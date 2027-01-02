"""Hierarchical finding enrichment, cascading facets, ROI/value/effort scoring & filtering.

Keeps `findings.py` focused on normalization/IDs and `<= 320` lines while adding:
  - Repo hierarchy: `component` -> `directory` -> `file`
  - Rubric hierarchy: `disciplineId` -> `domainId` -> `criterionId` (including `required_check`)
  - 4-tier effort (`simple`, `moderate`, `complicated`, `rewrite`)
  - Value-add band (`quick_win`, `high`, `medium`, `low`), `scoreDelta`, and `roiScore`
"""

from __future__ import annotations

import posixpath
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from .finding_explainer import build_plain_finding_summary, sanitize_finding_titles
from .finding_guidance import build_finding_guidance, is_doc_or_governance_rule
from .findings_jql import INACTIVE_STATUSES, evaluate_fql, matches_filters, parse_fql, parse_multi_param

EFFORT_TIERS = ("simple", "moderate", "complicated", "rewrite")
EFFORT_LABELS = {"simple": "Simple fix", "moderate": "Moderate fix", "complicated": "Complicated fix", "rewrite": "Complete rewrite"}
EFFORT_WEIGHT = {"simple": 1.0, "moderate": 2.0, "complicated": 3.5, "rewrite": 5.5}
EFFORT_ORDER = {k: i for i, k in enumerate(EFFORT_TIERS)}
VALUE_BANDS = ("quick_win", "high", "medium", "low")
VALUE_LABELS = {"quick_win": "Quick win", "high": "High value", "medium": "Medium value", "low": "Low value"}
_SEV_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}
_PATH_RE = re.compile(r"(?:[A-Za-z0-9._-]+/)+[A-Za-z0-9._-]+\.[A-Za-z0-9]{1,8}\b")


def _clean_title(raw: Any) -> str:
    return re.sub(r"`([^`]*)`", r"\1", str(raw or "")).strip()


def _parse_float(raw: Any) -> Optional[float]:
    if raw is None or str(raw).strip() == "":
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def _build_rubric_index(dossier: Dict[str, Any]) -> Dict[str, Dict[str, str]]:
    idx: Dict[str, Dict[str, str]] = {}
    for disc in (dossier.get("comprehensiveReport") or {}).get("disciplines") or []:
        did, dtitle = str(disc.get("id") or ""), _clean_title(disc.get("title") or disc.get("id"))
        for dom in disc.get("domains") or []:
            dom_id, dom_t = str(dom.get("id") or ""), _clean_title(dom.get("title") or dom.get("id"))
            for cat in dom.get("categories") or []:
                cat_id = str(cat.get("id") or "")
                for cr in cat.get("criteria") or []:
                    cid = str(cr.get("id") or "")
                    if cid:
                        idx[cid] = {"disciplineId": did, "disciplineTitle": dtitle, "domainId": dom_id, "domainTitle": dom_t, "categoryId": cat_id}
    return idx


def _extract_location(finding: Dict[str, Any], comp_paths: List[Tuple[str, str]]) -> Tuple[str, str, str]:
    raw_path = str(finding.get("path") or "").replace("\\", "/").strip("/")
    if not raw_path:
        for ev in finding.get("evidence") or []:
            m = _PATH_RE.search(str(ev).replace("\\", "/"))
            if m:
                raw_path = m.group(0).strip("./")
                break
    if not raw_path:
        return "(repo-wide)", "", ""
    base = posixpath.basename(raw_path)
    is_file = ("." in base and not base.startswith(".")) or finding.get("type") == "structural_lint"
    file_val = raw_path if is_file else ""
    dir_val = (posixpath.dirname(raw_path) or "(root)") if is_file else raw_path
    comp_id = ""
    for cp, cid in comp_paths:
        if raw_path == cp or raw_path.startswith(cp + "/"):
            comp_id = cid
            break
    if not comp_id:
        comp_id = raw_path.split("/")[0] if "/" in raw_path else "(root)"
    return comp_id, dir_val, file_val


def _classify_effort(finding: Dict[str, Any]) -> Tuple[str, str]:
    ftype, rule_id = str(finding.get("type") or ""), str(finding.get("ruleId") or "")
    score = float(finding.get("score")) if finding.get("score") is not None else 6.0
    if ftype == "component_anomaly": return "simple", "S"
    if ftype == "structural_lint":
        return ("moderate", "M") if ("lineViolations" in rule_id or "astLintIssues" in rule_id or "complexity" in rule_id.lower()) else ("simple", "S")
    if ftype == "operational_gap": return "moderate", "M"
    if is_doc_or_governance_rule(finding.get("criterionId") or rule_id):
        return ("simple", "S") if score >= 6.0 else ("moderate", "M")
    if ftype == "required_check":
        return ("rewrite", "L") if score < 3.8 else (("complicated", "L") if score < 5.0 else ("moderate", "M"))
    return ("simple", "S") if score >= 7.0 else (("moderate", "M") if score >= 5.5 else (("complicated", "L") if score >= 3.8 else ("rewrite", "L")))


def _compute_roi_and_value(finding: Dict[str, Any], effort_tier: str, score_delta: float) -> Tuple[float, str, str]:
    """Scores reward-to-effort ROI and classifies value so low-effort high-reward items rank first."""
    gain = min(float(finding.get("estimatedGain") or 0.0), 0.75)
    delta = min(float(score_delta), 4.0)
    sev = str(finding.get("severity") or "")
    ftype = str(finding.get("type") or "")
    sev_bonus = {"critical": 1.2, "high": 0.7, "medium": 0.25, "low": 0.0}.get(sev, 0.0)
    gk_bonus = 0.75 if ftype == "required_check" else 0.0
    reward = gain * 4.5 + delta * 0.65 + sev_bonus + gk_bonus
    roi_score = round(reward / EFFORT_WEIGHT[effort_tier], 2)

    if (effort_tier == "simple" and roi_score >= 1.6) or (effort_tier == "moderate" and roi_score >= 1.8):
        return roi_score, "quick_win", "Low effort · high reward"
    if roi_score >= 1.25 or (ftype == "required_check" and effort_tier != "rewrite"):
        rationale = "Strong reward-to-effort" if effort_tier in ("simple", "moderate") else "High impact · heavy effort"
        return roi_score, "high", rationale
    if roi_score >= 0.75 or sev in ("critical", "high"):
        rationale = "Moderate ROI · high effort" if effort_tier in ("complicated", "rewrite") else "Balanced effort & reward"
        return roi_score, "medium", rationale
    return roi_score, "low", "Low score leverage"


def enrich_repo_findings(findings: List[Dict[str, Any]], dossier: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Enriches normalized findings with repo hierarchy, rubric hierarchy, effort tier, value band & ROI."""
    rub_idx = _build_rubric_index(dossier)
    comp_paths = sorted(
        [(str(c.get("path") or "").replace("\\", "/").strip("/"), str(c.get("id") or c.get("path") or "")) for c in ((dossier.get("componentAudit") or {}).get("components") or []) if c.get("path")],
        key=lambda kv: -len(kv[0]),
    )
    comp_meta = {
        str(c.get("id") or c.get("path") or ""): (str(c.get("path") or "").replace("\\", "/").strip("/"), list(c.get("ancestors") or []))
        for c in ((dossier.get("componentAudit") or {}).get("components") or [])
    }
    for f in findings:
        raw_rule = str(f.get("ruleId") or "")
        crit_key = raw_rule.split(" (", 1)[0].strip() if f.get("type") == "required_check" else raw_rule
        meta = rub_idx.get(crit_key) or rub_idx.get(raw_rule) or {}
        if meta:
            f["disciplineId"] = meta["disciplineId"]
            f["disciplineTitle"] = meta["disciplineTitle"]
            f["domainId"] = meta["domainId"]
            f["domainTitle"] = meta["domainTitle"]
            f["categoryId"] = meta["categoryId"]
            f["criterionId"] = crit_key
        else:
            f["disciplineTitle"] = _clean_title(f.get("disciplineId") or "")
            f.setdefault("domainId", "")
            f.setdefault("domainTitle", "")
            f.setdefault("categoryId", "")
            f["criterionId"] = crit_key if "." in crit_key else ""
        comp, dpath, fpath = _extract_location(f, comp_paths)
        f["component"], f["directory"], f["file"] = comp, dpath, fpath
        f["componentId"] = comp
        if comp in comp_meta:
            f["componentPath"], f["componentAncestors"] = comp_meta[comp]
        else:
            f["componentPath"] = "" if comp == "(repo-wide)" else dpath
            f["componentAncestors"] = []
        if not f.get("path") and fpath:
            f["path"] = fpath
        tier, s_m_l = _classify_effort(f)
        f["effortTier"], f["effortLabel"], f["effort"] = tier, EFFORT_LABELS[tier], s_m_l
        sc, tgt = f.get("score"), f.get("targetScore")
        s_delta = round(max(0.0, float(tgt) - float(sc)), 2) if (sc is not None and tgt is not None) else round(float(f.get("estimatedGain") or 0.0), 2)
        f["scoreDelta"] = s_delta
        roi_score, vband, v_rationale = _compute_roi_and_value(f, tier, s_delta)
        f["valueBand"], f["valueLabel"], f["valueRationale"] = vband, VALUE_LABELS[vband], v_rationale
        f["roiScore"] = roi_score
        sanitize_finding_titles(f)
        f["plainSummary"] = build_plain_finding_summary(f)
        f["guidance"] = build_finding_guidance(f)
    return findings


def is_trivial_or_low_value(f: Dict[str, Any]) -> bool:
    """Returns True for low-value items or trivial score gains that add noise."""
    if f.get("valueBand") == "low":
        return True
    return f.get("type") != "required_check" and float(f.get("estimatedGain") or 0.0) < 0.15 and float(f.get("scoreDelta") or 0.0) < 0.8


def select_top_next_actions(findings: List[Dict[str, Any]], *, limit: int = 10) -> Dict[str, Any]:
    """Selects diverse high-value next actions while hiding low-value & trivial items."""
    open_all = [f for f in findings if f.get("status") == "open"]
    non_trivial = [f for f in open_all if not is_trivial_or_low_value(f)]
    high_pool = [f for f in non_trivial if f.get("valueBand") in ("quick_win", "high")]
    sk = lambda x: (-float(x.get("roiScore") or 0.0), EFFORT_ORDER.get(str(x.get("effortTier") or "moderate"), 9), -float(x.get("priorityIndex") or 0.0), -float(x.get("estimatedGain") or 0.0), str(x.get("id") or ""))
    ordered = sorted(high_pool, key=sk) + sorted([f for f in non_trivial if f.get("valueBand") not in ("quick_win", "high")], key=sk)
    rk_fn = lambda f: str(f.get("criterionId") or f.get("ruleId") or "")
    rule_repos: Dict[str, set] = {}
    for f in non_trivial:
        rk = rk_fn(f)
        if rk:
            rule_repos.setdefault(rk, set()).add(str(f.get("repo") or ""))
    picked: List[Dict[str, Any]] = []
    seen, repo_cnt, rule_cnt = set(), Counter(), Counter()
    for f in ordered:
        if len(picked) >= limit: break
        rk, rp = rk_fn(f), str(f.get("repo") or "")
        if repo_cnt[rp] >= 2 or (rk and rule_cnt[rk] >= 2): continue
        picked.append(f); seen.add(f["id"]); repo_cnt[rp] += 1
        if rk: rule_cnt[rk] += 1
    for f in ordered:
        if len(picked) >= limit: break
        if f["id"] not in seen: picked.append(f); seen.add(f["id"])
    items = [{**f, "rank": i + 1, "affectedRepoCount": len(rule_repos.get(rk_fn(f), ()))} for i, f in enumerate(picked)]
    return {"items": items, "totalOpen": len(open_all), "highValueTotal": len(high_pool), "hiddenLowOrTrivialCount": len(open_all) - len(non_trivial)}


def query_findings_extended(
    findings: List[Dict[str, Any]], *, repo: Optional[str] = None, component: Optional[str] = None,
    directory: Optional[str] = None, file: Optional[str] = None, discipline: Optional[str] = None,
    domain: Optional[str] = None, criterion: Optional[str] = None, severity: Optional[str] = None,
    effort: Optional[str] = None, effort_tier: Optional[str] = None, value_band: Optional[str] = None,
    min_delta: Optional[float] = None, min_gain: Optional[float] = None, ftype: Optional[str] = None,
    status: Optional[str] = None, label: Optional[str] = None, action_group: Optional[str] = None,
    action_sub: Optional[str] = None, q: Optional[str] = None, fql: Optional[str] = None,
    sort: str = "priority", hide_trivial: bool = False, include_resolved: bool = False,
    include_descendants: bool = False,
    facet_include_resolved: Optional[bool] = None, page: int = 1, page_size: int = 50, unpaged: bool = False,
) -> Dict[str, Any]:
    """Filters (multi-value + FQL), builds accurate facets, computes ROI summary, sorts, and paginates."""
    needle = str(q or "").strip().lower()
    repos, components, directories = parse_multi_param(repo), parse_multi_param(component), parse_multi_param(directory)
    files, disciplines, domains = parse_multi_param(file), parse_multi_param(discipline), parse_multi_param(domain)
    criteria, severities, effort_tiers = parse_multi_param(criterion), parse_multi_param(severity), parse_multi_param(effort_tier)
    efforts, value_bands, ftypes = parse_multi_param(effort), parse_multi_param(value_band), parse_multi_param(ftype)
    statuses, labels, action_groups, action_subs = parse_multi_param(status), parse_multi_param(label), parse_multi_param(action_group), parse_multi_param(action_sub)
    fql_ast, fql_err = parse_fql(fql)
    eff_facet_res = include_resolved if facet_include_resolved is None else facet_include_resolved
    status_pool = [f for f in findings if (not hide_trivial or not is_trivial_or_low_value(f))]
    facet_base = status_pool if (eff_facet_res or statuses) else [f for f in status_pool if f.get("status") not in INACTIVE_STATUSES]
    repo_scope = [f for f in facet_base if (not repos or f.get("repo") in repos)]
    status_repo_scope = [f for f in status_pool if (not repos or f.get("repo") in repos)]
    comp_scope = [f for f in repo_scope if (not components or f.get("component") in components)]
    dir_scope = [f for f in comp_scope if (not directories or f.get("directory") in directories)]
    disc_scope = [f for f in repo_scope if (not disciplines or f.get("disciplineId") in disciplines)]
    dom_scope = [f for f in disc_scope if (not domains or f.get("domainId") in domains)]
    ag_scope = [f for f in repo_scope if (not action_groups or f.get("actionGroupId") in action_groups)]
    if fql_err:
        pre_matched: List[Dict[str, Any]] = []
    else:
        pre_matched = [
            f for f in findings
            if matches_filters(
                f, repos=repos, components=components, include_descendants=include_descendants, directories=directories, files=files,
                disciplines=disciplines, domains=domains, criteria=criteria, severities=severities,
                effort_tiers=effort_tiers, efforts=efforts, value_bands=value_bands,
                min_delta=min_delta, min_gain=min_gain, ftypes=ftypes, statuses=statuses,
                labels=labels, action_groups=action_groups, action_subs=action_subs,
                include_resolved=include_resolved, needle=needle,
            ) and evaluate_fql(fql_ast, f)
        ]
    matched = [f for f in pre_matched if not is_trivial_or_low_value(f)] if hide_trivial else pre_matched
    hidden_trivial = len(pre_matched) - len(matched)
    disc_labels = {str(f["disciplineId"]): str(f.get("disciplineTitle") or f["disciplineId"]) for f in facet_base if f.get("disciplineId")}
    dom_labels = {str(f["domainId"]): str(f.get("domainTitle") or f["domainId"]) for f in disc_scope if f.get("domainId")}
    ag_labels = {str(f["actionGroupId"]): str(f.get("actionGroupTitle") or f["actionGroupId"]) for f in repo_scope if f.get("actionGroupId")}
    as_labels = {str(f["actionSubId"]): str(f.get("actionSubTitle") or f["actionSubId"]) for f in ag_scope if f.get("actionSubId")}
    as_parents = {str(f["actionSubId"]): str(f.get("actionGroupId") or "") for f in repo_scope if f.get("actionSubId")}
    facets = {
        "repo": dict(Counter(f["repo"] for f in facet_base)), "severity": dict(Counter(f["severity"] for f in repo_scope)),
        "type": dict(Counter(f["type"] for f in repo_scope)), "status": dict(Counter(f["status"] for f in status_repo_scope)),
        "discipline": dict(Counter(f["disciplineId"] for f in repo_scope if f.get("disciplineId"))),
        "domain": dict(Counter(f["domainId"] for f in disc_scope if f.get("domainId"))),
        "criterion": dict(Counter((f.get("criterionId") or f.get("ruleId")) for f in dom_scope if (f.get("criterionId") or f.get("ruleId")))),
        "component": dict(Counter(f["component"] for f in repo_scope if f.get("component"))),
        "directory": dict(Counter(f["directory"] for f in comp_scope if f.get("directory"))),
        "file": dict(Counter(f["file"] for f in dir_scope if f.get("file"))),
        "effortTier": dict(Counter(f.get("effortTier") or "moderate" for f in repo_scope)),
        "valueBand": dict(Counter(f.get("valueBand") or "medium" for f in repo_scope)),
        "label": dict(Counter(lb for f in repo_scope for lb in (f.get("labels") or []))),
        "actionGroup": dict(Counter(f["actionGroupId"] for f in repo_scope if f.get("actionGroupId"))),
        "actionSub": dict(Counter(f["actionSubId"] for f in ag_scope if f.get("actionSubId"))),
        "disciplineLabels": disc_labels, "domainLabels": dom_labels, "actionGroupLabels": ag_labels,
        "actionSubLabels": as_labels, "actionSubParents": as_parents,
    }
    if sort == "severity": matched.sort(key=lambda x: (-_SEV_RANK.get(x["severity"], 0), -float(x.get("priorityIndex") or 0), x["id"]))
    elif sort == "gain": matched.sort(key=lambda x: (-float(x.get("estimatedGain") or 0), -float(x.get("priorityIndex") or 0), x["id"]))
    elif sort == "delta": matched.sort(key=lambda x: (-float(x.get("scoreDelta") or 0), -float(x.get("estimatedGain") or 0), x["id"]))
    elif sort == "roi": matched.sort(key=lambda x: (-float(x.get("roiScore") or 0), EFFORT_ORDER.get(str(x.get("effortTier") or "moderate"), 9), -float(x.get("estimatedGain") or 0), x["id"]))
    elif sort == "effort": matched.sort(key=lambda x: (EFFORT_ORDER.get(str(x.get("effortTier") or "moderate"), 9), -float(x.get("roiScore") or 0), x["id"]))
    elif sort == "label": matched.sort(key=lambda x: (0 if (x.get("labels") or []) else 1, (x.get("labels") or ["zzz"])[0], -float(x.get("roiScore") or 0), x["id"]))
    else: matched.sort(key=lambda x: (-float(x.get("priorityIndex") or 0), -float(x.get("roiScore") or 0), x["id"]))
    summary = {
        "totalEstimatedGain": round(sum(float(x.get("estimatedGain") or 0.0) for x in matched), 2),
        "avgScoreDelta": round(sum(float(x.get("scoreDelta") or 0.0) for x in matched) / len(matched), 2) if matched else 0.0,
        "quickWinsCount": sum(1 for x in matched if x.get("valueBand") == "quick_win"),
        "highValueCount": sum(1 for x in matched if x.get("valueBand") in ("quick_win", "high")),
        "hiddenTrivialCount": hidden_trivial,
        "effortCounts": dict(Counter(x.get("effortTier") or "moderate" for x in matched)),
        "valueCounts": dict(Counter(x.get("valueBand") or "medium" for x in matched)),
    }
    pg, ps = max(1, int(page)), max(1, min(200, int(page_size)))
    start = (pg - 1) * ps
    out_items = matched if unpaged else matched[start:start + ps]
    return {"items": out_items, "total": len(matched), "page": 1 if unpaged else pg, "pageSize": len(matched) if unpaged else ps, "facets": facets, "summary": summary, "queryError": fql_err}


def query_findings_from_qs(findings: List[Dict[str, Any]], qs: Dict[str, List[str]]) -> Dict[str, Any]:
    """Parses HTTP query-string dict into `query_findings_extended` arguments."""
    g = lambda k: (qs.get(k) or [None])[0] or None
    gm = lambda k: ",".join(v for v in (qs.get(k) or []) if v) or None
    return query_findings_extended(
        findings, repo=gm("repo"), component=gm("component"), directory=gm("directory"), file=gm("file"),
        discipline=gm("discipline"), domain=gm("domain"), criterion=gm("criterion"), severity=gm("severity"),
        effort=gm("effort"), effort_tier=gm("effortTier"), value_band=gm("valueBand"),
        min_delta=_parse_float(g("minDelta")), min_gain=_parse_float(g("minGain")),
        ftype=gm("type"), status=gm("status"), label=gm("label"), action_group=gm("actionGroup"), action_sub=gm("actionSub"),
        q=g("q"), fql=g("fql"), sort=g("sort") or "priority",
        hide_trivial=str(g("hideTrivial") or "").strip().lower() in ("1", "true", "yes"),
        include_resolved=str(g("includeResolved") or "").strip().lower() in ("1", "true", "yes"),
        include_descendants=str(g("includeDescendants") or "").strip().lower() in ("1", "true", "yes"),
        page=int(g("page") or "1"), page_size=int(g("pageSize") or "50"),
    )


__all__ = ["EFFORT_LABELS", "EFFORT_ORDER", "EFFORT_TIERS", "EFFORT_WEIGHT", "VALUE_BANDS", "VALUE_LABELS", "enrich_repo_findings", "is_trivial_or_low_value", "query_findings_extended", "query_findings_from_qs", "select_top_next_actions"]
