"""
Deterministic UI, Accessibility & Developer Ergonomics Surface Auditor.

Evaluates generated local server portals, interactive HTML reports, and static docs/site
landing pages across 8 concrete UX/A11y/DX dimensions without requiring headless browsers.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List


_CHECKS = [
    ("semantic-landmarks", "Semantic Landmarks (<header>, <nav>, <main>, <section>)", lambda h: all(tag in h for tag in ("<header", "<nav", "<main", "<section"))),
    ("aria-and-roles", "ARIA Attributes (aria-label / role=)", lambda h: ("aria-label=" in h or "aria-labelledby=" in h) and "role=" in h),
    ("responsive-viewport", "Responsive Mobile Viewport Meta", lambda h: 'name="viewport"' in h and "@media" in h or ('name="viewport"' in h and "auto-fit" in h)),
    ("theme-toggle", "Accessible Dark / Light Theme Switcher", lambda h: "toggleTheme" in h or "data-theme" in h),
    ("focus-visible", "Keyboard Focus-Visible Accessibility Ring", lambda h: ":focus-visible" in h),
    ("interactive-filter", "Interactive Client Search / Filter Controls", lambda h: "<input" in h and ("oninput" in h or "addEventListener" in h)),
    ("print-stylesheet", "Print-to-PDF Friendly Layout (@media print)", lambda h: "@media print" in h),
    ("accessible-svg", "Inline Accessible Data Visualizations (<svg role/aria>)", lambda h: bool(re.search(r"<svg\b[^>]*(?:role=|aria-label=)", h, re.IGNORECASE))),
]


def audit_ui_surface_quality(html_text: str, surface_name: str = "ui-surface") -> Dict[str, Any]:
    """Scores an HTML interface across 8 deterministic UX, accessibility, and DX checks (0-10)."""
    low = html_text or ""
    passed: List[Dict[str, Any]] = []
    improvements: List[str] = []
    for cid, label, fn in _CHECKS:
        ok = bool(fn(low))
        passed.append({"id": cid, "label": label, "passed": ok})
        if not ok:
            improvements.append(f"Add {label} to `{surface_name}`.")
    ok_cnt = sum(1 for c in passed if c["passed"])
    score = round(2.0 + (ok_cnt / len(_CHECKS)) * 8.0, 2)
    grade = "A+" if score >= 9.5 else "A" if score >= 8.5 else "B" if score >= 7.0 else "C"
    return {
        "surface": surface_name,
        "score": score,
        "grade": grade,
        "passedChecks": ok_cnt,
        "totalChecks": len(_CHECKS),
        "checks": passed,
        "improvements": improvements,
    }


_COMMAND_CENTER_CHECKS = [
    ("app-shell-landmarks", "Command Center App Shell (<aside>, <header>, <nav>, <main>)", lambda h: all(t in h for t in ("<aside", "<header", "<nav", "<main"))),
    ("aria-dialogs", "ARIA Dialog & Region Landmarks (role='dialog' / aria-modal)", lambda h: 'role="dialog"' in h and 'aria-modal="true"' in h),
    ("command-palette", "Keyboard Command Palette (Ctrl+K / cmd-palette)", lambda h: "cmd-palette" in h and ("Ctrl+K" in h or "ctrlKey" in h)),
    ("inspector-drawer", "Slide-Over Detail Inspector Drawer (inspector-drawer)", lambda h: "inspector-drawer" in h),
    ("tabular-telemetry", "Tabular Monospace Numerals (tabular-nums)", lambda h: "tabular-nums" in h),
    ("dual-theme-tokens", "Obsidian Dark & Light Theme Tokens (toggleTheme)", lambda h: 'data-theme="dark"' in h and "data-theme='light'" in h.replace('"', "'") and "toggleTheme" in h),
    ("focus-visible-ring", "Keyboard Focus-Visible Ring (:focus-visible)", lambda h: ":focus-visible" in h),
    ("live-filter-sort", "Live Search, Status Filter & Sort Controls", lambda h: "<input" in h and "filterCards" in h and "sortCards" in h),
    ("live-devops-apis", "Live DevOps Operational API Controls (/api/rescore, /api/pr-gate, /api/sync-plan)", lambda h: all(ep in h for ep in ("/api/rescore", "/api/pr-gate", "/api/sync-plan"))),
    ("accessible-svgs", "Accessible Inline SVG Telemetry Charts (<svg role/aria>)", lambda h: bool(re.search(r"<svg\b[^>]*(?:role=|aria-label=)", h, re.I))),
    ("responsive-and-print", "Responsive Mobile Breakpoint & Print-to-PDF (@media print)", lambda h: "@media" in h and "@media print" in h),
    ("zero-cdn-integrity", "100% Zero-CDN Offline Integrity", lambda h: not re.search(r"<(?:script|link)\b[^>]+https?://", h, re.I)),
]


def audit_command_center_surface(html_text: str, surface_name: str = "command-center-portal") -> Dict[str, Any]:
    """Scores the dedicated Portal Command Center UI across 12 UX, DevOps & Craft criteria (0-10)."""
    text = html_text or ""
    checks: List[Dict[str, Any]] = []
    improvements: List[str] = []
    for cid, label, fn in _COMMAND_CENTER_CHECKS:
        ok = bool(fn(text))
        checks.append({"id": cid, "label": label, "passed": ok})
        if not ok:
            improvements.append(f"Add {label} to `{surface_name}`.")
    ok_cnt = sum(1 for c in checks if c["passed"])
    score = round(2.0 + (ok_cnt / len(_COMMAND_CENTER_CHECKS)) * 8.0, 2)
    grade = "A+" if score >= 9.5 else "A" if score >= 8.5 else "B" if score >= 7.0 else "C"
    return {
        "surface": surface_name,
        "score": score,
        "grade": grade,
        "passedChecks": ok_cnt,
        "totalChecks": len(_COMMAND_CENTER_CHECKS),
        "checks": checks,
        "improvements": improvements,
    }
