"""Scoped 4-Level Component Rubric Scoring, Bottom-Up Weighted Rollup & SQLite v4 History.

Evaluates each component strictly over its owned files (zero double-counting), rolls scores
up bottom-up with default equal sibling weight `1.0` and `allowScoreDip` / `experimental`
isolation, blends Repo-Wide Governance (default 30%) + Component Tree Rollup (default 70%),
and provides idempotent SQLite v4 `component_scores` migration and trend queries.
"""
from __future__ import annotations

import ast
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .component_policy import resolve_component_effective_policy
from .component_scoring import score_non_code_component
from .component_tree import assign_files_to_components, build_component_tree
from .repo_config import DEFAULT_IGNORE_DIRS, load_repo_config, should_exclude_relpath

DEFAULT_COMPOSITE_WEIGHTS: Dict[str, float] = {"repoWide": 0.30, "components": 0.70}
REPO_ONLY_DISCIPLINES = frozenset({"agent-habits", "customer-success"})
_CODE_EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".cs", ".rb", ".php", ".html", ".css"}
_STRICTNESS_CAP = {"enterprise-strict": 8.6, "balanced": 9.3, "lenient": 9.8}
_DISC_TITLES = {
    "engineering-design": "Engineering Design & Architecture",
    "quality": "Quality, Testing & Verification",
    "reliability": "Reliability, Observability & Safety",
    "user-experience": "UX, Documentation & Ergonomics",
    "product": "Product & Rubric Governance",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _infer_component_disciplines(tags: List[str], code_count: int, policy: Dict[str, Any]) -> List[str]:
    explicit = [d for d in (policy.get("disciplines") or []) if d not in REPO_ONLY_DISCIPLINES]
    disabled = set(policy.get("disabledDisciplines") or [])
    if explicit:
        return [d for d in explicit if d not in disabled]
    tset = set(tags or [])
    chosen = ["engineering-design", "quality"]
    if "ui-web" in tset or "docs-site" in tset or "docs" in tset or "portal" in tset:
        chosen.append("user-experience")
    if "api-backend" in tset or "infra-ci" in tset or "core-engine" in tset or code_count > 0:
        chosen.append("reliability")
    if "rubric-corpus" in tset or "docs" in tset:
        chosen.append("product")
    return [d for d in chosen if d not in disabled and d not in REPO_ONLY_DISCIPLINES] or ["engineering-design"]


def score_component_node_scoped(
    root: Path, node: Dict[str, Any], owned_files: List[str], effective_policy: Dict[str, Any],
    *, strictness: str = "enterprise-strict", matched_tests: int = 0,
) -> Dict[str, Any]:
    """Scores a single component strictly on its owned files using resolved policy standards."""
    if not owned_files:
        return {
            "ownScore": None, "disciplines": [], "oversizedFiles": [], "syntaxErrors": 0,
            "fileCount": 0, "codeFileCount": 0, "totalLines": 0, "maxFileLines": 0, "matchingTestsCount": matched_tests,
        }
    std = effective_policy.get("standards") or {}
    ideal_lim = int(std.get("idealFileLines") or 500)
    hard_lim = int(std.get("hardCeilingLines") or 1000)
    tags = list(node.get("tags") or [])
    cap = _STRICTNESS_CAP.get(str(effective_policy.get("strictness") or strictness), 8.6)
    disabled_c = set(effective_policy.get("disabledCriteria") or [])
    paths = [root / rp for rp in owned_files if (root / rp).is_file()]
    code_paths = [] if "generated-reports" in tags else [p for p in paths if p.suffix.lower() in _CODE_EXTS]
    total_lines, max_lines, oversized, syntax_err = 0, 0, [], 0
    for p, rp in [(root / r, r) for r in owned_files if (root / r).is_file() and (root / r).suffix.lower() in _CODE_EXTS and "generated-reports" not in tags]:
        txt = p.read_text(encoding="utf-8", errors="ignore")
        lc = len(txt.splitlines())
        total_lines += lc; max_lines = max(max_lines, lc)
        if lc > hard_lim:
            oversized.append({"file": rp, "lines": lc, "limit": hard_lim, "ideal": ideal_lim})
        if p.suffix.lower() == ".py":
            try: ast.parse(txt, filename=rp)
            except SyntaxError: syntax_err += 1
    has_docs = any(p.suffix.lower() in {".md", ".rst"} for p in paths) or any("doc" in t for t in tags)
    if code_paths:
        size_sc = round(min(cap, max(2.0, 9.2 - (len(oversized) / len(code_paths)) * 6.0)), 2)
        syn_sc = round(min(cap, max(1.0, 9.5 - syntax_err * 3.5)), 2)
        test_sc = round(min(cap, 9.0 if ("tests" in tags or matched_tests >= max(1, len(code_paths) // 3)) else (6.5 if matched_tests > 0 else 2.8)), 2)
        doc_sc = round(min(cap, 8.2 if has_docs else 4.8), 2)
        crit_map = {
            "engineering-design": [("eng.solid.srp.file-cohesion", "File Cohesion & Size Bounds", size_sc), ("eng.schemas.contract-integrity", "Syntax & Contract Integrity", syn_sc)],
            "quality": [("qual.testing.suite-completeness", "Matched Verification Coverage", test_sc)],
            "reliability": [("rel.obs.actionable-diagnostics", "Error-Free Static Hygiene", round((syn_sc + size_sc) / 2.0, 2))],
            "user-experience": [("ux.ia.progressive-disclosure-and-evidence-clarity", "Documentation & Clarity", doc_sc)],
            "product": [("prod.gov.criterion-justification-and-multi-perspective", "Artifact & Policy Completeness", doc_sc)],
        }
        disc_ids = _infer_component_disciplines(tags, len(code_paths), effective_policy)
        disciplines: List[Dict[str, Any]] = []
        for did in disc_ids:
            crits = [
                {"id": cid, "title": ct, "score": cs, "weight": 1.0}
                for cid, ct, cs in crit_map.get(did, [("eng.solid.srp.file-cohesion", "Scoped Quality", size_sc)])
                if cid not in disabled_c
            ]
            if not crits: continue
            dsc = round(sum(c["score"] for c in crits) / len(crits), 2)
            disciplines.append({"id": did, "title": _DISC_TITLES.get(did, did), "score": dsc, "weight": 1.0, "criteria": crits})
        own_sc = round(min(cap, max(1.0, sum(d["score"] for d in disciplines) / len(disciplines))), 2) if disciplines else None
    else:
        non_code_sc = round(min(cap, max(1.0, score_non_code_component(node["path"], paths, tags, matched_tests, has_docs, root))), 2)
        disc_ids = _infer_component_disciplines(tags, 0, effective_policy)
        disciplines = [{"id": did, "title": _DISC_TITLES.get(did, did), "score": non_code_sc, "weight": 1.0, "criteria": [{"id": f"{did}.non-code-hygiene", "title": "Non-Code Artifact Hygiene", "score": non_code_sc, "weight": 1.0}]} for did in disc_ids[:2]]
        own_sc = non_code_sc
    return {
        "ownScore": own_sc, "disciplines": disciplines, "oversizedFiles": oversized, "syntaxErrors": syntax_err,
        "fileCount": len(paths), "codeFileCount": len(code_paths), "totalLines": total_lines, "maxFileLines": max_lines, "matchingTestsCount": matched_tests,
    }


def _norm_rollup_weights(raw: Optional[Dict[str, Any]]) -> Dict[str, float]:
    if not isinstance(raw, dict):
        return dict(DEFAULT_COMPOSITE_WEIGHTS)
    rw = max(0.0, float(raw.get("repoWide", DEFAULT_COMPOSITE_WEIGHTS["repoWide"])))
    cw = max(0.0, float(raw.get("components", DEFAULT_COMPOSITE_WEIGHTS["components"])))
    total = rw + cw
    if total <= 0:
        return dict(DEFAULT_COMPOSITE_WEIGHTS)
    return {"repoWide": round(rw / total, 4), "components": round(cw / total, 4)}


def compute_hierarchical_rollup(
    tree_data: Dict[str, Any], node_scores: Dict[str, Dict[str, Any]], repo_wide_score: float,
    *, rollup_weights: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Computes bottom-up weighted means with `allowScoreDip` isolation and 30/70 composite score."""
    by_id: Dict[str, Dict[str, Any]] = tree_data["byId"]
    nodes: List[Dict[str, Any]] = tree_data["nodes"]
    rw = _norm_rollup_weights(rollup_weights)
    isolated_dips: List[Dict[str, Any]] = []
    computed: Dict[str, Dict[str, Any]] = {}

    # Post-order: deepest nodes first so every child is computed before its parent
    for n in sorted(nodes, key=lambda x: (-int(x.get("depth", 0)), x["path"])):
        cid = n["id"]
        ns = node_scores.get(cid) or {}
        own_sc = ns.get("ownScore")
        mat = str(n.get("maturity") or "unclassified")
        dip = bool(n.get("allowScoreDip") or mat == "experimental")
        rm = str(n.get("rollupMode") or ("isolated" if dip else "weighted"))
        w = max(0.0, float(n.get("weight", 1.0)))

        weighted_kids: List[Tuple[str, float, float]] = []
        iso_kids: List[str] = []
        for kid_id in n.get("childrenIds") or []:
            kc = computed.get(kid_id)
            if not kc: continue
            if kc["rollupMode"] != "weighted" or kc["effectiveScore"] is None or kc["weight"] <= 0:
                if kc["rollupMode"] == "isolated": iso_kids.append(kid_id)
                continue
            weighted_kids.append((kid_id, float(kc["effectiveScore"]), float(kc["weight"])))

        kid_w_sum = sum(kw for _, _, kw in weighted_kids)
        children_rollup = round(sum(ks * kw for _, ks, kw in weighted_kids) / kid_w_sum, 2) if kid_w_sum > 0 else None
        for kid_id, _, kw in weighted_kids:
            computed[kid_id]["rollupContribution"] = round(kw / kid_w_sum, 4) if kid_w_sum > 0 else 0.0

        if own_sc is not None and kid_w_sum > 0:
            eff_sc = round((float(own_sc) * 1.0 + sum(ks * kw for _, ks, kw in weighted_kids)) / (1.0 + kid_w_sum), 2)
        elif own_sc is not None:
            eff_sc = round(float(own_sc), 2)
        else:
            eff_sc = children_rollup

        if eff_sc is not None:
            eff_sc = round(min(10.0, max(1.0, eff_sc)), 2)
        status = "DIP_TOLERATED" if (dip and eff_sc is not None and eff_sc < 6.5) else ("HEALTHY" if (eff_sc is not None and eff_sc >= 6.5) else ("EMPTY" if eff_sc is None else "NEEDS_ATTENTION"))
        if dip and eff_sc is not None and eff_sc < 6.5:
            isolated_dips.append({"id": cid, "path": n["path"], "maturity": mat, "score": eff_sc, "reason": "Isolated from parent rollup (experimental / allowScoreDip)."})

        computed[cid] = {
            "id": cid, "path": n["path"], "parentId": n.get("parentId"), "ancestors": list(n.get("ancestors") or []),
            "depth": int(n.get("depth", 0)), "childrenIds": list(n.get("childrenIds") or []),
            "maturity": mat, "tags": list(n.get("tags") or []), "weight": w, "allowScoreDip": dip, "rollupMode": rm,
            "source": n.get("source"), "configPath": n.get("configPath"),
            "ownScore": round(float(own_sc), 2) if own_sc is not None else None,
            "childrenRollupScore": children_rollup, "effectiveScore": eff_sc,
            "score": eff_sc if eff_sc is not None else 0.0, "rollupContribution": 0.0,
            "isolatedChildren": iso_kids, "disciplines": list(ns.get("disciplines") or []),
            "fileCount": ns.get("fileCount", 0), "codeFileCount": ns.get("codeFileCount", 0),
            "totalLines": ns.get("totalLines", 0), "maxFileLines": ns.get("maxFileLines", 0),
            "oversizedFiles": list(ns.get("oversizedFiles") or []), "syntaxErrors": ns.get("syntaxErrors", 0),
            "matchingTestsCount": ns.get("matchingTestsCount", 0), "status": status,
        }

    roots = [n for n in nodes if not n.get("parentId") or n["parentId"] not in by_id]
    top_w = [(computed[r["id"]]["effectiveScore"], computed[r["id"]]["weight"], r["id"]) for r in roots if computed[r["id"]]["rollupMode"] == "weighted" and computed[r["id"]]["effectiveScore"] is not None and computed[r["id"]]["weight"] > 0]
    top_sum = sum(w for _, w, _ in top_w)
    comp_rollup = round(sum(s * w for s, w, _ in top_w) / top_sum, 2) if top_sum > 0 else round(float(repo_wide_score), 2)
    for _, w, rid in top_w:
        computed[rid]["rollupContribution"] = round(w / top_sum, 4) if top_sum > 0 else 0.0
    repo_w_sc = round(min(10.0, max(1.0, float(repo_wide_score))), 2)
    composite = round(min(10.0, max(1.0, rw["repoWide"] * repo_w_sc + rw["components"] * comp_rollup)), 2)

    def _build_t(cid: str) -> Dict[str, Any]:
        rec = computed[cid]
        return {**rec, "children": [_build_t(kid) for kid in rec["childrenIds"] if kid in computed]}

    return {
        "repoWideScore": repo_w_sc, "componentRollupScore": comp_rollup, "compositeScore": composite,
        "rollupWeights": rw, "isolatedDips": isolated_dips,
        "components": [computed[n["id"]] for n in nodes],
        "tree": [_build_t(r["id"]) for r in sorted(roots, key=lambda x: x["path"])],
    }


def evaluate_hierarchical_components(
    target_dir: str | Path, *, cfg: Optional[Dict[str, Any]] = None, gov_store: Any = None,
    repo_slug: Optional[str] = None, repo_wide_score: Optional[float] = None, strictness: str = "enterprise-strict",
) -> Dict[str, Any]:
    """Runs full tree assembly, longest-prefix file assignment, scoped scoring, and bottom-up rollup."""
    root = Path(target_dir).resolve()
    active = cfg if cfg is not None else load_repo_config(root)
    ignore = set(DEFAULT_IGNORE_DIRS) | set(active.get("ignoreDirs") or [])
    excludes = list(active.get("excludePaths") or [])
    tree_data = build_component_tree(root, active, auto_discover=True)
    rel_files: List[str] = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in sorted(dns) if d not in ignore and not d.endswith(".egg-info")]
        for fn in sorted(fns):
            rp = str((Path(dp) / fn).relative_to(root)).replace("\\", "/")
            if not should_exclude_relpath(rp, excludes):
                rel_files.append(rp)
    assign = assign_files_to_components(rel_files, tree_data["nodes"])
    test_files = [rf for rf in rel_files if "test" in Path(rf).name.lower() or "/tests/" in f"/{rf.lower()}/"]
    node_scores: Dict[str, Dict[str, Any]] = {}
    for n in tree_data["nodes"]:
        cid = n["id"]
        owned = assign["ownedFilesByComponent"].get(cid) or []
        pol = resolve_component_effective_policy(root, cid, gov_store=gov_store, repo_slug=repo_slug)
        toks = {cid.lower(), Path(n["path"]).name.lower()} | {Path(o).stem.lower() for o in owned if Path(o).suffix.lower() in _CODE_EXTS}
        mt = sum(1 for tf in test_files if any(len(t) > 2 and t in tf.lower() for t in toks))
        node_scores[cid] = score_component_node_scoped(root, n, owned, pol, strictness=strictness, matched_tests=mt)
    base_repo = repo_wide_score
    if base_repo is None:
        vals = [v["ownScore"] for v in node_scores.values() if v["ownScore"] is not None]
        base_repo = round(sum(vals) / len(vals), 2) if vals else 6.5
    rollup = compute_hierarchical_rollup(tree_data, node_scores, base_repo, rollup_weights=active.get("rollupWeights"))
    return {**rollup, "componentTree": {"maxDepth": tree_data["maxDepth"], "colocatedConfigCount": tree_data["colocatedConfigCount"], "valid": tree_data["valid"], "validationErrors": tree_data["validationErrors"]}}


def ensure_component_scores_v4_schema(conn: sqlite3.Connection) -> None:
    """Idempotently upgrades `component_scores` table to v4 hierarchy/rollup columns."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(component_scores)").fetchall()}
    additions = (
        ("parent_id", "TEXT"), ("depth", "INTEGER DEFAULT 0"), ("weight", "REAL DEFAULT 1.0"),
        ("rollup_mode", "TEXT DEFAULT 'weighted'"), ("own_score", "REAL"), ("rollup_score", "REAL"),
        ("files_count", "INTEGER DEFAULT 0"), ("findings_count", "INTEGER DEFAULT 0"),
        ("status", "TEXT"), ("disciplines_json", "TEXT"),
    )
    for col, ctype in additions:
        if col not in cols:
            conn.execute(f"ALTER TABLE component_scores ADD COLUMN {col} {ctype}")
    conn.execute("INSERT OR IGNORE INTO schema_migrations (version, applied_at, note) VALUES (?, ?, ?)", (4, _utc_now(), "v4 hierarchical component_scores rollup columns"))


def persist_component_scores_v4(conn: sqlite3.Connection, run_id: str, components: List[Dict[str, Any]]) -> None:
    """Persists flat or hierarchical component records into SQLite v4 `component_scores`."""
    for cm in components or []:
        eff = cm.get("effectiveScore", cm.get("score", 0.0))
        conn.execute(
            """INSERT OR REPLACE INTO component_scores
            (run_id, component_id, path, maturity, score, allow_score_dip, tags_json,
             parent_id, depth, weight, rollup_mode, own_score, rollup_score, files_count, findings_count, status, disciplines_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                run_id, cm["id"], cm["path"], cm.get("maturity", "unclassified"), float(eff if eff is not None else 0.0),
                1 if cm.get("allowScoreDip") else 0, json.dumps(cm.get("tags") or []),
                cm.get("parentId"), int(cm.get("depth", 0)), float(cm.get("weight", 1.0)),
                str(cm.get("rollupMode") or "weighted"), cm.get("ownScore"), cm.get("childrenRollupScore"),
                int(cm.get("fileCount", 0)), int(cm.get("findingsCount", 0)), cm.get("status"),
                json.dumps(cm.get("disciplines") or []),
            ),
        )


def query_component_history_v4(conn: sqlite3.Connection, component_id: str, limit: int = 30) -> List[Dict[str, Any]]:
    """Queries chronological trend history for a single component from SQLite v4."""
    rows = conn.execute(
        """SELECT cs.*, r.branch, r.commit_sha, r.created_at FROM component_scores cs
        JOIN runs r ON r.run_id = cs.run_id
        WHERE (cs.component_id = ? OR cs.path = ?) AND r.status = 'COMPLETED'
        ORDER BY r.rowid DESC LIMIT ?""",
        (component_id, component_id, int(limit)),
    ).fetchall()
    return [
        {
            "runId": r["run_id"], "componentId": r["component_id"], "path": r["path"],
            "parentId": r["parent_id"], "depth": r["depth"], "maturity": r["maturity"],
            "weight": r["weight"], "rollupMode": r["rollup_mode"], "score": r["score"],
            "ownScore": r["own_score"], "childrenRollupScore": r["rollup_score"],
            "filesCount": r["files_count"], "findingsCount": r["findings_count"],
            "status": r["status"], "branch": r["branch"], "commitSha": r["commit_sha"], "createdAt": r["created_at"],
        }
        for r in reversed(rows)
    ]
