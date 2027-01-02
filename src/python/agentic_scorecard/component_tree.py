"""Arbitrary-Depth Component Tree, Co-Located YAML Discovery & Longest-Prefix Ownership.

Assembles hierarchical `ComponentNode` trees in deterministic ascending precedence:
  auto-discovered -> architecture-doc -> root config -> co-located `<dir>/scorecard.yaml`.
Validates duplicate IDs, dangling parents, cycles, path escapes, weights, and rollup modes.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from .config_presets import normalize_human_config_dict
from .repo_config import DEFAULT_IGNORE_DIRS, load_repo_config, should_exclude_relpath
from .yaml_codec import loads_yaml

COLOCATED_CONFIG_FILES: Tuple[str, ...] = ("scorecard.yaml", "scorecard.yml", "agentic-scorecard.config.yaml", "agentic-scorecard.config.yml", ".repo-score.json")
MANIFEST_MARKERS: Tuple[str, ...] = ("pyproject.toml", "package.json", "Cargo.toml", "go.mod", "Dockerfile", "pom.xml")
VALID_ROLLUP_MODES: Tuple[str, ...] = ("weighted", "isolated", "excluded")
VALID_MATURITIES: Tuple[str, ...] = ("production", "beta", "experimental", "deprecated", "unclassified")
_WRAPPER_DIRS = {"src", "python", "packages", "apps", "services", "js"}
_ABS_WIN_RE = re.compile(r"^[A-Za-z]:[/\\]")
_INHERIT_KEYS = ("preset", "maturity", "weight", "allowScoreDip", "rollupMode", "scoreIndependently", "disciplines", "disabledDisciplines", "disabledCriteria", "criterionOverrides", "standards")


def _norm_rel_path(raw: str, base: str = "") -> Tuple[str, bool]:
    s = str(raw or "").strip().replace("\\", "/")
    if not s or s == ".": return (base or "."), False
    if s.startswith("/") or _ABS_WIN_RE.match(s): return s, True
    if base and base != "." and not s.startswith(f"{base}/"): s = f"{base}/{s}"
    parts: List[str] = []
    for seg in s.split("/"):
        if seg in ("", "."): continue
        if seg == "..":
            if not parts: return s, True
            parts.pop()
            continue
        parts.append(seg)
    return ("/".join(parts) if parts else "."), False


def _dedupe_strs(items: Any) -> List[str]:
    out: List[str] = []
    for x in (items or []):
        v = str(x or "").strip()
        if v and v not in out: out.append(v)
    return out


def _parse_config_file(cfg_path: Path) -> Dict[str, Any]:
    text = cfg_path.read_text(encoding="utf-8-sig")
    try:
        parsed = loads_yaml(text) if cfg_path.suffix.lower() in (".yaml", ".yml") else json.loads(text)
    except (ValueError, json.JSONDecodeError, OSError):
        return {}
    return normalize_human_config_dict(parsed) if isinstance(parsed, dict) else {}


def discover_colocated_configs(root: Path, ignore_dirs: Set[str], exclude_paths: List[str]) -> List[Tuple[str, Path, Dict[str, Any]]]:
    """Discovers co-located `<subdir>/scorecard.yaml` or `.repo-score.json` configs."""
    found: List[Tuple[str, Path, Dict[str, Any]]] = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in sorted(dns) if d not in ignore_dirs and not d.endswith(".egg-info") and (not d.startswith(".") or d == ".github")]
        cur = Path(dp)
        if cur.resolve() == root.resolve(): continue
        rel_dir = str(cur.relative_to(root)).replace("\\", "/")
        if should_exclude_relpath(rel_dir, exclude_paths): dns[:] = []; continue
        cfg_name = next((c for c in COLOCATED_CONFIG_FILES if c in set(fns)), None)
        if cfg_name:
            found.append((rel_dir, cur / cfg_name, _parse_config_file(cur / cfg_name)))
    return sorted(found, key=lambda t: (t[0].count("/"), t[0]))


def validate_component_tree(entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Validates path escapes, duplicate IDs, dangling parents, cycles, weights, and rollup modes."""
    errors: List[Dict[str, Any]] = []
    seen_ids: Dict[str, str] = {}
    by_id: Dict[str, Dict[str, Any]] = {}
    for e in entries:
        cid, cpath = str(e.get("id") or ""), str(e.get("path") or "")
        if e.get("_pathEscaped"):
            errors.append({"code": "PATH_OUTSIDE_REPO", "componentId": cid, "path": cpath, "message": f"Component `{cid}` path `{cpath}` escapes repository root."})
        if cid in seen_ids and seen_ids[cid] != cpath:
            errors.append({"code": "DUPLICATE_COMPONENT_ID", "componentId": cid, "path": cpath, "message": f"Duplicate component id `{cid}` for `{seen_ids[cid]}` and `{cpath}`."})
        else:
            seen_ids[cid] = cpath; by_id[cid] = e
        w = e.get("weight", 1.0)
        if isinstance(w, bool) or not isinstance(w, (int, float)) or w < 0:
            errors.append({"code": "INVALID_WEIGHT", "componentId": cid, "path": cpath, "message": f"Component `{cid}` has invalid weight `{w}` (must be >= 0)."})
        rm = e.get("rollupMode")
        if rm is not None and rm not in VALID_ROLLUP_MODES:
            errors.append({"code": "INVALID_ROLLUP_MODE", "componentId": cid, "path": cpath, "message": f"Component `{cid}` has invalid rollupMode `{rm}`."})
    for e in entries:
        pid = e.get("_explicitParentId")
        if pid and pid not in by_id:
            errors.append({"code": "DANGLING_PARENT_ID", "componentId": e["id"], "path": e["path"], "message": f"Component `{e['id']}` references unknown parent `{pid}`."})
    state: Dict[str, int] = {}
    reported: Set[str] = set()

    def _dfs(cid: str) -> None:
        state[cid] = 1
        pid = (by_id.get(cid) or {}).get("_explicitParentId")
        if pid and pid in by_id:
            if state.get(pid) == 1 and cid not in reported:
                reported.add(cid)
                errors.append({"code": "COMPONENT_CYCLE", "componentId": cid, "path": by_id[cid]["path"], "message": f"Cycle detected involving component `{cid}` and parent `{pid}`."})
            elif state.get(pid, 0) == 0:
                _dfs(pid)
        state[cid] = 2

    for cid in sorted(by_id):
        if state.get(cid, 0) == 0: _dfs(cid)
    return errors


def _default_node(cid: str, rel_path: str, source: str) -> Dict[str, Any]:
    return {
        "id": cid, "path": rel_path, "parentId": None, "ancestors": [], "depth": 0, "childrenIds": [],
        "maturity": "unclassified", "tags": [], "weight": 1.0, "allowScoreDip": None, "rollupMode": None,
        "scoreIndependently": True, "preset": None, "disciplines": [], "disabledDisciplines": [],
        "disabledCriteria": [], "criterionOverrides": {}, "standards": {}, "source": source, "sources": [source],
        "configPath": None, "declaredInConfig": False, "declaredInArchitecture": False, "_explicitParentId": None, "_pathEscaped": False,
    }


def _merge_entry(by_path: Dict[str, Dict[str, Any]], raw: Dict[str, Any], source: str, *, base_path: str = "", explicit_parent: Optional[str] = None, config_path: Optional[str] = None, escaped_list: Optional[List[Dict[str, Any]]] = None) -> Optional[str]:
    raw_p = raw.get("path") if raw.get("path") is not None else raw.get("id")
    rel_path, escaped = _norm_rel_path(str(raw_p or "."), base=base_path)
    if escaped:
        if escaped_list is not None:
            escaped_list.append({"id": str(raw.get("id") or rel_path), "path": str(raw_p or ""), "_pathEscaped": True, "weight": raw.get("weight", 1.0), "rollupMode": raw.get("rollupMode")})
        return None
    cid = str(raw.get("id") or (rel_path.replace("/", "-") if rel_path != "." else "root")).strip()
    cur = by_path.get(rel_path)
    if cur is None:
        cur = _default_node(cid, rel_path, source); by_path[rel_path] = cur
    else:
        if raw.get("id"): cur["id"] = str(raw["id"]).strip()
        cur["source"] = source
        if source not in cur["sources"]: cur["sources"].append(source)
    if config_path: cur["configPath"] = config_path
    if source in ("root-config", "colocated-yaml"): cur["declaredInConfig"] = True
    if source == "architecture-doc": cur["declaredInArchitecture"] = True
    par = raw.get("parentId") or raw.get("parent") or explicit_parent
    if par: cur["_explicitParentId"] = str(par).strip()
    if raw.get("tags"): cur["tags"] = sorted(set(cur["tags"]) | set(_dedupe_strs(raw["tags"])))
    for k in _INHERIT_KEYS:
        if k in raw and raw[k] is not None:
            if k in ("criterionOverrides", "standards") and isinstance(raw[k], dict): cur[k] = {**cur[k], **raw[k]}
            elif k in ("disciplines", "disabledDisciplines", "disabledCriteria"): cur[k] = _dedupe_strs(raw[k])
            else: cur[k] = raw[k]
    return rel_path


def _flatten_config_items(by_path: Dict[str, Dict[str, Any]], items: List[Dict[str, Any]], source: str, base_path: str, explicit_parent: Optional[str], config_path: Optional[str], escaped_list: List[Dict[str, Any]]) -> None:
    for item in items or []:
        if not isinstance(item, dict): continue
        rel = _merge_entry(by_path, item, source, base_path=base_path, explicit_parent=explicit_parent, config_path=config_path, escaped_list=escaped_list)
        if rel is not None and isinstance(item.get("children"), list):
            _flatten_config_items(by_path, item["children"], source, rel, by_path[rel]["id"], config_path, escaped_list)


def _auto_discover_dirs(root: Path, ignore_dirs: Set[str], exclude_paths: List[str]) -> List[Tuple[str, str]]:
    found: Dict[str, str] = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in sorted(dns) if d not in ignore_dirs and not d.endswith(".egg-info") and (not d.startswith(".") or d == ".github")]
        cur = Path(dp)
        if cur.resolve() == root.resolve():
            for d in dns:
                if not should_exclude_relpath(d, exclude_paths): found[d] = d
            continue
        rel = str(cur.relative_to(root)).replace("\\", "/")
        if should_exclude_relpath(rel, exclude_paths): dns[:] = []; continue
        if (cur.parent.resolve() != root.resolve() and cur.parent.name.lower() in _WRAPPER_DIRS and rel.count("/") == 1) or any(m in fns for m in MANIFEST_MARKERS):
            found[rel] = rel.replace("/", "-")
    return [(cid, rp) for rp, cid in sorted(found.items())]


def _finalize_node(n: Dict[str, Any]) -> Dict[str, Any]:
    mat = str(n.get("maturity") or "unclassified").lower()
    mat = mat if mat in VALID_MATURITIES else "unclassified"
    dip = bool(n["allowScoreDip"]) if n["allowScoreDip"] is not None else (mat == "experimental")
    rm = n["rollupMode"] if n["rollupMode"] is not None else ("isolated" if dip else "weighted")
    return {**{k: v for k, v in n.items() if not k.startswith("_")}, "maturity": mat, "allowScoreDip": dip, "rollupMode": rm}


def build_component_tree(target_dir: str | Path = ".", cfg: Optional[Dict[str, Any]] = None, *, arch_entries: Optional[List[Dict[str, Any]]] = None, auto_discover: bool = True) -> Dict[str, Any]:
    """Builds, validates, and links an arbitrary-depth `ComponentNode` tree for a repository."""
    root = Path(target_dir).resolve()
    active = cfg if cfg is not None else load_repo_config(root)
    ignore = set(DEFAULT_IGNORE_DIRS) | set(active.get("ignoreDirs") or [])
    excludes = list(active.get("excludePaths") or [])
    by_path: Dict[str, Dict[str, Any]] = {}
    escaped_entries: List[Dict[str, Any]] = []
    if auto_discover:
        for cid, rel in _auto_discover_dirs(root, ignore, excludes): _merge_entry(by_path, {"id": cid, "path": rel}, "auto-discovered")
    for ae in arch_entries or []: _merge_entry(by_path, ae, "architecture-doc", escaped_list=escaped_entries)
    _flatten_config_items(by_path, list(active.get("moduleScopes") or []), "root-config", "", None, active.get("configPath"), escaped_entries)
    _flatten_config_items(by_path, list(active.get("components") or []), "root-config", "", None, active.get("configPath"), escaped_entries)
    colocated = discover_colocated_configs(root, ignore, excludes)
    for rel_dir, cfg_path, data in colocated:
        rel_cfg = str(cfg_path.relative_to(root)).replace("\\", "/")
        patch = {k: v for k, v in data.items() if k not in ("children", "components")}; patch["path"] = rel_dir
        _merge_entry(by_path, patch, "colocated-yaml", config_path=rel_cfg, escaped_list=escaped_entries)
        children = data.get("children") if isinstance(data.get("children"), list) else data.get("components")
        if isinstance(children, list): _flatten_config_items(by_path, children, "colocated-yaml", rel_dir, by_path[rel_dir]["id"], rel_cfg, escaped_entries)
    raw_entries = list(by_path.values())
    errors = validate_component_tree(raw_entries + escaped_entries)
    by_id_raw = {n["id"]: n for n in raw_entries}
    cyclic_ids = {err["componentId"] for err in errors if err["code"] == "COMPONENT_CYCLE"}
    for n in raw_entries:
        ep = n.get("_explicitParentId")
        if ep and ep in by_id_raw and n["id"] not in cyclic_ids and ep != n["id"]: n["parentId"] = ep
        elif not ep and n["path"] != ".":
            anc = [p for p in by_path if p != n["path"] and (p == "." or n["path"].startswith(f"{p}/"))]
            if anc: n["parentId"] = by_path[max(anc, key=len)]["id"]
    nodes = [_finalize_node(n) for n in sorted(raw_entries, key=lambda x: (x["path"].count("/"), x["path"]))]
    by_id, by_path_fin = {n["id"]: n for n in nodes}, {n["path"]: n for n in nodes}
    for n in nodes:
        if n["parentId"] and n["parentId"] in by_id: by_id[n["parentId"]]["childrenIds"].append(n["id"])
    for n in nodes: n["childrenIds"].sort()
    for n in nodes:
        anc, seen, cur_p = [], {n["id"]}, n["parentId"]
        while cur_p and cur_p in by_id and cur_p not in seen:
            seen.add(cur_p); anc.append(cur_p); cur_p = by_id[cur_p]["parentId"]
        anc.reverse(); n["ancestors"], n["depth"] = anc, len(anc)
    _to_tree = lambda n: {**n, "children": [_to_tree(by_id[cid]) for cid in n["childrenIds"] if cid in by_id]}
    roots = sorted([n for n in nodes if not n["parentId"] or n["parentId"] not in by_id], key=lambda x: x["path"])
    ordered: List[Dict[str, Any]] = []
    def _pre(n: Dict[str, Any]) -> None:
        ordered.append(n)
        for cid in n["childrenIds"]:
            if cid in by_id: _pre(by_id[cid])
    for r in roots: _pre(r)
    return {
        "tree": [_to_tree(r) for r in roots], "nodes": ordered, "byId": by_id, "byPath": by_path_fin,
        "maxDepth": max((n["depth"] for n in nodes), default=0), "colocatedConfigCount": len(colocated),
        "valid": len(errors) == 0, "validationErrors": errors,
    }


def resolve_file_owner(rel_path: str, nodes: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Returns the single deepest owning component node for `rel_path` via longest-prefix match."""
    norm, escaped = _norm_rel_path(rel_path)
    if escaped: return None
    best, best_len = None, -1
    for n in nodes:
        np = n.get("path", "")
        if np == "." and best_len < 0: best, best_len = n, 0
        elif np != "." and (norm == np or norm.startswith(f"{np}/")) and len(np) > best_len: best, best_len = n, len(np)
    return best


def assign_files_to_components(rel_paths: List[str], nodes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Partitions files across component nodes with zero double-counting in `ownedFilesByComponent`."""
    file_to_comp: Dict[str, str] = {}
    owned: Dict[str, List[str]] = {n["id"]: [] for n in nodes}
    subtree: Dict[str, List[str]] = {n["id"]: [] for n in nodes}
    unowned: List[str] = []
    for rp in sorted(rel_paths):
        owner = resolve_file_owner(rp, nodes)
        if owner is None: unowned.append(rp); continue
        oid = owner["id"]; file_to_comp[rp] = oid; owned[oid].append(rp); subtree[oid].append(rp)
        for aid in owner.get("ancestors") or []:
            if aid in subtree: subtree[aid].append(rp)
    return {"fileToComponent": file_to_comp, "ownedFilesByComponent": owned, "subtreeFilesByComponent": subtree, "unownedFiles": unowned}
