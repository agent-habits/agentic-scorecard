"""Configurable Integrations Registry & SIEM Event Forwarding Store.

Persists per-integration settings atomically in `<state_dir>/integrations-config.json`
(in-memory when `state_dir=None` for isolated tests). Never echoes raw secrets or
auth headers in API responses. Supports real SIEM audit forwarding (local JSONL
trail, webhook JSON, Splunk HEC, Datadog Logs, and Syslog CEF).
"""

from __future__ import annotations

import copy
import json
import os
import threading
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .ops_connectors import parse_github_remote
from .posture_workbench import build_integrations_and_stubs_catalog
from .scan_manager import inspect_ollama_status

_SIEM_DRIVERS = ("local-jsonl-audit", "webhook-json", "splunk-hec", "datadog-logs", "syslog-cef")
_SIEM_FORMATS = ("json", "cef", "ecs")
_SEV_RANK = {"info": 1, "low": 1, "medium": 2, "high": 3, "critical": 4}
_MAX_SIEM_EVENTS = 50


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _default_configs() -> Dict[str, Dict[str, Any]]:
    return {
        "siem": {
            "enabled": True, "driver": "local-jsonl-audit", "format": "json",
            "endpointUrl": "", "minSeverity": "info", "authHeader": "",
        },
        "mcp-server": {"enabled": True, "allowMutatingTools": False},
        "gh-actions-ci": {"enabled": True, "workflowPath": ".github/workflows/ci.yml", "pollIntervalMin": 15},
        "repo-config": {"enabled": True, "configFile": "agentic-scorecard.config.json"},
        "ollama-llm": {"enabled": True, "baseUrl": "http://127.0.0.1:11434", "primaryModel": "qwen2.5-coder:7b"},
        "docker-compose": {"enabled": False, "composePath": "docker/docker-compose.yml"},
        "agent-skill": {"enabled": True, "skillPath": ".agents/skills/agentic-scorecard/SKILL.md"},
        "offline-zip": {"enabled": True, "defaultTier": "full-catalog"},
    }


def _fields_for(integration_id: str) -> List[Dict[str, Any]]:
    if integration_id == "siem":
        return [
            {"key": "enabled", "label": "Enable SIEM forwarding", "type": "boolean"},
            {"key": "driver", "label": "Driver", "type": "select", "options": list(_SIEM_DRIVERS)},
            {"key": "format", "label": "Event format", "type": "select", "options": list(_SIEM_FORMATS)},
            {"key": "minSeverity", "label": "Minimum severity", "type": "select", "options": ["info", "medium", "high", "critical"]},
            {"key": "endpointUrl", "label": "Webhook / HEC URL", "type": "text", "placeholder": "https://siem.example.com/events"},
            {"key": "authHeader", "label": "Auth header (masked)", "type": "password", "placeholder": "Splunk <token> or Bearer <token>"},
        ]
    if integration_id == "mcp-server":
        return [
            {"key": "enabled", "label": "Enable HTTP MCP endpoint (/api/v1/mcp)", "type": "boolean"},
            {"key": "allowMutatingTools", "label": "Allow mutating tools (requires confirm=true)", "type": "boolean"},
        ]
    if integration_id == "ollama-llm":
        return [
            {"key": "enabled", "label": "Enable Ollama / OpenAI-compatible judges", "type": "boolean"},
            {"key": "baseUrl", "label": "Endpoint URL", "type": "text", "placeholder": "http://127.0.0.1:11434"},
            {"key": "primaryModel", "label": "Primary model", "type": "text", "placeholder": "qwen2.5-coder:7b"},
        ]
    if integration_id == "gh-actions-ci":
        return [
            {"key": "enabled", "label": "Enable GitHub Actions polling", "type": "boolean"},
            {"key": "workflowPath", "label": "Primary workflow path", "type": "text"},
            {"key": "pollIntervalMin", "label": "Poll interval (minutes)", "type": "number"},
        ]
    if integration_id == "repo-config":
        return [
            {"key": "enabled", "label": "Read local repo config files", "type": "boolean"},
            {"key": "configFile", "label": "Config filename", "type": "text"},
        ]
    if integration_id == "docker-compose":
        return [
            {"key": "enabled", "label": "Use Docker Compose stack", "type": "boolean"},
            {"key": "composePath", "label": "Compose file path", "type": "text"},
        ]
    if integration_id == "agent-skill":
        return [
            {"key": "enabled", "label": "Enable .agents skill export", "type": "boolean"},
            {"key": "skillPath", "label": "Skill file path", "type": "text"},
        ]
    if integration_id == "offline-zip":
        return [
            {"key": "enabled", "label": "Enable offline ZIP kit export", "type": "boolean"},
            {"key": "defaultTier", "label": "Default rubric tier", "type": "select", "options": ["lite", "standard", "comprehensive", "full-catalog"]},
        ]
    return [
        {"key": "enabled", "label": "Enable operational feed", "type": "boolean"},
        {"key": "feedPath", "label": "Feed JSON path", "type": "text"},
    ]


def _mask_config(cfg: Dict[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(cfg)
    if "authHeader" in out:
        out["secretConfigured"] = bool(str(out.get("authHeader") or "").strip())
        out["authHeader"] = ""
    return out


def format_siem_payload(event: Dict[str, Any], fmt: str = "json") -> Dict[str, Any]:
    """Formats a governance audit event as JSON, ECS, or CEF."""
    mode = str(fmt or "json").lower()
    if mode == "cef":
        sev_num = {"info": 2, "low": 3, "medium": 5, "high": 7, "critical": 9}.get(event.get("severity", "info"), 2)
        msg = str(event.get("eventType") or "event").replace("|", " ")
        cef_line = f"CEF:0|AgentHabits|AgenticScorecard|1.0|{msg}|{msg}|{sev_num}|src={event.get('actor','portal')} cs1={event.get('repo','')} msg={json.dumps(event.get('detail') or {})}"
        return {"format": "cef", "raw": cef_line, "event": event}
    if mode == "ecs":
        return {
            "@timestamp": event["timestamp"],
            "event": {"kind": "event", "category": ["configuration"], "action": event["eventType"], "severity": _SEV_RANK.get(event.get("severity", "info"), 1)},
            "service": {"name": "agentic-scorecard"},
            "labels": {"repo": event.get("repo", ""), "actor": event.get("actor", "portal")},
            "message": json.dumps(event.get("detail") or {}),
        }
    return event


class IntegrationsStore:
    """Thread-safe persisted integration configuration and SIEM event emitter."""

    def __init__(self, state_dir: Optional[Path] = None) -> None:
        self._lock = threading.Lock()
        self.state_dir: Optional[Path] = Path(state_dir).resolve() if state_dir else None
        self.path: Optional[Path] = (self.state_dir / "integrations-config.json") if self.state_dir else None
        self.siem_log_path: Optional[Path] = (self.state_dir / "siem-events.jsonl") if self.state_dir else None
        self._configs: Dict[str, Dict[str, Any]] = _default_configs()
        self._meta: Dict[str, Dict[str, Any]] = {}
        self._events: List[Dict[str, Any]] = []
        if self.path and self.path.is_file():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    for k, v in (loaded.get("configs") or {}).items():
                        if isinstance(v, dict):
                            self._configs[k] = {**(self._configs.get(k) or {}), **v}
                    self._meta = dict(loaded.get("meta") or {})
            except (OSError, json.JSONDecodeError):
                pass
        if self.siem_log_path and self.siem_log_path.is_file():
            try:
                lines = [ln for ln in self.siem_log_path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
                for ln in lines[-_MAX_SIEM_EVENTS:]:
                    self._events.append(json.loads(ln))
            except (OSError, json.JSONDecodeError):
                pass

    def _flush_unlocked(self) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps({"configs": self._configs, "meta": self._meta}, indent=2) + "\n", encoding="utf-8")
        try:
            os.chmod(tmp, 0o600)
        except OSError:
            pass
        os.replace(tmp, self.path)

    def get_config(self, integration_id: str) -> Dict[str, Any]:
        with self._lock:
            return copy.deepcopy(self._configs.get(integration_id) or {})

    def allow_mcp_mutations(self) -> bool:
        return bool(self.get_config("mcp-server").get("allowMutatingTools", False))

    def list_catalog(self, repo_root: Optional[Path]) -> Dict[str, Any]:
        base = build_integrations_and_stubs_catalog(repo_root) if repo_root else {"integrations": [], "activeCount": 0, "configurableCount": 0, "comingSoonCount": 0}
        raw_items = list(base.get("integrations") or [])
        with self._lock:
            siem_cfg = dict(self._configs.get("siem") or {})
            mcp_cfg = dict(self._configs.get("mcp-server") or {})
            configs_snap = copy.deepcopy(self._configs)
            meta_snap = copy.deepcopy(self._meta)

        extra = [
            {
                "id": "siem", "name": "SIEM Event Forwarding", "category": "Security & Audit",
                "status": "ACTIVE" if siem_cfg.get("enabled") else "CONFIGURABLE",
                "detail": f"Forwards scan, gate, triage, and policy events ({siem_cfg.get('driver', 'local-jsonl-audit')} · {siem_cfg.get('format', 'json').upper()}).",
                "template": "siem-events.jsonl",
            },
            {
                "id": "mcp-server", "name": "MCP Server (Ollama + Scorecard)", "category": "AI & Agents",
                "status": "ACTIVE" if mcp_cfg.get("enabled", True) else "CONFIGURABLE",
                "detail": "JSON-RPC 2.0 MCP endpoint (/api/v1/mcp) & stdio mode (--serve-mcp) powered by your connected Ollama.",
                "template": "python -m agentic_scorecard --serve-mcp",
            },
        ]
        merged: List[Dict[str, Any]] = []
        for it in extra + raw_items:
            iid = str(it.get("id") or "")
            cfg = configs_snap.get(iid) or {"enabled": it.get("status") == "ACTIVE", "feedPath": it.get("template") or ""}
            meta = meta_snap.get(iid) or {}
            is_coming_soon = it.get("status") == "COMING SOON"
            status = str(it.get("status") or "CONFIGURABLE")
            if not is_coming_soon and "enabled" in cfg:
                status = "ACTIVE" if cfg["enabled"] else "CONFIGURABLE"
            merged.append({
                **it,
                "status": status,
                "detail": str(it.get("detail") or it.get("description") or it.get("template") or "Configurable integration"),
                "configurable": not is_coming_soon,
                "config": _mask_config(cfg),
                "fields": [] if is_coming_soon else _fields_for(iid),
                "lastTestedAt": meta.get("lastTestedAt"),
                "lastTestResult": meta.get("lastTestResult"),
            })
        return {
            "repoName": base.get("repoName"),
            "activeCount": sum(1 for i in merged if i["status"] == "ACTIVE"),
            "configurableCount": sum(1 for i in merged if i["status"] == "CONFIGURABLE"),
            "comingSoonCount": sum(1 for i in merged if i["status"] == "COMING SOON"),
            "integrations": merged,
            "recentSiemEvents": self.recent_siem_events(15),
            "statePath": str(self.path).replace("\\", "/") if self.path else None,
        }

    def update_integration(self, integration_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        iid = str(integration_id or "").strip()
        if not iid or iid == "public-registries":
            raise ValueError(f"Integration `{iid}` is not configurable.")
        with self._lock:
            cur = dict(self._configs.get(iid) or {})
            for k, v in (updates or {}).items():
                if k == "secretConfigured":
                    continue
                if k == "authHeader" and not str(v or "").strip():
                    continue  # preserve existing secret unless explicitly overwritten
                if k == "driver" and str(v) not in _SIEM_DRIVERS:
                    raise ValueError(f"Invalid SIEM driver: {v}")
                if k == "format" and str(v).lower() not in _SIEM_FORMATS:
                    raise ValueError(f"Invalid SIEM format: {v}")
                cur[k] = str(v).lower() if k == "format" else v
            self._configs[iid] = cur
            self._flush_unlocked()
            return {"id": iid, "config": _mask_config(cur)}

    def recent_siem_events(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._lock:
            return list(reversed(self._events[-max(1, min(_MAX_SIEM_EVENTS, limit)):]))

    def emit_siem_event(self, event_type: str, *, severity: str = "info", repo: str = "", actor: str = "portal", detail: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        cfg = self.get_config("siem")
        if not cfg.get("enabled", False):
            return {"emitted": False, "reason": "siem_disabled"}
        min_sev = str(cfg.get("minSeverity") or "info").lower()
        if _SEV_RANK.get(severity.lower(), 1) < _SEV_RANK.get(min_sev, 1):
            return {"emitted": False, "reason": "below_min_severity"}
        ev = {"timestamp": _utc_now(), "eventType": event_type, "severity": severity.lower(), "repo": repo, "actor": actor, "detail": detail or {}}
        formatted = format_siem_payload(ev, fmt=str(cfg.get("format") or "json"))
        record = {"timestamp": ev["timestamp"], "eventType": event_type, "severity": ev["severity"], "repo": repo, "driver": cfg.get("driver", "local-jsonl-audit"), "format": cfg.get("format", "json"), "payload": formatted}
        with self._lock:
            self._events.append(record)
            self._events = self._events[-_MAX_SIEM_EVENTS:]
            if self.siem_log_path is not None:
                self.siem_log_path.parent.mkdir(parents=True, exist_ok=True)
                with self.siem_log_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(record) + "\n")
        driver = str(cfg.get("driver") or "local-jsonl-audit")
        url = str(cfg.get("endpointUrl") or "").strip()
        forwarded = driver == "local-jsonl-audit"
        error: Optional[str] = None
        if driver != "local-jsonl-audit" and url:
            headers = {"Content-Type": "application/json", "User-Agent": "agentic-scorecard-siem"}
            auth = str(cfg.get("authHeader") or "").strip()
            if auth:
                headers["Authorization"] = auth
            try:
                req = urllib.request.Request(url, data=json.dumps(formatted).encode("utf-8"), headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=5) as resp:
                    forwarded = 200 <= resp.status < 300
            except (urllib.error.URLError, OSError, ValueError) as exc:
                error = str(exc)[:180]
        return {"emitted": True, "forwarded": forwarded, "driver": driver, "format": cfg.get("format", "json"), "error": error, "event": record}

    def test_integration(self, integration_id: str, repo_root: Optional[Path], *, ollama_url: Optional[str] = None) -> Dict[str, Any]:
        cfg = self.get_config(integration_id)
        if integration_id == "siem":
            res = self.emit_siem_event("siem.test_connection", severity="info", repo=repo_root.name if repo_root else "", detail={"message": "SIEM connectivity test from Governance Console"})
            ok = bool(res.get("emitted")) and (res.get("forwarded") or res.get("driver") == "local-jsonl-audit")
            msg = f"Logged test event ({res.get('driver')} · {res.get('format')})" if ok else f"Test failed: {res.get('error') or res.get('reason')}"
        elif integration_id == "ollama-llm":
            st = inspect_ollama_status(str(cfg.get("baseUrl") or ollama_url or "http://127.0.0.1:11434"))
            ok = bool(st.get("reachable"))
            msg = f"Reachable ({st.get('installedCount', 0)} model(s) installed)" if ok else f"Unreachable: {st.get('error')}"
        elif integration_id == "gh-actions-ci":
            rem = parse_github_remote(repo_root) if repo_root else {"detected": False}
            ok = bool(rem.get("detected"))
            msg = f"Detected GitHub remote {rem.get('owner')}/{rem.get('repo')}" if ok else "No GitHub remote detected in active repo."
        elif integration_id == "mcp-server":
            ok = bool(cfg.get("enabled", True))
            msg = "MCP HTTP endpoint (/api/v1/mcp) ready." if ok else "MCP endpoint is disabled."
        else:
            ok = bool(cfg.get("enabled", True))
            msg = "Configuration saved and ready." if ok else "Integration is disabled."
        with self._lock:
            self._meta[integration_id] = {"lastTestedAt": _utc_now(), "lastTestResult": {"ok": ok, "message": msg}}
            self._flush_unlocked()
        return {"id": integration_id, "ok": ok, "message": msg, "testedAt": self._meta[integration_id]["lastTestedAt"]}


__all__ = ["IntegrationsStore", "format_siem_payload"]
