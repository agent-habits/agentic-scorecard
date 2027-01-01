"""Finding collector aggregation engine (within-repo, cross-repo & action-space grouping).

Keeps every individual `fnd-...` finding as a first-class persisted entity while grouping
related findings into separate `col-...` Collector entities with their own triage state,
labels, member data-table rows, and overlap-damped combined score gain.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .finding_guidance import build_collector_guidance
from .finding_lifecycle import normalize_labels
from .findings_query import EFFORT_LABELS, EFFORT_ORDER, EFFORT_WEIGHT, VALUE_LABELS, query_findings_extended

COLLECTOR_STATE_FILENAME = "collectors-state.json"
COLLECTOR_ACTION_TO_STATUS = {
    "reopen": "open", "open": "open", "in_progress": "in_progress",
    "resolve": "resolved", "mark_resolved": "resolved", "complete": "resolved",
    "dismiss": "dismissed", "hide": "hidden",
}
_SEV_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}
_INACTIVE_STATUSES = frozenset({"resolved", "hidden", "dismissed", "not_applicable"})


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class CollectorStateStore:
    """Persists collector-level triage status and labels inside `<state_dir>/collectors-state.json`."""

    def __init__(self, state_dir: Optional[Path]) -> None:
        self.path = (Path(state_dir) / COLLECTOR_STATE_FILENAME) if state_dir else None
        self._mem: Dict[str, Dict[str, Any]] = {}

    def get_all(self) -> Dict[str, Dict[str, Any]]:
        if not self.path or not self.path.is_file():
            return dict(self._mem)
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            return dict(raw.get("collectors") or {}) if isinstance(raw, dict) else {}
        except (OSError, json.JSONDecodeError, ValueError):
            return dict(self._mem)

    def _save(self, collectors: Dict[str, Dict[str, Any]]) -> None:
        self._mem = dict(collectors)
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps({"version": 1, "collectors": collectors}, indent=2, sort_keys=True) + "\n"
        fd, tmp = tempfile.mkstemp(prefix=".collectors-", suffix=".tmp", dir=str(self.path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(payload)
            os.replace(tmp, self.path)
        except Exception:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise

    def update_collector(
        self,
        collector_id: str,
        *,
        action: Optional[str] = None,
        reason: str = "",
        labels: Optional[List[str]] = None,
        add_labels: Optional[List[str]] = None,
        remove_labels: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        cid = str(collector_id or "").strip()
        if not cid:
            raise ValueError("collectorId must not be empty.")
        all_cols = self.get_all()
        rec = dict(all_cols.get(cid) or {"collectorId": cid, "status": "open", "reason": "", "labels": [], "history": []})
        ts = _utc_now()
        if action:
            act = str(action).strip().lower()
            if act not in COLLECTOR_ACTION_TO_STATUS:
                raise ValueError(f"Unsupported collector action '{action}'.")
            rec["status"] = COLLECTOR_ACTION_TO_STATUS[act]
            rec["reason"] = str(reason or "").strip()
            rec["history"] = (list(rec.get("history") or []) + [{"action": act, "status": rec["status"], "reason": rec["reason"], "at": ts}])[-25:]
        cur_labels = set(normalize_labels(rec.get("labels")))
        if labels is not None:
            cur_labels = set(normalize_labels(labels))
        if add_labels:
            cur_labels.update(normalize_labels(add_labels))
        if remove_labels:
            cur_labels.difference_update(normalize_labels(remove_labels))
        rec["labels"] = sorted(cur_labels)[:20]
        rec["updatedAt"] = ts
        all_cols[cid] = rec
        self._save(all_cols)
        return rec


def _member_row(f: Dict[str, Any]) -> Dict[str, Any]:
    g = f.get("guidance") or {}
    sigs = g.get("checkedSignals") or []
    return {
        "id": f.get("id", ""), "contentHash": f.get("contentHash", ""),
        "repo": f.get("repo", ""), "type": f.get("type", ""),
        "component": f.get("component", "(repo-wide)"), "directory": f.get("directory", ""),
        "file": f.get("file", ""), "path": f.get("path", ""),
        "movedFromPath": f.get("movedFromPath", ""), "previousPaths": list(f.get("previousPaths") or []),
        "ruleId": f.get("ruleId", ""), "criterionId": f.get("criterionId", ""),
        "criterionScore": f.get("criterionScore"), "criterionRank": f.get("criterionRank"),
        "criterionTotal": f.get("criterionTotal"), "score": f.get("score"),
        "targetScore": f.get("targetScore"), "scoreDelta": float(f.get("scoreDelta") or 0.0),
        "estimatedGain": float(f.get("estimatedGain") or 0.0), "severity": f.get("severity", "medium"),
        "status": f.get("status", "open"), "statusReason": f.get("statusReason", ""),
        "appliesToScope": f.get("appliesToScope", "applicable"), "labels": list(f.get("labels") or []),
        "title": f.get("title", ""),
        "whatWeFound": (f.get("plainSummary") or {}).get("whatWeFound") or f.get("title", ""),
        "whyItMatters": (f.get("plainSummary") or {}).get("whyItMatters") or g.get("whyItMatters", ""),
        "whatToDo": (f.get("plainSummary") or {}).get("whatToDo") or f.get("remediation", ""),
        "evidence": list(f.get("evidence") or [])[:6],
        "missingSignals": [str(s.get("label") or "") for s in sigs if s.get("status") == "missing" and s.get("label")],
        "remediation": f.get("remediation", ""), "effortTier": f.get("effortTier", "moderate"),
        "effortLabel": f.get("effortLabel", "Moderate fix"), "valueBand": f.get("valueBand", "medium"),
        "valueLabel": f.get("valueLabel", "Medium value"), "resolvedAt": f.get("resolvedAt"),
        "actionGroupTitle": f.get("actionGroupTitle", ""), "actionSubId": f.get("actionSubId", ""), "actionSubTitle": f.get("actionSubTitle", ""),
    }


def _compute_collector_id(mode: str, scope: str, repo: Optional[str], key: str) -> str:
    prefix = "col-area" if mode == "by_action_area" else ("col-act" if mode == "by_action" else "col-rule")
    raw = f"{scope}|{repo or 'org'}|{key}"
    return f"{prefix}-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:12]}"


def aggregate_findings_into_collectors(
    findings: List[Dict[str, Any]],
    *,
    mode: str = "by_rule",
    scope: str = "org",
    collector_states: Optional[Dict[str, Any]] = None,
    repo: Optional[str] = None,
    severity: Optional[str] = None,
    ftype: Optional[str] = None,
    status: Optional[str] = None,
    discipline: Optional[str] = None,
    domain: Optional[str] = None,
    criterion: Optional[str] = None,
    component: Optional[str] = None,
    directory: Optional[str] = None,
    file_path: Optional[str] = None,
    effort_tier: Optional[str] = None,
    value_band: Optional[str] = None,
    label: Optional[str] = None,
    action_group: Optional[str] = None, action_sub: Optional[str] = None,
    q: Optional[str] = None, fql: Optional[str] = None,
    hide_trivial: bool = True,
    include_resolved: bool = False,
    sort: str = "roi",
    page: int = 1,
    page_size: int = 50,
) -> Dict[str, Any]:
    """Groups findings into `col-rule-*`, `col-act-*` (sub-action) or `col-area-*` collectors."""
    ml = str(mode or "").lower()
    eff_mode = "by_action_area" if ml in ("by_action_area", "area", "action_area") else ("by_action" if ml in ("by_action", "action", "sub_action") else "by_rule")
    eff_scope = "repo" if (scope == "repo" or (repo and "," not in str(repo))) else "org"
    c_states = collector_states or {}

    base_res = query_findings_extended(
        findings, repo=repo, component=component, directory=directory, file=file_path,
        discipline=discipline, domain=domain, criterion=criterion, severity=severity,
        effort_tier=effort_tier, value_band=value_band, ftype=ftype, status=status,
        label=label, action_group=action_group, action_sub=action_sub, q=q, fql=fql, sort="priority",
        hide_trivial=hide_trivial, include_resolved=True, facet_include_resolved=include_resolved, unpaged=True,
    )
    all_matched: List[Dict[str, Any]] = base_res["items"]
    facets = base_res["facets"]

    groups: Dict[str, List[Dict[str, Any]]] = {}
    for f in all_matched:
        if eff_mode == "by_action_area":
            key = str(f.get("actionGroupId") or "action:components-ecosystem")
        elif eff_mode == "by_action":
            key = str(f.get("actionSubId") or f.get("actionGroupId") or "action:components-ecosystem/component-config-triage")
        else:
            key = str(f.get("criterionId") or f.get("ruleId") or f.get("title") or "unknown")
        groups.setdefault(key, []).append(f)

    collectors: List[Dict[str, Any]] = []
    for key, raw_members in groups.items():
        cid = _compute_collector_id(eff_mode, eff_scope, repo, key)
        c_rec = c_states.get(cid) or {}
        c_status = str(c_rec.get("status") or "open")
        c_labels = normalize_labels(c_rec.get("labels"))
        if not include_resolved and not status and c_status in ("hidden", "dismissed"):
            continue
        open_members = [m for m in raw_members if m.get("status") == "open"]
        resolved_cnt = sum(1 for m in raw_members if m.get("status") == "resolved")
        dismissed_cnt = sum(1 for m in raw_members if m.get("status") == "dismissed")
        hidden_cnt = sum(1 for m in raw_members if m.get("status") == "hidden")
        na_cnt = sum(1 for m in raw_members if m.get("status") == "not_applicable")
        visible_members = raw_members if (include_resolved or status) else [m for m in raw_members if m.get("status") not in _INACTIVE_STATUSES]
        if not visible_members:
            continue
        if not status and not include_resolved and c_status == "resolved" and not open_members:
            continue
        active_for_score = open_members or visible_members
        gains = sorted((float(m.get("estimatedGain") or 0.0) for m in active_for_score), reverse=True)
        gain_cap = 3.5 if eff_scope == "repo" else 5.0
        combined_gain = round(min(gain_cap, sum(g * (0.82 ** i) for i, g in enumerate(gains[:12]))), 2)
        avg_delta = round(sum(float(m.get("scoreDelta") or 0.0) for m in active_for_score) / len(active_for_score), 2)
        efforts = sorted(EFFORT_ORDER.get(str(m.get("effortTier") or "moderate"), 1) for m in active_for_score)
        med_effort_idx = efforts[len(efforts) // 2]
        effort_key = next((k for k, v in EFFORT_ORDER.items() if v == med_effort_idx), "moderate")
        max_sev = max((str(m.get("severity") or "low") for m in active_for_score), key=lambda s: _SEV_RANK.get(s, 0))
        repos = sorted({str(m.get("repo") or "") for m in visible_members if m.get("repo")})
        comps = sorted({str(m.get("component") or "") for m in visible_members if m.get("component")})
        files = sorted({str(m.get("file") or m.get("path") or "") for m in visible_members if (m.get("file") or m.get("path"))})
        criteria_ids = sorted({str(m.get("criterionId") or m.get("ruleId") or "") for m in visible_members if (m.get("criterionId") or m.get("ruleId"))})
        sev_bonus = {"critical": 1.2, "high": 0.7, "medium": 0.25, "low": 0.0}.get(max_sev, 0.0)
        compound_roi = round(
            (combined_gain * 4.5 + min(avg_delta, 4.0) * 0.65 + sev_bonus + min(len(criteria_ids), 6) * 0.35 + min(len(repos), 6) * 0.25)
            / EFFORT_WEIGHT[effort_key],
            2,
        )
        if effort_key in ("simple", "moderate") and compound_roi >= 1.6:
            vband = "quick_win"
        elif compound_roi >= 1.2 or combined_gain >= 0.45:
            vband = "high"
        elif combined_gain >= 0.15:
            vband = "medium"
        else:
            vband = "low"
        sample = sorted(active_for_score, key=lambda x: (-_SEV_RANK.get(x.get("severity", "low"), 0), -float(x.get("priorityIndex") or 0.0)))[0]
        title = str(sample.get("actionGroupTitle") or key) if eff_mode == "by_action_area" else (str(sample.get("actionSubTitle") or key) if eff_mode == "by_action" else str(sample.get("title") or key))
        sub_cnt = Counter((str(m.get("actionSubId") or ""), str(m.get("actionSubTitle") or "")) for m in visible_members if m.get("actionSubId"))
        sub_actions = [{"id": sid, "title": st, "count": cnt} for (sid, st), cnt in sorted(sub_cnt.items(), key=lambda kv: (-kv[1], kv[0][0]))]
        action_sum = str(sample.get("actionSummary") or sample.get("remediation") or "")
        all_labels = sorted(set(c_labels) | {lb for m in visible_members for lb in (m.get("labels") or [])})[:25]
        if len(repos) > 1:
            lev = f"1 fix addresses {len(visible_members)} findings across {len(repos)} repos · {len(criteria_ids)} criteria (+{combined_gain:.2f} est. gain)"
        else:
            loc_cnt = max(1, len(files) or len(comps))
            lev = f"1 fix addresses {len(visible_members)} findings across {loc_cnt} comps/files · {len(criteria_ids)} criteria (+{combined_gain:.2f} est. gain)"
        members_out = sorted(
            (_member_row(m) for m in visible_members),
            key=lambda m: (-_SEV_RANK.get(m["severity"], 0), -m["estimatedGain"], m["repo"], m["path"], m["id"]),
        )
        collectors.append({
            "collectorId": cid, "mode": eff_mode, "scope": eff_scope, "key": key,
            "title": title, "plainSummary": (sample.get("plainSummary") or {}).get("whatToDo") or action_sum,
            "actionSummary": action_sum, "actionGroupId": str(sample.get("actionGroupId") or ""),
            "actionGroupTitle": str(sample.get("actionGroupTitle") or ""),
            "actionSubId": str(sample.get("actionSubId") or "") if eff_mode != "by_action_area" else "",
            "actionSubTitle": str(sample.get("actionSubTitle") or "") if eff_mode != "by_action_area" else "",
            "subActionCount": len(sub_actions), "subActions": sub_actions,
            "ruleId": str(sample.get("ruleId") or "") if eff_mode == "by_rule" else "",
            "criterionId": str(sample.get("criterionId") or "") if eff_mode == "by_rule" else "",
            "disciplineId": str(sample.get("disciplineId") or ""), "disciplineTitle": str(sample.get("disciplineTitle") or ""),
            "domainId": str(sample.get("domainId") or ""), "domainTitle": str(sample.get("domainTitle") or ""),
            "status": c_status, "statusReason": str(c_rec.get("reason") or ""),
            "labels": all_labels, "collectorLabels": c_labels,
            "findingIds": [m["id"] for m in members_out], "memberCount": len(members_out),
            "openCount": len(open_members), "resolvedCount": resolved_cnt,
            "dismissedCount": dismissed_cnt, "hiddenCount": hidden_cnt, "notApplicableCount": na_cnt,
            "repoCount": len(repos), "repos": repos, "componentCount": len(comps),
            "fileCount": len(files), "criteriaCount": len(criteria_ids), "criteriaIds": criteria_ids,
            "maxSeverity": max_sev, "effortTier": effort_key, "effortLabel": EFFORT_LABELS[effort_key],
            "combinedEstimatedGain": combined_gain, "avgScoreDelta": avg_delta,
            "compoundRoiScore": compound_roi, "valueBand": vband, "valueLabel": VALUE_LABELS[vband],
            "leverageNote": lev, "remediation": str(sample.get("remediation") or action_sum),
            "guidance": build_collector_guidance(sample, visible_members),
            "members": members_out,
        })

    if sort == "gain":
        collectors.sort(key=lambda c: (-c["combinedEstimatedGain"], -c["compoundRoiScore"], c["collectorId"]))
    elif sort == "count":
        collectors.sort(key=lambda c: (-c["memberCount"], -c["combinedEstimatedGain"], c["collectorId"]))
    elif sort == "severity":
        collectors.sort(key=lambda c: (-_SEV_RANK.get(c["maxSeverity"], 0), -c["compoundRoiScore"], c["collectorId"]))
    elif sort == "label":
        collectors.sort(key=lambda c: (0 if c["labels"] else 1, c["labels"][0] if c["labels"] else "zzz", -c["compoundRoiScore"], c["collectorId"]))
    else:
        collectors.sort(key=lambda c: (-c["compoundRoiScore"], -c["combinedEstimatedGain"], -c["memberCount"], c["collectorId"]))

    total_cols = len(collectors)
    raw_count = sum(c["memberCount"] for c in collectors)
    pg, ps = max(1, int(page)), max(1, min(200, int(page_size)))
    start = (pg - 1) * ps
    return {
        "items": collectors[start:start + ps], "total": total_cols, "rawFindingCount": raw_count,
        "mode": eff_mode, "scope": eff_scope, "page": pg, "pageSize": ps, "facets": facets,
        "queryError": base_res.get("queryError"),
        "summary": {
            "collectors": total_cols, "findings": raw_count,
            "dedupeRatio": round(raw_count / total_cols, 2) if total_cols else 1.0,
            "multiRepoCollectors": sum(1 for c in collectors if c["repoCount"] > 1),
            "multiCriterionCollectors": sum(1 for c in collectors if c["criteriaCount"] > 1),
            "hiddenTrivialCount": int((base_res.get("summary") or {}).get("hiddenTrivialCount") or 0),
        },
    }


__all__ = ["COLLECTOR_ACTION_TO_STATUS", "COLLECTOR_STATE_FILENAME", "CollectorStateStore", "aggregate_findings_into_collectors"]
