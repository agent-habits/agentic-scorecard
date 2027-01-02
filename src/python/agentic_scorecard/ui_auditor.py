"""
Deterministic UI, Accessibility & Developer Ergonomics Surface Auditor.

Evaluates generated local server portals, interactive HTML reports, and static docs/site
landing pages across 8 concrete UX/A11y/DX dimensions without requiring headless browsers.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional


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


_LOCAL_REF_RE = re.compile(r"""(?:src|href)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)


def _find_missing_local_assets(html_text: str, site_dir: Optional[Path]) -> List[str]:
    if not site_dir:
        return []
    missing: List[str] = []
    seen = set()
    for match in _LOCAL_REF_RE.finditer(html_text or ""):
        raw = match.group(1).strip()
        if not raw or raw.startswith(("http://", "https://", "#", "mailto:", "data:", "javascript:", "//")):
            continue
        rel = raw.split("#", 1)[0].split("?", 1)[0].strip()
        if not rel or rel in seen:
            continue
        seen.add(rel)
        if not (site_dir / rel).resolve().exists():
            missing.append(rel)
    return sorted(missing)


_DOCS_SITE_CHECKS = [
    ("semantic-landmarks", "Semantic Landmarks (<header>, <nav>, <main>, <section>, <footer>)", lambda h: all(t in h for t in ("<header", "<nav", "<main", "<section", "<footer"))),
    ("skip-and-focus", "Skip Link, :focus-visible & prefers-reduced-motion", lambda h: ("skip-link" in h or "#main-content" in h) and ":focus-visible" in h and "prefers-reduced-motion" in h),
    ("aria-semantics", "ARIA Labels, Roles & Expanded State", lambda h: ("aria-label=" in h or "aria-labelledby=" in h) and "role=" in h and "aria-expanded=" in h),
    ("responsive-mobile-nav", "Responsive Viewport, @media & Mobile Navigation", lambda h: 'name="viewport"' in h and "@media" in h and ("mobile-nav" in h or "mobile-menu-toggle" in h)),
    ("dual-theme-and-color", "Dual Light/Dark Theme Toggle & theme-color Meta", lambda h: "data-theme" in h and 'name="theme-color"' in h and ("theme-toggle" in h or "toggleTheme" in h)),
    ("seo-and-social-meta", "SEO Description, Canonical & OpenGraph/Twitter Cards", lambda h: all(t in h for t in ('name="description"', 'rel="canonical"', 'property="og:title"', 'property="og:image"', 'name="twitter:card"'))),
    ("print-stylesheet", "Print-to-PDF Friendly Layout (@media print)", lambda h: "@media print" in h),
    ("zero-cdn-fonts", "Zero External Google Fonts CDN References", lambda h: "fonts.googleapis.com" not in h and "fonts.gstatic.com" not in h),
    ("editorial-visuals", "Accessible Inline SVG Visuals, <figure> & <figcaption>", lambda h: bool(re.search(r"<svg\b[^>]*(?:role=|aria-label=)", h, re.I)) and "<figure" in h and "<figcaption" in h),
    ("interactive-discovery", "Interactive Discovery (Tabs/Search, Copy Buttons & Multi-Page Links)", lambda h: (("<input" in h and ("oninput" in h or "addEventListener" in h)) or ('role="tab"' in h and "rubrics.html" in h) or ("rubrics.html" in h and "ways-to-use.html" in h and ("<dialog" in h or "lightbox" in h))) and "copy-btn" in h and ("<details" in h or "ways-to-use.html" in h)),
    ("showcase-plates-and-viewer", "Alt-Tagged Showcase Images & Lightbox Viewer (<dialog>)", lambda h: "<img" in h and "alt=" in h and ("<dialog" in h or "lightbox" in h)),
]


def audit_static_docs_site_surface(
    html_text: str,
    surface_name: str = "docs/site/index.html",
    site_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Scores a static GitHub Pages docs page across UX, SEO, A11y, fonts & asset checks (0-10)."""
    text = html_text or ""
    norm = surface_name.replace("\\", "/")
    is_root_home = norm.endswith("index.html")
    checks: List[Dict[str, Any]] = []
    improvements: List[str] = []
    for cid, label, fn in _DOCS_SITE_CHECKS:
        if not is_root_home and cid in ("editorial-visuals", "interactive-discovery", "showcase-plates-and-viewer"):
            continue
        ok = bool(fn(text))
        checks.append({"id": cid, "label": label, "passed": ok})
        if not ok:
            improvements.append(f"Add {label} to `{surface_name}`.")
    missing_assets = _find_missing_local_assets(text, site_dir)
    checks.append({"id": "local-asset-integrity", "label": "Local Relative Asset & Download Integrity", "passed": not missing_assets})
    if missing_assets:
        improvements.append(f"Fix missing local asset references in `{surface_name}`: {', '.join(missing_assets[:6])}.")
    hygiene_ok = ("Self-Scored across" not in text) and ("(`agent-habits.github.io`)" not in text) and ("MIT" in text)
    checks.append({"id": "docs-site-hygiene", "label": "Docs-Site Hygiene (No Self-Score Dump, Clean Prose, License)", "passed": hygiene_ok})
    if not hygiene_ok:
        improvements.append(f"Remove self-score dumps or raw markdown backticks and retain MIT license attribution in `{surface_name}`.")
    ok_cnt = sum(1 for c in checks if c["passed"])
    score = round(2.0 + (ok_cnt / len(checks)) * 8.0, 2)
    grade = "A+" if score >= 9.5 else "A" if score >= 8.5 else "B" if score >= 7.0 else "C"
    return {"surface": surface_name, "score": score, "grade": grade, "passedChecks": ok_cnt, "totalChecks": len(checks), "checks": checks, "missingAssets": missing_assets, "improvements": improvements}


_SLOP_PHRASES = (
    "delve", "leverage", "seamless", "robust", "unlock", "tapestry", "beacon",
    "game-changer", "supercharge", "cutting-edge", "revolutionize",
    "it's not just", "stands as a testament", "in today's fast-paced", "serves as a catalyst",
)
_VAGUE_AUTHORITY = ("industry experts argue", "studies show", "many experts believe")
_MECHANISM_VERBS = ("scans", "reads", "checks", "scores", "blocks", "compares", "outputs", "runs")
_HERO_LEAD_RE = re.compile(r"""<p\b[^>]*class=["'][^"']*title-lead[^"']*["'][^>]*>(.*?)</p>""", re.I | re.S)


def _visible_prose(raw: str) -> str:
    cleaned = re.sub(r"""<(style|script|pre)\b[^>]*>.*?</\1>""", " ", raw or "", flags=re.I | re.S)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def audit_copywriting_clarity(
    text: str,
    surface_name: str = "docs/site/index.html",
    has_style_rule: bool = False,
) -> Dict[str, Any]:
    """Audits prose for AI-slop lexicon, concise hero tagline, plain-language mechanism & style rule (0-10)."""
    raw = text or ""
    prose = _visible_prose(raw)
    low = prose.lower()
    slop_hits = [p for p in _SLOP_PHRASES if re.search(rf"\b{re.escape(p)}\b", low)]
    auth_hits = [p for p in _VAGUE_AUTHORITY if p in low]
    hero_m = _HERO_LEAD_RE.search(raw)
    hero_text = _visible_prose(hero_m.group(1)) if hero_m else ""
    hero_words = len(hero_text.split()) if hero_text else 0
    hero_ok = (not hero_text) or hero_words <= 42
    tagline_ok = ("zero-dependency governance and scoring framework" not in hero_text.lower()) and (hero_text.count(",") < 4)
    mech_ok = sum(1 for v in _MECHANISM_VERBS if re.search(rf"\b{v}\b", low)) >= 2

    checks = [
        {"id": "zero-ai-slop-lexicon", "label": "Zero Banned AI-Slop Vocabulary", "passed": not slop_hits},
        {"id": "concise-hero-lead", "label": "Concise Hero Lead (<= 42 words)", "passed": hero_ok},
        {"id": "concrete-mechanism", "label": "Plain-Language Action Mechanism Verbs", "passed": mech_ok},
        {"id": "zero-vague-authority", "label": "Zero Phantom-Authority Claims", "passed": not auth_hits},
        {"id": "style-rule-codified", "label": "Codified Editorial & Anti-Slop Rule", "passed": bool(has_style_rule)},
        {"id": "zero-feature-list-tagline", "label": "No Cluttered Feature-List Tagline", "passed": tagline_ok},
    ]
    improvements: List[str] = []
    if slop_hits:
        improvements.append(f"Remove banned AI-slop terms in `{surface_name}`: {', '.join(slop_hits[:6])}.")
    if not hero_ok:
        improvements.append(f"Tighten hero tagline in `{surface_name}` ({hero_words} words > 42 limit).")
    if not mech_ok:
        improvements.append(f"Add concrete plain-language verbs explaining what `{surface_name}` reads, checks, and outputs.")
    if auth_hits:
        improvements.append(f"Replace vague authority claims in `{surface_name}`: {', '.join(auth_hits)}.")
    if not has_style_rule:
        improvements.append("Add `.agents/rules/copywriting-and-anti-slop.md` editorial style rule.")
    if not tagline_ok:
        improvements.append(f"Rewrite comma-stacked feature-list tagline in `{surface_name}` into one clear thesis.")
    ok_cnt = sum(1 for c in checks if c["passed"])
    score = round(2.0 + (ok_cnt / len(checks)) * 8.0, 2)
    grade = "A+" if score >= 9.5 else "A" if score >= 8.5 else "B" if score >= 7.0 else "C"
    return {
        "surface": surface_name, "score": score, "grade": grade,
        "passedChecks": ok_cnt, "totalChecks": len(checks),
        "slopHits": slop_hits, "heroWordCount": hero_words,
        "checks": checks, "improvements": improvements,
    }


_REQUIRED_PORTAL_ASSETS = (
    "src/portal/assets/command-center.css",
    "src/portal/assets/command-center.js",
    "src/portal/assets/command-center-workbench.js",
    "docs/assets/brand/agentic-scorecard-mark.svg",
)
_CSS_VAR_DEF_RE = re.compile(r"(--[a-z0-9-]+)\s*:", re.I)
_CSS_VAR_USE_RE = re.compile(r"var\(\s*(--[a-z0-9-]+)", re.I)


def audit_css_variables(css_text: str) -> Dict[str, Any]:
    """Verifies every `var(--token)` usage in CSS is defined in `:root` / `[data-theme]` blocks."""
    defined = set(_CSS_VAR_DEF_RE.findall(css_text or ""))
    used = set(_CSS_VAR_USE_RE.findall(css_text or ""))
    undefined = sorted(used - defined)
    return {"passed": not undefined, "definedCount": len(defined), "usedCount": len(used), "undefinedVars": undefined}


def audit_portal_assets(repo_root: str | Path) -> Dict[str, Any]:
    """Checks required portal CSS/JS/SVG files exist, are non-empty, and pass CSS token integrity."""
    root = Path(repo_root).resolve()
    missing: List[str] = []
    sizes: Dict[str, int] = {}
    for rel in _REQUIRED_PORTAL_ASSETS:
        fp = root / rel
        sz = fp.stat().st_size if fp.is_file() else 0
        sizes[rel] = sz
        if sz <= 200:
            missing.append(rel)
    css_path = root / "src/portal/assets/command-center.css"
    css_text = css_path.read_text(encoding="utf-8", errors="ignore") if css_path.is_file() else ""
    css_audit = audit_css_variables(css_text)
    return {"passed": (not missing) and css_audit["passed"], "missingAssets": missing, "assetSizes": sizes, "cssAudit": css_audit}


def audit_portal_component(repo_root: str | Path) -> Dict[str, Any]:
    """Scores `src/portal` honestly from real dist build, budget, schema, self-badge & Playwright/axe evidence."""
    from .portal_auditor import audit_dist_bundle_and_cdn, find_self_score_badges, load_portal_qa_evidence

    root = Path(repo_root).resolve()
    assets = audit_portal_assets(root)
    dist = audit_dist_bundle_and_cdn(root, audit_css_variables)
    schema_dir = root / "src" / "portal" / "api-schema"
    schema_count = len(list(schema_dir.glob("*.json"))) if schema_dir.is_dir() else 0
    badge_hits = find_self_score_badges(root)
    qa = load_portal_qa_evidence(root)
    srv_py = root / "src" / "python" / "agentic_scorecard" / "portal_server.py"
    srv_txt = srv_py.read_text(encoding="utf-8", errors="ignore") if srv_py.is_file() else ""
    qa_passed = bool(qa and qa.get("status") == "pass" and int(qa.get("axeSeriousCritical", 1)) == 0)
    checks = [
        ("portal-dist-built", "Built SPA Dist & Vite Manifest Present (`src/portal/dist/`)", dist["distPresent"]),
        ("portal-bundle-budget", "Bundle Budget OK (JS<=120KB gz, CSS<=30KB gz, Fonts<=250KB)", dist["budgetOk"]),
        ("portal-dist-css-tokens", "Zero Undefined CSS Custom Properties in Built Stylesheet", dist["cssAudit"]["passed"]),
        ("portal-zero-cdn", "Zero External CDN References in Built Dist Bundle", not dist["cdnHits"]),
        ("portal-api-schemas", "API v1 Draft 2020-12 JSON Schemas Present (>=8)", schema_count >= 8),
        ("portal-api-v1-health", "Portal Server Exposes `/api/v1` Router & Health Endpoint", "ApiV1Router" in srv_txt and "/api/health" in srv_txt),
        ("portal-no-self-badges", "Zero Self-Awarded UX Badges Inside Portal UI", not badge_hits),
        ("portal-playwright-axe", "Playwright E2E & Axe Evidence (0 Serious/Critical)", qa_passed),
    ]
    rows = [{"id": cid, "label": label, "passed": bool(ok)} for cid, label, ok in checks]
    missing_evidence = [] if qa is not None else ["playwright-axe-report"]
    improvements = [f"Fix portal check `{label}` in `src/portal`." for _, label, ok in checks if not ok]
    if dist["cssAudit"]["undefinedVars"]:
        improvements.append(f"Define or replace undefined CSS variables: {', '.join(dist['cssAudit']['undefinedVars'])}.")
    if badge_hits:
        improvements.append(f"Remove self-awarded UX badges from: {', '.join(badge_hits)}.")
    ok_cnt = sum(1 for r in rows if r["passed"])
    raw_score = 2.0 + (ok_cnt / len(rows)) * 8.0
    if not dist["distPresent"] or not dist["budgetOk"] or not dist["cssAudit"]["passed"]:
        raw_score = min(raw_score, 5.5)
    elif qa is None:
        raw_score = min(raw_score, 8.5)
    score = round(raw_score, 2)
    grade = "A+" if score >= 9.5 else "A" if score >= 8.5 else "B" if score >= 7.0 else "C"
    return {
        "surface": "src/portal", "score": score, "grade": grade, "passedChecks": ok_cnt, "totalChecks": len(rows),
        "undefinedCssVars": dist["cssAudit"]["undefinedVars"], "missingAssets": [] if dist["distPresent"] else ["src/portal/dist/index.html"],
        "missingEvidence": missing_evidence, "apiSchemaCount": schema_count, "cdnHits": dist["cdnHits"],
        "bundleBudget": {"jsGzipBytes": dist["jsGzipBytes"], "cssGzipBytes": dist["cssGzipBytes"], "fontsBytes": dist["fontsBytes"]},
        "assetSizes": assets["assetSizes"], "checks": rows, "improvements": improvements,
    }
