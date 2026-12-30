"""Persistent per-repository finding triage state store.

Stores triage decisions (`open`, `accepted_risk`, `dismissed`, `exported`) inside
`<repo>/.repo-scoring/findings-state.json` using atomic temp-file replacement.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from .repo_config import ensure_repo_scoring_workspace

STATE_VERSION = 2
STATE_FILENAME = "findings-state.json"

ACTION_TO_STATUS: Dict[str, str] = {
    "reopen": "open",
    "accept_risk": "accepted_risk",
    "accept": "accepted_risk",
    "dismiss": "dismissed",
    "hide": "hidden",
    "not_applicable": "not_applicable",
    "mark_na": "not_applicable",
    "resolve": "resolved",
    "mark_resolved": "resolved",
    "complete": "resolved",
    "fixed": "resolved",
    "export": "exported",
    "mark_exported": "exported",
}
REASON_REQUIRED_STATUSES = frozenset({"accepted_risk", "dismissed", "not_applicable"})
VALID_STATUSES = frozenset({"open", "accepted_risk", "dismissed", "hidden", "not_applicable", "resolved", "exported"})


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def state_file_path(repo_root: str | Path) -> Path:
    """Returns `<repo>/.repo-scoring/findings-state.json` without creating stray files outside the repo."""
    root = Path(repo_root).resolve()
    ws = ensure_repo_scoring_workspace(root)
    return Path(ws["workspaceDir"]) / STATE_FILENAME


def load_finding_states(repo_root: str | Path) -> Dict[str, Any]:
    """Loads persisted finding triage states; returns empty v1 structure if missing or corrupt."""
    root = Path(repo_root).resolve()
    path = root / ".repo-scoring" / STATE_FILENAME
    if not path.is_file():
        return {"version": STATE_VERSION, "states": {}}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError):
        return {"version": STATE_VERSION, "states": {}}
    if not isinstance(raw, dict) or not isinstance(raw.get("states"), dict):
        return {"version": STATE_VERSION, "states": {}}
    return {"version": int(raw.get("version") or STATE_VERSION), "states": dict(raw["states"])}


def save_finding_states(repo_root: str | Path, data: Dict[str, Any]) -> Path:
    """Atomically writes `findings-state.json` in UTF-8 with LF newlines."""
    target = state_file_path(repo_root)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": STATE_VERSION,
        "states": dict(data.get("states") or {}),
    }
    encoded = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=".findings-state-", suffix=".tmp", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(encoded)
        os.replace(tmp_name, target)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    return target


def apply_finding_triage(
    repo_root: str | Path,
    finding_id: str,
    action: str,
    reason: str = "",
    snapshot: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Applies a triage action to `finding_id` while preserving labels, hashes & lifecycle metadata."""
    fid = str(finding_id or "").strip()
    if not fid:
        raise ValueError("finding_id must not be empty.")
    act = str(action or "").strip().lower()
    if act not in ACTION_TO_STATUS:
        raise ValueError(f"Unsupported triage action '{action}'. Expected one of {sorted(ACTION_TO_STATUS)}.")
    new_status = ACTION_TO_STATUS[act]
    clean_reason = str(reason or "").strip()
    if new_status in REASON_REQUIRED_STATUSES and not clean_reason:
        raise ValueError(f"A non-empty reason is required when marking a finding '{new_status}'.")

    doc = load_finding_states(repo_root)
    states = doc["states"]
    existing = dict(states.get(fid) or {})
    history: List[Dict[str, Any]] = list(existing.get("history") or [])
    ts = _utc_now_iso()
    history.append({
        "action": act,
        "status": new_status,
        "reason": clean_reason,
        "at": ts,
    })
    record = dict(existing)
    record.update({
        "findingId": fid,
        "status": new_status,
        "reason": clean_reason,
        "updatedAt": ts,
        "history": history[-25:],
    })
    if new_status == "resolved":
        record["resolvedAt"] = ts
    elif new_status == "open":
        record["resolvedAt"] = None
    if snapshot:
        record.setdefault("repo", str(snapshot.get("repo") or ""))
        record.setdefault("contentHash", str(snapshot.get("contentHash") or ""))
        record.setdefault("lastPath", str(snapshot.get("path") or ""))
        record.setdefault("firstSeenAt", str(snapshot.get("firstSeenAt") or ts))
        snap_keys = (
            "id", "contentHash", "repo", "type", "severity", "ruleId", "criterionId", "title",
            "disciplineId", "disciplineTitle", "domainId", "domainTitle", "categoryId",
            "component", "directory", "file", "path", "lineBucket", "score", "targetScore",
            "scoreDelta", "priorityIndex", "effort", "effortTier", "effortLabel", "estimatedGain",
            "roiScore", "valueBand", "valueLabel", "valueRationale", "criterionScore",
            "criterionRank", "criterionTotal", "actionGroupId", "actionGroupTitle",
            "actionSummary", "evidence", "remediation", "plainSummary", "actions",
        )
        record["snapshot"] = {k: snapshot[k] for k in snap_keys if k in snapshot}
    states[fid] = record
    save_finding_states(repo_root, doc)
    return record


__all__ = [
    "ACTION_TO_STATUS",
    "STATE_FILENAME",
    "STATE_VERSION",
    "VALID_STATUSES",
    "apply_finding_triage",
    "load_finding_states",
    "save_finding_states",
    "state_file_path",
]
