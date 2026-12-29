"""Honest evidence-based auditor for the built `src/portal/dist/` SPA and QA artifacts."""

from __future__ import annotations

import gzip
import json
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional


def audit_dist_bundle_and_cdn(root: Path, css_var_auditor: Callable[[str], Dict[str, Any]]) -> Dict[str, Any]:
    """Checks committed `src/portal/dist/` manifest, gzip bundle budgets, CDN purity & CSS variables."""
    dist_dir = root / "src" / "portal" / "dist"
    idx = dist_dir / "index.html"
    manifest = dist_dir / ".vite" / "manifest.json"
    js_gz = css_gz = fonts_raw = 0
    cdn_hits: List[str] = []
    css_parts: List[str] = []
    if dist_dir.is_dir():
        for fp in dist_dir.rglob("*"):
            if not fp.is_file():
                continue
            raw = fp.read_bytes()
            rel = fp.relative_to(dist_dir).as_posix()
            if fp.suffix == ".js":
                js_gz += len(gzip.compress(raw))
                if re.search(r"https?://(?:fonts\.googleapis|cdn\.jsdelivr|unpkg\.com|cdnjs\.cloudflare)", raw.decode("utf-8", errors="ignore"), re.I):
                    cdn_hits.append(rel)
            elif fp.suffix == ".css":
                css_gz += len(gzip.compress(raw))
                txt = raw.decode("utf-8", errors="ignore")
                css_parts.append(txt)
                if re.search(r"https?://", txt, re.I):
                    cdn_hits.append(rel)
            elif fp.suffix == ".html":
                if re.search(r"""(?:src|href)\s*=\s*["']https?://""", raw.decode("utf-8", errors="ignore"), re.I):
                    cdn_hits.append(rel)
            elif fp.suffix == ".woff2":
                fonts_raw += len(raw)
    css_audit = css_var_auditor("\n".join(css_parts))
    return {
        "distPresent": idx.is_file() and idx.stat().st_size > 100 and manifest.is_file(),
        "jsGzipBytes": js_gz,
        "cssGzipBytes": css_gz,
        "fontsBytes": fonts_raw,
        "budgetOk": (js_gz > 0) and (js_gz <= 120 * 1024) and (css_gz <= 30 * 1024) and (fonts_raw <= 250 * 1024),
        "cdnHits": cdn_hits,
        "cssAudit": css_audit,
    }


def find_self_score_badges(root: Path) -> List[str]:
    """Detects prohibited self-awarded UX badges inside `src/portal/app/src/`."""
    app_src = root / "src" / "portal" / "app" / "src"
    hits: List[str] = []
    pat = re.compile(r"\b(?:Grade\s*A\+|10/10\s*UX|UX\s*Self-Score|self-awarded)\b", re.I)
    if app_src.is_dir():
        for fp in app_src.rglob("*.tsx"):
            if pat.search(fp.read_text(encoding="utf-8", errors="ignore")):
                hits.append(fp.relative_to(root).as_posix())
    return sorted(hits)


def load_portal_qa_evidence(root: Path) -> Optional[Dict[str, Any]]:
    """Loads CI/local Playwright & axe QA summary JSON when present."""
    for rel in (".repo-scoring/portal-qa.json", "src/portal/app/test-results/portal-qa.json"):
        fp = root / rel
        if fp.is_file():
            try:
                data = json.loads(fp.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return data
            except (OSError, ValueError):
                return None
    return None
