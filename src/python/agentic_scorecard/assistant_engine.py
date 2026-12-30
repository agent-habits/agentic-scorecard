"""Internal AI Governance Assistant Engine (Toggleable Context & Permissioned Actions).

Grounds answers in selectable context slices (7 Agent Habits, App Docs, Portfolio,
Active Repo, Top Findings, Governance/Ops) with explicit token-budget accounting.
Defaults to strictly read-only Q&A. Action proposals are allowlisted and NEVER
executed until explicitly approved by the human user (`approved: true`).
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from .agent_habits_catalog import AGENT_HABITS_VERBATIM
from .api_v1_views import build_portfolio_v1, build_repo_summary_v1
from .branch_scanner import list_repo_branches, scan_branch_delta
from .finding_state import apply_finding_triage, load_finding_states
from .findings import normalize_repo_findings
from .findings_query import query_findings_extended
from .scan_manager import inspect_ollama_status

DEFAULT_SCOPES: Dict[str, bool] = {
    "agentHabits": True,
    "appDocs": True,
    "portfolio": True,
    "activeRepo": False,
    "topFindings": False,
    "governance": False,
}
ALLOWED_ACTIONS = ("start_scan", "run_gate", "scan_branch", "triage_finding", "update_org_policy")
MAX_CONTEXT_TOKENS = 8192
_PROPOSED_RE = re.compile(r"PROPOSED_ACTIONS:\s*(\[.*?\])", re.DOTALL)

_APP_DOCS_BRIEF = (
    "Agentic Scorecard Governance Console concepts:\n"
    "- Observational Posture (default): Reports factual status (Strong, On target, Near target, Below reference, gatekeeper gaps) without issuing harsh Block verdicts.\n"
    "- Companion Decision Policy (/policy): Optional org layer (Observe-only default, Advisory, or Enforced Block/Hold/Pass).\n"
    "- Merged Scoring: Combines Deterministic Non-AI rules/probes (65%) with live 3-agent Ollama review (35%) when run in live-ollama mode.\n"
    "- Prescribe & Govern Tooling: Detects linters, tests, SAST, and CI configs and recommends free OSS tools without executing third-party tools.\n"
    "- Gate / Run Gate: Runs a live non-regression check comparing a repo/branch against its base branch (e.g. main) without overwriting saved scan history.\n"
    "- Findings Value & ROI: Weights low-effort high-reward Quick wins ahead of heavy rewrites, clamping raw outlier gaps.\n"
    "- Integrations & SIEM (/settings/integrations): Configurable integrations incl. SIEM event forwarding (local-jsonl-audit, webhook-json, Splunk HEC, Datadog, CEF).\n"
    "- MCP Server (/help/mcp): JSON-RPC 2.0 MCP endpoint (/api/v1/mcp) and stdio mode (--serve-mcp) powered by local Ollama."
)


def _est_tokens(text: str) -> int:
    return max(0, (len(text) + 3) // 4)


def _entries(router: Any) -> List[Dict[str, Any]]:
    raw = router.load_entries(router.registry.paths())
    ws_map = {Path(w["path"]).resolve(): w["name"] for w in router.registry.list_workspaces()}
    for e in raw:
        e["slug"] = ws_map.get(e["root"].resolve(), e["root"].name)
    return raw


def build_assistant_context(
    router: Any,
    scopes: Optional[Dict[str, Any]] = None,
    active_repo: Optional[str] = None,
    max_chars: int = 24000,
) -> Dict[str, Any]:
    """Builds bounded, toggleable context text and per-scope token estimates."""
    eff = {k: bool((scopes or {}).get(k, DEFAULT_SCOPES[k])) for k in DEFAULT_SCOPES}
    blocks: List[Tuple[str, str]] = []
    entries = _entries(router) if any(eff[k] for k in ("portfolio", "activeRepo", "topFindings")) else []

    if eff["agentHabits"]:
        lines = [f"- H{num} ({dom_id}): {title} — {str(desc)[:150]}" for num, title, dom_id, _url, desc in AGENT_HABITS_VERBATIM]
        blocks.append(("agentHabits", "## 7 Agent Habits\n" + "\n".join(lines)))
    if eff["appDocs"]:
        blocks.append(("appDocs", "## Application Docs\n" + _APP_DOCS_BRIEF))
    if eff["portfolio"] and entries:
        pf = build_portfolio_v1(entries, gov_store=router.gov_store)
        pp = pf.get("portfolioPosture") or {}
        rows = [f"- {r['repoName']}: posture={r['posture']['label']}, merged={r.get('mergedScore')}, rules={r.get('deterministicScore')}, ai={r.get('aiReviewScore')}, highFindings={r.get('highOrCriticalFindings')}" for r in (pf.get("repos") or [])[:30]]
        blocks.append(("portfolio", f"## Portfolio (avg merged={pp.get('avgMergedScore')}, rules={pp.get('avgDeterministicScore')}, ai={pp.get('avgAiReviewScore')})\n" + "\n".join(rows)))
    if eff["activeRepo"] and active_repo:
        hit = next((e for e in entries if e["slug"] == active_repo), None)
        if hit:
            sm = build_repo_summary_v1(hit, gov_store=router.gov_store)
            br = list_repo_branches(hit["root"])
            discs = ", ".join(f"{d.get('id')}={d.get('score')}" for d in (sm.get("disciplines") or [])[:12])
            tp = sm.get("toolingPosture") or {}
            blocks.append(("activeRepo", f"## Active Repo: {active_repo}\nPosture: {sm['posture']['summary']}\nDisciplines: {discs}\nTooling: {tp.get('detectedCategoriesCount')}/{tp.get('totalCategories')} detected\nBranches: {br.get('branchCount')} total, current={br.get('currentBranch')}, changed={br.get('changedBranchCount')}"))
    if eff["topFindings"] and entries:
        all_f: List[Dict[str, Any]] = []
        target_entries = [e for e in entries if not active_repo or e["slug"] == active_repo] if eff["activeRepo"] else entries
        for e in target_entries:
            all_f.extend(normalize_repo_findings(e["slug"], e["dossier"], state_map=load_finding_states(e["root"])))
        top = query_findings_extended(all_f, sort="roi", page=1, page_size=12)["items"]
        lines = [f"- [{f['id']}] {f['repo']} | {f['plainSummary']['headline']} | {f['valueLabel']} ROI={f.get('roiScore')} | {f['effortLabel']} | {f['severity']}" for f in top]
        blocks.append(("topFindings", "## Top Findings (Best ROI)\n" + "\n".join(lines)))
    if eff["governance"]:
        gov = router.gov_store.snapshot()
        org = gov.get("org") or {}
        gh_st = router._gh_auth.inspect_status() if hasattr(router, "_gh_auth") else {}
        siem = router.integrations_store.get_config("siem") if hasattr(router, "integrations_store") else {}
        blocks.append(("governance", f"## Governance & Ops\nOrg: {org.get('name')} | defaultBaseBranch={org.get('defaultBaseBranch')} | minScore={org.get('minimumPassScore')} | decisionPolicy={org.get('decisionPolicy')}\nGroups: {list((gov.get('groups') or {}).keys())}\nGitHub: connected={gh_st.get('connected')} login={gh_st.get('login')}\nSIEM: enabled={siem.get('enabled')} driver={siem.get('driver')}"))

    scope_tokens: Dict[str, int] = {k: 0 for k in DEFAULT_SCOPES}
    used = 0
    kept: List[str] = []
    truncated = False
    for k, text in blocks:
        if used + len(text) > max_chars:
            rem = max(0, max_chars - used)
            if rem > 120:
                snippet = text[:rem] + "\n...[truncated]"
                kept.append(snippet)
                scope_tokens[k] = _est_tokens(snippet)
            truncated = True
            break
        kept.append(text)
        scope_tokens[k] = _est_tokens(text)
        used += len(text) + 2

    full_text = "\n\n".join(kept)
    est_tok = _est_tokens(full_text)
    return {
        "contextText": full_text,
        "estimatedTokens": est_tok,
        "maxContextTokens": MAX_CONTEXT_TOKENS,
        "budgetPct": round(min(100.0, (est_tok / MAX_CONTEXT_TOKENS) * 100.0), 1),
        "scopeTokens": scope_tokens,
        "activeScopes": eff,
        "truncated": truncated,
    }


def assistant_status(router: Any) -> Dict[str, Any]:
    """Reports live LLM availability and assistant configuration."""
    prvs = router._providers or {}
    base_url = str(prvs.get("baseUrl") or "http://127.0.0.1:11434").rstrip("/")
    model = str(prvs.get("primaryModel") or "qwen2.5-coder:7b")
    st = inspect_ollama_status(base_url)
    return {
        "available": bool(st.get("reachable")),
        "provider": str(prvs.get("provider") or "ollama"),
        "model": model,
        "baseUrl": base_url,
        "installedModels": st.get("models") or [],
        "maxContextTokens": MAX_CONTEXT_TOKENS,
        "defaultScopes": DEFAULT_SCOPES,
        "allowedActions": list(ALLOWED_ACTIONS),
        "error": None if st.get("reachable") else (st.get("error") or "No LLM provider reachable."),
    }


def _call_llm_chat(base_url: str, model: str, messages: List[Dict[str, str]], timeout: int = 45) -> str:
    url = base_url.rstrip("/")
    if url.endswith("/v1") or "/v1/" in url:
        endpoint = f"{url.rstrip('/')}/chat/completions"
        body = {"model": model, "messages": messages, "stream": False}
    else:
        endpoint = f"{url}/api/chat"
        body = {"model": model, "messages": messages, "stream": False}
    req = urllib.request.Request(endpoint, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if isinstance(data.get("message"), dict):
        return str(data["message"].get("content") or "")
    choices = data.get("choices") or []
    if choices and isinstance(choices[0], dict):
        return str((choices[0].get("message") or {}).get("content") or "")
    return ""


def _parse_proposed_actions(reply: str) -> Tuple[str, List[Dict[str, Any]]]:
    match = _PROPOSED_RE.search(reply or "")
    if not match:
        return reply.strip(), []
    clean_reply = (reply[:match.start()] + reply[match.end():]).strip()
    actions: List[Dict[str, Any]] = []
    try:
        raw = json.loads(match.group(1))
        if isinstance(raw, list):
            for it in raw[:4]:
                if isinstance(it, dict) and str(it.get("action") or "") in ALLOWED_ACTIONS:
                    actions.append({
                        "action": str(it["action"]),
                        "label": str(it.get("label") or it["action"]),
                        "params": dict(it.get("params") or {}),
                    })
    except json.JSONDecodeError:
        pass
    return clean_reply, actions


def chat_with_assistant(
    router: Any,
    *,
    message: str,
    history: Optional[List[Dict[str, str]]] = None,
    scopes: Optional[Dict[str, Any]] = None,
    active_repo: Optional[str] = None,
    allow_actions: bool = False,
    llm_fn: Optional[Callable[[str, str, List[Dict[str, str]]], str]] = None,
) -> Dict[str, Any]:
    """Answers a user question grounded strictly in enabled context scopes."""
    text = str(message or "").strip()
    if not text:
        return {"error": "Message must not be empty.", "statusCode": 400}
    st = assistant_status(router)
    if not llm_fn and not st["available"]:
        return {"error": "Assistant disabled: no LLM provider is currently reachable. Configure Ollama in Settings -> Providers.", "statusCode": 503, "available": False}

    ctx = build_assistant_context(router, scopes, active_repo=active_repo)
    action_rule = (
        f"If the user asks to perform an action, DO NOT claim it is already done. Append one line:\nPROPOSED_ACTIONS: [{{\"action\": \"<{'|'.join(ALLOWED_ACTIONS)}>\", \"label\": \"Short label\", \"params\": {{...}}}}]"
        if allow_actions
        else "You are in STRICT READ-ONLY Q&A mode. Never propose or emit PROPOSED_ACTIONS."
    )
    sys_prompt = (
        "You are the Agentic Scorecard Governance Console Assistant. Answer concisely in plain English grounded strictly in the CONTEXT below. "
        "Cite exact repo names, scores, and habits when present. Say clearly when requested data is not in the enabled context toggles.\n"
        f"{action_rule}\n\nCONTEXT:\n{ctx['contextText']}"
    )
    msgs: List[Dict[str, str]] = [{"role": "system", "content": sys_prompt}]
    for h in (history or [])[-6:]:
        role = str(h.get("role") or "user")
        if role in ("user", "assistant") and str(h.get("content") or "").strip():
            msgs.append({"role": role, "content": str(h["content"])[:2000]})
    msgs.append({"role": "user", "content": text})

    t0 = time.perf_counter()
    try:
        call = llm_fn or _call_llm_chat
        raw_reply = call(st["baseUrl"], st["model"], msgs)
    except (urllib.error.URLError, OSError, TimeoutError, ValueError) as exc:
        return {"error": f"LLM request failed: {str(exc)[:180]}", "statusCode": 502}
    dur_ms = int((time.perf_counter() - t0) * 1000)
    clean_reply, proposed = _parse_proposed_actions(raw_reply) if allow_actions else (raw_reply.strip(), [])
    return {
        "reply": clean_reply,
        "proposedActions": proposed,
        "contextMetrics": {k: v for k, v in ctx.items() if k != "contextText"},
        "model": st["model"],
        "durationMs": dur_ms,
        "readOnly": not allow_actions,
    }


def execute_assistant_action(router: Any, *, action: str, params: Dict[str, Any], approved: bool = False) -> Dict[str, Any]:
    """Executes an allowlisted user action ONLY when `approved is True` (Habit 4)."""
    if approved is not True:
        raise PermissionError("Explicit user approval (`approved: true`) is required before executing assistant actions.")
    act = str(action or "").strip()
    if act not in ALLOWED_ACTIONS:
        raise ValueError(f"Action `{act}` is not in the assistant allowlist.")
    if act == "start_scan":
        repo = str(params.get("repo") or "").strip()
        job = router.scan_mgr.start_scan({"repo": repo, "mode": str(params.get("mode") or "static"), "profile": str(params.get("profile") or "comprehensive"), "asyncRun": True})
        out = {"ok": True, "action": act, "summary": f"Queued scan {job['jobId']} for {repo}.", "result": job}
    elif act == "run_gate":
        repo = str(params.get("repo") or "").strip()
        code, _, body = router.handle_post("/api/v1/gates", {"repo": repo, "baseBranch": str(params.get("baseBranch") or "main")}) or (500, "", b"{}")
        if code >= 400: raise ValueError(body.decode("utf-8", errors="replace")[:200])
        res = json.loads(body.decode("utf-8"))
        out = {"ok": True, "action": act, "summary": f"Ran live gate for {repo}: {res.get('verdict')}.", "result": res}
    elif act == "scan_branch":
        repo, branch = str(params.get("repo") or "").strip(), str(params.get("branch") or "").strip()
        r_root = router.registry.get_path(repo)
        if not r_root: raise ValueError(f"Unknown repository: {repo}")
        eff = router.gov_store.resolve_effective_policy(repo, r_root)
        res = scan_branch_delta(r_root, branch, base_branch=eff.get("defaultBaseBranch") or "main", min_score=float(eff.get("minimumPassScore") or 6.5), policy_overlay=eff)
        out = {"ok": True, "action": act, "summary": f"Scanned branch {branch} on {repo}: {res.get('verdict')}.", "result": res}
    elif act == "triage_finding":
        repo, fid = str(params.get("repo") or "").strip(), str(params.get("findingId") or "").strip()
        r_root = router.registry.get_path(repo)
        if not r_root: raise ValueError(f"Unknown repository: {repo}")
        rec = apply_finding_triage(r_root, fid, str(params.get("status") or "accept_risk"), reason=str(params.get("reason") or "Approved via Governance Assistant"))
        out = {"ok": True, "action": act, "summary": f"Triaged {fid} on {repo} -> {rec['status']}.", "result": rec}
    else:
        org = router.gov_store.update_org(params)
        out = {"ok": True, "action": act, "summary": f"Updated organization policy ({org.get('name')}).", "result": org}

    if hasattr(router, "integrations_store"):
        router.integrations_store.emit_siem_event(f"assistant.action.{act}", severity="medium", repo=str(params.get("repo") or ""), actor="assistant-approved", detail={"summary": out["summary"]})
    return out


__all__ = ["ALLOWED_ACTIONS", "DEFAULT_SCOPES", "assistant_status", "build_assistant_context", "chat_with_assistant", "execute_assistant_action"]
