"""
Multi-Repo Workspace Batch Runner & Zero-Copy Local Visual Portfolio Portal.

Evaluates multiple local repositories while storing all SQLite DBs, chunk caches, and
HTML/MD/JSON reports strictly inside each repo's own `.repo-scoring/` directory, and serves
a zero-CDN portfolio src/portal on `127.0.0.1` reading directly from each repo's workspace.
"""

from __future__ import annotations

import http.server
import json
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List

from .feedback_report import (
    generate_target_repo_feedback_report,
    render_feedback_report_markdown,
    write_feedback_report_bundle,
)
from .feedback_sync import build_feedback_sync_plan
from .html_report import render_interactive_html_report
from .model_advisor import route_models_for_repo
from .portal_ui import render_portfolio_portal_html
from .posture_workbench import handle_workbench_get, handle_workbench_post
from .repo_config import ensure_repo_scoring_workspace
from .scan_manager import PortalScanManager, WorkspaceRegistry, inspect_ollama_status
from .service_api import compute_run_diff_from_db, evaluate_pr_non_regression_gate
from .ui_auditor import audit_static_docs_site_surface


def _site_audit() -> Dict[str, Any] | None:
    site_html = Path(__file__).resolve().parents[3] / "docs/site" / "index.html"
    return audit_static_docs_site_surface(site_html.read_text(encoding="utf-8"), "docs/site/index.html", site_dir=site_html.parent) if site_html.is_file() else None


def evaluate_workspace_repos(
    repo_paths: List[str | Path],
    profile: str = "comprehensive",
    include_live_llm: bool = False,
    max_batches: int | str = 4,
    scan_strategy: str | None = "dual-cross",
    include_ops_live: bool = True,
    run_custom_hooks: bool = False,
    strictness: str | None = None,
    horizon: str | None = None,
) -> Dict[str, Any]:
    """Evaluates each target repo cleanly into its own `<repo>/.repo-scoring/` workspace."""
    entries: List[Dict[str, Any]] = []
    for rp in repo_paths:
        root = Path(rp).resolve()
        dossier = generate_target_repo_feedback_report(
            root,
            profile=profile,
            include_live_llm=include_live_llm,
            max_batches=max_batches,
            scan_strategy=scan_strategy,
            include_ops_live=include_ops_live,
            run_custom_hooks=run_custom_hooks,
            strictness=strictness,
            horizon=horizon,
        )
        md_text = render_feedback_report_markdown(dossier)
        html_text = render_interactive_html_report(dossier, markdown_text=md_text)
        written = write_feedback_report_bundle(dossier, md_text, html_text)
        csum = dossier["comprehensiveReport"]["summary"]
        live = dossier.get("liveLlmEvaluation") or {}
        entries.append({
            "repoName": dossier["repoName"],
            "targetRepo": dossier["targetRepo"],
            "detectedArchetypes": dossier.get("detectedArchetypes", []),
            "workspacePaths": dossier["workspacePaths"],
            "reportsWritten": written,
            "sqliteRunId": dossier.get("sqliteRunId"),
            "staticScore": csum["finalScore"],
            "projectedFutureScore": csum.get("projectedFutureScore"),
            "calibration": dossier.get("calibration"),
            "hybridScore": (live.get("scores") or {}).get("hybridCompositeScore"),
            "gateAction": csum["gateAction"],
            "tier": csum["tier"],
            "fullContentScan": {k: dossier["fullContentScan"][k] for k in ("totalFiles", "totalLinesScanned", "totalChunks", "linesDroppedCount")},
            "llmVerdict": (live.get("llmHealthTelemetry") or {}).get("limitsCheckVerdict"),
        })
    return {
        "portalId": "agentic-scorecard-portfolio",
        "repositoriesEvaluated": len(entries),
        "storagePolicy": "PER_REPO_GITIGNORED_DOT_REPO_SCORING",
        "repositories": entries,
    }


def load_portfolio_entries(repo_paths: List[str | Path]) -> List[Dict[str, Any]]:
    """Loads latest report dossier directly from each target repo's `.repo-scoring/reports/`."""
    entries: List[Dict[str, Any]] = []
    for rp in repo_paths:
        root = Path(rp).resolve()
        rep_dir = Path(ensure_repo_scoring_workspace(root)["reportsDir"])
        jf = rep_dir / f"{root.name}-feedback-report.json"
        dossier: Dict[str, Any] = json.loads(jf.read_text(encoding="utf-8")) if jf.is_file() else generate_target_repo_feedback_report(root)
        if not jf.is_file():
            md_text = render_feedback_report_markdown(dossier)
            html_text = render_interactive_html_report(dossier, markdown_text=md_text)
            write_feedback_report_bundle(dossier, md_text, html_text)
        entries.append({"root": root, "reportsDir": rep_dir, "dossier": dossier})
    return entries


def create_portal_server(repo_paths: List[str | Path], host: str = "127.0.0.1", port: int = 8765) -> http.server.ThreadingHTTPServer:
    """Creates a ThreadingHTTPServer bound to `(host, port)` for the Command Center Portal."""
    registry = WorkspaceRegistry(repo_paths)
    scan_mgr = PortalScanManager(registry)
    site_dir = (Path(__file__).resolve().parents[3] / "docs/site").resolve()
    docs_assets_dir = (Path(__file__).resolve().parents[3] / "docs" / "assets").resolve()
    portal_assets_dir = (Path(__file__).resolve().parents[3] / "src/portal" / "assets").resolve()

    class PortalHandler(http.server.BaseHTTPRequestHandler):
        def _send_bytes(self, code: int, ctype: str, data: bytes, filename: str | None = None) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            if filename:
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _send_json(self, code: int, payload: Any) -> None:
            self._send_bytes(code, "application/json", json.dumps(payload, indent=2).encode("utf-8"))

        def _read_json_body(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(length).decode("utf-8") or "{}")

        def do_GET(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            path = urllib.parse.unquote(parsed.path)
            qs = urllib.parse.parse_qs(parsed.query)
            if path in ("/", "/index.html"):
                self._send_bytes(200, "text/html; charset=utf-8", render_portfolio_portal_html(load_portfolio_entries(registry.paths()), site_audit=_site_audit()).encode("utf-8"))
                return
            if path == "/favicon.ico":
                icon_p = (Path(__file__).resolve().parents[3] / "docs" / "assets" / "brand" / "agentic-scorecard-mark.svg").resolve()
                svg_b = icon_p.read_bytes() if icon_p.is_file() else b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"/>'
                self._send_bytes(200, "image/svg+xml; charset=utf-8", svg_b)
                return
            if path == "/api/health":
                names = ("command-center.css", "command-center.js", "command-center-workbench.js")
                a_sizes = {fn: (portal_assets_dir / fn).stat().st_size for fn in names if (portal_assets_dir / fn).is_file()}
                self._send_json(200 if len(a_sizes) == len(names) else 500, {"status": "ok" if len(a_sizes) == len(names) else "degraded", "portalViews": 8, "workspaces": len(registry.paths()), "assets": a_sizes})
                return
            if path == "/api/portfolio":
                payload = [{"repoName": e["dossier"]["repoName"], "summary": e["dossier"]["comprehensiveReport"]["summary"], "componentAudit": {"componentCount": (e["dossier"].get("componentAudit") or {}).get("componentCount", 0), "anomalyCount": (e["dossier"].get("componentAudit") or {}).get("anomalyCount", 0)}, "versionMetadata": e["dossier"].get("versionMetadata"), "prRegressionCheck": e["dossier"].get("prRegressionCheck"), "liveOperationalEvidence": e["dossier"].get("liveOperationalEvidence")} for e in load_portfolio_entries(registry.paths())]
                self._send_json(200, payload)
                return
            if path == "/api/workspaces":
                self._send_json(200, {"workspaces": registry.list_workspaces()})
                return
            if path == "/api/ollama/status":
                self._send_json(200, inspect_ollama_status((qs.get("url") or [None])[0]))
                return
            if path == "/api/scan":
                jid = (qs.get("jobId") or [None])[0]
                if jid:
                    job = scan_mgr.get_job(jid)
                    self._send_json(200, job) if job else self.send_error(404, "Unknown scan job")
                    return
                self._send_json(200, {"jobs": scan_mgr.list_jobs()})
                return
            if path == "/api/route-model":
                paths = registry.paths()
                rname = (qs.get("repo") or [paths[0].name if paths else ""])[0]
                r_root = registry.get_path(rname)
                if r_root is None:
                    self.send_error(404, "Unknown repo")
                    return
                vram = float(qs["vram"][0]) if qs.get("vram") and qs["vram"][0] else None
                disc = (qs.get("discipline") or ["engineering-design"])[0]
                self._send_json(200, route_models_for_repo(r_root, discipline=disc, host_vram_gb=vram))
                return
            if path == "/api/run-diff":
                paths = registry.paths()
                rname = (qs.get("repo") or [paths[0].name if paths else ""])[0]
                r_root = registry.get_path(rname)
                if r_root is None:
                    self.send_error(404, "Unknown repo")
                    return
                self._send_json(200, compute_run_diff_from_db(ensure_repo_scoring_workspace(r_root)["dbPath"], r_root.name))
                return
            wb_get = handle_workbench_get(path, qs, registry)
            if wb_get is not None:
                code, ctype, data = wb_get
                fname = "agentic-scorecard-offline-kit.zip" if ctype == "application/zip" else None
                self._send_bytes(code, ctype, data, filename=fname)
                return
            if path.startswith("/portal-assets/"):
                rel = path[len("/portal-assets/"):]
                target = (portal_assets_dir / rel).resolve()
                if target.parent == portal_assets_dir and target.is_file():
                    ctype = "text/css; charset=utf-8" if target.suffix == ".css" else "application/javascript; charset=utf-8" if target.suffix == ".js" else "text/plain; charset=utf-8"
                    self._send_bytes(200, ctype, target.read_bytes())
                    return
            if path.startswith("/assets/"):
                rel = path[len("/assets/"):]
                target = (docs_assets_dir / rel).resolve()
                if target.is_relative_to(docs_assets_dir) and target.is_file():
                    ctype = "image/svg+xml; charset=utf-8" if target.suffix == ".svg" else "image/png" if target.suffix == ".png" else "application/json" if target.suffix == ".json" else "text/plain; charset=utf-8"
                    self._send_bytes(200, ctype, target.read_bytes())
                    return
            if path.startswith("/site/"):
                rel = path[len("/site/"):] or "index.html"
                target = (site_dir / rel).resolve()
                if str(target).startswith(str(site_dir)) and target.is_file():
                    ctype = "text/html; charset=utf-8" if target.suffix == ".html" else "image/svg+xml" if target.suffix == ".svg" else "application/json" if target.suffix == ".json" else "text/plain; charset=utf-8"
                    self._send_bytes(200, ctype, target.read_bytes())
                    return
            if path.startswith("/repos/"):
                parts = [p for p in path[len("/repos/"):].split("/") if p]
                base_dir = registry.get_reports_dir(parts[0]) if len(parts) == 2 else None
                if base_dir is not None:
                    target = (base_dir / parts[1]).resolve()
                    if target.parent == base_dir and target.is_file():
                        ctype = "text/html; charset=utf-8" if target.suffix == ".html" else "application/json" if target.suffix == ".json" else "text/csv; charset=utf-8" if target.suffix == ".csv" else "text/markdown; charset=utf-8" if target.suffix == ".md" else "text/plain; charset=utf-8"
                        self._send_bytes(200, ctype, target.read_bytes())
                        return
            self.send_error(404, "Not found")

        def do_DELETE(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            if urllib.parse.unquote(parsed.path) != "/api/workspaces":
                self.send_error(404, "Not found")
                return
            name = (urllib.parse.parse_qs(parsed.query).get("name") or [""])[0]
            if not name or not registry.remove_workspace(name):
                self._send_json(404, {"ok": False, "error": f"Unknown workspace: {name}"})
                return
            self._send_json(200, {"ok": True, "removed": name})

        def do_POST(self) -> None:  # noqa: N802
            route = urllib.parse.urlparse(self.path)
            route = urllib.parse.unquote(route.path)
            allowed = ("/api/rescore", "/api/pr-gate", "/api/sync-plan", "/api/workspaces", "/api/workspaces/remove", "/api/scan", "/api/repo-config", "/api/triage-action")
            if route not in allowed:
                self.send_error(404, "Not found")
                return
            try:
                req = self._read_json_body()
            except json.JSONDecodeError as exc:
                self._send_json(400, {"ok": False, "error": f"Invalid JSON body: {exc}"})
                return
            if route == "/api/workspaces":
                try:
                    ws = registry.add_workspace(req.get("path") or "")
                    job = scan_mgr.start_scan({"repo": ws["name"], "asyncRun": bool(req.get("asyncRun", True))}) if req.get("scanNow") else None
                    self._send_json(201, {"ok": True, "workspace": ws, "job": job})
                except ValueError as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
                return
            if route == "/api/workspaces/remove":
                name = str(req.get("name") or "")
                self._send_json(200 if registry.remove_workspace(name) else 404, {"ok": bool(name), "removed": name})
                return
            if route == "/api/scan":
                try:
                    job = scan_mgr.start_scan(req)
                    self._send_json(202 if job["status"] in ("queued", "running") else 200, {"ok": True, "job": job})
                except ValueError as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
                return

            if route in ("/api/repo-config", "/api/triage-action"):
                def _rescore(rp: Path) -> float:
                    d = generate_target_repo_feedback_report(rp, profile="comprehensive", include_live_llm=False)
                    md_t = render_feedback_report_markdown(d)
                    write_feedback_report_bundle(d, md_t, render_interactive_html_report(d, markdown_text=md_t))
                    return float(d["comprehensiveReport"]["summary"]["finalScore"])
                wb_post = handle_workbench_post(route, req, registry, _rescore)
                if wb_post is not None:
                    self._send_json(wb_post[0], wb_post[1])
                    return
            name = str(req.get("repo") or "")
            r_root = registry.get_path(name)
            if r_root is None:
                self.send_error(404, "Unknown repo")
                return
            if route == "/api/pr-gate":
                dossier = generate_target_repo_feedback_report(r_root, profile="comprehensive", include_live_llm=False, save_to_db=False, include_ops_live=False)
                gate = evaluate_pr_non_regression_gate(dossier, db_path=ensure_repo_scoring_workspace(r_root)["dbPath"], base_branch=str(req.get("baseBranch") or "main"), min_score=float(req.get("minScore") or 6.5))
                self._send_json(200, gate)
                return
            if route == "/api/sync-plan":
                self._send_json(200, build_feedback_sync_plan(r_root))
                return
            dossier = generate_target_repo_feedback_report(r_root, profile="comprehensive", include_live_llm=False)
            md_text = render_feedback_report_markdown(dossier)
            html_text = render_interactive_html_report(dossier, markdown_text=md_text)
            write_feedback_report_bundle(dossier, md_text, html_text)
            self._send_json(200, {"ok": True, "repo": name, "finalScore": dossier["comprehensiveReport"]["summary"]["finalScore"]})

        def log_message(self, format: str, *args: Any) -> None:
            return None

    return http.server.ThreadingHTTPServer((host, int(port)), PortalHandler)


def serve_multi_repo_portal(repo_paths: List[str | Path], port: int = 8765) -> None:
    """Serves the interactive Multi-Repo Visual Portal & live `/api/*` endpoints from `<repo>/.repo-scoring/`."""
    try:
        with create_portal_server(repo_paths, port=port) as httpd:
            print(f"[portal] Command Center: http://127.0.0.1:{port}/ | Health: http://127.0.0.1:{port}/api/health (Ctrl+C to stop)")
            httpd.serve_forever()
    except OSError as exc:
        raise RuntimeError(f"Cannot bind portal to port {port} ({exc}). Stop any existing process on :{port} or re-run with `--port {port + 1}`.") from exc
