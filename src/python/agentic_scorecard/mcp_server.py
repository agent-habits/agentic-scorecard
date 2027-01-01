"""Zero-Dependency Model Context Protocol (MCP 2024-11-05) Server Adapter.

Exposes Agentic Scorecard data and an Ollama-powered advisor via JSON-RPC 2.0
over both HTTP (`POST /api/v1/mcp`) and stdio (`python -m agentic_scorecard --serve-mcp`).
Mutating tools are disabled unless explicitly enabled in Settings -> Integrations
AND invoked with `confirm: true`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .api_docs import build_openapi_spec
from .api_v1_views import build_habits_matrix_v1, build_portfolio_v1, build_repo_summary_v1
from .branch_scanner import list_repo_branches, scan_branch_delta
from .finding_state import load_finding_states
from .findings import normalize_repo_findings
from .findings_query import query_findings_extended

MCP_PROTOCOL_VERSION = "2024-11-05"

MCP_TOOLS: List[Dict[str, Any]] = [
    {"name": "get_portfolio_posture", "description": "Get observational posture, Rules/AI averages, and repo list across all tracked repositories.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "get_repo_summary", "description": "Get posture, scoring breakdown, tooling posture, and disciplines for one repository.", "inputSchema": {"type": "object", "properties": {"repo": {"type": "string"}}, "required": ["repo"]}},
    {"name": "search_findings", "description": "Search normalized findings with plain-English summaries, ROI, effort, and value bands.", "inputSchema": {"type": "object", "properties": {"repo": {"type": "string"}, "severity": {"type": "string"}, "effortTier": {"type": "string"}, "valueBand": {"type": "string"}, "sort": {"type": "string"}, "limit": {"type": "integer"}}}},
    {"name": "list_repo_branches", "description": "List local Git branches with ahead/behind counts and changed files relative to base.", "inputSchema": {"type": "object", "properties": {"repo": {"type": "string"}}, "required": ["repo"]}},
    {"name": "get_governance_policies", "description": "Get Org/Group/Repo governance policies and companion decisionPolicy.", "inputSchema": {"type": "object", "properties": {"repo": {"type": "string"}}}},
    {"name": "get_agent_habits", "description": "Get the 7 Agent Habits scores across all repos or one repository.", "inputSchema": {"type": "object", "properties": {"repo": {"type": "string"}}}},
    {"name": "export_repo_report", "description": "Export a repository scoring report or coding-agent action brief in machine-readable JSON, YAML, CSV, pure-scores CSV, or Markdown.", "inputSchema": {"type": "object", "properties": {"repo": {"type": "string"}, "format": {"type": "string", "enum": ["agent-json", "agent-yaml", "agent-md", "json", "yaml", "csv", "scores-csv", "backlog-json", "backlog-yaml", "backlog-md"]}, "hideTrivial": {"type": "boolean"}, "maxActions": {"type": "integer"}}, "required": ["repo"]}},
    {"name": "ask_ollama_advisor", "description": "Ask the connected local Ollama model a question grounded in live Scorecard data.", "inputSchema": {"type": "object", "properties": {"question": {"type": "string"}, "repo": {"type": "string"}}, "required": ["question"]}},
    {"name": "run_branch_delta_gate", "description": "Run a non-destructive branch-delta check (requires MCP mutating tools enabled + confirm=true).", "inputSchema": {"type": "object", "properties": {"repo": {"type": "string"}, "branch": {"type": "string"}, "confirm": {"type": "boolean"}}, "required": ["repo", "branch", "confirm"]}},
]

MCP_RESOURCES: List[Dict[str, str]] = [
    {"uri": "scorecard://portfolio", "name": "Portfolio Posture", "mimeType": "application/json"},
    {"uri": "scorecard://habits", "name": "7 Agent Habits Matrix", "mimeType": "application/json"},
    {"uri": "scorecard://openapi", "name": "Governance Console OpenAPI 3.1", "mimeType": "application/json"},
]


def _rpc_ok(req_id: Any, result: Dict[str, Any]) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _rpc_err(req_id: Any, code: int, message: str) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _text_result(payload: Any, *, is_error: bool = False) -> Dict[str, Any]:
    text = payload if isinstance(payload, str) else json.dumps(payload, indent=2)
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


class McpServerAdapter:
    """Routes MCP JSON-RPC 2.0 requests directly against an active `ApiV1Router`."""

    def __init__(self, router: Any) -> None:
        self.router = router

    def _entries(self) -> List[Dict[str, Any]]:
        raw = self.router.load_entries(self.router.registry.paths())
        ws_map = {Path(w["path"]).resolve(): w["name"] for w in self.router.registry.list_workspaces()}
        for e in raw:
            e["slug"] = ws_map.get(e["root"].resolve(), e["root"].name)
        return raw

    def info(self) -> Dict[str, Any]:
        from . import __version__
        allow_mut = bool(self.router.integrations_store.allow_mcp_mutations()) if hasattr(self.router, "integrations_store") else False
        return {
            "protocolVersion": MCP_PROTOCOL_VERSION,
            "serverName": "agentic-scorecard-mcp",
            "version": __version__,
            "httpEndpoint": "/api/v1/mcp",
            "stdioCommand": "python -m agentic_scorecard --serve-mcp",
            "allowMutatingTools": allow_mut,
            "toolCount": len(MCP_TOOLS),
            "tools": MCP_TOOLS,
            "resources": MCP_RESOURCES,
        }

    def _call_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name == "get_portfolio_posture":
            return _text_result(build_portfolio_v1(self._entries(), gov_store=self.router.gov_store))
        if name == "get_repo_summary":
            repo = str(args.get("repo") or "").strip()
            entry = next((e for e in self._entries() if e["slug"] == repo), None)
            if not entry:
                return _text_result(f"Unknown repository: {repo}", is_error=True)
            return _text_result(build_repo_summary_v1(entry, gov_store=self.router.gov_store))
        if name == "search_findings":
            all_f: List[Dict[str, Any]] = []
            for e in self._entries():
                all_f.extend(normalize_repo_findings(e["slug"], e["dossier"], state_map=load_finding_states(e["root"])))
            lim = max(1, min(50, int(args.get("limit") or 10)))
            res = query_findings_extended(
                all_f, repo=args.get("repo"), severity=args.get("severity"),
                effort_tier=args.get("effortTier"), value_band=args.get("valueBand"),
                sort=str(args.get("sort") or "roi"), page=1, page_size=lim,
            )
            return _text_result(res)
        if name == "list_repo_branches":
            repo = str(args.get("repo") or "").strip()
            r_root = self.router.registry.get_path(repo)
            if not r_root:
                return _text_result(f"Unknown repository: {repo}", is_error=True)
            eff = self.router.gov_store.resolve_effective_policy(repo, r_root)
            return _text_result(list_repo_branches(r_root, default_base=eff.get("defaultBaseBranch") or "main"))
        if name == "get_governance_policies":
            repo = str(args.get("repo") or "").strip()
            if repo:
                return _text_result(self.router.gov_store.resolve_effective_policy(repo, self.router.registry.get_path(repo)))
            return _text_result(self.router.gov_store.snapshot())
        if name == "get_agent_habits":
            repo = str(args.get("repo") or "").strip()
            entries = [e for e in self._entries() if not repo or e["slug"] == repo]
            return _text_result(build_habits_matrix_v1(entries))
        if name == "export_repo_report":
            from .agent_report_exporter import export_repo_report
            repo = str(args.get("repo") or "").strip()
            entry = next((e for e in self._entries() if e["slug"] == repo), None)
            if not entry:
                return _text_result(f"Unknown repository: {repo}", is_error=True)
            try:
                exp = export_repo_report(
                    entry["dossier"], fmt=str(args.get("format") or "agent-json"), repo_root=entry["root"],
                    hide_trivial=bool(args.get("hideTrivial", True)), max_actions=int(args.get("maxActions") or 15),
                )
            except ValueError as exc:
                return _text_result(str(exc), is_error=True)
            return _text_result(exp["content"])
        if name == "ask_ollama_advisor":
            from .assistant_engine import DEFAULT_SCOPES, chat_with_assistant
            question = str(args.get("question") or "").strip()
            if not question:
                return _text_result("`question` is required.", is_error=True)
            repo = str(args.get("repo") or "").strip() or None
            scopes = {**DEFAULT_SCOPES, "activeRepo": bool(repo), "topFindings": True}
            ans = chat_with_assistant(self.router, message=question, history=[], scopes=scopes, active_repo=repo, allow_actions=False)
            if ans.get("error"):
                return _text_result(str(ans["error"]), is_error=True)
            return _text_result({"reply": ans.get("reply"), "model": ans.get("model"), "contextMetrics": ans.get("contextMetrics")})
        if name == "run_branch_delta_gate":
            allow_mut = bool(self.router.integrations_store.allow_mcp_mutations()) if hasattr(self.router, "integrations_store") else False
            if not allow_mut:
                return _text_result("Mutating MCP tools are disabled. Enable in Settings -> Integrations -> MCP Server.", is_error=True)
            if args.get("confirm") is not True:
                return _text_result("Explicit `confirm: true` is required to run a branch delta gate.", is_error=True)
            repo, branch = str(args.get("repo") or "").strip(), str(args.get("branch") or "").strip()
            r_root = self.router.registry.get_path(repo)
            if not r_root:
                return _text_result(f"Unknown repository: {repo}", is_error=True)
            eff = self.router.gov_store.resolve_effective_policy(repo, r_root)
            res = scan_branch_delta(r_root, branch, base_branch=eff.get("defaultBaseBranch") or "main", min_score=float(eff.get("minimumPassScore") or 6.5), policy_overlay=eff)
            return _text_result(res)
        return _text_result(f"Unknown MCP tool: {name}", is_error=True)

    def _read_resource(self, uri: str) -> Dict[str, Any]:
        from . import __version__
        if uri == "scorecard://portfolio":
            return {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(build_portfolio_v1(self._entries(), gov_store=self.router.gov_store))}]}
        if uri == "scorecard://habits":
            return {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(build_habits_matrix_v1(self._entries()))}]}
        if uri == "scorecard://openapi":
            return {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(build_openapi_spec(__version__))}]}
        raise ValueError(f"Unknown resource URI: {uri}")

    def handle_jsonrpc(self, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not isinstance(payload, dict):
            return _rpc_err(None, -32600, "Invalid JSON-RPC request.")
        req_id = payload.get("id")
        method = str(payload.get("method") or "")
        params = payload.get("params") if isinstance(payload.get("params"), dict) else {}
        if method == "notifications/initialized":
            return None
        if method == "initialize":
            from . import __version__
            return _rpc_ok(req_id, {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {}, "resources": {}},
                "serverInfo": {"name": "agentic-scorecard-mcp", "version": __version__},
            })
        if method == "tools/list":
            return _rpc_ok(req_id, {"tools": MCP_TOOLS})
        if method == "tools/call":
            return _rpc_ok(req_id, self._call_tool(str(params.get("name") or ""), params.get("arguments") or {}))
        if method == "resources/list":
            return _rpc_ok(req_id, {"resources": MCP_RESOURCES})
        if method == "resources/read":
            try:
                return _rpc_ok(req_id, self._read_resource(str(params.get("uri") or "")))
            except ValueError as exc:
                return _rpc_err(req_id, -32602, str(exc))
        return _rpc_err(req_id, -32601, f"Method not found: {method}")


__all__ = ["MCP_RESOURCES", "MCP_TOOLS", "McpServerAdapter"]
