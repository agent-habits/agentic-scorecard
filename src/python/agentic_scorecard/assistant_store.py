"""Persistent Copilot state store: config, sessions, memory, FIFO queue & approval workflow.

Zero-dependency stdlib module storing Copilot state atomically in `<state_dir>/assistant-state.json`.
Enforces Habit 4 (Defers Irreversibility): action AND context-access requests ALWAYS remain
`pending` until explicitly approved or denied by the human user.
"""

from __future__ import annotations

import json
import os
import queue
import tempfile
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .assistant_engine import ACCESS_ACTIONS, ALLOWED_ACTIONS, DEFAULT_SCOPES, DEFAULT_TIMEOUT_SEC, MAX_CONTEXT_TOKENS, chat_with_assistant, execute_assistant_action

ASSISTANT_STATE_FILENAME = "assistant-state.json"
_MAX_SESSIONS, _MAX_MESSAGES, _MAX_MEMORY, _MAX_QUEUE, _MAX_APPROVALS = 40, 100, 40, 80, 100

DEFAULT_ASSISTANT_CONFIG: Dict[str, Any] = {
    "model": "", "provider": "", "baseUrl": "", "temperature": 0.2,
    "maxContextTokens": MAX_CONTEXT_TOKENS, "maxHistoryTurns": 12, "requestTimeoutSec": DEFAULT_TIMEOUT_SEC,
    "allowActions": True, "allowedActions": list(ALLOWED_ACTIONS),
    "defaultScopes": dict(DEFAULT_SCOPES), "systemInstructions": "",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


class AssistantStore:
    """Thread-safe atomic JSON persistence & FIFO queue runner for the AI Copilot."""

    def __init__(self, state_dir: Optional[Path]) -> None:
        self._lock = threading.Lock()
        self.path = (Path(state_dir) / ASSISTANT_STATE_FILENAME) if state_dir else None
        self._worker_q: "queue.Queue[tuple[str, Any, Any]]" = queue.Queue()
        self._worker_started = False
        self._data: Dict[str, Any] = {"version": 1, "config": dict(DEFAULT_ASSISTANT_CONFIG), "sessions": [], "queue": [], "approvals": []}
        if self.path and self.path.is_file():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    cfg = {**DEFAULT_ASSISTANT_CONFIG, **(loaded.get("config") or {})}
                    self._data = {
                        "version": 1, "config": cfg,
                        "sessions": list(loaded.get("sessions") or [])[:_MAX_SESSIONS],
                        "queue": list(loaded.get("queue") or [])[:_MAX_QUEUE],
                        "approvals": list(loaded.get("approvals") or [])[:_MAX_APPROVALS],
                    }
                    for t in self._data["queue"]:
                        if t.get("status") in ("queued", "running"): t["status"], t["error"] = "cancelled", "Interrupted by server restart"
            except (OSError, json.JSONDecodeError, ValueError):
                pass

    def _flush_unlocked(self) -> None:
        if not self.path: return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(self._data, indent=2) + "\n"
        fd, tmp = tempfile.mkstemp(prefix=".copilot-", suffix=".tmp", dir=str(self.path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh: fh.write(payload)
            os.replace(tmp, self.path)
        except Exception:
            if os.path.exists(tmp): os.unlink(tmp)
            raise

    def _find_session_unlocked(self, sid: str) -> Optional[Dict[str, Any]]:
        return next((s for s in self._data["sessions"] if s.get("sessionId") == sid), None)

    def get_config(self) -> Dict[str, Any]:
        with self._lock:
            out = dict(self._data["config"])
            out["defaultScopes"] = dict(out.get("defaultScopes") or DEFAULT_SCOPES)
            out["allowedActions"] = list(out.get("allowedActions") or ALLOWED_ACTIONS)
            return out

    def update_config(self, patch: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            cfg = dict(self._data["config"])
            for k in ("model", "provider", "baseUrl", "systemInstructions"):
                if k in patch and patch[k] is not None: cfg[k] = str(patch[k]).strip()
            if patch.get("temperature") is not None: cfg["temperature"] = max(0.0, min(1.5, float(patch["temperature"])))
            if patch.get("maxContextTokens") is not None: cfg["maxContextTokens"] = max(1024, min(65536, int(patch["maxContextTokens"])))
            if patch.get("maxHistoryTurns") is not None: cfg["maxHistoryTurns"] = max(2, min(40, int(patch["maxHistoryTurns"])))
            if patch.get("requestTimeoutSec") is not None: cfg["requestTimeoutSec"] = max(30, min(600, int(patch["requestTimeoutSec"])))
            if patch.get("allowActions") is not None: cfg["allowActions"] = bool(patch["allowActions"])
            if isinstance(patch.get("allowedActions"), list): cfg["allowedActions"] = [str(a) for a in patch["allowedActions"] if str(a) in ALLOWED_ACTIONS]
            if isinstance(patch.get("defaultScopes"), dict): cfg["defaultScopes"] = {k: bool(patch["defaultScopes"].get(k, DEFAULT_SCOPES[k])) for k in DEFAULT_SCOPES}
            self._data["config"] = cfg
            self._flush_unlocked()
            return dict(cfg)

    def list_sessions(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [{
                "sessionId": s["sessionId"], "title": s.get("title") or "Untitled session", "activeRepo": s.get("activeRepo") or "",
                "scopes": dict(s.get("scopes") or DEFAULT_SCOPES), "messageCount": len(s.get("messages") or []),
                "memoryCount": len(s.get("memory") or []), "createdAt": s.get("createdAt"), "updatedAt": s.get("updatedAt"),
            } for s in self._data["sessions"]]

    def get_session(self, sid: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            s = self._find_session_unlocked(sid)
            return json.loads(json.dumps(s)) if s else None

    def create_session(self, title: Optional[str] = None, active_repo: Optional[str] = None, scopes: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        with self._lock:
            ts = _utc_now()
            base_sc = scopes or self._data["config"].get("defaultScopes") or DEFAULT_SCOPES
            eff_scopes = {k: bool(base_sc.get(k, DEFAULT_SCOPES[k])) for k in DEFAULT_SCOPES}
            sess = {"sessionId": _new_id("ses"), "title": (str(title or "").strip() or "New Copilot session")[:80], "activeRepo": str(active_repo or "").strip(), "scopes": eff_scopes, "createdAt": ts, "updatedAt": ts, "messages": [], "memory": []}
            self._data["sessions"].insert(0, sess)
            self._data["sessions"] = self._data["sessions"][:_MAX_SESSIONS]
            self._flush_unlocked()
            return json.loads(json.dumps(sess))

    def update_session(self, sid: str, *, title: Optional[str] = None, active_repo: Optional[str] = None, scopes: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        with self._lock:
            s = self._find_session_unlocked(sid)
            if not s: return None
            if title is not None and str(title).strip(): s["title"] = str(title).strip()[:80]
            if active_repo is not None: s["activeRepo"] = str(active_repo).strip()
            if isinstance(scopes, dict): s["scopes"] = {k: bool(scopes.get(k, s["scopes"].get(k, DEFAULT_SCOPES[k]))) for k in DEFAULT_SCOPES}
            s["updatedAt"] = _utc_now()
            self._flush_unlocked()
            return json.loads(json.dumps(s))

    def delete_session(self, sid: str) -> bool:
        with self._lock:
            before = len(self._data["sessions"])
            self._data["sessions"] = [s for s in self._data["sessions"] if s.get("sessionId") != sid]
            if len(self._data["sessions"]) == before: return False
            self._flush_unlocked()
            return True

    def append_message(self, sid: str, role: str, content: str, *, meta: str = "", attachments: Optional[List[Dict[str, Any]]] = None, approval_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        with self._lock:
            s = self._find_session_unlocked(sid)
            if not s: raise ValueError(f"Unknown session: {sid}")
            ts = _utc_now()
            msg = {"id": _new_id("msg"), "role": role, "content": str(content or ""), "meta": str(meta or ""), "createdAt": ts, "attachments": list(attachments or []), "approvalIds": list(approval_ids or [])}
            s.setdefault("messages", []).append(msg)
            s["messages"] = s["messages"][-_MAX_MESSAGES:]
            if role == "user" and s.get("title") in ("New Copilot session", "Untitled session"):
                s["title"] = str(content or "").strip().replace("\n", " ")[:60] or s["title"]
            s["updatedAt"] = ts
            self._flush_unlocked()
            return dict(msg)

    def add_memory(self, sid: str, text: str, source: str = "user") -> Dict[str, Any]:
        clean = str(text or "").strip()
        if not clean: raise ValueError("Memory text must not be empty.")
        with self._lock:
            s = self._find_session_unlocked(sid)
            if not s: raise ValueError(f"Unknown session: {sid}")
            item = {"id": _new_id("mem"), "text": clean[:400], "source": str(source or "user"), "createdAt": _utc_now()}
            s.setdefault("memory", []).append(item)
            s["memory"] = s["memory"][-_MAX_MEMORY:]
            s["updatedAt"] = item["createdAt"]
            self._flush_unlocked()
            return dict(item)

    def remove_memory(self, sid: str, mem_id: str) -> bool:
        with self._lock:
            s = self._find_session_unlocked(sid)
            if not s: return False
            before = len(s.get("memory") or [])
            s["memory"] = [m for m in (s.get("memory") or []) if m.get("id") != mem_id]
            if len(s["memory"]) == before: return False
            s["updatedAt"] = _utc_now(); self._flush_unlocked(); return True

    def create_approval(self, session_id: str, *, kind: str, action: str, label: str, params: Optional[Dict[str, Any]] = None, reason: str = "", queue_id: Optional[str] = None) -> Dict[str, Any]:
        eff_kind = "access" if (kind == "access" or action in ACCESS_ACTIONS) else "action"
        if eff_kind == "action" and action not in ALLOWED_ACTIONS: raise ValueError(f"Action `{action}` is not in the Copilot allowlist.")
        with self._lock:
            rec = {"approvalId": _new_id("apr"), "sessionId": session_id, "queueId": queue_id or "", "kind": eff_kind, "action": action, "label": str(label or action)[:120], "reason": str(reason or "")[:300], "params": dict(params or {}), "status": "pending", "createdAt": _utc_now(), "decidedAt": None, "decisionReason": "", "resultSummary": ""}
            self._data["approvals"].insert(0, rec); self._data["approvals"] = self._data["approvals"][:_MAX_APPROVALS]
            self._flush_unlocked(); return dict(rec)

    def list_approvals(self, status: Optional[str] = None, session_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._lock: return [dict(a) for a in self._data["approvals"] if (not status or a.get("status") == status) and (not session_id or a.get("sessionId") == session_id)]

    def decide_approval(self, approval_id: str, router: Any, *, approved: bool, decision_reason: str = "") -> Dict[str, Any]:
        with self._lock:
            rec = next((a for a in self._data["approvals"] if a.get("approvalId") == approval_id), None)
            if not rec: raise ValueError(f"Unknown approval request: {approval_id}")
            if rec.get("status") != "pending": raise ValueError(f"Approval {approval_id} already decided ({rec.get('status')}).")
            rec["decidedAt"], rec["decisionReason"] = _utc_now(), str(decision_reason or "").strip()
            if not approved:
                rec["status"], rec["resultSummary"] = "denied", "Denied by user."
                self._flush_unlocked()
                out = dict(rec)
        if not approved:
            if out.get("sessionId") and self.get_session(out["sessionId"]):
                self.append_message(out["sessionId"], "assistant", f"Request denied: {out['label']}. {out['decisionReason']}".strip())
            return out
        if rec["kind"] == "access":
            sid = rec.get("sessionId") or ""
            req_scopes = [str(k) for k in ((rec.get("params") or {}).get("scopes") or []) if str(k) in DEFAULT_SCOPES]
            s = self.get_session(sid) if sid else None
            if s: self.update_session(sid, scopes={**dict(s.get("scopes") or DEFAULT_SCOPES), **{k: True for k in req_scopes}})
            status, summary = "executed", f"Granted context access: {', '.join(req_scopes) or 'requested scopes'}."
        else:
            try: status, summary = "executed", str(execute_assistant_action(router, action=rec["action"], params=rec.get("params") or {}, approved=True).get("summary") or "Executed.")
            except Exception as exc: status, summary = "failed", str(exc)[:240]
        with self._lock:
            rec["status"], rec["resultSummary"] = status, summary
            self._flush_unlocked()
            out = dict(rec)
        if out.get("sessionId") and self.get_session(out["sessionId"]):
            self.append_message(out["sessionId"], "assistant", f"Approved ({out['status']}): {out['label']} — {out['resultSummary']}")
        return out

    def list_queue(self, session_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._lock: return [dict(t) for t in self._data["queue"] if (not session_id or t.get("sessionId") == session_id)]

    def cancel_task(self, queue_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            t = next((x for x in self._data["queue"] if x.get("queueId") == queue_id), None)
            if not t: return None
            if t.get("status") in ("queued", "awaiting_approval"):
                t["status"], t["finishedAt"] = "cancelled", _utc_now(); self._flush_unlocked()
            return dict(t)

    def _worker_loop(self) -> None:
        while True:
            qid, router, llm_fn = self._worker_q.get()
            try: self.process_task(qid, router, llm_fn=llm_fn)
            finally: self._worker_q.task_done()

    def _start_worker_unlocked(self, qid: str, router: Any, llm_fn: Any) -> None:
        if not self._worker_started:
            self._worker_started = True
            threading.Thread(target=self._worker_loop, daemon=True, name="copilot-task-queue").start()
        self._worker_q.put((qid, router, llm_fn))

    def enqueue_task(self, router: Any, *, prompt: str, title: str = "", session_id: Optional[str] = None, item_kind: str = "prompt", item_ref: Optional[Dict[str, Any]] = None, active_repo: Optional[str] = None, auto_run: bool = True, llm_fn: Optional[Callable[..., str]] = None) -> Dict[str, Any]:
        clean = str(prompt or "").strip()
        if not clean: raise ValueError("Task prompt must not be empty.")
        sid = session_id if (session_id and self.get_session(session_id)) else self.create_session(title=title or clean[:50], active_repo=active_repo)["sessionId"]
        task = {
            "queueId": _new_id("tsk"), "sessionId": sid, "title": (str(title or "").strip() or clean[:60])[:100],
            "prompt": clean, "itemKind": str(item_kind or "prompt"), "itemRef": dict(item_ref or {}),
            "activeRepo": str(active_repo or "").strip(), "status": "queued", "stage": "queued",
            "stageLabel": "Queued — waiting for worker", "model": "", "durationMs": None, "createdAt": _utc_now(),
            "startedAt": None, "finishedAt": None, "reply": "", "approvalIds": [], "error": None,
        }
        with self._lock:
            self._data["queue"].insert(0, task)
            self._data["queue"] = self._data["queue"][:_MAX_QUEUE]
            self._flush_unlocked()
            if auto_run: self._start_worker_unlocked(task["queueId"], router, llm_fn)
            return dict(task)

    def retry_task(self, queue_id: str, router: Any, *, auto_run: bool = True, llm_fn: Optional[Callable[..., str]] = None) -> Optional[Dict[str, Any]]:
        with self._lock:
            t = next((x for x in self._data["queue"] if x.get("queueId") == queue_id), None)
            if not t: return None
            if t.get("status") not in ("failed", "cancelled"): raise ValueError(f"Task {queue_id} cannot be retried from status '{t.get('status')}'.")
            t.update({"status": "queued", "stage": "queued", "stageLabel": "Queued for retry", "error": None, "startedAt": None, "finishedAt": None, "durationMs": None})
            self._flush_unlocked()
            if auto_run: self._start_worker_unlocked(t["queueId"], router, llm_fn)
            return dict(t)

    def _set_stage(self, qid: str, stage: str, label: str, model: str = "") -> None:
        with self._lock:
            t = next((x for x in self._data["queue"] if x.get("queueId") == qid), None)
            if t:
                t["stage"], t["stageLabel"] = stage, label
                if model: t["model"] = model
                self._flush_unlocked()

    def process_task(self, queue_id: str, router: Any, *, llm_fn: Optional[Callable[..., str]] = None) -> Optional[Dict[str, Any]]:
        cfg = self.get_config()
        eff_model = str(cfg.get("model") or (getattr(router, "_providers", None) or {}).get("primaryModel") or "")
        with self._lock:
            task = next((x for x in self._data["queue"] if x.get("queueId") == queue_id), None)
            if not task or task.get("status") != "queued": return dict(task) if task else None
            task.update({"status": "running", "stage": "starting", "stageLabel": "Starting task…", "model": eff_model, "startedAt": _utc_now()})
            self._flush_unlocked()
            sid, prompt, item_kind, item_ref, repo = task["sessionId"], task["prompt"], task["itemKind"], dict(task.get("itemRef") or {}), task.get("activeRepo") or None
        sess = self.get_session(sid) or self.create_session(active_repo=repo)
        self.append_message(sid, "user", prompt, attachments=([{"kind": item_kind, **item_ref}] if (item_kind != "prompt" or item_ref) else []))
        res = chat_with_assistant(router, message=prompt, history=sess.get("messages") or [], scopes=sess.get("scopes"), active_repo=repo or sess.get("activeRepo") or None, allow_actions=bool(cfg.get("allowActions", True)), config_override=cfg, session_memory=sess.get("memory") or [], llm_fn=llm_fn, on_stage=lambda st, lb: self._set_stage(queue_id, st, lb, eff_model))
        if res.get("error"):
            with self._lock:
                task.update({"status": "failed", "stage": "failed", "stageLabel": "Failed", "error": str(res["error"]), "finishedAt": _utc_now()})
                self._flush_unlocked()
            self.append_message(sid, "assistant", f"Queue task failed: {res['error']}")
            return dict(task)
        ap_ids = [self.create_approval(sid, kind="action", action=a["action"], label=a["label"], params=a["params"], reason=a.get("reason", ""), queue_id=queue_id)["approvalId"] for a in (res.get("proposedActions") or [])]
        ap_ids += [self.create_approval(sid, kind="access", action=ar["action"], label=ar["label"], params=ar["params"], reason=ar.get("reason", ""), queue_id=queue_id)["approvalId"] for ar in (res.get("accessRequests") or [])]
        meta = f"{res.get('model','')} · {res.get('durationMs',0)}ms · ~{(res.get('contextMetrics') or {}).get('estimatedTokens',0)} tok"
        self.append_message(sid, "assistant", res.get("reply") or "", meta=meta, approval_ids=ap_ids)
        with self._lock:
            fin_status = "awaiting_approval" if ap_ids else "completed"
            task.update({"status": fin_status, "stage": fin_status, "stageLabel": "Awaiting your approval" if ap_ids else "Completed", "model": str(res.get("model") or eff_model), "durationMs": res.get("durationMs"), "reply": str(res.get("reply") or "")[:1200], "approvalIds": ap_ids, "finishedAt": _utc_now()})
            self._flush_unlocked()
            return dict(task)


__all__ = ["ASSISTANT_STATE_FILENAME", "AssistantStore", "DEFAULT_ASSISTANT_CONFIG"]
