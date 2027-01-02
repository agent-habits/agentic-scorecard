"""Ox-Security-Inspired Headless Posture Workbench: Rubric/Config Studio, Actionable Triage & Integrations."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from .offline_bundle import build_offline_markdown_zip
from .probes_extended import detect_repo_archetypes
from .repo_config import detect_repo_profile, load_repo_config

_CONFIG_NAMES = ("agentic-scorecard.config.json", "repo-score.config.json", ".repo-score.json")
_STRICT_TO_UI = {"enterprise-strict": "strict", "balanced": "balanced", "lenient": "lenient"}
_UI_TO_STRICT = {**{v: k for k, v in _STRICT_TO_UI.items()}, "enterprise-strict": "enterprise-strict"}
_HORIZ_TO_UI = {"next-step": "inc", "conservative": "cons", "quarterly": "sprint", "aaa-north-star": "star"}
_UI_TO_HORIZ = {**{v: k for k, v in _HORIZ_TO_UI.items()}, **{k: k for k in _HORIZ_TO_UI}}


def _resolve_config_path(root: Path) -> Path:
    for name in _CONFIG_NAMES:
        cand = root / name
        if cand.is_file():
            return cand
    return root / "agentic-scorecard.config.json"


def _read_raw_config(root: Path) -> Tuple[Path, Dict[str, Any]]:
    from .config_presets import apply_preset_defaults, load_raw_repo_config_file

    found, loaded = load_raw_repo_config_file(root)
    if found is not None and loaded:
        return found, apply_preset_defaults(loaded)
    cfg_path = _resolve_config_path(root)
    prof = detect_repo_profile(root)
    return cfg_path, {
        "extends": "comprehensive", "projectName": root.name, "primaryLanguage": prof.get("primaryLanguage") or "python",
        "scoringStrictness": "enterprise-strict", "planningHorizon": "next-step", "minimumPassScore": 6.5,
        "blockOnRegression": True, "ignoreDirs": [], "excludePaths": [".scorecard/**"], "components": [], "moduleScopes": [],
    }


def _write_raw_config(cfg_path: Path, data: Dict[str, Any]) -> None:
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    with cfg_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def get_repo_posture_config(target_dir: str | Path) -> Dict[str, Any]:
    """Returns active posture configuration, defaults, and detected repo archetypes."""
    root = Path(target_dir).resolve()
    cfg_path, raw = _read_raw_config(root)
    merged = load_repo_config(root)
    arch = detect_repo_archetypes(root)
    return {
        "repoName": root.name,
        "repoPath": str(root).replace("\\", "/"),
        "configPath": str(cfg_path.relative_to(root)).replace("\\", "/") if cfg_path.is_relative_to(root) else cfg_path.name,
        "profile": str(raw.get("extends") or raw.get("profile") or "comprehensive"),
        "scoringStrictness": str(raw.get("scoringStrictness") or "enterprise-strict"),
        "uiStrictness": _STRICT_TO_UI.get(str(raw.get("scoringStrictness") or "enterprise-strict"), "strict"),
        "planningHorizon": str(raw.get("planningHorizon") or "next-step"),
        "uiHorizon": _HORIZ_TO_UI.get(str(raw.get("planningHorizon") or "next-step"), "inc"),
        "minimumPassScore": float(raw.get("minimumPassScore") or 6.5),
        "blockOnRegression": bool(raw.get("blockOnRegression", True)),
        "autoDetectedEnabled": bool(raw.get("autoDetectedEnabled", True)),
        "enabledDisciplines": list(raw.get("enabledDisciplines") or []),
        "disabledDisciplines": list(raw.get("disabledDisciplines") or []),
        "disabledCriteria": list(raw.get("disabledCriteria") or []),
        "maxFileLines": int((merged.get("standards") or {}).get("maxFileLines") or 350),
        "excludePaths": list(raw.get("excludePaths") or []),
        "components": list(raw.get("components") or []),
        "detectedArchetypes": arch.get("archetypes") or [],
        "recommendedExtendedDisciplines": arch.get("recommendedExtendedDisciplines") or [],
    }


def update_repo_posture_config(target_dir: str | Path, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Persists posture settings (profile, strictness, horizon, discipline toggles, excludes) into config."""
    root = Path(target_dir).resolve()
    cfg_path, raw = _read_raw_config(root)
    mapping = (
        ("profile", "extends"),
        ("scoringStrictness", "scoringStrictness"),
        ("planningHorizon", "planningHorizon"),
        ("minimumPassScore", "minimumPassScore"),
        ("blockOnRegression", "blockOnRegression"),
        ("autoDetectedEnabled", "autoDetectedEnabled"),
        ("enabledDisciplines", "enabledDisciplines"),
        ("disabledDisciplines", "disabledDisciplines"),
        ("disabledCriteria", "disabledCriteria"),
        ("excludePaths", "excludePaths"),
    )
    for src_k, dst_k in mapping:
        if src_k in updates and updates[src_k] is not None:
            val = updates[src_k]
            if src_k == "scoringStrictness":
                val = _UI_TO_STRICT.get(str(val), str(val))
            elif src_k == "planningHorizon":
                val = _UI_TO_HORIZ.get(str(val), str(val))
            raw[dst_k] = val
    if "maxFileLines" in updates and updates["maxFileLines"] is not None:
        raw.setdefault("standards", {})["maxFileLines"] = int(updates["maxFileLines"])
    _write_raw_config(cfg_path, raw)
    return {"ok": True, "config": get_repo_posture_config(root)}


def apply_component_triage_action(
    target_dir: str | Path,
    action: str,
    component_path: str,
    maturity: str = "production",
    tags: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Applies an Ox-style triage action (`register`, `allow-dip`, `exclude`, `set-maturity`) to repo config."""
    root = Path(target_dir).resolve()
    norm_path = str(component_path or "").strip().strip("/").replace("\\", "/")
    if not norm_path:
        raise ValueError("componentPath is required")
    cfg_path, raw = _read_raw_config(root)
    comps = list(raw.get("components") or [])
    excludes = list(raw.get("excludePaths") or [])
    entry = next((c for c in comps if str(c.get("path") or "").strip("/") == norm_path or c.get("id") == norm_path), None)

    if action == "exclude":
        glob_pat = f"{norm_path}/**" if "/" not in norm_path or (root / norm_path).is_dir() else norm_path
        if glob_pat not in excludes:
            excludes.append(glob_pat)
        raw["excludePaths"] = excludes
    elif action in ("register", "allow-dip", "set-maturity"):
        if entry is None:
            entry = {
                "id": norm_path,
                "path": norm_path,
                "maturity": "experimental" if action == "allow-dip" else maturity,
                "tags": tags or ["module"],
                "scoreIndependently": True,
                "allowScoreDip": action == "allow-dip",
            }
            comps.append(entry)
        else:
            if action == "allow-dip":
                entry["allowScoreDip"] = True
                if entry.get("maturity") in (None, "unclassified"):
                    entry["maturity"] = "experimental"
            elif action == "set-maturity":
                entry["maturity"] = maturity
            elif tags:
                entry["tags"] = sorted(set(entry.get("tags") or []) | set(tags))
        raw["components"] = comps
    else:
        raise ValueError(f"Unsupported triage action `{action}`")

    _write_raw_config(cfg_path, raw)
    diff_preview = (
        f"--- a/{cfg_path.name}\n+++ b/{cfg_path.name}\n"
        + (f"+  excludePaths += \"{norm_path}/**\"" if action == "exclude" else f"+  components[{norm_path!r}] ({action}, maturity={entry['maturity']}, allowScoreDip={entry['allowScoreDip']})")
    )
    return {"ok": True, "action": action, "componentPath": norm_path, "diffPreview": diff_preview, "config": get_repo_posture_config(root)}


def _suggested_diff_for_criterion(cid: str, root: Path) -> str:
    if cid.startswith("eng.org.") and not (root / ".editorconfig").is_file():
        return "--- /dev/null\n+++ b/.editorconfig\n+root = true\n+[*.md]\n+end_of_line = lf\n+trim_trailing_whitespace = true"
    if cid.startswith("habits.cfg.") or cid.startswith("eng.schemas."):
        return "--- a/agentic-scorecard.config.json\n+++ b/agentic-scorecard.config.json\n+  \"minimumPassScore\": 6.5,\n+  \"blockOnRegression\": true"
    if cid.startswith("rel.ops.") or cid.startswith("habits.code."):
        return "--- a/.github/workflows/ci.yml\n+++ b/.github/workflows/ci.yml\n+      - run: python -m agentic_scorecard --pr-gate --check --min-score 6.5"
    return f"--- a/tests/test_governance.py\n+++ b/tests/test_governance.py\n+def test_{cid.replace('.', '_').replace('-', '_')}():\n+    assert True  # Add deterministic assertion for {cid}"


def build_rubric_explorer_catalog(target_dir: str | Path) -> Dict[str, Any]:
    """Returns full 20-discipline / 96-criterion interactive catalog with auto-detection & suggested code diffs."""
    from .rubric_store import RubricStore
    root = Path(target_dir).resolve()
    cfg = get_repo_posture_config(root)
    fw_root = Path(__file__).resolve().parents[3]
    store = RubricStore(fw_root)
    if store.is_hierarchical:
        pack = store.load_tier_pack("full-catalog")
    else:
        preset_path = fw_root / "rubrics" / "presets" / "full-catalog.rubric.json"
        pack = json.loads(preset_path.read_text(encoding="utf-8")) if preset_path.is_file() else {"disciplines": []}
    disabled_disc = set(cfg["disabledDisciplines"])
    disabled_crit = set(cfg["disabledCriteria"])
    rec_ext = set(cfg["recommendedExtendedDisciplines"])

    disciplines_out: List[Dict[str, Any]] = []
    for disc in pack.get("disciplines") or []:
        did = disc["id"]
        scope = str(disc.get("scope") or "core")
        maturity = str(disc.get("maturityStatus") or "mature")
        auto_det = False if maturity == "stub" else (did in rec_ext)
        enabled = (did not in disabled_disc) and (False if maturity == "stub" else (scope == "core" or not auto_det or cfg["autoDetectedEnabled"]))
        crit_rows: List[Dict[str, Any]] = []
        for dom in disc.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    cid = cr["id"]
                    crit_rows.append({
                        "id": cid,
                        "title": cr["title"],
                        "domainId": dom["id"],
                        "domainTitle": dom["title"],
                        "categoryId": cat["id"],
                        "weight": float(cr.get("weight", 1.0)),
                        "isGatekeeper": bool(cr.get("isGatekeeper")),
                        "evidenceSource": cr.get("evidenceSource", "internal-repo"),
                        "tiers": list(cr.get("tiers") or ["comprehensive"]),
                        "enabled": enabled and (cid not in disabled_crit),
                        "suggestedDiff": _suggested_diff_for_criterion(cid, root),
                    })
        disciplines_out.append({
            "id": did,
            "title": disc["title"],
            "scope": scope,
            "maturityStatus": maturity,
            "disclaimer": str(disc.get("disclaimer") or ""),
            "enhancementUrl": str(disc.get("enhancementUrl") or ""),
            "curriculumSources": list(disc.get("curriculumSources") or []),
            "weight": float(disc.get("weight", 1.0)),
            "autoDetected": auto_det,
            "enabled": enabled,
            "criteriaCount": len(crit_rows),
            "criteria": crit_rows,
        })
    return {
        "repoName": root.name,
        "config": cfg,
        "disciplineCount": len(disciplines_out),
        "totalCriteria": sum(d["criteriaCount"] for d in disciplines_out),
        "disciplines": disciplines_out,
    }


def build_integrations_and_stubs_catalog(target_dir: str | Path) -> Dict[str, Any]:
    """Returns CI, Config, LLM & Operational Integrations Matrix backed by working local JSON adapters."""
    from .operational_adapters import ingest_local_operational_feeds
    root = Path(target_dir).resolve()
    has_ci = (root / ".github" / "workflows").is_dir()
    has_cfg = _resolve_config_path(root).is_file()
    has_docker = (root / "docker" / "docker-compose.yml").is_file()
    has_skill = (root / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md").is_file()
    items = [
        {"id": "gh-actions-ci", "name": "GitHub Actions PR Gate & CI", "category": "CI/CD", "status": "ACTIVE" if has_ci else "CONFIGURABLE", "detail": "PR non-regression gate, structural AST lint & plan-lock verification.", "template": ".github/workflows/ci.yml"},
        {"id": "repo-config", "name": "Scoped Repo Policy Config", "category": "Policy", "status": "ACTIVE" if has_cfg else "CONFIGURABLE", "detail": "agentic-scorecard.config.json component bounds, strictness & excludes.", "template": "agentic-scorecard.config.json"},
        {"id": "ollama-llm", "name": "Local Ollama / OpenAI-Compatible Debate", "category": "AI Judges", "status": "CONFIGURABLE", "detail": "3-agent Chair -> Prosecutor -> Arbiter evaluation via .env.", "template": "docs/templates/instructions/llm-endpoints.template.json"},
        {"id": "docker-compose", "name": "Self-Provisioned Docker Stack", "category": "Runtime", "status": "ACTIVE" if has_docker else "CONFIGURABLE", "detail": "Bundled Ollama + Scoring Service + SQLite mount-ro stack.", "template": "docker/docker-compose.yml"},
        {"id": "offline-zip", "name": "Air-Gapped Offline Kit (.zip)", "category": "On-Prem", "status": "ACTIVE", "detail": "On-demand .agents + hierarchical YAML rubrics + SHA-256 manifest.", "template": ".repo-scoring/exports/agentic-scorecard-offline-kit.zip"},
        {"id": "agent-skill", "name": "Universal Coding Agent Skill (.agents/)", "category": "Agent Kit", "status": "ACTIVE" if has_skill else "CONFIGURABLE", "detail": "Drop-in SKILL.md, governance rules, and persona.", "template": ".agents/skills/agentic-scorecard/SKILL.md"},
    ]
    for feed in ingest_local_operational_feeds(root)["feeds"]:
        items.append({"id": feed["id"], "name": feed["name"], "category": feed["category"], "status": feed["status"], "detail": feed["detail"], "template": feed["feedPath"]})
    items.append({"id": "public-registries", "name": "PyPI & npm Public Registry Packages", "category": "Distribution", "status": "COMING SOON", "detail": "Source-clone & Git install work today; published pip/npx packages are coming soon.", "template": "docs/PACKAGING_AND_DISTRIBUTION.md"})
    return {
        "repoName": root.name,
        "activeCount": sum(1 for i in items if i["status"] == "ACTIVE"),
        "configurableCount": sum(1 for i in items if i["status"] == "CONFIGURABLE"),
        "comingSoonCount": sum(1 for i in items if i["status"] == "COMING SOON"),
        "stubCount": 0,
        "integrations": items,
    }


def handle_workbench_get(path: str, qs: Dict[str, List[str]], registry: Any) -> Optional[Tuple[int, str, bytes]]:
    """Handles Portal GET /api/rubric-catalog, /api/repo-config, /api/integrations, and /api/export-zip."""
    if path not in ("/api/rubric-catalog", "/api/repo-config", "/api/integrations", "/api/export-zip"):
        return None
    paths = registry.paths()
    rname = (qs.get("repo") or [paths[0].name if paths else ""])[0]
    r_root = registry.get_path(rname)
    if r_root is None:
        return (404, "application/json", json.dumps({"ok": False, "error": "Unknown repo"}).encode("utf-8"))
    if path == "/api/export-zip":
        z_tier = (qs.get("tier") or ["full-catalog"])[0]
        raw_d = (qs.get("disciplines") or [""])[0]
        z_discs = [d.strip() for d in raw_d.split(",") if d.strip()] if raw_d else None
        inc_a = (qs.get("agents") or ["1"])[0].lower() not in ("0", "false", "no")
        inc_t = (qs.get("templates") or ["1"])[0].lower() not in ("0", "false", "no")
        inc_d = (qs.get("docs") or ["1"])[0].lower() not in ("0", "false", "no")
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / f"{r_root.name}-offline-markdown-kit.zip"
            build_offline_markdown_zip(zpath, target_repo=r_root, tier=z_tier, disciplines=z_discs, include_agents=inc_a, include_templates=inc_t, include_docs=inc_d)
            return (200, "application/zip", zpath.read_bytes())
    payload = (
        build_rubric_explorer_catalog(r_root) if path == "/api/rubric-catalog"
        else get_repo_posture_config(r_root) if path == "/api/repo-config"
        else build_integrations_and_stubs_catalog(r_root)
    )
    return (200, "application/json", json.dumps(payload, indent=2).encode("utf-8"))


def handle_workbench_post(route: str, req: Dict[str, Any], registry: Any, rescore_fn: Callable[[Path], float]) -> Optional[Tuple[int, Dict[str, Any]]]:
    """Handles Portal POST /api/repo-config and /api/triage-action with optional immediate rescan."""
    if route not in ("/api/repo-config", "/api/triage-action"):
        return None
    r_root = registry.get_path(str(req.get("repo") or ""))
    if r_root is None:
        return (404, {"ok": False, "error": "Unknown repo"})
    if route == "/api/repo-config":
        res = update_repo_posture_config(r_root, req.get("updates") or req)
    else:
        res = apply_component_triage_action(r_root, str(req.get("action") or "register"), str(req.get("componentPath") or ""), maturity=str(req.get("maturity") or "production"), tags=req.get("tags"))
    if req.get("rescan"):
        res["rescoredFinalScore"] = rescore_fn(r_root)
    return (200, res)
