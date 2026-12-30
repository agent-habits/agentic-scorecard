"""Finding content hashing, move tracking, action-space classification, criterion ranking & labels.

Provides durable entity identity across scans and file moves, keeps resolved/hidden/dismissed
findings alive via snapshots so hard links never 404, and maps findings into concrete fix
action spaces for cross-criterion aggregation.
"""

from __future__ import annotations

import hashlib
import posixpath
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .finding_state import load_finding_states, save_finding_states

_LABEL_CLEAN_RE = re.compile(r"[^a-z0-9._:-]+")
_PATH_TOKEN_RE = re.compile(r"(?:[A-Za-z0-9._-]+/)+[A-Za-z0-9._-]+")
_NUM_RE = re.compile(r"\b\d+(?:\.\d+)?\b")
_WS_RE = re.compile(r"\s+")

# 10 concrete Action / Resolution Spaces so overlapping findings/criteria share one fix collector.
ACTION_SPACES: List[Tuple[str, str, str, Tuple[str, ...]]] = [
    ("action:ci-pipeline-gates", "Configure CI pipelines, PR gates & branch protection",
     "Add/update automated CI workflows, required checks, and non-regression PR gates in `.github/`.",
     ("ci", "workflow", "pipeline", "branch-protection", "pr-gate", "github-action", "release-gate", "deployment")),
    ("action:automated-testing", "Add or expand automated unit, integration & E2E tests",
     "Create deterministic automated tests covering core paths, edge cases, and regressions.",
     ("test", "testing", "coverage", "e2e", "regression", "unit", "integration", "assertion", "benchmark")),
    ("action:agent-governance-docs", "Author AGENTS.md, governance rules & agent habit guardrails",
     "Document bounded agent roles, explicit constraints, escalation rules, and accountability workflows.",
     ("habits.", "agent", "guardrail", "autonomy", "escalation", "human-in-the-loop", "oversight", "governance", "role", "handoff")),
    ("action:srp-modularization", "Split oversized files & fix structural/AST lint violations",
     "Refactor oversized or complex modules into focused single-responsibility files and resolve lint errors.",
     ("srp", "lint", "complexity", "lineviolation", "ast", "modular", "decomposition", "architecture", "coupling", "cycle")),
    ("action:schema-and-contracts", "Add formal schemas, contract validation & typed boundaries",
     "Define machine-readable JSON/OpenAPI/type schemas and validate inputs/outputs at boundaries.",
     ("schema", "contract", "validation", "typed", "interface", "openapi", "drift", "serialization", "api-contract")),
    ("action:observability-diagnostics", "Add structured telemetry, actionable diagnostics & run logs",
     "Emit structured logs, scan telemetry, latency/coverage metrics, and actionable error messages.",
     ("observability", "telemetry", "diagnostic", "logging", "tracing", "metric", "slo", "alert", "monitor", "latency", "audit-log")),
    ("action:security-and-secrets", "Harden secret scanning, dependency pinning & security policies",
     "Enable secret scanning, pin dependencies, enforce least privilege, and add `SECURITY.md` policies.",
     ("security", "secret", "vuln", "supply-chain", "dependency", "auth", "permission", "sandbox", "owasp", "license", "threat")),
    ("action:docs-and-onboarding", "Improve README, quickstart, architecture & onboarding docs",
     "Document setup, architecture decisions, runbooks, and contributor onboarding steps.",
     ("doc", "readme", "onboarding", "quickstart", "runbook", "changelog", "adr", "tutorial", "knowledge", "explain")),
    ("action:ux-and-accessibility", "Improve UI ergonomics, accessibility & visual clarity",
     "Refine navigation, responsive layouts, keyboard/contrast accessibility, and plain-language feedback.",
     ("ux", "ui", "a11y", "accessibility", "ergonomic", "visual", "contrast", "responsive", "portal", "clarity", "navigation")),
    ("action:component-config-triage", "Triage repository components, scopes & configuration drift",
     "Align component boundaries, exclude paths, and repository configuration with actual layout.",
     ("component", "config", "anomaly", "scope", "ignore", "exclude", "discovery", "drift", "manifest")),
]


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalize_labels(raw: Any) -> List[str]:
    """Normalizes label tags to lowercase trimmed slug strings (`max 20`)."""
    if raw is None:
        return []
    items = [raw] if isinstance(raw, str) else list(raw) if isinstance(raw, (list, tuple, set)) else []
    seen = set()
    out: List[str] = []
    for item in items:
        s = _LABEL_CLEAN_RE.sub("-", str(item or "").strip().lower()).strip("-._:")
        if s and s not in seen:
            seen.add(s)
            out.append(s[:40])
    return sorted(out)[:20]


def _normalize_stem(text: str) -> str:
    cleaned = _PATH_TOKEN_RE.sub("<path>", str(text or "").lower())
    cleaned = _NUM_RE.sub("#", cleaned)
    cleaned = re.sub(r"[^a-z0-9<>\s._:-]", " ", cleaned)
    return _WS_RE.sub(" ", cleaned).strip()[:96]


def compute_content_hash(
    repo: str, ftype: str, rule_id: str, path: str = "", title: str = "", evidence: Optional[List[str]] = None,
) -> str:
    """Computes a path-independent deterministic hash (`fh-<16 hex>`) for move-tracking."""
    norm_path = str(path or "").replace("\\", "/").strip("/")
    base = posixpath.basename(norm_path).lower() if ("." in posixpath.basename(norm_path) or ftype == "structural_lint") else ""
    stem = _normalize_stem(title)
    ev0 = _normalize_stem((evidence or [""])[0]) if ftype in ("structural_lint", "component_anomaly") else ""
    raw = f"{repo}|{ftype}|{rule_id}|{base}|{stem}|{ev0}"
    return f"fh-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:16]}"


def classify_action_space(finding: Dict[str, Any]) -> Dict[str, str]:
    """Maps a finding to one of 10 Action / Resolution Spaces."""
    ftype = str(finding.get("type") or "")
    if ftype == "component_anomaly":
        aid, title, summary, _ = ACTION_SPACES[-1]
        return {"actionGroupId": aid, "actionGroupTitle": title, "actionSummary": summary}
    if ftype == "structural_lint":
        aid, title, summary, _ = ACTION_SPACES[3]
        return {"actionGroupId": aid, "actionGroupTitle": title, "actionSummary": summary}
    blob = " ".join([
        str(finding.get("criterionId") or ""), str(finding.get("ruleId") or ""),
        str(finding.get("domainId") or ""), str(finding.get("disciplineId") or ""),
        str(finding.get("title") or ""),
    ]).lower()
    for aid, title, summary, keywords in ACTION_SPACES:
        if any(kw in blob for kw in keywords):
            return {"actionGroupId": aid, "actionGroupTitle": title, "actionSummary": summary}
    aid, title, summary, _ = ACTION_SPACES[-1]
    return {"actionGroupId": aid, "actionGroupTitle": title, "actionSummary": summary}


def compute_criterion_ranks(dossier: Dict[str, Any]) -> Tuple[Dict[str, Tuple[float, int]], int]:
    """Ranks scored criteria ascending (rank #1 = lowest score / highest urgency)."""
    scored: List[Tuple[float, str]] = []
    for disc in (dossier.get("comprehensiveReport") or {}).get("disciplines") or []:
        for dom in disc.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    cid = str(cr.get("id") or "")
                    if cid and cr.get("score") is not None:
                        scored.append((round(float(cr["score"]), 2), cid))
    scored.sort(key=lambda pair: (pair[0], pair[1]))
    total = len(scored)
    ranks = {cid: (sc, idx + 1) for idx, (sc, cid) in enumerate(scored)}
    return ranks, total


def _make_snapshot(f: Dict[str, Any]) -> Dict[str, Any]:
    keys = (
        "id", "contentHash", "repo", "type", "severity", "ruleId", "criterionId", "title",
        "disciplineId", "disciplineTitle", "domainId", "domainTitle", "categoryId",
        "component", "directory", "file", "path", "lineBucket", "score", "targetScore",
        "scoreDelta", "priorityIndex", "effort", "effortTier", "effortLabel", "estimatedGain",
        "roiScore", "valueBand", "valueLabel", "valueRationale", "criterionScore",
        "criterionRank", "criterionTotal", "actionGroupId", "actionGroupTitle",
        "actionSummary", "evidence", "remediation", "plainSummary", "actions",
    )
    return {k: f[k] for k in keys if k in f}


def reconcile_repo_findings_lifecycle(
    repo_root: Optional[Path], repo_slug: str, dossier: Dict[str, Any],
    current_findings: List[Dict[str, Any]], *, include_resolved: bool = False,
    persist: bool = False, state_map: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Enriches findings with content hashes, ranks & action spaces; reconciles moves & resolutions."""
    ranks, rank_total = compute_criterion_ranks(dossier)
    has_root = repo_root is not None
    raw_sm = (state_map or {}).get("states") if isinstance(state_map, dict) and "states" in state_map else (state_map or {})
    doc = load_finding_states(repo_root) if has_root else {"version": 2, "states": dict(raw_sm)}
    states: Dict[str, Dict[str, Any]] = doc["states"]
    now = _utc_now_iso()
    dirty = False

    by_hash: Dict[str, List[str]] = {}
    for fid, rec in states.items():
        ch = str(rec.get("contentHash") or "")
        if ch and (not rec.get("repo") or rec.get("repo") == repo_slug):
            by_hash.setdefault(ch, []).append(fid)

    claimed = set()
    out: List[Dict[str, Any]] = []
    for f in current_findings:
        ch = compute_content_hash(repo_slug, str(f.get("type") or ""), str(f.get("ruleId") or ""), str(f.get("path") or ""), str(f.get("title") or ""), f.get("evidence") or [])
        f["contentHash"] = ch
        cid = str(f.get("criterionId") or f.get("ruleId") or "")
        if cid in ranks:
            f["criterionScore"], f["criterionRank"] = ranks[cid]
            f["criterionTotal"] = rank_total
        else:
            f.setdefault("criterionScore", f.get("score"))
            f.setdefault("criterionRank", None)
            f.setdefault("criterionTotal", rank_total or None)
        f.update(classify_action_space(f))

        raw_id = str(f["id"])
        matched_id: Optional[str] = raw_id if (raw_id in states and raw_id not in claimed) else next((c for c in by_hash.get(ch, []) if c not in claimed), None)
        cur_path = str(f.get("path") or "").replace("\\", "/").strip("/")

        if matched_id is not None:
            claimed.add(matched_id)
            rec = dict(states[matched_id])
            old_path = str(rec.get("lastPath") or (rec.get("snapshot") or {}).get("path") or "").replace("\\", "/").strip("/")
            prev_paths = [p for p in (rec.get("previousPaths") or []) if isinstance(p, str)]
            history = list(rec.get("history") or [])
            moved_from = ""
            if matched_id != raw_id:
                f["id"] = matched_id
            if old_path and cur_path and old_path != cur_path:
                moved_from = old_path
                prev_paths = (prev_paths + ([old_path] if old_path not in prev_paths else []))[-10:]
                history.append({"action": "moved", "status": rec.get("status") or "open", "reason": f"Moved from {old_path} to {cur_path}", "at": now})
                dirty = True
            st_val, st_reason, resolved_at = str(rec.get("status") or "open"), str(rec.get("reason") or ""), rec.get("resolvedAt")
            if st_val == "resolved":
                st_val, st_reason, resolved_at = "open", "Detected again on subsequent scan", None
                rec["reopenedCount"] = int(rec.get("reopenedCount") or 0) + 1
                history.append({"action": "reopened", "status": "open", "reason": st_reason, "at": now})
                dirty = True
            labels, first_seen, seen_cnt = normalize_labels(rec.get("labels")), str(rec.get("firstSeenAt") or now), max(1, int(rec.get("seenCount") or 0))
            if not rec.get("snapshot") or rec.get("lastPath") != cur_path or not rec.get("contentHash"):
                dirty = True
            f.update({
                "status": st_val, "statusReason": st_reason, "labels": labels,
                "appliesToScope": "not_applicable" if st_val == "not_applicable" else "applicable",
                "firstSeenAt": first_seen, "lastSeenAt": now, "seenCount": seen_cnt,
                "previousPaths": prev_paths, "movedFromPath": moved_from or str(rec.get("movedFromPath") or ""), "resolvedAt": resolved_at,
            })
            if has_root and persist:
                rec.update({
                    "findingId": f["id"], "repo": repo_slug, "contentHash": ch, "status": st_val,
                    "reason": st_reason, "labels": labels, "lastPath": cur_path, "previousPaths": prev_paths,
                    "movedFromPath": f["movedFromPath"], "firstSeenAt": first_seen, "lastSeenAt": now,
                    "seenCount": seen_cnt, "resolvedAt": resolved_at, "history": history[-25:], "snapshot": _make_snapshot(f),
                })
                states[f["id"]] = rec
        else:
            st_val = str(f.get("status") or "open")
            f.update({
                "labels": [], "appliesToScope": "not_applicable" if st_val == "not_applicable" else "applicable",
                "firstSeenAt": now, "lastSeenAt": now, "seenCount": 1,
                "previousPaths": [], "movedFromPath": "", "resolvedAt": None,
            })
            if has_root and persist:
                claimed.add(raw_id)
                states[raw_id] = {
                    "findingId": raw_id, "repo": repo_slug, "contentHash": ch, "status": st_val, "reason": "",
                    "labels": [], "lastPath": cur_path, "previousPaths": [], "movedFromPath": "",
                    "firstSeenAt": now, "lastSeenAt": now, "seenCount": 1, "resolvedAt": None,
                    "updatedAt": now, "history": [], "snapshot": _make_snapshot(f),
                }
                dirty = True
        out.append(f)

    for fid, rec in list(states.items()):
        if fid in claimed or (rec.get("repo") and rec.get("repo") != repo_slug):
            continue
        cur_st = str(rec.get("status") or "open")
        snap = rec.get("snapshot") if isinstance(rec.get("snapshot"), dict) else None
        if cur_st in ("open", "exported") and snap:
            cur_st = "resolved"
            hist = (list(rec.get("history") or []) + [{"action": "resolved", "status": "resolved", "reason": "No longer detected on subsequent scan", "at": now}])[-25:]
            rec.update({"status": "resolved", "reason": "No longer detected on subsequent scan", "resolvedAt": now, "updatedAt": now, "history": hist})
            states[fid] = rec
            dirty = True
        if include_resolved and snap:
            hydrated = dict(snap)
            hydrated.update({
                "id": fid, "status": cur_st, "statusReason": str(rec.get("reason") or ""),
                "labels": normalize_labels(rec.get("labels")),
                "appliesToScope": "not_applicable" if cur_st == "not_applicable" else "applicable",
                "firstSeenAt": str(rec.get("firstSeenAt") or ""), "lastSeenAt": str(rec.get("lastSeenAt") or ""),
                "seenCount": int(rec.get("seenCount") or 1), "previousPaths": list(rec.get("previousPaths") or []),
                "movedFromPath": str(rec.get("movedFromPath") or ""), "resolvedAt": rec.get("resolvedAt"),
            })
            out.append(hydrated)

    if persist and dirty and has_root and (repo_root / ".repo-scoring").is_dir():
        save_finding_states(repo_root, doc)
    return out


def update_finding_labels(
    repo_root: str | Path,
    finding_id: str,
    *,
    labels: Optional[List[str]] = None,
    add: Optional[List[str]] = None,
    remove: Optional[List[str]] = None,
    snapshot: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Updates labels on a finding without erasing triage state or lifecycle history."""
    fid = str(finding_id or "").strip()
    if not fid:
        raise ValueError("finding_id must not be empty.")
    doc = load_finding_states(repo_root)
    states = doc["states"]
    existing = dict(states.get(fid) or {})
    cur = set(normalize_labels(existing.get("labels")))
    if labels is not None:
        cur = set(normalize_labels(labels))
    if add:
        cur.update(normalize_labels(add))
    if remove:
        cur.difference_update(normalize_labels(remove))
    next_labels = sorted(cur)[:20]
    ts = _utc_now_iso()
    existing.setdefault("findingId", fid)
    existing.setdefault("status", "open")
    existing.setdefault("reason", "")
    existing.setdefault("history", [])
    existing["labels"] = next_labels
    existing["updatedAt"] = ts
    if snapshot:
        existing["repo"] = str(snapshot.get("repo") or existing.get("repo") or "")
        existing["contentHash"] = str(snapshot.get("contentHash") or existing.get("contentHash") or "")
        existing["lastPath"] = str(snapshot.get("path") or existing.get("lastPath") or "")
        existing.setdefault("firstSeenAt", str(snapshot.get("firstSeenAt") or ts))
        existing["snapshot"] = _make_snapshot(snapshot)
    states[fid] = existing
    save_finding_states(repo_root, doc)
    return {"findingId": fid, "labels": next_labels, "updatedAt": ts}


__all__ = [
    "ACTION_SPACES", "classify_action_space", "compute_content_hash",
    "compute_criterion_ranks", "normalize_labels", "reconcile_repo_findings_lifecycle",
    "update_finding_labels",
]
