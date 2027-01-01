"""HTTP API v1 route handlers for the full-page AI Copilot (`/api/v1/assistant/*`).

Handles dedicated Copilot configuration, persistent sessions & message history,
session memory notes, FIFO agent task queue, and human-approved action/access requests.
"""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional, Tuple

from .assistant_engine import assistant_status, build_assistant_context, chat_with_assistant, execute_assistant_action
from .assistant_store import AssistantStore

ApiResponse = Tuple[int, str, bytes]


def _j(code: int, payload: Dict[str, Any], envelope_fn: Callable[..., Dict[str, Any]]) -> ApiResponse:
    return code, "application/json; charset=utf-8", json.dumps(envelope_fn(payload, source="live"), indent=2).encode("utf-8")


def _store(router: Any) -> AssistantStore:
    st = getattr(router, "_assistant_store", None)
    if st is None:
        sdir = router.state_store.path.parent if (getattr(router, "state_store", None) and router.state_store.path) else None
        st = AssistantStore(sdir)
        router._assistant_store = st
    return st


def handle_assistant_get(parts: List[str], router: Any, envelope_fn: Callable[..., Dict[str, Any]], qs: Optional[Dict[str, List[str]]] = None) -> Optional[ApiResponse]:
    if not parts or parts[0] != "assistant":
        return None
    st = _store(router)
    g = lambda k: ((qs or {}).get(k) or [None])[0] or None
    if parts == ["assistant", "status"]:
        cfg = st.get_config()
        info = assistant_status(router, config_override=cfg)
        info["config"] = cfg
        q_items = st.list_queue()
        info["pendingApprovalsCount"] = len(st.list_approvals(status="pending"))
        info["queuedCount"] = sum(1 for t in q_items if t.get("status") in ("queued", "running"))
        info["runningTasks"] = [{
            "queueId": t.get("queueId"), "sessionId": t.get("sessionId"), "title": t.get("title"),
            "status": t.get("status"), "stage": t.get("stage", ""), "stageLabel": t.get("stageLabel", ""),
            "model": t.get("model", ""), "startedAt": t.get("startedAt"),
        } for t in q_items if t.get("status") in ("queued", "running")]
        info["sessionCount"] = len(st.list_sessions())
        return _j(200, info, envelope_fn)
    if parts == ["assistant", "config"]:
        return _j(200, {"config": st.get_config()}, envelope_fn)
    if parts == ["assistant", "sessions"]:
        return _j(200, {"sessions": st.list_sessions()}, envelope_fn)
    if len(parts) == 3 and parts[1] == "sessions":
        sess = st.get_session(parts[2])
        return _j(200, {"session": sess}, envelope_fn) if sess else _j(404, {"error": f"Unknown session: {parts[2]}"}, envelope_fn)
    if parts == ["assistant", "queue"]:
        return _j(200, {"tasks": st.list_queue(session_id=g("sessionId"))}, envelope_fn)
    if parts == ["assistant", "approvals"]:
        return _j(200, {"approvals": st.list_approvals(status=g("status"), session_id=g("sessionId"))}, envelope_fn)
    return None


def handle_assistant_post(parts: List[str], body: Dict[str, Any], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    if not parts or parts[0] != "assistant":
        return None
    st = _store(router)
    if parts == ["assistant", "sessions"]:
        sess = st.create_session(title=body.get("title"), active_repo=body.get("activeRepo"), scopes=body.get("scopes"))
        return _j(201, {"session": sess}, envelope_fn)
    if len(parts) == 4 and parts[1] == "sessions" and parts[3] == "memory":
        try:
            item = st.add_memory(parts[2], str(body.get("text") or ""), source=str(body.get("source") or "user"))
            return _j(201, {"memory": item, "session": st.get_session(parts[2])}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if parts == ["assistant", "queue"]:
        try:
            task = st.enqueue_task(
                router, prompt=str(body.get("prompt") or ""), title=str(body.get("title") or ""),
                session_id=str(body.get("sessionId") or "").strip() or None,
                item_kind=str(body.get("itemKind") or "prompt"),
                item_ref=body.get("itemRef") if isinstance(body.get("itemRef"), dict) else None,
                active_repo=str(body.get("activeRepo") or "").strip() or None,
                auto_run=bool(body.get("runNow", True)),
            )
            return _j(202, {"task": task, "sessionId": task["sessionId"]}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if len(parts) == 4 and parts[1] == "queue" and parts[3] == "retry":
        try:
            task = st.retry_task(parts[2], router, auto_run=bool(body.get("runNow", True)))
            return _j(202, {"task": task}, envelope_fn) if task else _j(404, {"error": f"Unknown task: {parts[2]}"}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if parts == ["assistant", "approvals"]:
        sid = str(body.get("sessionId") or "").strip()
        if not sid or not st.get_session(sid):
            sid = st.create_session(title=str(body.get("label") or "Approval request"), active_repo=body.get("activeRepo"))["sessionId"]
        try:
            rec = st.create_approval(
                sid, kind=str(body.get("kind") or "action"), action=str(body.get("action") or ""),
                label=str(body.get("label") or ""), params=body.get("params") if isinstance(body.get("params"), dict) else {},
                reason=str(body.get("reason") or ""),
            )
            return _j(201, {"approval": rec}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if len(parts) == 4 and parts[1] == "approvals" and parts[3] == "decide":
        try:
            rec = st.decide_approval(parts[2], router, approved=bool(body.get("approved", False)), decision_reason=str(body.get("reason") or ""))
            return _j(200, {"approval": rec, "session": st.get_session(rec["sessionId"]) if rec.get("sessionId") else None}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if parts == ["assistant", "context"]:
        cfg = st.get_config()
        ctx = build_assistant_context(router, body.get("scopes"), active_repo=body.get("activeRepo"), max_chars=max(4000, int(cfg.get("maxContextTokens") or 8192) * 3))
        return _j(200, {k: v for k, v in ctx.items() if k != "contextText"}, envelope_fn)
    if parts == ["assistant", "chat"]:
        cfg = st.get_config()
        sid = str(body.get("sessionId") or "").strip()
        sess = st.get_session(sid) if sid else None
        msg_text = str(body.get("message") or "").strip()
        eff_scopes = body.get("scopes") if isinstance(body.get("scopes"), dict) else (sess.get("scopes") if sess else cfg.get("defaultScopes"))
        eff_repo = str(body.get("activeRepo") or (sess.get("activeRepo") if sess else "") or "").strip() or None
        eff_allow = bool(body.get("allowActions", cfg.get("allowActions", False)))
        res = chat_with_assistant(
            router, message=msg_text,
            history=(body.get("history") if isinstance(body.get("history"), list) else (sess.get("messages") if sess else [])),
            scopes=eff_scopes, active_repo=eff_repo, allow_actions=eff_allow,
            config_override=cfg, session_memory=(sess.get("memory") if sess else None),
        )
        code = int(res.pop("statusCode", 200))
        if code < 400 and sess:
            st.append_message(sess["sessionId"], "user", msg_text)
            ap_recs = [st.create_approval(sess["sessionId"], kind="action", action=a["action"], label=a["label"], params=a["params"], reason=a.get("reason", "")) for a in (res.get("proposedActions") or [])]
            ap_recs += [st.create_approval(sess["sessionId"], kind="access", action=ar["action"], label=ar["label"], params=ar["params"], reason=ar.get("reason", "")) for ar in (res.get("accessRequests") or [])]
            meta = f"{res.get('model','')} · {res.get('durationMs',0)}ms · ~{(res.get('contextMetrics') or {}).get('estimatedTokens',0)} tok"
            st.append_message(sess["sessionId"], "assistant", res.get("reply") or "", meta=meta, approval_ids=[r["approvalId"] for r in ap_recs])
            res["approvals"] = ap_recs
            res["session"] = st.get_session(sess["sessionId"])
        return _j(code, res, envelope_fn)
    if parts == ["assistant", "execute"]:
        try:
            out = execute_assistant_action(router, action=str(body.get("action") or ""), params=body.get("params") if isinstance(body.get("params"), dict) else {}, approved=bool(body.get("approved", False)))
            return _j(200, out, envelope_fn)
        except PermissionError as exc:
            return _j(403, {"error": str(exc)}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    return None


def handle_assistant_put(parts: List[str], body: Dict[str, Any], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    if not parts or parts[0] != "assistant":
        return None
    st = _store(router)
    if parts == ["assistant", "config"]:
        try:
            return _j(200, {"config": st.update_config(body.get("config") if isinstance(body.get("config"), dict) else body)}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if len(parts) == 3 and parts[1] == "sessions":
        sess = st.update_session(parts[2], title=body.get("title"), active_repo=body.get("activeRepo"), scopes=body.get("scopes"))
        return _j(200, {"session": sess}, envelope_fn) if sess else _j(404, {"error": f"Unknown session: {parts[2]}"}, envelope_fn)
    return None


def handle_assistant_delete(parts: List[str], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    if not parts or parts[0] != "assistant":
        return None
    st = _store(router)
    if len(parts) == 3 and parts[1] == "sessions":
        ok = st.delete_session(parts[2])
        return _j(200 if ok else 404, {"removed": parts[2], "ok": ok}, envelope_fn)
    if len(parts) == 5 and parts[1] == "sessions" and parts[3] == "memory":
        ok = st.remove_memory(parts[2], parts[4])
        return _j(200 if ok else 404, {"removed": parts[4], "ok": ok, "session": st.get_session(parts[2])}, envelope_fn)
    if len(parts) == 3 and parts[1] == "queue":
        task = st.cancel_task(parts[2])
        return _j(200, {"task": task}, envelope_fn) if task else _j(404, {"error": f"Unknown task: {parts[2]}"}, envelope_fn)
    return None


__all__ = ["handle_assistant_delete", "handle_assistant_get", "handle_assistant_post", "handle_assistant_put"]
