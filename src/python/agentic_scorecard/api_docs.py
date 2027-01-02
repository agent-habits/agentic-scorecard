"""OpenAPI 3.1.0 specification & UI endpoint catalog for Portal API v1."""

from __future__ import annotations

from typing import Any, Dict, List

_ENDPOINTS: List[Dict[str, Any]] = [
    {"method": "GET", "path": "/api/v1/health", "tag": "System", "summary": "Server health, version, rubric fingerprint & workspace count."},
    {"method": "GET", "path": "/api/v1/docs/openapi", "tag": "System", "summary": "Full OpenAPI 3.1 specification and endpoint catalog."},
    {"method": "GET", "path": "/api/v1/portfolio", "tag": "Portfolio & Repos", "summary": "Portfolio posture, merged Rules/AI averages, repo rows, top findings & heatmap."},
    {"method": "GET", "path": "/api/v1/repos", "tag": "Portfolio & Repos", "summary": "List all tracked local repositories."},
    {"method": "POST", "path": "/api/v1/repos", "tag": "Portfolio & Repos", "summary": "Register a local repository and optionally trigger a scan."},
    {"method": "POST", "path": "/api/v1/repos/discover-dir", "tag": "Portfolio & Repos", "summary": "Discover immediate child Git repositories inside a parent directory."},
    {"method": "DELETE", "path": "/api/v1/repos/{repo}", "tag": "Portfolio & Repos", "summary": "Remove a repository from the active portal session."},
    {"method": "GET", "path": "/api/v1/repos/{repo}", "tag": "Portfolio & Repos", "summary": "Single-repo posture, scoring breakdown, tooling posture & scan telemetry."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/scorecard", "tag": "Portfolio & Repos", "summary": "Full 4-level rubric scorecard tree for a repository."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/criteria/{criterionId}", "tag": "Portfolio & Repos", "summary": "Detailed rubric criterion evidence, anchors & playbook."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/components", "tag": "Portfolio & Repos", "summary": "Detected architecture components and anomalies."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/coverage", "tag": "Portfolio & Repos", "summary": "Scannable vs binary static coverage and per-dir / per-component LLM batch gaps."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/history", "tag": "Portfolio & Repos", "summary": "Saved longitudinal evaluation runs."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/config", "tag": "Portfolio & Repos", "summary": "Current repository configuration JSON."},
    {"method": "POST", "path": "/api/v1/repos/{repo}/config/preview", "tag": "Portfolio & Repos", "summary": "Preview unified config diff without writing disk."},
    {"method": "PUT", "path": "/api/v1/repos/{repo}/config", "tag": "Portfolio & Repos", "summary": "Save validated repository config updates."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/branches", "tag": "Branches & GitHub", "summary": "List local Git branches with ahead/behind & changed files vs base."},
    {"method": "POST", "path": "/api/v1/repos/{repo}/branches/scan", "tag": "Branches & GitHub", "summary": "Non-destructively score a local branch (detached git worktree if non-current)."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/github", "tag": "Branches & GitHub", "summary": "Live GitHub Actions CI runs, open PRs, issues & operational scores."},
    {"method": "GET", "path": "/api/v1/github/status", "tag": "Branches & GitHub", "summary": "Local-device GitHub auth status (gh CLI / PAT / OAuth Device Flow)."},
    {"method": "POST", "path": "/api/v1/github/auth", "tag": "Branches & GitHub", "summary": "Manage PAT, OAuth Client ID, or Device Flow sign-in (never echoes secrets)."},
    {"method": "GET", "path": "/api/v1/findings", "tag": "Findings", "summary": "Hierarchical cascading findings query (repo/component/file, rubric, effort, ROI/value, delta, labels, resolved)."},
    {"method": "GET", "path": "/api/v1/findings/collectors", "tag": "Findings", "summary": "Aggregated finding collectors (by_rule or by_action, within-repo or org-wide) with member data tables & combined gain."},
    {"method": "POST", "path": "/api/v1/findings/collectors/{collectorId}/actions", "tag": "Findings", "summary": "Update collector status/labels independently or propagate to member findings (applyToMembers)."},
    {"method": "GET", "path": "/api/v1/findings/{id}", "tag": "Findings", "summary": "Single finding detail with contentHash, move history, criterion rank, labels & persistent resolved snapshot."},
    {"method": "POST", "path": "/api/v1/findings/{id}/actions", "tag": "Findings", "summary": "Triage a finding (accept_risk, dismiss, hide, not_applicable, resolve, reopen)."},
    {"method": "PUT", "path": "/api/v1/findings/{id}/labels", "tag": "Findings", "summary": "Replace, add, or remove persistent slug labels on a finding."},
    {"method": "POST", "path": "/api/v1/findings/export", "tag": "Findings", "summary": "Export findings as Markdown, CSV, or dry-run GitHub issues JSON."},
    {"method": "GET", "path": "/api/v1/scans", "tag": "Scans & Gates", "summary": "List recent and queued scan jobs (sequential FIFO for Ollama)."},
    {"method": "GET", "path": "/api/v1/scans/history", "tag": "Scans & Gates", "summary": "Longitudinal scan history across repos with deltas, durations, iterations, models & tokenomics."},
    {"method": "GET", "path": "/api/v1/scans/history/{repo}/{runId}", "tag": "Scans & Gates", "summary": "3-tier scan run detail (overview, criterion/discipline diffs, top findings, phase timings & LLM reviews)."},
    {"method": "POST", "path": "/api/v1/scans", "tag": "Scans & Gates", "summary": "Launch a rules-only or live-Ollama scan job."},
    {"method": "GET", "path": "/api/v1/scans/{id}/events", "tag": "Scans & Gates", "summary": "Server-Sent Events stream for scan progress."},
    {"method": "GET", "path": "/api/v1/gates", "tag": "Scans & Gates", "summary": "List live PR non-regression gate runs in this session."},
    {"method": "POST", "path": "/api/v1/gates", "tag": "Scans & Gates", "summary": "Run a live non-regression gate without overwriting saved history."},
    {"method": "GET", "path": "/api/v1/governance", "tag": "Governance & Policies", "summary": "Org, Group, and Repo governance policies & companion decisionPolicy."},
    {"method": "PUT", "path": "/api/v1/governance/org", "tag": "Governance & Policies", "summary": "Update Org defaults (base branch, min score, strictness, decisionPolicy)."},
    {"method": "GET", "path": "/api/v1/governance/effective", "tag": "Governance & Policies", "summary": "Resolve cascading effective policy for a repository (?repo=<slug>)."},
    {"method": "POST", "path": "/api/v1/governance/groups", "tag": "Governance & Policies", "summary": "Create or update a repository group."},
    {"method": "POST", "path": "/api/v1/governance/policies", "tag": "Governance & Policies", "summary": "Add a custom org/group/repo policy."},
    {"method": "PUT", "path": "/api/v1/governance/repos/{repo}", "tag": "Governance & Policies", "summary": "Set repository-level runtime policy overrides."},
    {"method": "GET", "path": "/api/v1/habits", "tag": "Governance & Policies", "summary": "7 Agent Habits matrix across all tracked repositories."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/habits", "tag": "Governance & Policies", "summary": "7 Agent Habits scores for a single repository."},
    {"method": "GET", "path": "/api/v1/settings/providers", "tag": "Integrations & SIEM", "summary": "Get persisted LLM provider settings."},
    {"method": "PUT", "path": "/api/v1/settings/providers", "tag": "Integrations & SIEM", "summary": "Update LLM provider endpoint and models."},
    {"method": "POST", "path": "/api/v1/settings/providers/test", "tag": "Integrations & SIEM", "summary": "Test LLM provider reachability and installed models."},
    {"method": "GET", "path": "/api/v1/settings/integrations", "tag": "Integrations & SIEM", "summary": "Configurable integrations matrix (incl. SIEM & MCP) + recent SIEM events."},
    {"method": "PUT", "path": "/api/v1/settings/integrations/{id}", "tag": "Integrations & SIEM", "summary": "Save configuration for a specific integration (secrets masked)."},
    {"method": "POST", "path": "/api/v1/settings/integrations/{id}/test", "tag": "Integrations & SIEM", "summary": "Run a live test for an integration (emits real SIEM test event for siem)."},
    {"method": "GET", "path": "/api/v1/mcp", "tag": "MCP Server", "summary": "Inspect MCP server status, tool catalog & resource URIs."},
    {"method": "POST", "path": "/api/v1/mcp", "tag": "MCP Server", "summary": "JSON-RPC 2.0 MCP endpoint (initialize, tools/list, tools/call, resources/read)."},
    {"method": "GET", "path": "/api/v1/assistant/status", "tag": "AI Assistant", "summary": "Assistant availability, connected LLM model, scopes & allowed actions."},
    {"method": "POST", "path": "/api/v1/assistant/context", "tag": "AI Assistant", "summary": "Preview estimated token budget for toggled context scopes."},
    {"method": "POST", "path": "/api/v1/assistant/chat", "tag": "AI Assistant", "summary": "Ask a grounded question (optional action proposals requiring approval)."},
    {"method": "POST", "path": "/api/v1/assistant/execute", "tag": "AI Assistant", "summary": "Execute an approved assistant action proposal (requires approved: true)."},
    {"method": "GET", "path": "/api/v1/repos/{repo}/export", "tag": "Exports", "summary": "Export repo report (agent-md/json/yaml, json, yaml, csv, scores-csv, backlog-md/json/yaml, feedback-md, html)."},
    {"method": "GET", "path": "/api/v1/scans/history/{repo}/{runId}/export", "tag": "Exports", "summary": "Export scan-run brief or scorecard (agent-md/json/yaml, scores-csv, csv)."},
    {"method": "GET", "path": "/api/v1/exports/offline-zip", "tag": "Exports", "summary": "Download air-gapped offline Markdown/YAML kit ZIP."},
]


def build_openapi_spec(version: str = "0.5.0-alpha.1") -> Dict[str, Any]:
    """Generates a clean OpenAPI 3.1.0 document + flattened `endpoints` table."""
    paths: Dict[str, Dict[str, Any]] = {}
    for ep in _ENDPOINTS:
        m = ep["method"].lower()
        paths.setdefault(ep["path"], {})[m] = {
            "tags": [ep["tag"]],
            "summary": ep["summary"],
            "responses": {"200": {"description": "JSON API v1 envelope response"}},
        }
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Agentic Scorecard Governance Console API",
            "version": version,
            "description": "Zero-dependency local API v1 powering the Governance Console, branch-delta gates, SIEM forwarding, MCP server, and AI Assistant.",
        },
        "servers": [{"url": "http://127.0.0.1:8765", "description": "Local Governance Console"}],
        "paths": paths,
        "endpoints": _ENDPOINTS,
    }


__all__ = ["build_openapi_spec"]
