"""Independent Component Scoring, Architecture File Discovery, Auto-Tagging & Anomaly Detection."""

from __future__ import annotations

import ast
import json
import os
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

from .component_scoring import EXTENDED_TAG_RULES, score_non_code_component
from .component_tree import build_component_tree
from .repo_config import DEFAULT_IGNORE_DIRS, load_repo_config, resolve_effective_project_root, resolve_line_limits_for_file, should_exclude_relpath

DEFAULT_ARCH_FILES = ("ARCHITECTURE.md", "docs/ARCHITECTURE.md", "docs/FRAMEWORK_ARCHITECTURE.md", ".repo-scoring/architecture.json")
CODE_EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".cs", ".rb", ".php", ".html", ".css"}
EXP_RE = re.compile(r"(^|[/_-])(poc|exp|experimental|sandbox|draft|proto|prototype|spike|lab|alpha|wip)([/_-]|$)", re.I)
ARCH_PATH_RE = re.compile(r"`([A-Za-z0-9_.\-/]+)/?`")
STRICTNESS_CAP = {"enterprise-strict": 8.6, "balanced": 9.3, "lenient": 9.8}


def _norm_rel(path: Path, root: Path) -> str:
    rel = str(path.resolve().relative_to(root.resolve())).replace("\\", "/").strip("/")
    return rel or "."


def parse_architecture_components(root: Path, eff_root: Path, cfg: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Parses declared components from `.repo-scoring/architecture.json` or repo Markdown architecture docs."""
    candidates = cfg.get("architectureFiles") or list(DEFAULT_ARCH_FILES)
    found_map: Dict[str, Dict[str, Any]] = {}
    parsed_files: List[str] = []
    seen_files: Set[Path] = set()
    ignore = set(DEFAULT_IGNORE_DIRS) | set(cfg.get("ignoreDirs") or [])

    for base in (root, eff_root):
        for rel in candidates:
            ap = (base / str(rel)).resolve()
            if not ap.is_file() or ap in seen_files:
                continue
            seen_files.add(ap)
            parsed_files.append(_norm_rel(ap, root))
            text = ap.read_text(encoding="utf-8", errors="ignore")
            if ap.suffix.lower() == ".json":
                try:
                    data = json.loads(text)
                    for item in (data.get("components") if isinstance(data, dict) else []) or []:
                        p_str = str(item.get("path") or "").strip("/")
                        if p_str and (base / p_str).exists():
                            r_path = _norm_rel(base / p_str, root)
                            found_map[r_path] = {**item, "path": r_path, "source": "architecture-json"}
                except json.JSONDecodeError:
                    pass
                continue
            for tok in (m.strip().strip("./") for m in ARCH_PATH_RE.findall(text)):
                if tok and tok.split("/")[0] not in ignore and not tok.startswith(("http", "v1", "npm")) and (base / tok).is_dir():
                    r_path = _norm_rel(base / tok, root)
                    if r_path != "." and r_path not in found_map:
                        found_map[r_path] = {"id": r_path.replace("/", "-"), "path": r_path, "source": "architecture-doc"}
    return list(found_map.values()), sorted(set(parsed_files))


def auto_tag_component(rel_path: str, files: List[Path], declared_tags: List[str], declared_maturity: Optional[str]) -> Tuple[List[str], str, bool]:
    """Auto-assigns deterministic component role tags and infers maturity when omitted."""
    tags: Set[str] = {str(t).strip().lower() for t in (declared_tags or []) if str(t).strip()}
    was_untagged = not bool(tags)
    low, exts, names = f"/{rel_path.lower()}/", {f.suffix.lower() for f in files}, {f.name.lower() for f in files}
    rules = (
        ("tests", ("/test", "/tests", "/spec", "/__tests__/")),
        ("docs", ("/doc", "/docs", "/wiki/", "/adr/")),
        ("ui-web", ("/site/", "/ui/", "/web/", "/frontend/", "/pages/", "/components/")),
        ("api-backend", ("/api/", "/backend/", "/server/", "/services/")),
        ("cli", ("/cli", "/bin/")),
        ("src/scripts", ("/script", "/scripts/")),
        ("infra-ci", ("/.github", "/infra/", "/docker/", "/deploy/")),
        ("generated-reports", ("/reports/", "/playwright-report/", "/coverage/")),
        ("game-interactive", ("/game", "/games/", "/levels/", "/maze/")),
        ("core-engine", ("/core", "/engine", "/python/", "/src/", "/lib/", "/packages/")),
    ) + EXTENDED_TAG_RULES
    for tag, needles in rules:
        if any(n in low for n in needles):
            tags.add(tag)
    if EXP_RE.search(rel_path):
        tags.add("experimental")
    if not tags:
        doc_files = [f for f in files if f.suffix.lower() in {".md", ".rst", ".txt"}]
        if exts & {".md", ".txt", ".rst"} and (not (exts & CODE_EXTS) or len(doc_files) / max(len(files), 1) >= 0.85):
            tags.add("docs")
        elif exts & {".svg", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp"} and not (exts & CODE_EXTS):
            tags.add("assets")
        elif "cli.py" in names or "cli.mjs" in names:
            tags.add("cli")
        elif exts & {".json", ".yml", ".yaml", ".toml"} and not (exts & CODE_EXTS):
            tags.add("config")
        else:
            tags.add("uncategorized-module")
    maturity = str(declared_maturity).lower() if declared_maturity else ("experimental" if EXP_RE.search(rel_path) else "unclassified")
    return sorted(tags), maturity, was_untagged


def _walk_files(folder: Path, root: Path, cfg: Dict[str, Any]) -> List[Path]:
    ignore, excludes, out = set(DEFAULT_IGNORE_DIRS) | set(cfg.get("ignoreDirs") or []), list(cfg.get("excludePaths") or []), []
    for dp, dns, fns in os.walk(folder):
        dns[:] = [d for d in sorted(dns) if d not in ignore]
        for fn in sorted(fns):
            p = Path(dp) / fn
            if not should_exclude_relpath(_norm_rel(p, root), excludes):
                out.append(p)
    return out


def _discover_component_specs(root: Path, eff_root: Path, cfg: Dict[str, Any]) -> Tuple[Dict[str, Dict[str, Any]], List[str]]:
    specs: Dict[str, Dict[str, Any]] = {}
    arch_entries, arch_files = parse_architecture_components(root, eff_root, cfg)
    ignore = set(DEFAULT_IGNORE_DIRS) | set(cfg.get("ignoreDirs") or [])
    wrapper_names = {"src", "python", "packages", "apps", "services", "js"}

    def _merge(entry: Dict[str, Any], from_cfg: bool = False, from_arch: bool = False, parent_rel: str = "") -> None:
        raw_p = str(entry.get("path") or "").strip("/")
        if parent_rel and raw_p and not raw_p.startswith(f"{parent_rel}/") and (root / parent_rel / raw_p).exists():
            raw_p = f"{parent_rel}/{raw_p}"
        if not raw_p: return
        full = (root / raw_p) if (root / raw_p).exists() else (eff_root / raw_p)
        if not full.exists(): return
        rel = _norm_rel(full, root)
        cur = specs.get(rel, {"id": str(entry.get("id") or rel.replace("/", "-")), "path": rel, "tags": [], "declaredInConfig": False, "declaredInArchitecture": False, "scoreIndependently": True})
        cur["id"] = str(entry.get("id") or cur["id"])
        cur["maturity"] = entry.get("maturity") or cur.get("maturity")
        cur["tags"] = sorted(set(cur["tags"]) | set(entry.get("tags") or []))
        cur["allowScoreDip"] = bool(entry.get("allowScoreDip") or cur.get("allowScoreDip"))
        if "scoreIndependently" in entry: cur["scoreIndependently"] = bool(entry["scoreIndependently"])
        cur["declaredInConfig"] = bool(cur["declaredInConfig"] or from_cfg)
        cur["declaredInArchitecture"] = bool(cur["declaredInArchitecture"] or from_arch)
        specs[rel] = cur
        for ch in entry.get("children") or []:
            if isinstance(ch, dict): _merge(ch, from_cfg=from_cfg, from_arch=from_arch, parent_rel=rel)

    for entry in (cfg.get("moduleScopes") or []) + (cfg.get("components") or []):
        _merge(entry, from_cfg=True)
    for entry in arch_entries:
        _merge(entry, from_arch=True)

    for base in sorted({root, eff_root}, key=lambda p: len(str(p))):
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir(), key=lambda p: p.name.lower()):
            if not child.is_dir() or child.name in ignore or child.name.endswith(".egg-info") or (child.name.startswith(".") and child.name != ".github"):
                continue
            rel = _norm_rel(child, root)
            expanded_subs = []
            if child.name.lower() in wrapper_names:
                for sub in sorted(child.iterdir(), key=lambda p: p.name.lower()):
                    if sub.is_dir() and sub.name not in ignore and not sub.name.endswith(".egg-info") and not sub.name.startswith(("__", ".")):
                        expanded_subs.append(_norm_rel(sub, root))
                        if _norm_rel(sub, root) not in specs:
                            _merge({"id": f"{child.name.lower()}-{sub.name.lower()}", "path": _norm_rel(sub, root)})
            if rel not in specs and (not expanded_subs or any(f.is_file() and f.suffix.lower() in CODE_EXTS for f in child.iterdir())):
                _merge({"id": child.name.lower(), "path": rel})
    if not specs and root.is_dir():
        _merge({"id": root.name.lower(), "path": "."})
    return specs, arch_files


def evaluate_components_and_anomalies(
    target_dir: str | Path = ".", cfg: Optional[Dict[str, Any]] = None, strictness: str = "enterprise-strict"
) -> Dict[str, Any]:
    """Scores discovered/declared components independently, auto-tags, and flags structural anomalies."""
    root = Path(target_dir).resolve()
    active_cfg = cfg if cfg is not None else load_repo_config(root)
    eff_root = resolve_effective_project_root(root)
    specs, arch_files = _discover_component_specs(root, eff_root, active_cfg)
    tree_data = build_component_tree(root, active_cfg, arch_entries=[{"id": s["id"], "path": s["path"], "tags": s.get("tags") or [], "maturity": s.get("maturity")} for s in specs.values() if s.get("declaredInArchitecture")], auto_discover=True)
    tree_by_path = tree_data["byPath"]

    all_repo_files = _walk_files(root, root, active_cfg)
    test_corpus = [f for f in all_repo_files if "test" in f.name.lower() or "/tests/" in str(f).replace("\\", "/").lower()]
    test_stems = {f.stem.lower().replace("test_", "").replace(".test", "").replace(".spec", "") for f in test_corpus}
    test_texts = {f: (f.read_text(encoding="utf-8", errors="ignore")[:8000].lower() if f.stat().st_size < 131072 else "") for f in test_corpus[:120]}

    cap = STRICTNESS_CAP.get(strictness, 8.6)
    components: List[Dict[str, Any]] = []
    anomalies: List[Dict[str, Any]] = []
    seen_paths: Set[str] = set()

    for rel, spec in sorted(specs.items()):
        if not spec.get("scoreIndependently", True) or rel in seen_paths:
            continue
        seen_paths.add(rel)
        files = _walk_files((root / rel).resolve(), root, active_cfg)
        if not files:
            continue
        tags, maturity, was_untagged = auto_tag_component(rel, files, spec.get("tags") or [], spec.get("maturity"))
        code_files = [] if "generated-reports" in tags else [f for f in files if f.suffix.lower() in CODE_EXTS]
        allow_dip = bool(spec.get("allowScoreDip") or maturity in ("experimental", "beta"))

        total_lines, max_lines, oversized, syntax_err = 0, 0, [], 0
        for f in code_files:
            txt = f.read_text(encoding="utf-8", errors="ignore")
            lines = len(txt.splitlines())
            total_lines += lines
            max_lines = max(max_lines, lines)
            f_rel = _norm_rel(f, root)
            _, hard_lim = resolve_line_limits_for_file(f_rel, active_cfg)
            if lines > hard_lim:
                oversized.append({"file": f_rel, "lines": lines, "limit": hard_lim})
            if f.suffix.lower() == ".py":
                try:
                    ast.parse(txt, filename=f_rel)
                except SyntaxError:
                    syntax_err += 1

        stems = {f.stem.lower() for f in code_files}
        comp_tokens = {spec["id"].lower(), Path(rel).name.lower()} | stems
        matched_tests = sum(1 for tf, ttxt in test_texts.items() if any(tok and len(tok) > 2 and (tok in str(tf).lower() or tok in ttxt) for tok in comp_tokens))
        if not matched_tests and (comp_tokens & test_stems):
            matched_tests = 1
        has_docs = any(f.suffix.lower() in {".md", ".rst"} for f in files) or any("doc" in t for t in tags)

        site_audit = portal_audit = None
        if rel == "rubrics" and (root / "rubrics" / "registry.yaml").is_file():
            from .rubric_linter import score_rubric_corpus
            raw_sc = float(score_rubric_corpus(root)["score"])
            tags = sorted(set(tags) | {"rubric-corpus"})
        elif ("docs-site" in tags or rel in ("docs/site", "site")) and (root / rel / "index.html").is_file():
            from .ui_auditor import audit_static_docs_site_surface
            site_audit = audit_static_docs_site_surface((root / rel / "index.html").read_text(encoding="utf-8", errors="ignore"), f"{rel}/index.html", site_dir=(root / rel))
            raw_sc, tags = float(site_audit["score"]), sorted(set(tags) | {"docs-site", "ui-web"})
        elif ("portal" in tags or rel in ("src/portal", "portal")) and (root / rel / "assets").is_dir():
            from .ui_auditor import audit_portal_component
            portal_audit = audit_portal_component(root)
            raw_sc, tags = float(portal_audit["score"]), sorted(set(tags) | {"portal", "ui-web"})
        elif code_files:
            size_score = max(2.0, 9.2 - (len(oversized) / len(code_files)) * 6.0)
            syntax_score = max(1.0, 9.5 - syntax_err * 3.5)
            test_score = 9.0 if ("tests" in tags or matched_tests >= max(1, len(code_files) // 3)) else (6.5 if matched_tests > 0 else 2.8)
            doc_score = 8.2 if has_docs else 4.8
            raw_sc = 0.25 * size_score + 0.25 * syntax_score + 0.35 * test_score + 0.15 * doc_score
        else:
            raw_sc = score_non_code_component(rel, files, tags, matched_tests, has_docs, root)
        score = round(min(cap, max(1.0, raw_sc)), 2)

        categorized = bool(spec.get("declaredInConfig") or spec.get("declaredInArchitecture"))
        status = "DIP_TOLERATED" if allow_dip and score < 6.0 else ("HEALTHY" if score >= 6.5 else "NEEDS_ATTENTION")
        tn = tree_by_path.get(rel) or {}
        comp_entry = {
            "id": spec["id"], "path": rel, "parentId": tn.get("parentId"), "ancestors": tn.get("ancestors", []),
            "depth": tn.get("depth", 0), "childrenIds": tn.get("childrenIds", []), "weight": tn.get("weight", 1.0),
            "rollupMode": tn.get("rollupMode", "isolated" if allow_dip else "weighted"), "source": tn.get("source", "auto-discovered"),
            "configPath": tn.get("configPath"), "maturity": maturity, "tags": tags, "autoTagged": was_untagged,
            "categorized": categorized, "declaredInConfig": spec["declaredInConfig"], "declaredInArchitecture": spec["declaredInArchitecture"],
            "allowScoreDip": allow_dip, "fileCount": len(files), "codeFileCount": len(code_files), "totalLines": total_lines,
            "maxFileLines": max_lines, "oversizedFiles": oversized, "syntaxErrors": syntax_err,
            "matchingTestsCount": matched_tests, "score": score, "status": status,
        }
        components.append(comp_entry)

        if code_files and not categorized and "tests" not in tags and "docs" not in tags:
            anomalies.append({"code": "UNCATEGORIZED_COMPONENT", "severity": "warning", "componentId": spec["id"], "message": f"`{rel}` has {len(code_files)} code files but is omitted from config/architecture docs.", "recommendation": f"Add `{rel}` to `agentic-scorecard.config.json` `components[]` or `ARCHITECTURE.md`."})
        if code_files and was_untagged and "tests" not in tags and "docs" not in tags:
            anomalies.append({"code": "UNTAGGED_COMPONENT", "severity": "info", "componentId": spec["id"], "message": f"`{rel}` had no explicit tags; auto-tagged as {', '.join(tags)}.", "recommendation": "Review inferred tags and maturity in `agentic-scorecard.config.json`."})
        if code_files and len(code_files) >= 2 and "tests" not in tags and "docs" not in tags and "infra-ci" not in tags and matched_tests == 0:
            anomalies.append({"code": "NO_MATCHING_TESTS", "severity": "warning", "componentId": spec["id"], "message": f"`{rel}` has {len(code_files)} code files with 0 matching tests.", "recommendation": f"Add unit/smoke tests targeting `{rel}`."})
        if oversized:
            anomalies.append({"code": "OVERSIZED_COMPONENT_FILE", "severity": "warning", "componentId": spec["id"], "message": f"`{oversized[0]['file']}` has {oversized[0]['lines']} lines (> {oversized[0]['limit']}).", "recommendation": "Split oversized module along cohesive responsibilities."})
        if site_audit and site_audit["passedChecks"] < site_audit["totalChecks"]:
            anomalies.append({"code": "DOCS_SITE_QUALITY_GAP", "severity": "warning", "componentId": spec["id"], "message": f"`{rel}/index.html` passed {site_audit['passedChecks']}/{site_audit['totalChecks']} docs-site checks.", "recommendation": site_audit["improvements"][0]})
        portal_miss = set(portal_audit.get("missingEvidence") or []) if portal_audit else set()
        portal_fails = [c for c in (portal_audit["checks"] if portal_audit else []) if not c["passed"] and not (c["id"] == "portal-playwright-axe" and "playwright-axe-report" in portal_miss)]
        if portal_audit and portal_fails:
            anomalies.append({"code": "PORTAL_QUALITY_GAP", "severity": "warning", "componentId": spec["id"], "message": f"`{rel}` failed {len(portal_fails)}/{portal_audit['totalChecks']} portal checks.", "recommendation": portal_audit["improvements"][0]})
        has_gap = bool((site_audit and site_audit["passedChecks"] < site_audit["totalChecks"]) or portal_fails)
        if maturity == "production" and (score < 7.5 or has_gap):
            anomalies.append({"code": "MATURITY_MISMATCH", "severity": "warning", "componentId": spec["id"], "message": f"Production component `{rel}` scored {score}/10 (requires >= 7.5 and passing surface audit).", "recommendation": "Fix failing checks/tests or downgrade maturity to `beta`/`experimental`."})
        elif maturity == "beta" and (score < 5.0 or (portal_audit and portal_audit["missingAssets"])):
            anomalies.append({"code": "MATURITY_MISMATCH", "severity": "warning", "componentId": spec["id"], "message": f"Beta component `{rel}` scored {score}/10 (< 5.0 or missing assets).", "recommendation": "Fix broken assets/tests or mark maturity as `experimental`."})
        elif maturity in ("beta", "experimental") and not has_gap and ((maturity == "beta" and score >= 8.0) or (maturity == "experimental" and score >= 7.0)):
            anomalies.append({"code": "MATURITY_READY_TO_PROMOTE", "severity": "info", "componentId": spec["id"], "message": f"`{rel}` ({maturity}) scored {score}/10 with passing checks.", "recommendation": "Consider promoting maturity level in `agentic-scorecard.config.json`."})

    avg_score = round(sum(c["score"] for c in components) / max(len(components), 1), 2)
    from .component_rollup import compute_hierarchical_rollup
    rollup_in = {c["id"]: {"ownScore": c["score"], "fileCount": c["fileCount"], "codeFileCount": c["codeFileCount"], "totalLines": c["totalLines"], "maxFileLines": c["maxFileLines"], "oversizedFiles": c["oversizedFiles"], "syntaxErrors": c["syntaxErrors"], "matchingTestsCount": c["matchingTestsCount"]} for c in components}
    h_rollup = compute_hierarchical_rollup(tree_data, rollup_in, avg_score, rollup_weights=active_cfg.get("rollupWeights"))
    h_by_id = {hc["id"]: hc for hc in h_rollup["components"]}
    for c in components:
        hr = h_by_id.get(c["id"]) or {}
        c.update({"ownScore": hr.get("ownScore", c["score"]), "childrenRollupScore": hr.get("childrenRollupScore"), "effectiveScore": hr.get("effectiveScore", c["score"]), "rollupContribution": hr.get("rollupContribution", 0.0), "isolatedChildren": hr.get("isolatedChildren", [])})
    dip_components: List[Dict[str, Any]] = []
    for c in components:
        if c["allowScoreDip"] and c["score"] < avg_score:
            dip_components.append({"id": c["id"], "path": c["path"], "maturity": c["maturity"], "score": c["score"]})
            anomalies.append({"code": "INTENTIONAL_EXPERIMENTAL_DIP", "severity": "info", "componentId": c["id"], "message": f"Early-stage component `{c['path']}` ({c['maturity']}) scored {c['score']}/10 below avg {avg_score}; tolerated.", "recommendation": "Mature tests & structure before promoting to `production`."})

    suggested = [{"id": c["id"], "path": c["path"], "maturity": "production" if c["maturity"] == "unclassified" and c["score"] >= 6.5 else c["maturity"], "tags": c["tags"], "scoreIndependently": True, "allowScoreDip": c["allowScoreDip"]} for c in components[:12]]
    return {
        "architectureFilesParsed": arch_files, "componentCount": len(components), "averageComponentScore": avg_score,
        "uncategorizedCount": sum(1 for c in components if c["codeFileCount"] > 0 and not c["categorized"] and "docs" not in (c.get("tags") or []) and "tests" not in (c.get("tags") or [])),
        "autoTaggedCount": sum(1 for c in components if c["autoTagged"]), "anomalyCount": len(anomalies),
        "intentionalDipComponents": dip_components, "components": components, "anomalies": anomalies, "suggestedComponentsConfig": suggested,
        "componentTree": {"maxDepth": tree_data["maxDepth"], "colocatedConfigCount": tree_data["colocatedConfigCount"], "valid": tree_data["valid"], "validationErrors": tree_data["validationErrors"], "tree": tree_data["tree"]},
        "hierarchicalRollup": {"repoWideScore": h_rollup["repoWideScore"], "componentRollupScore": h_rollup["componentRollupScore"], "compositeScore": h_rollup["compositeScore"], "rollupWeights": h_rollup["rollupWeights"], "isolatedDips": h_rollup["isolatedDips"], "tree": h_rollup["tree"]},
    }
def render_components_and_anomalies_html(comp_audit: Dict[str, Any], esc: Callable[[Any], str]) -> str:
    """Renders compact, jargon-free HTML tables for independent components and detected anomalies."""
    comps, anoms = comp_audit.get("components") or [], comp_audit.get("anomalies") or []
    c_rows = "".join(f"<tr><td><code>{esc(c['id'])}</code></td><td><code>{esc(c['path'])}</code></td><td>{esc(c['maturity'])}</td><td>{esc(', '.join(c.get('tags') or []))}</td><td>{c['codeFileCount']} ({c['matchingTestsCount']} tests)</td><td><b>{c['score']:.2f}</b></td><td><span class='pill {'ok' if c['status']=='HEALTHY' else 'warn'}'>{esc(c['status'])}</span></td></tr>" for c in comps) or "<tr><td colspan='7'>No components discovered.</td></tr>"
    a_rows = "".join(f"<tr><td><span class='pill {'warn' if a['severity']=='warning' else 'ok'}'>{esc(a['code'])}</span></td><td><code>{esc(a['componentId'])}</code></td><td>{esc(a['message'])}</td><td>{esc(a['recommendation'])}</td></tr>" for a in anoms) or "<tr><td colspan='4'>No structural or classification anomalies detected.</td></tr>"
    return f"<h3>Subsystems &amp; Components ({len(comps)})</h3><p class='muted'>Architecture docs: <code>{esc(', '.join(comp_audit.get('architectureFilesParsed') or ['none discovered']))}</code></p><table><thead><tr><th>Component</th><th>Path</th><th>Maturity</th><th>Tags</th><th>Code / Tests</th><th>Score</th><th>Status</th></tr></thead><tbody>{c_rows}</tbody></table><h3>Detected Anomalies &amp; Auto-Tag Findings ({len(anoms)})</h3><table><thead><tr><th>Anomaly</th><th>Component</th><th>Finding</th><th>Suggested Action</th></tr></thead><tbody>{a_rows}</tbody></table>"
def render_components_markdown_section(comp_audit: Dict[str, Any]) -> str:
    """Renders a clean Markdown summary of independent component scores and anomalies."""
    comps, anoms = comp_audit.get("components") or [], comp_audit.get("anomalies") or []
    lines = ["## Components & Structural Anomalies", "| Component | Path | Maturity | Tags | Code / Tests | Score |", "|:--- |:--- |:--- |:--- |:---: |:---: |"]
    for c in comps[:15]:
        lines.append(f"| `{c['id']}` | `{c['path']}` | {c['maturity']} | {', '.join(c.get('tags') or [])} | {c['codeFileCount']} / {c['matchingTestsCount']} | {c['score']:.2f} |")
    if anoms:
        lines.extend(["", f"### Anomalies ({len(anoms)})"])
        for a in anoms[:15]:
            lines.append(f"- **[{a['code']}]** `{a['componentId']}` — {a['message']} _{a['recommendation']}_")
    return "\n".join(lines)
