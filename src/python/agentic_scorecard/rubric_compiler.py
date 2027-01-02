"""Single-Source Markdown Rubric Parser, Tiered Compiler & User Extension Engine."""
from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .plan_lock import (
    audit_evaluation_plan_lock as _audit_lock,
    build_evaluation_plan_lock as _build_lock,
)
from .rubric_store import (
    CALIBRATION_ANCHORS,
    TIER_THRESHOLDS,
    RubricStore,
    build_slots,
)

HEADING_RE = re.compile(r"^(#{1,4})\s+(Discipline|Domain|Category|Criterion):\s*`([^`]+)`\s*[—-]\s*(.+)$")
META_RE = re.compile(r"^-\s+\*\*([^*]+)\*\*:\s*(.+)$")
_split = lambda v: [p.strip() for p in v.split("|") if p.strip()]


def compute_canonical_rubric_fingerprint(pack: Dict[str, Any]) -> str:
    shape = [
        {"id": d["id"], "w": d["weight"], "criteria": [{"id": cr["id"], "w": cr["weight"], "gk": cr["isGatekeeper"], "min": cr["minRequiredScore"], "src": cr.get("evidenceSource", "internal-repo"), "tiers": cr.get("tiers", []), "te": cr.get("tierEvaluation", {})} for dom in d.get("domains", []) for cat in dom.get("categories", []) for cr in cat.get("criteria", [])]}
        for d in pack.get("disciplines", [])
    ]
    return hashlib.sha256(json.dumps(shape, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()


def _apply_guidance_extras(node: Dict[str, Any], m: Dict[str, str]) -> Dict[str, Any]:
    for key in ("industryStandards", "improvementPlaybook", "actionItemTemplates"):
        if key in m:
            node[key] = _split(m[key])
    if "agentInstructions" in m:
        node["agentInstructions"] = m["agentInstructions"].strip()
    return node


def _finalize_criterion(raw: Dict[str, Any], source_doc: str, origin: str) -> Dict[str, Any]:
    m = raw["meta"]
    is_gk = str(m.get("isGatekeeper", "false")).lower() == "true"
    min_req = max(8.0, float(m.get("minRequiredScore", 5.0))) if is_gk else float(m.get("minRequiredScore", 5.0))
    crit: Dict[str, Any] = {
        "id": raw["id"], "title": raw["title"], "weight": float(m.get("weight", 1.0)), "isGatekeeper": is_gk, "minRequiredScore": min_req,
        "evidenceSource": m.get("evidenceSource", "internal-repo"), "probeId": m.get("probeId", f"probe:custom.{raw['id']}"),
        "tiers": [t.strip() for t in m.get("tiers", "lite, standard, comprehensive").split(",") if t.strip()],
        "sourceDoc": source_doc, "origin": origin,
        "persona": {"role": m.get("persona.role", "Custom Criterion Judge"), "personality": m.get("persona.personality", "Unsparing, evidence-driven, anti-inflationary, and constructive."), "expertise": _split(m.get("persona.expertise", "Governance Verification"))},
        "docsToFollow": _split(m.get("docsToFollow", "AGENTS.md")), "bestPractices": _split(m.get("bestPractices", "Provide verifiable empirical evidence.")),
        "considerations": _split(m.get("considerations", "Maintain objective evidence grounding.")), "evaluationMethods": _split(m.get("evaluationMethods", "Deterministic probe or audit check")),
        "rubricSlots": build_slots(raw["title"], m["slot.msp"], m["slot.benchmark"], m["slot.aaa"], m["example.low"], m["example.high"]),
    }
    te = {t: m[f"tierEvaluation.{t}"] for t in ("lite", "standard", "comprehensive") if f"tierEvaluation.{t}" in m}
    if te:
        crit["tierEvaluation"] = te
    if "component" in m:
        crit["component"] = m["component"]
    if "externalConnector.system" in m:
        crit["externalConnector"] = {"system": m["externalConnector.system"], "ingestionModes": _split(m.get("externalConnector.ingestionModes", "human-report-ingestion"))}
    if "parentCategoryId" in m:
        crit["_parentCategoryId"] = m["parentCategoryId"]
    return _apply_guidance_extras(crit, m)


def _base_node(raw: Dict[str, Any], source_doc: str, origin: str, child_key: str) -> Dict[str, Any]:
    m = raw["meta"]
    node: Dict[str, Any] = {
        "id": raw["id"], "title": raw["title"], "weight": float(m.get("weight", 1.0)),
        "tiers": [t.strip() for t in m.get("tiers", "lite, standard, comprehensive").split(",") if t.strip()], "sourceDoc": source_doc, "origin": origin,
        "persona": {"role": m.get("persona.role", "Governance Chair"), "personality": m.get("persona.personality", "Evidence-driven and uncompromising."), "expertise": _split(m.get("persona.expertise", "Governance"))},
        "docsToFollow": _split(m.get("docsToFollow", "AGENTS.md")), "bestPractices": _split(m.get("bestPractices", "Follow explicit repository standards.")),
        "considerations": _split(m.get("considerations", "Ensure auditability.")), "evaluationMethods": _split(m.get("evaluationMethods", "Deterministic check")), child_key: [],
    }
    for pk in ("scope", "parentDisciplineId", "parentDomainId"):
        if pk in m:
            node[f"_{pk}" if pk.startswith("parent") else pk] = m[pk]
    return _apply_guidance_extras(node, m)


def parse_rubric_markdown(md_text: str, source_path: str, default_origin: str = "core") -> Dict[str, Any]:
    raw_tree: Dict[int, Optional[Dict[str, Any]]] = {1: None, 2: None, 3: None, 4: None}
    cur_node: Optional[Dict[str, Any]] = None
    disciplines, detached_doms, detached_cats, detached_crits, top_nodes = [], [], [], [], []
    for line in md_text.splitlines():
        hm = HEADING_RE.match(line.strip())
        if hm:
            lvl = len(hm.group(1))
            entry = {"kind": hm.group(2), "id": hm.group(3).strip(), "title": hm.group(4).strip(), "meta": {}, "children": []}
            if lvl == 1:
                raw_tree = {1: entry, 2: None, 3: None, 4: None}
                top_nodes.append(("Discipline", entry))
            else:
                parent = raw_tree.get(lvl - 1)
                raw_tree[lvl] = entry
                for k in range(lvl + 1, 5):
                    raw_tree[k] = None
                (parent["children"] if parent else top_nodes).append(entry if parent else (entry["kind"], entry))
            cur_node = entry
            continue
        mm = META_RE.match(line.strip())
        if mm and cur_node is not None:
            k, v = mm.group(1).strip(), mm.group(2).strip()
            cur_node["meta"][k] = v
            if k in ("parentDisciplineId", "parentDomainId", "parentCategoryId") and top_nodes and top_nodes[-1][1] is not cur_node:
                for p_lvl in (1, 2, 3):
                    p = raw_tree.get(p_lvl)
                    if p and cur_node in p["children"]:
                        p["children"].remove(cur_node)
                        top_nodes.append((cur_node["kind"], cur_node))

    conv_cat = lambda rc, org: {**_base_node(rc, source_path, org, "criteria"), "criteria": [_finalize_criterion(cr, source_path, org) for cr in rc["children"]]}
    conv_dom = lambda rd, org: {**_base_node(rd, source_path, org, "categories"), "categories": [conv_cat(c, org) for c in rd["children"]]}
    for kind, node in top_nodes:
        origin = "user-extension" if default_origin == "user-extension" else node["meta"].get("scope", default_origin)
        if kind == "Discipline":
            disc = _base_node(node, source_path, origin, "domains")
            disc["domains"] = [conv_dom(d, origin) for d in node["children"]]
            disciplines.append(disc)
        elif kind == "Domain":
            detached_doms.append(conv_dom(node, default_origin))
        elif kind == "Category":
            detached_cats.append(conv_cat(node, default_origin))
        elif kind == "Criterion":
            detached_crits.append(_finalize_criterion(node, source_path, default_origin))
    sha = hashlib.sha256(md_text.replace("\r\n", "\n").encode("utf-8")).hexdigest()
    return {"disciplines": disciplines, "detachedDomains": detached_doms, "detachedCategories": detached_cats, "detachedCriteria": detached_crits, "sourceManifestEntry": {"path": source_path.replace("\\", "/"), "sha256": sha, "bytes": len(md_text.encode("utf-8")), "origin": default_origin}}


def merge_rubric_extensions(base_disciplines: List[Dict[str, Any]], extension_docs: List[Dict[str, Any]], owner_config: Optional[Dict[str, Any]] = None) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    merged = copy.deepcopy(base_disciplines)
    disc_map = {d["id"]: d for d in merged}
    dom_map = {dom["id"]: dom for d in merged for dom in d.get("domains", [])}
    cat_map = {cat["id"]: cat for dom in dom_map.values() for cat in dom.get("categories", [])}
    crit_ids = {c["id"] for cat in cat_map.values() for c in cat.get("criteria", [])}
    def _idx_dom(dom: Dict[str, Any]) -> None:
        dom_map[dom["id"]] = dom
        for cat in dom.get("categories", []):
            cat_map[cat["id"]] = cat
            crit_ids.update(cr["id"] for cr in cat.get("criteria", []))
    for doc in extension_docs:
        for d in doc.get("disciplines", []):
            if d["id"] in disc_map:
                raise ValueError(f"Duplicate discipline extension ID '{d['id']}'.")
            merged.append(d); disc_map[d["id"]] = d
            for dom in d.get("domains", []):
                _idx_dom(dom)
        for dom in doc.get("detachedDomains", []):
            pid = dom.pop("_parentDisciplineId", None)
            if pid not in disc_map:
                raise ValueError(f"Extension domain '{dom['id']}' references missing parentDisciplineId '{pid}'.")
            disc_map[pid]["domains"].append(dom); _idx_dom(dom)
        for cat in doc.get("detachedCategories", []):
            pid = cat.pop("_parentDomainId", None)
            if pid not in dom_map:
                raise ValueError(f"Extension category '{cat['id']}' references missing parentDomainId '{pid}'.")
            dom_map[pid]["categories"].append(cat); cat_map[cat["id"]] = cat; crit_ids.update(cr["id"] for cr in cat.get("criteria", []))
        for cr in doc.get("detachedCriteria", []):
            pid = cr.pop("_parentCategoryId", None)
            if pid not in cat_map:
                raise ValueError(f"Extension criterion '{cr['id']}' references missing parentCategoryId '{pid}'.")
            if cr["id"] in crit_ids:
                raise ValueError(f"Duplicate criterion extension ID '{cr['id']}'.")
            cat_map[pid]["criteria"].append(cr); crit_ids.add(cr["id"])
    return merged, list((owner_config or {}).get("customComponents") or [])


def filter_disciplines_by_tier(disciplines: List[Dict[str, Any]], tier: str) -> List[Dict[str, Any]]:
    if tier not in ("lite", "standard", "comprehensive"):
        return copy.deepcopy(disciplines)
    out: List[Dict[str, Any]] = []
    for d in disciplines:
        if tier not in d.get("tiers", ("lite", "standard", "comprehensive")):
            continue
        doms = []
        for dom in d.get("domains", []):
            if tier not in dom.get("tiers", ("lite", "standard", "comprehensive")):
                continue
            cats = [{**copy.deepcopy(cat), "criteria": [copy.deepcopy(c) for c in cat.get("criteria", []) if tier in c.get("tiers", ("lite", "standard", "comprehensive"))]} for cat in dom.get("categories", []) if tier in cat.get("tiers", ("lite", "standard", "comprehensive"))]
            cats = [c for c in cats if c["criteria"]]
            if cats:
                doms.append({**copy.deepcopy(dom), "categories": cats})
        if doms:
            out.append({**copy.deepcopy(d), "domains": doms})
    return out


def compile_rubrics_from_source(root_dir: str | Path, extension_paths: Optional[List[str | Path]] = None, owner_config: Optional[Dict[str, Any]] = None, write_presets: bool = False) -> Dict[str, Any]:
    from .rubric_store import RubricStore
    root = Path(root_dir).resolve()
    cfg_file = next((root / n for n in ("agentic-scorecard.config.json", "repo-score.config.json") if (root / n).is_file()), root / "agentic-scorecard.config.json")
    cfg = owner_config if owner_config is not None else (json.loads(cfg_file.read_text(encoding="utf-8")) if cfg_file.exists() else {})
    store = RubricStore(root)
    if store.is_hierarchical:
        if write_presets:
            store.rebuild_tier_manifests(compute_canonical_rubric_fingerprint)
        base_full = store.load_tier_pack("full-catalog", use_disk_cache=False)
        core_docs = base_full["disciplines"]
        manifest = store.build_source_manifest("full-catalog")
    else:
        core_docs, manifest = [], []
        for f in sorted((root / "rubrics" / "source" / "disciplines").glob("*.md")):
            parsed = parse_rubric_markdown(f.read_text(encoding="utf-8"), str(f.relative_to(root)).replace("\\", "/"), "core")
            manifest.append(parsed["sourceManifestEntry"]); core_docs.extend(parsed["disciplines"])
    ext_docs, ext_manifests, seen_ext = [], [], set()
    for ep in [*(cfg.get("customRubricPaths") or []), *(extension_paths or [])]:
        p = Path(ep) if Path(ep).is_absolute() else (root / ep)
        targets = sorted(list(p.glob("*.md")) + list(p.glob("*.yaml")) + list(p.glob("*.yml"))) if p.is_dir() else [p]
        for xf in targets:
            if xf.resolve() in seen_ext or not xf.is_file():
                continue
            seen_ext.add(xf.resolve())
            rel = str(xf.relative_to(root)).replace("\\", "/") if str(xf).startswith(str(root)) else str(xf).replace("\\", "/")
            if xf.suffix.lower() in (".yaml", ".yml"):
                import hashlib as _hl
                raw_b = xf.read_bytes().replace(b"\r\n", b"\n")
                ext_manifests.append(xf)
                manifest.append({"path": rel, "sha256": _hl.sha256(raw_b).hexdigest(), "bytes": len(raw_b), "origin": "user-extension"})
            else:
                parsed = parse_rubric_markdown(xf.read_text(encoding="utf-8"), rel, "user-extension")
                manifest.append(parsed["sourceManifestEntry"]); ext_docs.append(parsed)
    all_disciplines, custom_components = merge_rubric_extensions(core_docs, ext_docs, cfg)
    if ext_manifests:
        from .rubric_store import apply_extension_manifests
        all_disciplines = apply_extension_manifests({"disciplines": all_disciplines}, ext_manifests)["disciplines"]
    core_and_user = [d for d in all_disciplines if d.get("origin") != "extended"]
    mk = lambda pid, name, prof, desc, discs: {**({"customComponents": custom_components} if custom_components else {}), "id": pid, "name": name, "schemaVersion": "1.2.0", "version": "1.0.0", "profile": prof, "description": desc, "calibrationAnchors": CALIBRATION_ANCHORS, "tierThresholds": TIER_THRESHOLDS, "disciplines": discs, "sourceManifest": manifest}
    comp = mk("agent-habits-comprehensive", "Agent Habits Comprehensive Multi-Discipline Governance Rubric", "comprehensive", "Exhaustive depth compiled from hierarchical rubrics across all 9 Core Disciplines.", filter_disciplines_by_tier(core_and_user, "comprehensive"))
    std = mk("agent-habits-standard", "Agent Habits Standard Depth Multi-Discipline Governance Rubric", "standard", "Balanced multi-domain governance compiled from hierarchical rubrics.", filter_disciplines_by_tier(core_and_user, "standard"))
    lite = mk("agent-habits-lite", "Agent Habits Lightweight Fast-Depth Governance Rubric", "lite", "Zero-token-cost fast anchor governance compiled from hierarchical rubrics.", filter_disciplines_by_tier(core_and_user, "lite"))
    full = mk("agent-habits-full-catalog", "Agent Habits Full 20-Discipline Multi-Industry Governance Catalog", "full-catalog", "All 20 compiled Disciplines (9 Core + 11 Extended Multi-Industry + User Extensions).", filter_disciplines_by_tier(all_disciplines, "comprehensive"))
    return {"comprehensivePack": comp, "standardPack": std, "litePack": lite, "fullCatalogPack": full, "sourceManifest": manifest, "customComponents": custom_components}


def build_evaluation_plan_lock(root_dir: str | Path, tier: str = "comprehensive", disciplines: Optional[List[str]] = None, domains: Optional[List[str]] = None, evidence_track: str = "combined", extension_paths: Optional[List[str | Path]] = None, write_files: bool = False) -> Dict[str, Any]:
    return _build_lock(root_dir, compile_rubrics_from_source, compute_canonical_rubric_fingerprint, tier=tier, disciplines=disciplines, domains=domains, evidence_track=evidence_track, extension_paths=extension_paths, write_files=write_files)


def audit_evaluation_plan_lock(root_dir: str | Path, lock_path: str | Path) -> Dict[str, Any]:
    return _audit_lock(root_dir, lock_path, compile_rubrics_from_source, compute_canonical_rubric_fingerprint)
