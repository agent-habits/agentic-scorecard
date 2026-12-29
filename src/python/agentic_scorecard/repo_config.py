"""
Configurable Per-Repository Standards, Profiler & Config/Integration Suggester.

Detects whether a target is `repo-scoring` itself or an external repository, merges
optional `repo-score.config.json` / `.repo-score.json` thresholds, excludes generated UI
and reference assets from noisy SRP penalties, and suggests tailored configs & integrations.
"""

from __future__ import annotations

import fnmatch
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

DEFAULT_IGNORE_DIRS = {
    "node_modules", ".git", "dist", "build", ".next", ".astro", "playwright-report",
    "test-results", "__pycache__", ".venv", "venv", ".pytest_cache", ".mypy_cache",
    ".ruff_cache", "tmp-ci-artifact", ".repo-scoring", "docker-data", "local-exports", "tmp", ".tmp",
}
IGNORED_LOCKFILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "uv.lock",
    "composer.lock", "Cargo.lock",
}
DEFAULT_EXCLUDE_GLOBS = ["**/components/ui/**", "**/vendor/**", "**/generated/**", "**/*.min.js"]
DEFAULT_SOURCE_CANDIDATES = (
    "src/python", "src/node", "src/portal", "src/scripts", "python", "src", "backend", "frontend/src", "app", "lib",
    "packages", "services", "bin", "js", "src/scripts", "wrappers", "games", "levels",
)
DEFAULT_DATA_DIRS = ("reference", "data", "static")
DEFAULT_REPO_STANDARDS: Dict[str, Any] = {
    "idealFileLines": 500,
    "hardCeilingLines": 1000,
    "maxSourceFileBytes": 256 * 1024,
    "maxJsonBytes": 512 * 1024,
}


def is_self_repo(root_dir: str | Path) -> bool:
    """True only when inspecting `agentic-scorecard` itself."""
    root = Path(root_dir).resolve()
    return (root / "src" / "python" / "agentic_scorecard" / "engine.py").exists() and (
        root / "rubrics" / "source" / "RUBRIC_FORMAT_SPEC.md"
    ).exists()


def should_exclude_relpath(rel_path: str, exclude_patterns: List[str]) -> bool:
    """Evaluates glob & subtree exclusions cleanly across POSIX/Windows relative paths."""
    rel = rel_path.replace("\\", "/").lstrip("./")
    for raw_pat in exclude_patterns or []:
        pat = str(raw_pat).replace("\\", "/").lstrip("./")
        if not pat:
            continue
        if pat.startswith("**/") and pat.endswith("/**"):
            token = pat[3:-3].strip("/")
            if token and (f"/{token}/" in f"/{rel}" or rel.startswith(f"{token}/")):
                return True
        if pat.endswith("/**"):
            prefix = pat[:-3].rstrip("/")
            if rel == prefix or rel.startswith(f"{prefix}/"):
                return True
        if fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(f"/{rel}", pat):
            return True
    return False


def check_gitignore_covers_workspace(target_dir: str | Path = ".") -> bool:
    """True if target repo's root `.gitignore` already ignores `.repo-scoring`."""
    gi = Path(target_dir).resolve() / ".gitignore"
    if not gi.is_file():
        return False
    return ".repo-scoring" in gi.read_text(encoding="utf-8", errors="ignore")


def ensure_repo_scoring_workspace(
    target_dir: str | Path = ".",
    update_gitignore: bool = False,
    ensure_local_git_exclude: bool = True,
) -> Dict[str, str]:
    """Ensures `<target_repo>/.repo-scoring/` holds DB, reports & temp files with Git ignore protection."""
    root = Path(target_dir).resolve()
    ws, reports_dir, tmp_dir = root / ".repo-scoring", root / ".repo-scoring" / "reports", root / ".repo-scoring" / "tmp"
    try:
        reports_dir.mkdir(parents=True, exist_ok=True)
        tmp_dir.mkdir(parents=True, exist_ok=True)
        probe = tmp_dir / ".write_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        if not (ws / ".gitignore").exists():
            (ws / ".gitignore").write_text("*\n!config.json\n!.gitignore\n", encoding="utf-8")
    except OSError:
        base = Path(os.environ["REPO_SCORE_DB_PATH"]).parent if os.environ.get("REPO_SCORE_DB_PATH") else Path(tempfile.gettempdir()) / "agentic-scorecard"
        ws = base / "workspaces" / (root.name or "target")
        reports_dir, tmp_dir = ws / "reports", ws / "tmp"
        reports_dir.mkdir(parents=True, exist_ok=True)
        tmp_dir.mkdir(parents=True, exist_ok=True)
        return {"workspaceDir": str(ws).replace("\\", "/"), "dbPath": str(ws / "scores.db").replace("\\", "/"), "reportsDir": str(reports_dir).replace("\\", "/"), "tmpDir": str(tmp_dir).replace("\\", "/"), "gitignoreStatus": "readonly_target_fallback"}
    status = "root_gitignore"
    if not check_gitignore_covers_workspace(root):
        if update_gitignore:
            root_gi = root / ".gitignore"
            existing = root_gi.read_text(encoding="utf-8", errors="ignore") if root_gi.is_file() else ""
            root_gi.write_text(f"{existing}{'' if not existing or existing.endswith(chr(10)) else chr(10)}.repo-scoring/\n", encoding="utf-8")
        elif ensure_local_git_exclude and (root / ".git" / "info").is_dir():
            excl = root / ".git" / "info" / "exclude"
            existing = excl.read_text(encoding="utf-8", errors="ignore") if excl.is_file() else ""
            if ".repo-scoring" not in existing:
                excl.write_text(f"{existing}{'' if not existing or existing.endswith(chr(10)) else chr(10)}.repo-scoring/\n", encoding="utf-8")
            status = "local_git_exclude"
        else:
            status = "workspace_gitignore_only"
    return {"workspaceDir": str(ws).replace("\\", "/"), "dbPath": str(ws / "scores.db").replace("\\", "/"), "reportsDir": str(reports_dir).replace("\\", "/"), "tmpDir": str(tmp_dir).replace("\\", "/"), "gitignoreStatus": status}


def load_repo_config(target_dir: str | Path = ".") -> Dict[str, Any]:
    """Loads `agentic-scorecard.config.json`, `repo-score.config.json`, `.repo-score.json`, or `.repo-scoring/config.json`."""
    root = Path(target_dir).resolve()
    cands = ("agentic-scorecard.config.json", "repo-score.config.json", ".repo-score.json", ".repo-scoring/config.json")
    cfg_path = next((root / name for name in cands if (root / name).is_file()), None)
    raw: Dict[str, Any] = {}
    if cfg_path:
        try:
            raw = json.loads(cfg_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            raw = {}

    std = {**DEFAULT_REPO_STANDARDS, **(raw.get("standards") or {})}
    ignore_dirs = set(DEFAULT_IGNORE_DIRS) | set(raw.get("ignoreDirs") or [])
    exclude_paths = list(raw["excludePaths"]) if "excludePaths" in raw else list(DEFAULT_EXCLUDE_GLOBS)
    return {
        **raw,
        "configFound": cfg_path is not None,
        "configPath": str(cfg_path.relative_to(root)).replace("\\", "/") if cfg_path else None,
        "isSelfRepo": is_self_repo(root),
        "standards": std,
        "sourceDirs": list(raw.get("sourceDirs") or []),
        "ignoreDirs": sorted(ignore_dirs),
        "excludePaths": exclude_paths,
        "commitPostureSnapshot": bool(raw.get("commitPostureSnapshot", False)),
        "postureSnapshotPath": str(raw.get("postureSnapshotPath") or ".scorecard/posture").strip("/") or ".scorecard/posture",
        "moduleScopes": list(raw.get("moduleScopes") or []),
        "discovery": dict(raw.get("discovery") or {}),
        "llm": dict(raw.get("llm") or {}),
    }


def resolve_posture_output_paths(target_dir: str | Path = ".", cfg: Dict[str, Any] | None = None, force_commit: bool = False) -> Dict[str, Any]:
    """Resolves ephemeral `.repo-scoring/reports/` and optional configured committed posture snapshot path."""
    root = Path(target_dir).resolve()
    eff = cfg if cfg is not None else load_repo_config(root)
    ephemeral_dir = ensure_repo_scoring_workspace(root)["reportsDir"]
    commit_enabled = bool(force_commit or eff.get("commitPostureSnapshot", False))
    rel_posture = str(eff.get("postureSnapshotPath") or ".scorecard/posture").strip("/").replace("\\", "/")
    committed_dir = str((root / rel_posture).resolve()).replace("\\", "/") if commit_enabled else None
    return {
        "ephemeralReportsDir": ephemeral_dir,
        "commitPostureSnapshot": commit_enabled,
        "postureSnapshotRelPath": rel_posture,
        "committedPostureDir": committed_dir,
    }


def resolve_line_limits_for_file(rel_path: str, cfg: Dict[str, Any]) -> Tuple[int, int]:
    """Returns `(ideal_lines, hard_ceiling_lines)` honoring matching `moduleScopes` first."""
    rel = rel_path.replace("\\", "/").lstrip("./")
    std = cfg.get("standards") or DEFAULT_REPO_STANDARDS
    ideal = int(std.get("idealFileLines", 350))
    hard = int(std.get("hardCeilingLines", 600))
    for scope in cfg.get("moduleScopes") or []:
        sp = str(scope.get("path", "")).replace("\\", "/").strip("/")
        if sp and (rel == sp or rel.startswith(f"{sp}/")) and scope.get("maxFileLines"):
            limit = int(scope["maxFileLines"])
            return limit, max(limit, hard)
    return ideal, hard


def resolve_effective_project_root(root_dir: str | Path = ".") -> Path:
    """Detects nested project root `<repo>/<repoName>/` when root only wraps an inner repo directory."""
    root = Path(root_dir).resolve()
    nested = root / root.name
    if nested.is_dir() and not (root / "AGENTS.md").exists() and not (root / "README.md").exists():
        if any((nested / m).exists() for m in ("README.md", "AGENTS.md", "frontend", "src", ".github")):
            return nested
    return root


def detect_repo_profile(target_dir: str | Path = ".") -> Dict[str, Any]:
    """Auto-discovers repository structure, nested roots, agent docs, analyzers, and tests."""
    root = Path(target_dir).resolve()
    eff = resolve_effective_project_root(root)
    rel_of = lambda p: str(p.relative_to(root)).replace("\\", "/")
    top_entries = {p.name.lower(): p.name for p in eff.iterdir()} if eff.exists() else {}
    src_set = {d for d in DEFAULT_SOURCE_CANDIDATES if (root / d).exists()} | {rel_of(eff / d) for d in DEFAULT_SOURCE_CANDIDATES if (eff / d).exists()}
    for sub in root.iterdir():
        if sub.is_dir() and sub.name not in DEFAULT_IGNORE_DIRS and (sub / "frontend" / "src").is_dir():
            src_set.add(rel_of(sub / "frontend" / "src"))
    src_dirs = sorted(src_set)
    data_dirs = [d for d in DEFAULT_DATA_DIRS if (root / d).exists() or (eff / d).exists()]
    ui_dirs = sorted({rel_of(base / d) for base in {root, eff} for d in ("frontend/src/components/ui", "src/components/ui") if (base / d).exists()})

    agent_docs: List[str] = []
    for cand in ("agents.md", "claude.md", "copilot-instructions.md", "llm_operating_guide.md", "project_context.md"):
        if cand in top_entries:
            agent_docs.append(rel_of(eff / top_entries[cand]))
    for base in {root, eff}:
        for rel in (".agent-directives", ".agents", ".github/copilot-instructions.md", "wiki", "docs"):
            if (base / rel).exists():
                agent_docs.append(rel_of(base / rel))

    analyzer_cands = (
        "pytest.ini", "pyproject.toml", "ruff.toml", "mypy.ini", "tsconfig.json", "frontend/tsconfig.json",
        "eslint.config.js", "eslint.config.mjs", "frontend/eslint.config.js", "Dockerfile", "docker-compose.yml",
        ".pre-commit-config.yaml", "package.json",
    )
    analyzers = [rel_of(base / a) for base in {root, eff} for a in analyzer_cands if (base / a).exists()]
    for base in {root, eff}:
        wf_dir = base / ".github" / "workflows"
        if wf_dir.is_dir():
            analyzers.extend(rel_of(p) for p in sorted(wf_dir.glob("*.yml")))

    test_files: List[str] = []
    for dirpath, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in dirs if d not in DEFAULT_IGNORE_DIRS and not d.endswith(".egg-info")]
        for fn in filenames:
            if fn.endswith((".test.mjs", ".test.js", ".test.ts", ".test.tsx", "_test.py")) or (fn.startswith("test_") and fn.endswith(".py")):
                test_files.append(rel_of(Path(dirpath) / fn))

    return {
        "repoName": root.name,
        "effectiveRoot": str(eff).replace("\\", "/"),
        "sourceDirs": src_dirs,
        "dataDirs": data_dirs,
        "generatedUiDirs": ui_dirs,
        "agentDocs": sorted(set(agent_docs)),
        "staticAnalyzers": sorted(set(analyzers)),
        "testFilesCount": len(test_files),
        "testFilesSample": sorted(test_files)[:12],
        "hasSecurityDoc": "security.md" in top_entries,
        "hasLicense": "license" in top_entries or "license.md" in top_entries,
        "hasContributing": "contributing.md" in top_entries,
        "hasEnvExample": (root / ".env.example").exists() or (eff / ".env.example").exists(),
        "hasGitignore": (root / ".gitignore").exists() or (eff / ".gitignore").exists(),
        "hasHusky": (root / ".husky").exists() or (eff / ".husky").exists(),
        "hasLegacyDir": (root / "legacy").is_dir(),
        "hasDocker": any((b / f).exists() for b in (root, eff) for f in ("Dockerfile", "docker-compose.yml")),
        "hasCiWorkflow": (root / ".github" / "workflows").is_dir() or (eff / ".github" / "workflows").is_dir(),
        "hasOperationalConfig": (root / "docs" / "templates" / "operational").is_dir(),
    }


def suggest_repo_config_and_integrations(target_dir: str | Path = ".") -> Dict[str, Any]:
    """Builds a tailored `repo-score.config.json` recommendation and missing operational integrations."""
    root = Path(target_dir).resolve()
    cfg = load_repo_config(root)
    prof = detect_repo_profile(root)
    excludes = [f"{d}/**" for d in prof["generatedUiDirs"]] + [f"{d}/**" for d in prof["dataDirs"]]
    if prof.get("hasLegacyDir"):
        excludes.append("legacy/**")
    if (root / "js" / "levels").is_dir():
        excludes.append("js/levels/**")
    if (root / "js" / "stories").is_dir() and any(p.is_file() and (p.stat().st_size > 65536 or len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) > 1000) for p in (root / "js" / "stories").rglob("*")):
        excludes.append("js/stories/**")
    if not excludes:
        excludes = list(DEFAULT_EXCLUDE_GLOBS)

    scopes = []
    for sd in prof["sourceDirs"]:
        if sd in ("backend", "python", "src", "frontend/src", "wrappers", "src/scripts"):
            scopes.append({
                "id": sd,
                "path": sd,
                "maxFileLines": 700 if sd in ("backend", "frontend/src") else 500,
                "customInstructions": f"Keep hand-authored `{sd}` modules cohesive and unit-tested.",
            })

    default_comps = [{"id": s["id"].replace("/", "-"), "path": s["path"], "maturity": "production", "scoreIndependently": True, "allowScoreDip": False} for s in scopes]
    for ddir in prof["dataDirs"]:
        default_comps.append({"id": ddir.replace("/", "-"), "path": ddir, "maturity": "production", "tags": ["data"], "scoreIndependently": True, "allowScoreDip": False})
    suggested = {
        "extends": "comprehensive",
        "projectName": prof["repoName"],
        "minimumPassScore": 6.5,
        "blockOnRegression": True,
        "sourceDirs": prof["sourceDirs"] or ["src"],
        "excludePaths": excludes,
        "standards": {"idealFileLines": 500, "hardCeilingLines": 1000, "maxSourceFileBytes": 262144},
        "moduleScopes": scopes,
        "components": default_comps,
        "versionMigrations": {"renamedCriteria": {}, "deprecatedCriteria": []},
        "llm": {"maxBatches": "all", "numCtx": 8192, "maxChunkChars": 11000, "chunkOverlapLines": 20},
    }

    recs = []
    if not cfg["configFound"]:
        recs.append(f"Add `repo-score.config.json` or `.repo-scoring/config.json` so SRP, source dirs (`{', '.join(prof['sourceDirs'])}`), and excludes reflect project conventions.")
    if not check_gitignore_covers_workspace(root):
        recs.append("Add `.repo-scoring/` to root `.gitignore` (or run `repo-score --init-workspace`) so local SQLite history & reports stay untracked.")
    if prof["generatedUiDirs"]:
        recs.append(f"Exclude generated UI library files (`{', '.join(prof['generatedUiDirs'])}`) from hand-authored SRP penalties.")
    if prof["dataDirs"]:
        recs.append(f"Classify reference/data directories (`{', '.join(prof['dataDirs'])}`) separately from authored source code coverage & LLM batches.")

    missing_ops = [
        {"id": "op-ci-telemetry", "area": "CI & Test Flake Telemetry", "status": "missing", "recommendation": "Register GitHub Actions pass/duration/flake metrics (`docs/templates/operational/ci-test-telemetry-api.template.json`) into `external-operational` runs."},
        {"id": "op-ticket-velocity", "area": "Issue & PR Cycle-Time Feed", "status": "missing", "recommendation": "Connect GitHub Issues / Linear velocity metrics (`docs/templates/operational/ticket-system-api.template.json`) for delivery outcome scoring."},
        {"id": "op-sre-finops", "area": "Runtime Observability & Cost Feed", "status": "missing", "recommendation": "Wire backend runtime latency, error-budget, and LLM token cost telemetry (`observability-and-finops-api.template.json`)."},
        {"id": "op-pr-regression-gate", "area": "PR Non-Regression CI Gate", "status": "missing", "recommendation": "Add `repo-scoring` PR workflow gate (`action.yml`) comparing PR branch scores against `main` baseline."},
    ]
    return {
        "configFound": cfg["configFound"],
        "existingConfigPath": cfg["configPath"],
        "detectedProfile": prof,
        "suggestedConfig": suggested,
        "configRecommendations": recs,
        "missingOperationalIntegrations": missing_ops,
    }
