"""N-Layer Hierarchical Component Config & Policy Cascade.

Resolves effective settings along:
  default -> preset -> org -> group -> repo-file -> repo-app -> ancestor(s) (file+app) -> component (file+app)
with full per-knob provenance and compact co-located `<dir>/scorecard.yaml` export/diff.
"""
from __future__ import annotations

import copy
import difflib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .component_tree import VALID_MATURITIES, VALID_ROLLUP_MODES, build_component_tree
from .config_presets import GOVERNANCE_PRESETS, explain_effective_config
from .criterion_policy_view import merge_criterion_overrides

_VALID_STRICTNESS = ("enterprise-strict", "balanced", "lenient")
COMPONENT_OVERRIDE_KEYS: Tuple[str, ...] = (
    "preset", "maturity", "weight", "allowScoreDip", "rollupMode", "minimumPassScore", "strictness",
    "disciplines", "disabledDisciplines", "enabledDisciplines", "disabledCriteria", "enabledCriteria",
    "criterionOverrides", "standards",
)
_COMP_KNOB_META: Tuple[Tuple[str, str, str], ...] = (
    ("maturity", "Maturity Stage", "Lifecycle classification (production, beta, experimental, deprecated, unclassified)."),
    ("weight", "Rollup Weight", "Relative sibling weight when rolling child components up into their parent (default 1.0)."),
    ("allowScoreDip", "Allow Score Dip", "Isolate early-stage score dips from dragging down production parent rollups."),
    ("rollupMode", "Rollup Mode", "How this node participates in parent rollup (weighted, isolated, excluded)."),
    ("disciplines", "Applicable Disciplines", "Explicit discipline scope for this component (empty inherits parent/repo scope)."),
)


def _dedupe(items: Any) -> List[str]:
    out: List[str] = []
    for x in (items or []):
        v = str(x or "").strip()
        if v and v not in out:
            out.append(v)
    return out


def normalize_component_override(existing: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
    """Validates and merges app-level component override updates without mutating target repo files."""
    cur = copy.deepcopy(existing or {})
    if "preset" in updates:
        val = str(updates["preset"] or "").strip()
        cur["preset"] = val if val in GOVERNANCE_PRESETS else None
    if "maturity" in updates:
        m = str(updates["maturity"] or "").strip().lower()
        if m and m not in VALID_MATURITIES:
            raise ValueError(f"Invalid maturity `{m}`. Expected one of {VALID_MATURITIES}.")
        cur["maturity"] = m or None
    if "weight" in updates:
        w = updates["weight"]
        if w in (None, ""):
            cur["weight"] = None
        else:
            if isinstance(w, bool) or not isinstance(w, (int, float)) or float(w) < 0:
                raise ValueError(f"Invalid weight `{w}` (must be >= 0).")
            cur["weight"] = round(float(w), 3)
    if "allowScoreDip" in updates:
        cur["allowScoreDip"] = None if updates["allowScoreDip"] is None else bool(updates["allowScoreDip"])
    if "rollupMode" in updates:
        rm = str(updates["rollupMode"] or "").strip().lower()
        if rm and rm not in VALID_ROLLUP_MODES:
            raise ValueError(f"Invalid rollupMode `{rm}`. Expected one of {VALID_ROLLUP_MODES}.")
        cur["rollupMode"] = rm or None
    if "minimumPassScore" in updates:
        val = updates["minimumPassScore"]
        cur["minimumPassScore"] = None if val in (None, "") else round(max(1.0, min(10.0, float(val))), 2)
    if "strictness" in updates:
        st = str(updates["strictness"] or "").strip()
        if st and st not in _VALID_STRICTNESS:
            raise ValueError(f"Invalid strictness `{st}`. Expected one of {_VALID_STRICTNESS}.")
        cur["strictness"] = st or None
    for k in ("disciplines", "disabledDisciplines", "enabledDisciplines", "disabledCriteria", "enabledCriteria"):
        if k in updates:
            cur[k] = _dedupe(updates[k])
    if "criterionOverrides" in updates and isinstance(updates["criterionOverrides"], dict):
        cur["criterionOverrides"] = merge_criterion_overrides(cur.get("criterionOverrides"), updates["criterionOverrides"])
    if "standards" in updates and isinstance(updates["standards"], dict):
        std = dict(cur.get("standards") or {})
        for sk, sv in updates["standards"].items():
            if sv is None:
                std.pop(sk, None)
            else:
                std[sk] = int(sv) if sk in ("idealFileLines", "hardCeilingLines", "maxSourceFileBytes", "maxJsonBytes") else sv
        cur["standards"] = std
    return {k: v for k, v in cur.items() if v is not None}


def _find_node(tree_data: Dict[str, Any], component_id: str) -> Optional[Dict[str, Any]]:
    raw = str(component_id or "").strip().replace("\\", "/").strip("/")
    if not raw:
        return None
    if raw in tree_data["byId"]:
        return tree_data["byId"][raw]
    if raw in tree_data["byPath"]:
        return tree_data["byPath"][raw]
    return None


def _push(tracker: Dict[str, List[Tuple[Any, str, str]]], key: str, val: Any, source: str, detail: str) -> None:
    if val is not None:
        tracker[key].append((val, source, detail))


def explain_component_config(target_dir: str | Path, component_id: str, *, gov_store: Any = None, repo_slug: Optional[str] = None) -> Dict[str, Any]:
    """Resolves full N-layer config & policy cascade with per-knob provenance for a component node."""
    root = Path(target_dir).resolve()
    slug = str(repo_slug or root.name).strip()
    tree_data = build_component_tree(root)
    node = _find_node(tree_data, component_id)
    if node is None:
        raise KeyError(f"Unknown component `{component_id}` in `{slug}`.")

    repo_exp = explain_effective_config(root, gov_store=gov_store, repo_slug=slug)
    snap = gov_store.snapshot() if gov_store else {"components": {}}
    comp_ovs = snap.get("components") or {}

    tr: Dict[str, List[Tuple[Any, str, str]]] = {
        k["key"]: [(copy.deepcopy(k["value"]), k["source"], k["sourceDetail"])] for k in repo_exp["knobs"]
    }
    tr["maturity"] = [("unclassified", "default", "Built-in component default")]
    tr["weight"] = [(1.0, "default", "Built-in equal sibling default")]
    tr["allowScoreDip"] = [(False, "default", "Built-in component default")]
    tr["rollupMode"] = [("weighted", "default", "Built-in component default")]
    tr["disciplines"] = [([], "default", "Inherits repository discipline scope")]
    crit_ov: Dict[str, Dict[str, Any]] = {}
    layers = list(repo_exp["layers"])
    chain_ids = list(node.get("ancestors") or []) + [node["id"]]
    has_app_override = False

    for cid in chain_ids:
        cur_node = tree_data["byId"].get(cid)
        if not cur_node:
            continue
        if cur_node.get("declaredInConfig") or cur_node.get("source") in ("root-config", "colocated-yaml"):
            src_tag = f"component-file:{cid}"
            detail = cur_node.get("configPath") or repo_exp.get("configPath") or "root-config"
            layers.append(src_tag)
            p_id = cur_node.get("preset")
            if p_id in GOVERNANCE_PRESETS:
                pdef = GOVERNANCE_PRESETS[p_id]
                _push(tr, "preset", p_id, src_tag, detail)
                _push(tr, "profile", pdef["profile"], src_tag, detail)
                _push(tr, "enforcement", pdef["enforcement"], src_tag, detail)
                _push(tr, "scoringStrictness", pdef["scoringStrictness"], src_tag, detail)
                _push(tr, "minimumPassScore", pdef["minimumPassScore"], src_tag, detail)
                _push(tr, "blockOnRegression", pdef["blockOnRegression"], src_tag, detail)
                _push(tr, "idealFileLines", pdef["standards"]["idealFileLines"], src_tag, detail)
                _push(tr, "hardCeilingLines", pdef["standards"]["hardCeilingLines"], src_tag, detail)
            _push(tr, "maturity", cur_node.get("maturity"), src_tag, detail)
            _push(tr, "weight", cur_node.get("weight"), src_tag, detail)
            _push(tr, "allowScoreDip", cur_node.get("allowScoreDip"), src_tag, detail)
            _push(tr, "rollupMode", cur_node.get("rollupMode"), src_tag, detail)
            if cur_node.get("disciplines"):
                _push(tr, "disciplines", list(cur_node["disciplines"]), src_tag, detail)
            if cur_node.get("disabledDisciplines"):
                _push(tr, "disabledDisciplines", sorted(set(tr["disabledDisciplines"][-1][0]) | set(cur_node["disabledDisciplines"])), src_tag, detail)
            if cur_node.get("disabledCriteria"):
                _push(tr, "disabledCriteria", sorted(set(tr["disabledCriteria"][-1][0]) | set(cur_node["disabledCriteria"])), src_tag, detail)
            std = cur_node.get("standards") or {}
            _push(tr, "idealFileLines", std.get("idealFileLines"), src_tag, detail)
            _push(tr, "hardCeilingLines", std.get("hardCeilingLines"), src_tag, detail)
            if cur_node.get("criterionOverrides"):
                crit_ov = merge_criterion_overrides(crit_ov, cur_node["criterionOverrides"])

        app_key = f"{slug}::{cid}"
        app_ov = comp_ovs.get(app_key)
        if isinstance(app_ov, dict) and app_ov:
            if cid == node["id"]:
                has_app_override = True
            a_tag = f"component-app:{cid}"
            layers.append(a_tag)
            p_id = app_ov.get("preset")
            if p_id in GOVERNANCE_PRESETS:
                pdef = GOVERNANCE_PRESETS[p_id]
                _push(tr, "preset", p_id, a_tag, app_key)
                _push(tr, "profile", pdef["profile"], a_tag, app_key)
                _push(tr, "enforcement", pdef["enforcement"], a_tag, app_key)
                _push(tr, "scoringStrictness", pdef["scoringStrictness"], a_tag, app_key)
                _push(tr, "minimumPassScore", pdef["minimumPassScore"], a_tag, app_key)
                _push(tr, "idealFileLines", pdef["standards"]["idealFileLines"], a_tag, app_key)
                _push(tr, "hardCeilingLines", pdef["standards"]["hardCeilingLines"], a_tag, app_key)
            for k, ak in (("maturity", "maturity"), ("weight", "weight"), ("allowScoreDip", "allowScoreDip"), ("rollupMode", "rollupMode"), ("minimumPassScore", "minimumPassScore"), ("scoringStrictness", "strictness")):
                _push(tr, k, app_ov.get(ak), a_tag, app_key)
            if app_ov.get("disciplines"):
                _push(tr, "disciplines", list(app_ov["disciplines"]), a_tag, app_key)
            if app_ov.get("disabledDisciplines") or app_ov.get("enabledDisciplines"):
                s = (set(tr["disabledDisciplines"][-1][0]) | set(app_ov.get("disabledDisciplines") or [])) - set(app_ov.get("enabledDisciplines") or [])
                _push(tr, "disabledDisciplines", sorted(s), a_tag, app_key)
            if app_ov.get("disabledCriteria") or app_ov.get("enabledCriteria"):
                s = (set(tr["disabledCriteria"][-1][0]) | set(app_ov.get("disabledCriteria") or [])) - set(app_ov.get("enabledCriteria") or [])
                _push(tr, "disabledCriteria", sorted(s), a_tag, app_key)
            astd = app_ov.get("standards") or {}
            _push(tr, "idealFileLines", astd.get("idealFileLines"), a_tag, app_key)
            _push(tr, "hardCeilingLines", astd.get("hardCeilingLines"), a_tag, app_key)
            if app_ov.get("criterionOverrides"):
                crit_ov = merge_criterion_overrides(crit_ov, app_ov["criterionOverrides"])

    comp_tags = {f"component-file:{node['id']}", f"component-app:{node['id']}"}
    meta_list = [(k["key"], k["label"], k["rationale"]) for k in repo_exp["knobs"]] + list(_COMP_KNOB_META)
    knobs: List[Dict[str, Any]] = []
    for key, label, rationale in meta_list:
        hist = tr[key]
        val, src, detail = hist[-1]
        inh_val = hist[-2][0] if len(hist) >= 2 else val
        knobs.append({
            "key": key, "label": label, "value": val, "source": src, "sourceDetail": detail,
            "rationale": rationale, "inheritedValue": inh_val, "overridden": len(hist) > 1 and val != hist[0][0],
            "overriddenAtComponent": src in comp_tags,
        })
    km = {k["key"]: k["value"] for k in knobs}
    eff_policy = {
        "preset": km.get("preset"), "maturity": km.get("maturity", "unclassified"),
        "weight": float(km.get("weight", 1.0)), "allowScoreDip": bool(km.get("allowScoreDip", False)),
        "rollupMode": str(km.get("rollupMode", "weighted")), "minimumPassScore": float(km.get("minimumPassScore", 6.5)),
        "strictness": str(km.get("scoringStrictness", "enterprise-strict")), "disciplines": list(km.get("disciplines") or []),
        "disabledDisciplines": list(km.get("disabledDisciplines") or []), "disabledCriteria": list(km.get("disabledCriteria") or []),
        "criterionOverrides": crit_ov,
        "standards": {"idealFileLines": int(km.get("idealFileLines", 500)), "hardCeilingLines": int(km.get("hardCeilingLines", 1000))},
    }
    return {
        "repoName": slug, "componentId": node["id"], "componentPath": node["path"],
        "parentId": node["parentId"], "ancestors": list(node["ancestors"]), "depth": node["depth"],
        "childrenIds": list(node["childrenIds"]), "configPath": node.get("configPath"), "source": node.get("source"),
        "layers": layers, "hasAppOverride": has_app_override, "knobs": knobs, "effectivePolicy": eff_policy,
    }


def resolve_component_effective_policy(target_dir: str | Path, component_id: str, *, gov_store: Any = None, repo_slug: Optional[str] = None) -> Dict[str, Any]:
    """Returns flattened effective component policy plus provenance knobs and node identity."""
    exp = explain_component_config(target_dir, component_id, gov_store=gov_store, repo_slug=repo_slug)
    return {
        **exp["effectivePolicy"], "repoName": exp["repoName"], "componentId": exp["componentId"],
        "componentPath": exp["componentPath"], "parentId": exp["parentId"], "ancestors": exp["ancestors"],
        "depth": exp["depth"], "childrenIds": exp["childrenIds"], "hasAppOverride": exp["hasAppOverride"],
        "configPath": exp["configPath"], "layers": exp["layers"], "knobs": exp["knobs"],
    }


def export_component_config_yaml_with_diff(target_dir: str | Path, component_id: str, *, gov_store: Any = None, repo_slug: Optional[str] = None) -> Dict[str, Any]:
    """Exports a compact inline-commented `<componentPath>/scorecard.yaml` with unified diff."""
    exp = explain_component_config(target_dir, component_id, gov_store=gov_store, repo_slug=repo_slug)
    root = Path(target_dir).resolve()
    rel_target = f"{exp['componentPath']}/scorecard.yaml" if exp["componentPath"] != "." else "scorecard.yaml"
    existing_path = exp.get("configPath") if exp.get("configPath") and exp["configPath"].startswith(f"{exp['componentPath']}/") else (rel_target if (root / rel_target).is_file() else None)
    existing_text = (root / existing_path).read_text(encoding="utf-8-sig") if existing_path and (root / existing_path).is_file() else ""
    ep = exp["effectivePolicy"]
    ov = {k["key"]: k["value"] for k in exp["knobs"] if k["overriddenAtComponent"]}
    lines = [f"# Component config for `{exp['componentId']}` ({exp['componentPath']})"]
    if "preset" in ov and ep["preset"]: lines.append(f"preset: {ep['preset']}")
    if "maturity" in ov or ep["maturity"] != "unclassified": lines.append(f"maturity: {ep['maturity']}  # production | beta | experimental | deprecated")
    if "weight" in ov or ep["weight"] != 1.0: lines.append(f"weight: {ep['weight']:g}  # sibling rollup weight")
    if "allowScoreDip" in ov: lines.append(f"allowScoreDip: {'true' if ep['allowScoreDip'] else 'false'}")
    if "rollupMode" in ov: lines.append(f"rollupMode: {ep['rollupMode']}  # weighted | isolated | excluded")
    if "minimumPassScore" in ov: lines.append(f"referenceScore: {ep['minimumPassScore']:g}")
    if "idealFileLines" in ov or "hardCeilingLines" in ov:
        lines.extend(["sizing:", f"  idealLines: {ep['standards']['idealFileLines']}", f"  hardCeiling: {ep['standards']['hardCeilingLines']}"])
    for lk in ("disciplines", "disabledDisciplines", "disabledCriteria"):
        if lk in ov and ov[lk]:
            lines.append(f"{lk}:")
            lines.extend(f"  - {item}" for item in ov[lk])
    yaml_text = "\n".join(lines) + "\n"
    diff = list(difflib.unified_diff(existing_text.splitlines(), yaml_text.splitlines(), fromfile=existing_path or "(none)", tofile=rel_target, lineterm=""))
    return {
        "repoName": exp["repoName"], "componentId": exp["componentId"], "componentPath": exp["componentPath"],
        "targetConfigPath": rel_target, "existingConfigPath": existing_path, "existingContent": existing_text,
        "yamlContent": yaml_text, "lineCount": len(yaml_text.strip().splitlines()), "diffLines": diff, "explain": exp,
    }


__all__ = [
    "COMPONENT_OVERRIDE_KEYS", "normalize_component_override", "explain_component_config",
    "resolve_component_effective_policy", "export_component_config_yaml_with_diff",
]
