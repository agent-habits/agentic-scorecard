"""
Agentic Scorecard SVG Posture Badge Exporter & Interactive CDP UI Click-Through Orchestrator.

Pure Python 3.9+ stdlib module:
  - Generates branded `Agentic Scorecard` SVG posture badges calibrated to a repository's latest score & tier.
  - Orchestrates headless Chromium/Edge interactive click-through UX scoring (`src/scripts/ui_clickthrough_audit.mjs`)
    against a live or ephemeral `create_portal_server` instance.
"""

from __future__ import annotations

import html
import json
import subprocess
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from .feedback_report import generate_target_repo_feedback_report
from .portfolio_portal import create_portal_server


def render_repo_scoring_badge_svg(repo_name: str, score: float, tier: str = "B", passed: bool = True) -> str:
    """Renders a crisp, standalone Obsidian + Precision Teal SVG posture badge for `repo_name`."""
    accent = "#3fb950" if passed and score >= 7.0 else "#d29922" if score >= 6.0 else "#f85149"
    right_txt = f"{score:.2f}/10 ({tier})"
    lbl = f"Agentic Scorecard: {repo_name} {right_txt}"
    w_left, w_right = 144, max(96, len(right_txt) * 7 + 18)
    total_w = w_left + w_right
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="24" viewBox="0 0 {total_w} 24" role="img" aria-label="{html.escape(lbl, quote=True)}">'
        f'<rect width="{total_w}" height="24" rx="5" fill="#0f1318" stroke="#222933" stroke-width="1"/>'
        f'<path d="M{w_left} 0 H{total_w - 5} a5 5 0 0 1 5 5 v14 a5 5 0 0 1 -5 5 H{w_left} Z" fill="#151a22"/>'
        f'<polygon points="12,4 19,8 19,16 12,20 5,16 5,8" fill="#090b0e" stroke="#2dd4bf" stroke-width="1.3"/>'
        f'<line x1="12" y1="12" x2="16" y2="8" stroke="#3fb950" stroke-width="1.6" stroke-linecap="round"/>'
        f'<text x="26" y="15.5" fill="#e6edf3" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600">Agentic Scorecard</text>'
        f'<text x="{w_left + w_right / 2:.1f}" y="15.5" text-anchor="middle" fill="{accent}" font-family="ui-monospace,monospace" font-size="11" font-weight="700">{html.escape(right_txt)}</text>'
        f"</svg>\n"
    )


def export_repo_scoring_badge(target_dir: str | Path = ".", out_path: str | Path | None = None) -> Dict[str, Any]:
    """Exports a branded `Agentic Scorecard` SVG posture badge for `target_dir`."""
    root = Path(target_dir).resolve()
    cached = root / ".repo-scoring" / "reports" / f"{root.name}-feedback-report.json"
    dossier: Dict[str, Any]
    if cached.is_file():
        dossier = json.loads(cached.read_text(encoding="utf-8"))
    else:
        dossier = generate_target_repo_feedback_report(root, save_to_db=False, include_ops_live=False)
    cs = (dossier.get("comprehensiveReport") or {}).get("summary") or {}
    score = float(cs.get("finalScore") or 0.0)
    tier = str(cs.get("tier") or "C")
    passed = bool(cs.get("gatekeepersPassed"))
    svg = render_repo_scoring_badge_svg(root.name, score, tier=tier, passed=passed)
    dest = Path(out_path).resolve() if out_path else (root / ".repo-scoring" / "reports" / f"{root.name}-badge.svg").resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(svg, encoding="utf-8")
    return {"repoName": root.name, "score": score, "tier": tier, "gatekeepersPassed": passed, "badgePath": str(dest).replace("\\", "/")}


def run_interactive_ui_clickthrough_audit(
    repo_paths: Optional[List[str | Path]] = None,
    *,
    portal_url: Optional[str] = None,
    out_dir: str | Path | None = None,
    timeout_sec: int = 90,
) -> Dict[str, Any]:
    """Runs headless Chrome/Edge CDP interactive click-through UX audit across Portal, Report, and Docs Site."""
    script = Path(__file__).resolve().parents[3] / "src/scripts" / "ui_clickthrough_audit.mjs"
    httpd = None
    th = None
    url = portal_url
    try:
        if not url:
            paths = [Path(p).resolve() for p in (repo_paths or [Path(".").resolve()])]
            httpd = create_portal_server(paths, port=0, portal_mode="legacy")
            url = f"http://127.0.0.1:{httpd.server_address[1]}/"
            th = threading.Thread(target=httpd.serve_forever, daemon=True)
            th.start()
        cmd = ["node", str(script), url]
        if out_dir:
            cmd.append(str(Path(out_dir).resolve()))
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_sec, check=False)
        if not proc.stdout.strip():
            raise RuntimeError(f"Interactive UI audit produced no output (rc={proc.returncode}): {proc.stderr.strip()}")
        return json.loads(proc.stdout)
    finally:
        if httpd is not None:
            httpd.shutdown()
            httpd.server_close()
        if th is not None:
            th.join(timeout=5)
