"""Standalone stdio runner for the JSON-RPC 2.0 MCP server."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import List

from .api_v1 import ApiV1Router
from .governance_store import GovernancePolicyStore
from .mcp_server import McpServerAdapter, _rpc_err
from .portal_server import load_portfolio_entries
from .portal_state import PortalStateStore
from .scan_manager import PortalScanManager, WorkspaceRegistry


def serve_mcp_stdio(repo_paths: List[str | Path], state_path: str | Path | None = "auto") -> None:
    """Runs the JSON-RPC 2.0 MCP server over stdin/stdout for IDE/agent clients."""
    state_store = PortalStateStore(state_path) if state_path else None
    gov_store = GovernancePolicyStore(state_path)
    registry = WorkspaceRegistry(repo_paths, state_store=state_store)
    scan_mgr = PortalScanManager(registry, state_store=state_store, governance_store=gov_store)
    router = ApiV1Router(registry, scan_mgr, load_portfolio_entries, state_store=state_store, governance_store=gov_store)
    adapter = McpServerAdapter(router)
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps(_rpc_err(None, -32700, "Parse error")) + "\n")
            sys.stdout.flush()
            continue
        resp = adapter.handle_jsonrpc(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


__all__ = ["serve_mcp_stdio"]
