"""Commented `scorecard.yaml` Loader, 4 Governance Presets & 6-Layer Config Provenance Explainer."""
from __future__ import annotations

import copy
import difflib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .yaml_codec import dumps_yaml, loads_yaml

CONFIG_FILE_CANDIDATES: Tuple[str, ...] = (
    "scorecard.yaml", "scorecard.yml", "agentic-scorecard.config.yaml", "agentic-scorecard.config.yml",
    "agentic-scorecard.config.json", "repo-score.config.json", ".repo-score.json", ".repo-scoring/config.json",
)
GOVERNANCE_PRESETS: Dict[str, Dict[str, Any]] = {
    "prototype-solo": {
        "id": "prototype-solo", "label": "Prototype / Solo",
        "summary": "Fast observational posture with relaxed sizing bounds and lite depth.",
        "recommendedFor": "Experiments, hackathons, and solo prototypes.",
        "profile": "lite", "enforcement": "observe-only", "scoringStrictness": "lenient",
        "minimumPassScore": 5.0, "blockOnRegression": False,
        "standards": {"idealFileLines": 750, "hardCeilingLines": 1500, "maxSourceFileBytes": 524288, "maxJsonBytes": 1048576},
    },
    "team-production": {
        "id": "team-production", "label": "Team Production",
        "summary": "Balanced defaults, standard depth, and advisory posture without hard CI blocks.",
        "recommendedFor": "Active team repositories shipping production code regularly.",
        "profile": "standard", "enforcement": "advisory", "scoringStrictness": "balanced",
        "minimumPassScore": 6.5, "blockOnRegression": False,
        "standards": {"idealFileLines": 500, "hardCeilingLines": 1000, "maxSourceFileBytes": 262144, "maxJsonBytes": 524288},
    },
    "enterprise-governed": {
        "id": "enterprise-governed", "label": "Enterprise Governed",
        "summary": "Strict gatekeepers, comprehensive depth, and regression blocking enabled.",
        "recommendedFor": "Regulated, mission-critical, or multi-team platform repositories.",
        "profile": "comprehensive", "enforcement": "enforced", "scoringStrictness": "enterprise-strict",
        "minimumPassScore": 7.0, "blockOnRegression": True,
        "standards": {"idealFileLines": 400, "hardCeilingLines": 800, "maxSourceFileBytes": 262144, "maxJsonBytes": 524288},
    },
    "observe-only": {
        "id": "observe-only", "label": "Observe Only",
        "summary": "Full comprehensive visibility with zero blocking enforcement.",
        "recommendedFor": "Onboarding legacy repos or baselining posture before setting policy.",
        "profile": "comprehensive", "enforcement": "observe-only", "scoringStrictness": "balanced",
        "minimumPassScore": 6.5, "blockOnRegression": False,
        "standards": {"idealFileLines": 500, "hardCeilingLines": 1000, "maxSourceFileBytes": 262144, "maxJsonBytes": 524288},
    },
}
_KNOB_META: Tuple[Tuple[str, str, str], ...] = (
    ("preset", "Governance Preset", "Named baseline bundle supplying safe defaults for depth, enforcement, and sizing."),
    ("profile", "Evaluation Depth", "How deeply each selected domain is inspected (lite, standard, comprehensive, full-catalog)."),
    ("enforcement", "Enforcement Mode", "Whether findings only inform (observe-only), warn (advisory), or block checks (enforced)."),
    ("scoringStrictness", "Scoring Strictness", "Calibration profile applied when mapping observed evidence to 1-10 scores."),
    ("minimumPassScore", "Reference Score", "Target posture score used for gap tracking and policy thresholds (1.0-10.0)."),
    ("blockOnRegression", "Block on Regression", "Fail PR gates when posture drops below baseline or reference thresholds."),
    ("defaultBaseBranch", "Default Base Branch", "Branch compared against when computing local branch or PR delta posture."),
    ("idealFileLines", "Ideal Max Lines / File", "Soft cohesion guideline tuned to keep files reviewable by humans and agents."),
    ("hardCeilingLines", "Hard File Line Ceiling", "Upper line bound signaling oversized modules that likely mix responsibilities."),
    ("sourceDirs", "Source Directories", "Directories scanned as hand-authored executable source code."),
    ("excludePaths", "Excluded Paths", "Glob patterns skipped from noise/SRP penalties (generated UI, vendor, fixtures)."),
    ("disabledDisciplines", "Disabled Disciplines", "Disciplines intentionally turned off in the active governance cascade."),
    ("disabledCriteria", "Disabled Criteria", "Individual criteria intentionally exempted in the active governance cascade."),
)


def list_governance_presets() -> List[Dict[str, Any]]:
    """Returns all 4 named plain-English governance presets."""
    return [copy.deepcopy(v) for v in GOVERNANCE_PRESETS.values()]


def normalize_human_config_dict(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Maps human shorthand keys (`depth`, `referenceScore`, `sizing`, `ignore`) into canonical keys."""
    out = copy.deepcopy(raw) if isinstance(raw, dict) else {}
    if "depth" in out and "extends" not in out:
        out["extends"] = out["depth"]
    if "referenceScore" in out and "minimumPassScore" not in out:
        out["minimumPassScore"] = out["referenceScore"]
    if "strictness" in out and "scoringStrictness" not in out:
        out["scoringStrictness"] = out["strictness"]
    enf = str(out.get("enforcement") or "").strip().lower()
    if enf in ("observe-only", "advisory", "enforced"):
        out["enforcement"] = enf
        if "blockOnRegression" not in out:
            out["blockOnRegression"] = enf == "enforced"
    sizing = out.get("sizing")
    if isinstance(sizing, dict):
        std = dict(out.get("standards") or {})
        if "idealLines" in sizing and "idealFileLines" not in std:
            std["idealFileLines"] = int(sizing["idealLines"])
        if "hardCeiling" in sizing and "hardCeilingLines" not in std:
            std["hardCeilingLines"] = int(sizing["hardCeiling"])
        if std:
            out["standards"] = std
    if "excludePaths" not in out:
        for alt in ("exclude", "ignore"):
            if isinstance(out.get(alt), list):
                out["excludePaths"] = list(out[alt])
                break
    return out


def load_raw_repo_config_file(root: Path) -> Tuple[Optional[Path], Dict[str, Any]]:
    """Loads highest-priority YAML or JSON repo config file without third-party dependencies."""
    cfg_path = next((root / name for name in CONFIG_FILE_CANDIDATES if (root / name).is_file()), None)
    if not cfg_path:
        return None, {}
    text = cfg_path.read_text(encoding="utf-8-sig")
    try:
        parsed = loads_yaml(text) if cfg_path.suffix.lower() in (".yaml", ".yml") else json.loads(text)
    except (ValueError, json.JSONDecodeError):
        parsed = {}
    return cfg_path, normalize_human_config_dict(parsed if isinstance(parsed, dict) else {})


def apply_preset_defaults(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Layers explicit config keys on top of the selected governance preset defaults."""
    preset_id = str(raw.get("preset") or "").strip()
    preset = GOVERNANCE_PRESETS.get(preset_id)
    if not preset:
        return dict(raw)
    merged: Dict[str, Any] = {
        "preset": preset_id, "extends": preset["profile"], "enforcement": preset["enforcement"],
        "scoringStrictness": preset["scoringStrictness"], "minimumPassScore": preset["minimumPassScore"],
        "blockOnRegression": preset["blockOnRegression"], "standards": dict(preset["standards"]),
    }
    for k, v in raw.items():
        if k == "standards" and isinstance(v, dict):
            merged["standards"] = {**merged["standards"], **v}
        elif v is not None:
            merged[k] = v
    return merged


def _pick_preset_from_layers(raw: Dict[str, Any], org: Dict[str, Any], repo_ov: Dict[str, Any]) -> Tuple[Optional[str], str]:
    if repo_ov.get("preset") in GOVERNANCE_PRESETS:
        return str(repo_ov["preset"]), "app-override"
    if raw.get("preset") in GOVERNANCE_PRESETS:
        return str(raw["preset"]), "repo-file"
    if org.get("preset") in GOVERNANCE_PRESETS:
        return str(org["preset"]), "org"
    return None, "default"


def _set_layer(tracker: Dict[str, List[Tuple[Any, str, str]]], key: str, val: Any, source: str, detail: str) -> None:
    if val is not None:
        tracker[key].append((val, source, detail))


def explain_effective_config(target_dir: str | Path, *, gov_store: Any = None, repo_slug: Optional[str] = None) -> Dict[str, Any]:
    """Resolves `default -> preset -> org -> group -> repo-file -> app-override` with full provenance."""
    root = Path(target_dir).resolve()
    slug = str(repo_slug or root.name).strip()
    cfg_path, raw = load_raw_repo_config_file(root)
    rel_cfg = str(cfg_path.relative_to(root)).replace("\\", "/") if cfg_path else None
    cfg_fmt = ("yaml" if cfg_path.suffix.lower() in (".yaml", ".yml") else "json") if cfg_path else None
    snap = gov_store.snapshot() if gov_store else {"org": {}, "groups": {}, "repos": {}}
    org = snap.get("org") or {}
    groups = [g for g in (snap.get("groups") or {}).values() if slug in (g.get("repos") or [])]
    repo_ov = (snap.get("repos") or {}).get(slug) or {}
    preset_id, preset_src = _pick_preset_from_layers(raw, org, repo_ov)
    preset = GOVERNANCE_PRESETS.get(preset_id or "")

    base_defaults: Dict[str, Any] = {
        "preset": None, "profile": "comprehensive", "enforcement": "advisory", "scoringStrictness": "enterprise-strict",
        "minimumPassScore": 6.5, "blockOnRegression": False, "defaultBaseBranch": "main",
        "idealFileLines": 500, "hardCeilingLines": 1000, "sourceDirs": [], "excludePaths": [],
        "disabledDisciplines": [], "disabledCriteria": [],
    }
    tr: Dict[str, List[Tuple[Any, str, str]]] = {k: [(v, "default", "Built-in framework default")] for k, v in base_defaults.items()}
    if preset:
        pd = f"preset:{preset_id}"
        for k, pk in (("preset", "id"), ("profile", "profile"), ("enforcement", "enforcement"), ("scoringStrictness", "scoringStrictness"), ("minimumPassScore", "minimumPassScore"), ("blockOnRegression", "blockOnRegression")):
            _set_layer(tr, k, preset[pk], "preset", pd)
        _set_layer(tr, "idealFileLines", preset["standards"]["idealFileLines"], "preset", pd)
        _set_layer(tr, "hardCeilingLines", preset["standards"]["hardCeilingLines"], "preset", pd)

    if org:
        od = f"org:{org.get('name') or 'Local Workspace Org'}"
        for k, ok in (("preset", "preset"), ("scoringStrictness", "strictness"), ("minimumPassScore", "minimumPassScore"), ("defaultBaseBranch", "defaultBaseBranch")):
            _set_layer(tr, k, org.get(ok), "org", od)
        if org.get("disabledDisciplines"): _set_layer(tr, "disabledDisciplines", sorted(set(org["disabledDisciplines"])), "org", od)
        if org.get("disabledCriteria"): _set_layer(tr, "disabledCriteria", sorted(set(org["disabledCriteria"])), "org", od)
    for grp in groups:
        gd = f"group:{grp.get('id')}"
        if grp.get("disabledDisciplines"): _set_layer(tr, "disabledDisciplines", sorted(set(tr["disabledDisciplines"][-1][0]) | set(grp["disabledDisciplines"])), "group", gd)
        if grp.get("disabledCriteria"): _set_layer(tr, "disabledCriteria", sorted(set(tr["disabledCriteria"][-1][0]) | set(grp["disabledCriteria"])), "group", gd)
    if cfg_path and raw:
        rd = rel_cfg or "repo-file"
        _set_layer(tr, "preset", raw.get("preset"), "repo-file", rd)
        _set_layer(tr, "profile", raw.get("extends") or raw.get("profile"), "repo-file", rd)
        _set_layer(tr, "enforcement", raw.get("enforcement"), "repo-file", rd)
        _set_layer(tr, "scoringStrictness", raw.get("scoringStrictness"), "repo-file", rd)
        _set_layer(tr, "minimumPassScore", raw.get("minimumPassScore"), "repo-file", rd)
        _set_layer(tr, "blockOnRegression", raw.get("blockOnRegression"), "repo-file", rd)
        std = raw.get("standards") or {}
        _set_layer(tr, "idealFileLines", std.get("idealFileLines"), "repo-file", rd)
        _set_layer(tr, "hardCeilingLines", std.get("hardCeilingLines"), "repo-file", rd)
        if raw.get("sourceDirs"): _set_layer(tr, "sourceDirs", list(raw["sourceDirs"]), "repo-file", rd)
        if "excludePaths" in raw: _set_layer(tr, "excludePaths", list(raw["excludePaths"]), "repo-file", rd)
        rov = raw.get("rubricOverrides") or {}
        if rov.get("disabledDisciplines"): _set_layer(tr, "disabledDisciplines", sorted(set(tr["disabledDisciplines"][-1][0]) | set(rov["disabledDisciplines"])), "repo-file", rd)
        if rov.get("disabledCriteria"): _set_layer(tr, "disabledCriteria", sorted(set(tr["disabledCriteria"][-1][0]) | set(rov["disabledCriteria"])), "repo-file", rd)
    if repo_ov:
        ad = f"app-override:{slug}"
        for k, ak in (("preset", "preset"), ("scoringStrictness", "strictness"), ("minimumPassScore", "minimumPassScore"), ("defaultBaseBranch", "defaultBaseBranch")):
            _set_layer(tr, k, repo_ov.get(ak), "app-override", ad)
        if repo_ov.get("disabledDisciplines") or repo_ov.get("enabledDisciplines"):
            s = (set(tr["disabledDisciplines"][-1][0]) | set(repo_ov.get("disabledDisciplines") or [])) - set(repo_ov.get("enabledDisciplines") or [])
            _set_layer(tr, "disabledDisciplines", sorted(s), "app-override", ad)
        if repo_ov.get("disabledCriteria") or repo_ov.get("enabledCriteria"):
            s = (set(tr["disabledCriteria"][-1][0]) | set(repo_ov.get("disabledCriteria") or [])) - set(repo_ov.get("enabledCriteria") or [])
            _set_layer(tr, "disabledCriteria", sorted(s), "app-override", ad)

    knobs = []
    for key, label, rationale in _KNOB_META:
        hist = tr[key]
        val, src, detail = hist[-1]
        inh_val = hist[-2][0] if len(hist) >= 2 else val
        knobs.append({"key": key, "label": label, "value": val, "source": src, "sourceDetail": detail, "rationale": rationale, "inheritedValue": inh_val, "overridden": len(hist) > 1 and val != hist[0][0]})
    return {
        "repoName": slug, "repoPath": str(root).replace("\\", "/"), "configPath": rel_cfg, "configFormat": cfg_fmt,
        "preset": preset_id, "presetSource": preset_src,
        "layers": ["default", "preset", "org", "group", "repo-file", "app-override"],
        "groups": [g.get("id") for g in groups], "knobs": knobs,
    }


def render_commented_scorecard_yaml(explained_or_cfg: Dict[str, Any], *, compact: bool = True) -> str:
    """Renders a clean, inline-commented `scorecard.yaml` (`<= 15` lines in compact mode)."""
    if "knobs" in explained_or_cfg:
        km = {k["key"]: k["value"] for k in explained_or_cfg["knobs"]}
    else:
        n = apply_preset_defaults(normalize_human_config_dict(explained_or_cfg))
        std = n.get("standards") or {}
        km = {"preset": n.get("preset"), "profile": n.get("extends") or n.get("profile") or "standard", "enforcement": n.get("enforcement") or "advisory", "minimumPassScore": n.get("minimumPassScore", 6.5), "idealFileLines": std.get("idealFileLines", 500), "hardCeilingLines": std.get("hardCeilingLines", 1000), "excludePaths": n.get("excludePaths") or []}
    preset = str(km.get("preset") or "team-production")
    pdef = GOVERNANCE_PRESETS.get(preset, GOVERNANCE_PRESETS["team-production"])
    lines = [
        "# Agentic Scorecard repository config (docs: agent-habits.github.io)",
        f"preset: {preset}  # prototype-solo | team-production | enterprise-governed | observe-only",
    ]
    prof = str(km.get("profile") or pdef["profile"])
    enf = str(km.get("enforcement") or pdef["enforcement"])
    ref = float(km.get("minimumPassScore") or pdef["minimumPassScore"])
    if not compact or prof != pdef["profile"]:
        lines.append(f"depth: {prof}  # lite | standard | comprehensive")
    if not compact or enf != pdef["enforcement"]:
        lines.append(f"enforcement: {enf}  # observe-only | advisory | enforced")
    if not compact or ref != float(pdef["minimumPassScore"]):
        lines.append(f"referenceScore: {ref:g}  # target posture score (1.0 - 10.0)")
    il, hc = int(km.get("idealFileLines") or pdef["standards"]["idealFileLines"]), int(km.get("hardCeilingLines") or pdef["standards"]["hardCeilingLines"])
    if not compact or il != pdef["standards"]["idealFileLines"] or hc != pdef["standards"]["hardCeilingLines"]:
        lines.extend(["sizing:", f"  idealLines: {il}  # soft cohesion target", f"  hardCeiling: {hc}  # max lines before split alert"])
    excl = list(km.get("excludePaths") or [])
    if not compact and excl:
        lines.append("exclude:")
        lines.extend(f"  - {p}" for p in excl[:8])
    return "\n".join(lines) + "\n"


def export_repo_config_yaml_with_diff(target_dir: str | Path, *, gov_store: Any = None, repo_slug: Optional[str] = None) -> Dict[str, Any]:
    """Exports a compact commented `scorecard.yaml` plus unified diff against existing repo config."""
    explained = explain_effective_config(target_dir, gov_store=gov_store, repo_slug=repo_slug)
    root = Path(target_dir).resolve()
    existing_path = explained["configPath"]
    existing_text = (root / existing_path).read_text(encoding="utf-8-sig") if existing_path and (root / existing_path).is_file() else ""
    yaml_text = render_commented_scorecard_yaml(explained, compact=True)
    diff = list(difflib.unified_diff(existing_text.splitlines(), yaml_text.splitlines(), fromfile=existing_path or "(none)", tofile="scorecard.yaml", lineterm=""))
    return {
        "repoName": explained["repoName"], "existingConfigPath": existing_path, "existingFormat": explained["configFormat"],
        "existingContent": existing_text, "yamlContent": yaml_text, "lineCount": len(yaml_text.strip().splitlines()),
        "diffLines": diff, "preset": explained["preset"], "explain": explained,
    }


def run_config_cli(action: str, target_dir: str | Path) -> Dict[str, Any]:
    """Dispatches `--config explain|export-yaml|presets` cleanly for `cli.py`."""
    if action == "presets":
        return {"presets": list_governance_presets()}
    if action == "export-yaml":
        return export_repo_config_yaml_with_diff(target_dir)
    return explain_effective_config(target_dir)


__all__ = [
    "CONFIG_FILE_CANDIDATES", "GOVERNANCE_PRESETS", "list_governance_presets", "normalize_human_config_dict",
    "load_raw_repo_config_file", "apply_preset_defaults", "explain_effective_config",
    "render_commented_scorecard_yaml", "export_repo_config_yaml_with_diff", "run_config_cli",
]
