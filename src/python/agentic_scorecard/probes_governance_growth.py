"""Deterministic enablement probes for minimal footprint, ADR guides, behavioral tests,
collaboration ergonomics, scalability/DR, and enterprise supportability/SIEM readiness.

All checks are read-only, zero-dependency, and gracefully handle repos without git history
or optional tooling so scores act as constructive enablement guides rather than blockers.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_SKIP_DIRS = {".git", "node_modules", "__pycache__", ".repo-scoring", "dist", "build", ".venv", "venv"}
_CODE_EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".go", ".rs", ".java", ".cs"}
_MOCK_RE = re.compile(r"\b(?:unittest\.mock|MagicMock|patch\(|jest\.mock|vi\.mock|sinon\.)\b")
_BEHAV_NAME_RE = re.compile(r"(?:e2e|integration|contract|workflow|system|api_v1|playwright|spec\.|smoke|portal)", re.I)


def _eval_obj(score: float, evidence: List[str], detractors: List[str], next_steps: List[str]) -> Dict[str, Any]:
    sc = round(max(1.0, min(10.0, float(score))), 2)
    rem = round(max(0.0, 10.0 - sc), 2)
    return {
        "score": sc,
        "evidence": evidence,
        "detractors": [{"severity": "advisory" if sc >= 5.5 else "minor", "issue": d, "impactPoints": round(rem / max(1, len(detractors)), 2)} for d in detractors if d],
        "nextSteps": [{"action": ns, "expectedDelta": round(min(2.5, rem / max(1, len(next_steps))), 2), "targetScore": min(10.0, round(sc + 1.5, 2))} for ns in next_steps if ns],
    }


def _git_recent_diff_stats(root: Path, limit: int = 15) -> Optional[Tuple[int, float, float]]:
    if not (root / ".git").exists():
        return None
    try:
        proc = subprocess.run(
            ["git", "log", f"-n{limit}", "--shortstat", "--format=COMMIT"],
            cwd=str(root), capture_output=True, text=True, timeout=3, check=False,
        )
        if proc.returncode != 0:
            return None
        files_per: List[int] = []
        loc_per: List[int] = []
        for ln in proc.stdout.splitlines():
            mf = re.search(r"(\d+)\s+file", ln)
            if mf:
                files_per.append(int(mf.group(1)))
                ins = sum(int(x) for x in re.findall(r"(\d+)\s+insertion", ln))
                dels = sum(int(x) for x in re.findall(r"(\d+)\s+deletion", ln))
                loc_per.append(ins + dels)
        if not files_per:
            return None
        files_per.sort(); loc_per.sort()
        mid = len(files_per) // 2
        return len(files_per), float(files_per[mid]), float(loc_per[mid])
    except (OSError, subprocess.SubprocessError):
        return None


def _count_runtime_deps(root: Path) -> int:
    count = 0
    pkg = root / "package.json"
    if pkg.is_file():
        try:
            deps = json.loads(pkg.read_text(encoding="utf-8", errors="ignore")).get("dependencies") or {}
            if isinstance(deps, dict):
                count += len(deps)
        except (OSError, json.JSONDecodeError, ValueError):
            pass
    pyp = root / "pyproject.toml"
    if pyp.is_file():
        m = re.search(r"(?ms)^dependencies\s*=\s*\[(.*?)\]", pyp.read_text(encoding="utf-8", errors="ignore"))
        if m:
            count += len(re.findall(r'["\'][A-Za-z0-9._-]+', m.group(1)))
    return count


def _probe_minimal_footprint(root: Path, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    p = params or {}
    t_med, t_deps, t_cf, t_cl = int(p.get("targetMedianFileLines", 180)), int(p.get("maxRuntimeDependencies", 8)), int(p.get("maxMedianCommitFiles", 8)), int(p.get("maxMedianCommitLoc", 450))
    line_counts: List[int] = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in _SKIP_DIRS]
        for fn in fns:
            fp = Path(dp) / fn
            if fp.suffix.lower() in _CODE_EXTS and fp.stat().st_size <= 262144:
                try:
                    line_counts.append(len(fp.read_text(encoding="utf-8", errors="ignore").splitlines()))
                except OSError:
                    pass
    line_counts.sort()
    median_loc = line_counts[len(line_counts) // 2] if line_counts else 0
    deps = _count_runtime_deps(root)
    git_stat = _git_recent_diff_stats(root)
    score = 5.5
    ev: List[str] = [f"Scanned {len(line_counts)} source file(s) (median {median_loc} lines); runtime dependencies: {deps}."]
    det: List[str] = []
    nxt: List[str] = []
    if median_loc and median_loc <= t_med:
        score += 1.5
    elif median_loc <= int(t_med * 1.55):
        score += 0.8
    else:
        det.append(f"Median source file length ({median_loc} lines) exceeds target {t_med} lines.")
        nxt.append("Extract secondary concerns from large modules and delete unused helpers.")
    if deps == 0:
        score += 1.2
    elif deps <= t_deps:
        score += 0.6
    else:
        det.append(f"Runtime dependency count ({deps}) exceeds preferred max ({t_deps}).")
        nxt.append("Audit runtime dependencies and replace trivial packages with standard-library calls.")
    if git_stat:
        n_c, med_f, med_l = git_stat
        ev.append(f"Recent {n_c} git commit(s): median {med_f:.0f} file(s) and {med_l:.0f} changed line(s) per commit.")
        if med_f <= t_cf and med_l <= t_cl:
            score += 1.2
        elif med_f <= int(t_cf * 1.85):
            score += 0.5
        else:
            det.append(f"Recent commits average a wide blast radius (median {med_f:.0f} files, {med_l:.0f} lines).")
            nxt.append("Keep changes scoped to one intent per commit so reviews stay fast and reversible.")
    else:
        nxt.append("Initialize or expose git commit history to enable atomic diff-footprint tracking.")
    if not nxt:
        nxt.append("Maintain lean diffs and periodically prune obsolete helpers or dormant flags.")
    return _eval_obj(score, ev, det, nxt)


def _probe_adr_guides(root: Path) -> Dict[str, Any]:
    has = lambda *p: root.joinpath(*p).exists()
    adr_dirs = [p for p in ("docs/adr", "adr", "docs/decisions", "architecture/decisions") if (root / p).is_dir()]
    adr_count = sum(len(list((root / d).glob("*.md"))) for d in adr_dirs)
    guides = [g for g in ("AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "README.md", "docs/FRAMEWORK_ARCHITECTURE.md") if has(g)]
    pr_tpl = has(".github", "PULL_REQUEST_TEMPLATE.md") or has(".github", "PULL_REQUEST_TEMPLATE")
    roadmap = has("CHANGELOG.md") or has("ROADMAP.md") or has("src", "portal", "ROADMAP.md")
    score = 2.5 + min(2.5, adr_count * 0.5) + min(2.5, len(guides) * 0.55) + (1.0 if pr_tpl else 0.0) + (0.8 if roadmap else 0.0)
    ev = [f"ADRs found: {adr_count} across {adr_dirs or ['none']}; guides: {guides or ['none']}; PR template: {pr_tpl}; roadmap/changelog: {roadmap}."]
    det, nxt = [], []
    if adr_count == 0:
        det.append("No numbered ADR directory detected for recording architecture decisions.")
        nxt.append("Add docs/adr/ with short numbered ADRs capturing context, options, and trade-offs.")
    if not (has("AGENTS.md") or has("CONTRIBUTING.md")):
        det.append("Missing AGENTS.md or CONTRIBUTING.md workflow guide.")
        nxt.append("Add a concise 1-page contributor & agent guide explaining how to test and record changes.")
    if not pr_tpl:
        det.append("No PR template found to guide intent and rollback recording.")
        nxt.append("Add .github/PULL_REQUEST_TEMPLATE.md capturing intent, verification, and rollback notes.")
    return _eval_obj(score, ev, det, nxt or ["Keep ADR index and workflow guides linked when conventions evolve."])


def _probe_behavioral_tests(root: Path, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    p = params or {}
    min_ratio, max_mock = float(p.get("minBehavioralRatioPct", 25)) / 100.0, float(p.get("maxMockDensityPerFile", 4.0))
    test_files: List[Path] = []
    behav_files = 0
    mock_hits = 0
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in _SKIP_DIRS]
        for fn in fns:
            rel = str((Path(dp) / fn).relative_to(root)).replace("\\", "/")
            if not re.search(r"(^|/)tests?/|test_|_test\.|\.test\.|\.spec\.|/e2e/", rel, re.I):
                continue
            fp = Path(dp) / fn
            if fp.suffix.lower() not in {".py", ".js", ".mjs", ".ts", ".tsx"}:
                continue
            test_files.append(fp)
            if _BEHAV_NAME_RE.search(rel):
                behav_files += 1
            try:
                if fp.stat().st_size <= 262144:
                    mock_hits += len(_MOCK_RE.findall(fp.read_text(encoding="utf-8", errors="ignore")))
            except OSError:
                pass
    total = len(test_files)
    ratio = round(behav_files / total, 2) if total else 0.0
    mock_density = round(mock_hits / total, 2) if total else 0.0
    score = 2.0 if total == 0 else (5.0 + min(2.6, behav_files * 0.35) + (1.2 if ratio >= min_ratio else 0.4) - (1.0 if mock_density > max_mock else 0.0))
    ev = [f"Test files: {total}; behavioral/integration/E2E files: {behav_files} ({int(ratio * 100)}%, target >= {int(min_ratio * 100)}%); mock density: {mock_density}/file (max {max_mock})."]
    det, nxt = [], []
    if total == 0:
        det.append("No automated test files discovered.")
        nxt.append("Start with one durable end-to-end smoke test covering the core user flow.")
    elif behav_files == 0:
        det.append("No behavioral, integration, or E2E test suites detected alongside unit checks.")
        nxt.append("Promote key product workflows into durable API, CLI, or E2E behavioral tests.")
    if mock_density > max_mock:
        det.append(f"Elevated mock density ({mock_density}/test file > {max_mock}) can make suites brittle during refactors.")
        nxt.append("Prefer asserting real observable contracts and prune temporary mock-heavy scaffolding.")
    return _eval_obj(score, ev, det, nxt or ["Review suites periodically to keep durable behavior specs lean and fast."])


def _probe_collaboration_extensibility(root: Path) -> Dict[str, Any]:
    has = lambda *p: root.joinpath(*p).exists()
    signals = {
        "CONTRIBUTING.md": has("CONTRIBUTING.md"),
        "CODEOWNERS": has(".github", "CODEOWNERS") or has("CODEOWNERS"),
        "examples": (root / "examples").is_dir(),
        "extensionManifests": has("examples", "custom-rubric-extension", "extension.manifest.yaml") or has("plugins") or has("src", "plugins"),
        "oneCommandDev": has("package.json") or has("pyproject.toml") or has("Makefile"),
        "readme": has("README.md"),
    }
    found = [k for k, v in signals.items() if v]
    score = 3.0 + len(found) * 1.05
    ev = [f"Collaboration & extensibility signals ({len(found)}/{len(signals)}): {', '.join(found) or 'none'}."]
    det, nxt = [], []
    if not signals["CONTRIBUTING.md"]:
        det.append("Missing CONTRIBUTING.md onboarding guide.")
        nxt.append("Document local setup, branch/PR workflow, and test commands in CONTRIBUTING.md.")
    if not signals["CODEOWNERS"]:
        det.append("No CODEOWNERS file defining review ownership.")
        nxt.append("Add .github/CODEOWNERS to clarify module stewardship for collaborators.")
    if not signals["examples"]:
        det.append("No runnable examples/ directory found for adopters or extenders.")
        nxt.append("Add a minimal runnable example demonstrating extension or integration usage.")
    return _eval_obj(score, ev, det, nxt or ["Validate examples in CI so onboarding guides remain trustworthy."])


def _probe_scalability_dr(root: Path) -> Dict[str, Any]:
    docker_path = next((p for p in ("docker/docker-compose.yml", "docker-compose.yml", "Dockerfile") if (root / p).exists()), "")
    dr_doc_path = next((p for p in ("docker/README.md", "docs/RECOVERY.md", "docs/FRAMEWORK_ARCHITECTURE.md") if (root / p).exists()), "")
    health_path = ""
    atomic_path = ""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in _SKIP_DIRS]
        for fn in fns:
            fp = Path(dp) / fn
            if fp.suffix.lower() not in {".py", ".js", ".mjs", ".ts"} or fp.stat().st_size > 200000:
                continue
            try:
                txt = fp.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            rel = fp.relative_to(root).as_posix()
            if not health_path and ("/health" in txt or "healthcheck" in txt.lower()):
                health_path = rel
            if not atomic_path and ("os.replace(" in txt or "mkstemp(" in txt or "renameSync(" in txt):
                atomic_path = rel
            if health_path and atomic_path:
                break
        if health_path and atomic_path:
            break
    found_count = sum(1 for p in (atomic_path, health_path, docker_path, dr_doc_path) if p)
    score = 3.5 + (1.8 if atomic_path else 0.0) + (1.6 if health_path else 0.0) + (1.4 if docker_path else 0.0) + (1.0 if dr_doc_path else 0.0)
    ev = [f"Scalability/DR signals ({found_count}/4): atomic={atomic_path or 'none'}, health={health_path or 'none'}, container={docker_path or 'none'}, docs={dr_doc_path or 'none'}."]
    det, nxt = [], []
    if not atomic_path:
        det.append("No atomic temp-file/rename persistence pattern detected.")
        nxt.append("Write critical state files via temp file + atomic replace to avoid corruption.")
    if not health_path:
        det.append("No `/health` or readiness check detected.")
        nxt.append("Add a lightweight health/readiness check for deployments and automated monitors.")
    if not docker_path:
        det.append("No container/Compose deployment definition detected.")
        nxt.append("Consider adding a reproducible container runtime for isolated scaling and recovery.")
    return _eval_obj(score, ev, det, nxt or ["Document and periodically rehearse backup/restore recovery steps."])


def _probe_enterprise_siem(root: Path) -> Dict[str, Any]:
    sec_path = next((p for p in ("SECURITY.md", "SUPPORT.md") if (root / p).exists()), "")
    siem_path = ""
    trace_path = ""
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in _SKIP_DIRS]
        for fn in fns:
            fp = Path(dp) / fn
            if fp.suffix.lower() not in {".py", ".js", ".mjs", ".ts"} or fp.stat().st_size > 200000:
                continue
            try:
                txt = fp.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            rel = fp.relative_to(root).as_posix()
            low = txt.lower()
            if not siem_path and ("siem" in low or "cef" in low or "jsonl" in low):
                siem_path = rel
            if not trace_path and ("provenance" in low or "audit" in low or "correlation" in low):
                trace_path = rel
            if siem_path and trace_path:
                break
        if siem_path and trace_path:
            break
    found_count = sum(1 for p in (siem_path, trace_path, sec_path) if p)
    score = 3.5 + (2.0 if siem_path else 0.0) + (1.8 if trace_path else 0.0) + (1.7 if sec_path else 0.0)
    ev = [f"Enterprise supportability signals ({found_count}/3): siem={siem_path or 'none'}, audit={trace_path or 'none'}, doc={sec_path or 'none'}."]
    det, nxt = [], []
    if not siem_path:
        det.append("No structured JSONL/SIEM audit export adapter detected.")
        nxt.append("Emit secret-free JSONL/webhook audit events compatible with SIEM collectors.")
    if not trace_path:
        det.append("No explicit audit/provenance correlation trail detected.")
        nxt.append("Attach run/action IDs to key mutations for end-to-end support traceability.")
    if not sec_path:
        det.append("Missing SECURITY.md or SUPPORT.md disclosure/support guide.")
        nxt.append("Add SECURITY.md with contact and vulnerability triage guidance.")
    return _eval_obj(score, ev, det, nxt or ["Keep SIEM event schemas redacted and verify delivery in staging."])


def evaluate_governance_growth_probes(root: Path, cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Dict[str, Any]]:
    """Evaluates all 6 new enablement criteria across both internal and external repos."""
    cp = (cfg or {}).get("criterionParameters") or {}
    return {
        "eng.solid.minimal-footprint-and-parsimony": _probe_minimal_footprint(root, cp.get("eng.solid.minimal-footprint-and-parsimony")),
        "prod.trace.adr-guides-and-dev-playbook": _probe_adr_guides(root),
        "qual.testing.behavioral-vs-ephemeral-tests": _probe_behavioral_tests(root, cp.get("qual.testing.behavioral-vs-ephemeral-tests")),
        "ux.dx.collaboration-and-extensibility-readiness": _probe_collaboration_extensibility(root),
        "rel.persist.scalability-robustness-and-dr": _probe_scalability_dr(root),
        "rel.obs.enterprise-supportability-and-siem": _probe_enterprise_siem(root),
    }


__all__ = ["evaluate_governance_growth_probes"]
