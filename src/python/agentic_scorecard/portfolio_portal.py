"""Backwards-compatible facade re-exporting the split portal server modules.

Server logic now lives in `portal_server.py` (static, SPA fallback, legacy routes)
and `api_v1.py` / `api_v1_views.py` (versioned `/api/v1/*` JSON API).
"""

from __future__ import annotations

from .portal_server import (
    create_portal_server,
    evaluate_workspace_repos,
    load_portfolio_entries,
    serve_multi_repo_portal,
)
from .portal_ui import render_portfolio_portal_html

__all__ = [
    "create_portal_server",
    "evaluate_workspace_repos",
    "load_portfolio_entries",
    "render_portfolio_portal_html",
    "serve_multi_repo_portal",
]
