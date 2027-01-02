"""L1 Discipline / L2 Domain Knowledge Payloads & Read-Only Policy Impact Simulator."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from .config_presets import GOVERNANCE_PRESETS
from .finding_state import load_finding_states
from .findings import normalize_repo_findings
from .rubric_store import RubricStore


def _rubric_store() -> RubricStore:
    return RubricStore(Path(__file__).resolve().parents[3])


def _extract_narrative(node: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "summary": str(node.get("summary") or "").strip(),
        "whatItMeans": str(node.get("whatItMeans") or "").strip(),
        "whyItMatters": str(node.get("whyItMatters") or "").strip(),
        "justification": str(node.get("justification") or "").strip(),
        "perspectives": list(node.get("perspectives") or []),
        "references": list(node.get("references") or []),
    }


def _repo_disc_score(entry: Dict[str, Any], disc_id: str) -> Optional[float]:
    for d in (entry.get("dossier", {}).get("comprehensiveReport") or {}).get("disciplines") or []:
        if d.get("id") == disc_id and d.get("score") is not None:
            return round(float(d["score"]), 2)
    return None


def _repo_dom_score(entry: Dict[str, Any], dom_id: str) -> Optional[float]:
    for d in (entry.get("dossier", {}).get("comprehensiveReport") or {}).get("disciplines") or []:
        for dom in d.get("domains") or []:
            if dom.get("id") == dom_id and dom.get("score") is not None:
                return round(float(dom["score"]), 2)
    return None


def build_discipline_knowledge_v1(
    discipline_id: str,
    entries: List[Dict[str, Any]],
    gov_store: Any,
) -> Optional[Dict[str, Any]]:
    """Builds `GET /api/v1/policy/disciplines/:id` Reading Room payload."""
    store = _rubric_store()
    if not any(d.get("id") == discipline_id for d in store.registry().get("disciplines") or []):
        return None
    loaded = store.load_discipline(discipline_id, tier="full-catalog")
    snap = gov_store.snapshot() if gov_store else {"org": {}}
    org_dis = set((snap.get("org") or {}).get("disabledDisciplines") or [])
    domains_out: List[Dict[str, Any]] = []
    total_crit = 0
    for dom in loaded.get("domains") or []:
        cids = [str(cr["id"]) for cat in (dom.get("categories") or []) for cr in (cat.get("criteria") or []) if cr.get("id")]
        total_crit += len(cids)
        domains_out.append({
            "id": str(dom.get("id") or ""),
            "title": str(dom.get("title") or dom.get("id") or ""),
            "summary": str(dom.get("summary") or "").strip(),
            "weight": float(dom.get("weight") or 1.0),
            "criteriaCount": len(cids),
            "criteriaIds": cids,
        })
    repo_scores = [
        {"repo": str(e.get("slug") or e["root"].name), "score": _repo_disc_score(e, discipline_id)}
        for e in entries
    ]
    return {
        "disciplineId": discipline_id,
        "title": str(loaded.get("title") or discipline_id),
        "scope": str(loaded.get("scope") or "core"),
        "origin": str(loaded.get("origin") or "core"),
        "maturityStatus": str(loaded.get("maturityStatus") or "mature"),
        "disclaimer": str(loaded.get("disclaimer") or ""),
        "enhancementUrl": str(loaded.get("enhancementUrl") or ""),
        "curriculumSources": list(loaded.get("curriculumSources") or []),
        "weight": float(loaded.get("weight") or 1.0),
        "tiers": list(loaded.get("tiers") or []),
        "sourceDoc": str(loaded.get("sourceDoc") or ""),
        **_extract_narrative(loaded),
        "persona": dict(loaded.get("persona") or {}),
        "bestPractices": list(loaded.get("bestPractices") or []),
        "considerations": list(loaded.get("considerations") or []),
        "evaluationMethods": list(loaded.get("evaluationMethods") or []),
        "improvementPlaybook": list(loaded.get("improvementPlaybook") or []),
        "docsToFollow": list(loaded.get("docsToFollow") or []),
        "orgEnabled": discipline_id not in org_dis,
        "domainCount": len(domains_out),
        "criteriaCount": total_crit,
        "domains": domains_out,
        "repoScores": repo_scores,
    }


def build_domain_knowledge_v1(
    domain_id: str,
    entries: List[Dict[str, Any]],
    gov_store: Any,
) -> Optional[Dict[str, Any]]:
    """Builds `GET /api/v1/policy/domains/:id` Reading Room payload."""
    _ = gov_store
    store = _rubric_store()
    for d_meta in store.registry().get("disciplines") or []:
        if domain_id not in (d_meta.get("domainIds") or []):
            continue
        loaded = store.load_discipline(d_meta["id"], tier="full-catalog")
        disc_title = str(loaded.get("title") or d_meta.get("title") or d_meta["id"])
        for dom in loaded.get("domains") or []:
            if dom.get("id") != domain_id:
                continue
            cats_out: List[Dict[str, Any]] = []
            crit_count = 0
            for cat in dom.get("categories") or []:
                crits = []
                for cr in cat.get("criteria") or []:
                    crit_count += 1
                    crits.append({
                        "id": str(cr.get("id") or ""),
                        "title": str(cr.get("title") or cr.get("id") or ""),
                        "summary": str(cr.get("summary") or "").strip(),
                        "weight": float(cr.get("weight") or 1.0),
                        "minRequiredScore": float(cr.get("minRequiredScore") or 5.0),
                        "isGatekeeper": bool(cr.get("isGatekeeper", False)),
                        "evidenceSource": str(cr.get("evidenceSource") or "internal-repo"),
                        "tiers": list(cr.get("tiers") or []),
                    })
                cats_out.append({"id": str(cat.get("id") or ""), "title": str(cat.get("title") or cat.get("id") or ""), "criteria": crits})
            repo_scores = [
                {"repo": str(e.get("slug") or e["root"].name), "score": _repo_dom_score(e, domain_id)}
                for e in entries
            ]
            return {
                "domainId": domain_id,
                "disciplineId": str(d_meta["id"]),
                "disciplineTitle": disc_title,
                "title": str(dom.get("title") or domain_id),
                "weight": float(dom.get("weight") or 1.0),
                "tiers": list(dom.get("tiers") or []),
                "sourceDoc": str(dom.get("sourceDoc") or ""),
                **_extract_narrative(dom),
                "persona": dict(dom.get("persona") or {}),
                "bestPractices": list(dom.get("bestPractices") or []),
                "considerations": list(dom.get("considerations") or []),
                "evaluationMethods": list(dom.get("evaluationMethods") or []),
                "docsToFollow": list(dom.get("docsToFollow") or []),
                "criteriaCount": crit_count,
                "categories": cats_out,
                "repoScores": repo_scores,
            }
    return None


def _weighted_score(dossier: Dict[str, Any], dis_discs: set[str], dis_crits: set[str]) -> Optional[float]:
    num = den = 0.0
    for disc in (dossier.get("comprehensiveReport") or {}).get("disciplines") or []:
        if disc.get("id") in dis_discs:
            continue
        dw = float(disc.get("weight") or 1.0)
        for dom in disc.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    if cr.get("id") in dis_crits or cr.get("score") is None:
                        continue
                    w = dw * float(cr.get("weight") or 1.0)
                    num += float(cr["score"]) * w
                    den += w
    return round(num / den, 2) if den > 0 else None


def _status_for(score: Optional[float], threshold: float) -> str:
    if score is None:
        return "not_scanned"
    return "passing" if score >= threshold else "below_threshold"


def _effective_findings_count(fnds: List[Dict[str, Any]], dis_discs: set[str], dis_crits: set[str], threshold: float, orig_threshold: float) -> int:
    count = 0
    for f in fnds:
        if f.get("status") != "open":
            continue
        if f.get("disciplineId") in dis_discs:
            continue
        cid = str(f.get("criterionId") or "").strip()
        if cid and cid in dis_crits:
            continue
        sc = f.get("score")
        if f.get("type") in ("required_check", "criterion_gap") and sc is not None and threshold != orig_threshold:
            if float(sc) >= threshold and float(f.get("targetScore") or orig_threshold) <= orig_threshold:
                continue
        count += 1
    return count


def simulate_policy_change_v1(
    changes: Dict[str, Any],
    entries: List[Dict[str, Any]],
    gov_store: Any,
    registry: Any,
) -> Dict[str, Any]:
    """Read-only `POST /api/v1/policy/simulate` estimator; NEVER mutates saved state."""
    _ = registry
    src = changes if isinstance(changes, dict) else {}
    scope = str(src.get("scope") or "org").strip().lower()
    scope_target = str(src.get("scopeTarget") or "").strip()
    preset_id = str(src.get("preset") or "").strip()
    preset = GOVERNANCE_PRESETS.get(preset_id) if preset_id else None

    sim_min_override = src.get("minimumPassScore")
    if sim_min_override is None and preset:
        sim_min_override = preset["minimumPassScore"]
    sim_strict = src.get("strictness") or (preset["scoringStrictness"] if preset else None)
    sim_enf = src.get("enforcement") or (preset["enforcement"] if preset else None)

    snap = gov_store.snapshot() if gov_store else {"org": {}, "groups": {}, "repos": {}}
    grp_members = set(((snap.get("groups") or {}).get(scope_target) or {}).get("repos") or []) if scope == "group" else set()

    repo_rows: List[Dict[str, Any]] = []
    before_scores: List[float] = []
    after_scores: List[float] = []
    newly_passing = newly_below = repos_changed = total_fnd_delta = 0

    for entry in entries:
        slug = str(entry.get("slug") or entry["dossier"].get("repoName") or entry["root"].name)
        if scope == "repo" and scope_target and slug != scope_target:
            continue
        if scope == "group" and scope_target and slug not in grp_members:
            continue
        eff = gov_store.resolve_effective_policy(slug, entry["root"]) if gov_store else {"minimumPassScore": 6.5, "disabledDisciplines": [], "disabledCriteria": []}
        thr_before = float(eff.get("minimumPassScore") or 6.5)
        thr_after = round(max(1.0, min(10.0, float(sim_min_override))), 2) if sim_min_override not in (None, "") else thr_before

        dis_d_before = set(eff.get("disabledDisciplines") or [])
        dis_c_before = set(eff.get("disabledCriteria") or [])
        dis_d_after = set(src["disabledDisciplines"]) if isinstance(src.get("disabledDisciplines"), list) else set(dis_d_before)
        dis_c_after = set(src["disabledCriteria"]) if isinstance(src.get("disabledCriteria"), list) else set(dis_c_before)
        dis_d_after -= set(src.get("repoEnabledDisciplines") or [])
        dis_c_after -= set(src.get("repoEnabledCriteria") or [])

        raw_final = (entry["dossier"].get("comprehensiveReport") or {}).get("summary", {}).get("finalScore")
        score_before = _weighted_score(entry["dossier"], dis_d_before, dis_c_before)
        if score_before is None and raw_final is not None:
            score_before = round(float(raw_final), 2)
        score_after = _weighted_score(entry["dossier"], dis_d_after, dis_c_after) if (dis_d_after != dis_d_before or dis_c_after != dis_c_before) else score_before
        score_delta = round(score_after - score_before, 2) if (score_before is not None and score_after is not None) else 0.0

        fnds = normalize_repo_findings(slug, entry["dossier"], state_map=load_finding_states(entry["root"]), repo_root=entry["root"], include_resolved=False, persist_lifecycle=False)
        f_before = _effective_findings_count(fnds, dis_d_before, dis_c_before, thr_before, thr_before)
        f_after = _effective_findings_count(fnds, dis_d_after, dis_c_after, thr_after, thr_before)
        f_delta = f_after - f_before

        st_before = _status_for(score_before, thr_before)
        st_after = _status_for(score_after, thr_after)
        st_change = "improved" if (st_before == "below_threshold" and st_after == "passing") else ("regressed" if (st_before == "passing" and st_after == "below_threshold") else "unchanged")
        if st_change == "improved":
            newly_passing += 1
        elif st_change == "regressed":
            newly_below += 1
        if score_delta != 0 or f_delta != 0 or st_change != "unchanged" or thr_after != thr_before:
            repos_changed += 1
        total_fnd_delta += f_delta
        if score_before is not None:
            before_scores.append(score_before)
        if score_after is not None:
            after_scores.append(score_after)
        repo_rows.append({
            "repo": slug, "scoreBefore": score_before, "scoreAfter": score_after, "scoreDelta": score_delta,
            "thresholdBefore": thr_before, "thresholdAfter": thr_after,
            "openFindingsBefore": f_before, "openFindingsAfter": f_after, "findingsDelta": f_delta,
            "statusBefore": st_before, "statusAfter": st_after, "statusChange": st_change,
        })

    avg_b = round(sum(before_scores) / len(before_scores), 2) if before_scores else None
    avg_a = round(sum(after_scores) / len(after_scores), 2) if after_scores else None
    avg_d = round(avg_a - avg_b, 2) if (avg_b is not None and avg_a is not None) else 0.0
    return {
        "simulated": True, "mutated": False, "scope": scope, "scopeTarget": scope_target,
        "appliedChanges": {"preset": preset_id or None, "minimumPassScore": sim_min_override, "strictness": sim_strict, "enforcement": sim_enf},
        "summary": {
            "reposEvaluated": len(repo_rows), "reposChanged": repos_changed,
            "avgScoreBefore": avg_b, "avgScoreAfter": avg_a, "avgScoreDelta": avg_d,
            "totalFindingsDelta": total_fnd_delta, "newlyPassingRepos": newly_passing,
            "newlyBelowThresholdRepos": newly_below,
        },
        "repos": repo_rows,
    }


__all__ = ["build_discipline_knowledge_v1", "build_domain_knowledge_v1", "simulate_policy_change_v1"]
