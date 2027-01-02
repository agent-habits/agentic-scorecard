"""Automated audit for public docs, wiki chapters, examples, and curated screenshots."""

from pathlib import Path
import re
import unittest

ROOT_DIR = Path(__file__).resolve().parents[2]
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
_LEAK_PATTERNS = (
    re.compile(r"\bsync_to" + r"_public\b"),
    re.compile(r"\bpublic_" + r"export\b"),
    re.compile(r"\bmaintain_" + r"repo\b"),
    re.compile(r"C:/dev/|C:\\\\dev\\\\|C:/Users/|C:\\\\Users\\\\"),
)


class PublicDocsAndExamplesTests(unittest.TestCase):
    """Validates polished public wiki, examples, curated screenshots, and zero private leaks."""

    def test_01_curated_screenshots_exist_with_valid_png_headers(self) -> None:
        shots_dir = ROOT_DIR / "docs" / "assets" / "screenshots"
        expected_shots = (
            "portal-dark.png",
            "portal-light.png",
            "portal-scan-manager.png",
            "portal-rubrics.png",
            "portal-integrations.png",
            "report-tab1.png",
            "report-tab2.png",
            "report-tab3.png",
            "report-tab4.png",
            "report-tab5.png",
            "site-dark.png",
        )
        for name in expected_shots:
            img = shots_dir / name
            self.assertTrue(img.is_file(), f"Missing screenshot: {img}")
            raw = img.read_bytes()
            self.assertTrue(raw.startswith(PNG_MAGIC), f"Invalid PNG signature: {name}")
            self.assertGreater(len(raw), 10240, f"Screenshot looks unexpectedly tiny: {name}")

    def test_02_wiki_and_examples_complete_and_clean(self) -> None:
        expected_rel = [
            "docs/AGENT_HABITS_CROSSLINKS.md",
            "docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md",
            "README.md",
            "docs/assets/README.md",
            "docs/wiki/Home.md",
            "docs/wiki/01-Quickstart-and-Adoption-Guide.md",
            "docs/wiki/02-Four-Level-Hierarchy-and-Disciplines.md",
            "docs/wiki/03-Scoring-Routines-and-PR-Gating.md",
            "docs/wiki/04-Operational-Data-and-Agent-Habits.md",
            "docs/wiki/05-Version-Schemas-and-Migration-Guide.md",
            "docs/wiki/06-Packaging-and-Distribution.md",
            "examples/README.md",
            "examples/SAMPLE_OUTPUTS.md",
            "examples/lightweight-starter/README.md",
            "examples/game-and-interactive-app/README.md",
            "examples/full-product-governance/README.md",
            "examples/custom-rubric-extension/README.md",
        ]
        for rel in expected_rel:
            fpath = ROOT_DIR / rel
            self.assertTrue(fpath.is_file(), f"Missing public doc: {rel}")
            text = fpath.read_text(encoding="utf-8")
            for pat in _LEAK_PATTERNS:
                self.assertIsNone(pat.search(text), f"Private token leaked in {rel}: {pat.pattern}")

        readme = (ROOT_DIR / "README.md").read_text(encoding="utf-8")
        self.assertIn("docs/assets/screenshots/portal-dark.png", readme)
        self.assertIn("docs/assets/screenshots/report-tab1.png", readme)
        ex_readme = (ROOT_DIR / "examples" / "README.md").read_text(encoding="utf-8")
        self.assertIn("custom-rubric-extension/", ex_readme)
        self.assertIn("SAMPLE_OUTPUTS.md", ex_readme)

        self.assertFalse(any("LAUNCH_BLOG" in p.name for p in (ROOT_DIR / "docs").glob("*.md")), "Private launch drafts must stay out of docs/")
        cross = (ROOT_DIR / "docs" / "AGENT_HABITS_CROSSLINKS.md").read_text(encoding="utf-8")
        self.assertIn("agent-habits.github.io", cross)

    def test_03_static_site_no_broken_js_or_assets_and_has_seven_habits(self) -> None:
        import gzip
        import json
        import sys

        sys.path.insert(0, str(ROOT_DIR / "src" / "python"))
        from agentic_scorecard.rubric_store import RubricStore

        site_root = ROOT_DIR / "docs" / "site"
        site_html = (site_root / "index.html").read_text(encoding="utf-8")
        self.assertIn("../assets/brand/agentic-scorecard-mark.svg", site_html)
        self.assertIn("../assets/badges/practices-agent-habits.svg", site_html)
        self.assertIn("#fcfcfa", site_html)
        self.assertIn("#8a1c2e", site_html)
        self.assertIn("Source Serif 4", site_html)
        self.assertNotIn("fonts.googleapis.com", site_html)
        self.assertNotIn("fonts.gstatic.com", site_html)
        self.assertNotIn("Self-Scored across", site_html)
        self.assertNotIn("(`agent-habits.github.io`)", site_html)
        self.assertIn('property="og:title"', site_html)
        self.assertIn('property="og:image"', site_html)
        self.assertIn("skip-link", site_html)
        self.assertIn('id="mobile-nav"', site_html)
        self.assertIn('id="plate-lightbox"', site_html)
        self.assertIn('href="philosophy.html"', site_html)
        self.assertIn('href="habits.html"', site_html)
        self.assertIn('href="ways-to-use.html"', site_html)
        self.assertIn('href="rubrics.html"', site_html)
        self.assertIn('href="agent-quickstart.html"', site_html)
        self.assertIn("IntersectionObserver", site_html)
        self.assertIn('id="badge"', site_html)
        self.assertNotIn("zero-dependency governance and scoring framework", site_html.lower())
        for shot in ("portal-dark.png", "portal-rubrics.png", "portal-scan-manager.png", "report-tab1.png"):
            self.assertIn(f"../assets/screenshots/{shot}", site_html)

        fonts_dir = ROOT_DIR / "docs" / "assets" / "fonts"
        self.assertEqual(len(list(fonts_dir.glob("*.woff2"))), 6)

        badge_svg = (ROOT_DIR / "docs" / "assets" / "badges" / "practices-agent-habits.svg").read_text(encoding="utf-8")
        for token in ("GOVERNED", "#fcfcfa", "#8a1c2e", 'width="270"'):
            self.assertIn(token, badge_svg)

        habits_html = (site_root / "habits.html").read_text(encoding="utf-8")
        for title in (
            "Clearly Bounded Role", "Embedded in Workflows", "Explicit Constraints",
            "Defers Irreversibility", "Optimizes for System Outcomes",
            "Progress Through Structure", "Visible Accountability",
        ):
            self.assertIn(title, habits_html)
        self.assertIn("EXTERNAL / OPERATIONAL", habits_html)

        agents_html = (site_root / "agent-quickstart.html").read_text(encoding="utf-8")
        for token in (
            "agent-quickstart.html", "scorecard.yaml", "--config explain", "--scaffold-criterion",
            ".github/workflows/agentic-scorecard.yml", "Operating Constraints",
            "Defer Irreversibility", "Ask Human Controller First", "--static-only",
            "No LLM out of the box", "opt in",
        ):
            self.assertIn(token, agents_html)

        for rel in (
            "philosophy.html", "habits.html", "ways-to-use.html", "agent-quickstart.html", "rubrics.html",
            "guides/governance-console.html", "guides/cli.html",
            "guides/machine-readable-reports.html", "guides/ci-and-docker.html",
        ):
            p = site_root / rel
            self.assertTrue(p.is_file(), f"Missing page: docs/site/{rel}")
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("IntersectionObserver", txt, f"Scroll-spy leaked onto sub-page: {rel}")
            self.assertNotIn("fonts.googleapis.com", txt, f"Google Fonts CDN leaked into: {rel}")

        store = RubricStore(ROOT_DIR)
        pack = store.load_tier_pack("full-catalog")
        discs = pack["disciplines"]
        live_crits = sum(len(cat["criteria"]) for d in discs for dm in d["domains"] for cat in dm["categories"])
        idx_path = site_root / "rubrics" / "search-index.json"
        raw_idx = idx_path.read_bytes()
        gz_idx = gzip.compress(raw_idx)
        idx_data = json.loads(raw_idx.decode("utf-8"))
        self.assertEqual(len(idx_data), live_crits)
        self.assertLessEqual(len(raw_idx), 45 * 1024, f"search-index.json raw too large: {len(raw_idx)}B")
        self.assertLessEqual(len(gz_idx), 12 * 1024, f"search-index.json gzip too large: {len(gz_idx)}B")

        rubrics_html = (site_root / "rubrics.html").read_text(encoding="utf-8")
        self.assertIn("tier-scale", rubrics_html)
        self.assertIn('id="rubric-global-search"', rubrics_html)
        self.assertIn("rubric_proposal.yml", rubrics_html)
        for d in discs:
            dp = site_root / "rubrics" / f"{d['id']}.html"
            self.assertTrue(dp.is_file(), f"Missing discipline Reading Room: {dp}")
            self.assertNotIn("IntersectionObserver", dp.read_text(encoding="utf-8"))
        ux_html = (site_root / "rubrics" / "user-experience.html").read_text(encoding="utf-8")
        cs_html = (site_root / "rubrics" / "customer-success.html").read_text(encoding="utf-8")
        self.assertIn("ux.vis.public-docs-site-and-brand-fidelity", ux_html)
        self.assertIn("cs.docs.copywriting-and-anti-slop-clarity", cs_html)
        self.assertIn("View Markdown Source on GitHub", ux_html)

    def test_04_zero_broken_relative_markdown_links(self) -> None:
        fence = "`" * 3
        link_re = re.compile(r"\[[^\]]*\]\(([^)#\s]+)")
        broken: list[str] = []
        for p in sorted(ROOT_DIR.rglob("*.md")):
            rel = str(p.relative_to(ROOT_DIR)).replace("\\", "/")
            if rel.startswith((".git/", ".repo-scoring/", ".tmp/", "private/", "node_modules/", "docs/site/downloads/")) or "/node_modules/" in f"/{rel}":
                continue
            txt = re.sub(fence + r"[\s\S]*?" + fence, "", p.read_text(encoding="utf-8", errors="ignore"))
            for m in link_re.finditer(txt):
                href = m.group(1).strip()
                if href.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if not (p.parent / href).resolve().exists():
                    broken.append(f"{rel} -> {href}")
        self.assertEqual(broken, [], f"Broken relative Markdown links: {broken}")

    def test_05_docs_site_scored_as_component_and_rubric_criterion(self) -> None:
        import sys
        sys.path.insert(0, str(ROOT_DIR / "src" / "python"))
        from agentic_scorecard.components import evaluate_components_and_anomalies
        from agentic_scorecard.ui_auditor import audit_copywriting_clarity, audit_static_docs_site_surface

        site_root = ROOT_DIR / "docs" / "site"
        site_path = site_root / "index.html"
        html = site_path.read_text(encoding="utf-8")
        res = audit_static_docs_site_surface(html, "docs/site/index.html", site_dir=site_root)
        self.assertEqual(res["passedChecks"], res["totalChecks"], f"Failed checks: {res['improvements']}")
        self.assertEqual(res["totalChecks"], 13)
        self.assertEqual(res["score"], 10.0)
        self.assertEqual(res["grade"], "A+")

        copy_res = audit_copywriting_clarity(html, "docs/site/index.html", has_style_rule=(ROOT_DIR / ".agents" / "rules" / "copywriting-and-anti-slop.md").is_file())
        self.assertEqual(copy_res["passedChecks"], 6, f"Copywriting issues: {copy_res['improvements']}")
        self.assertEqual(copy_res["slopHits"], [])

        all_pages = sorted(site_root.rglob("*.html"))
        self.assertGreaterEqual(len(all_pages), 31)
        for page in all_pages:
            rel = str(page.relative_to(ROOT_DIR)).replace("\\", "/")
            p_res = audit_static_docs_site_surface(page.read_text(encoding="utf-8"), rel, site_dir=page.parent)
            self.assertEqual(p_res["missingAssets"], [], f"Missing assets in {rel}: {p_res['missingAssets']}")
            self.assertEqual(p_res["passedChecks"], p_res["totalChecks"], f"Failed checks in {rel}: {p_res['improvements']}")
            self.assertEqual(p_res["score"], 10.0, f"Sub-10 score on {rel}")

        bad = audit_static_docs_site_surface(html.replace('property="og:title"', '').replace('portal-dark.png', 'missing-shot.png'), "bad.html", site_dir=site_root)
        self.assertLess(bad["passedChecks"], 10)
        self.assertIn("missing-shot.png", " ".join(bad["missingAssets"]))

        comp_audit = evaluate_components_and_anomalies(ROOT_DIR)
        site_comp = next((c for c in comp_audit["components"] if c["id"] == "docs/site"), None)
        self.assertIsNotNone(site_comp)
        self.assertEqual(site_comp["status"], "HEALTHY")
        self.assertGreaterEqual(site_comp["score"], 8.0)
        oversized_site = [a for a in comp_audit["anomalies"] if a["code"] == "OVERSIZED_COMPONENT_FILE" and a["componentId"] in ("docs/site", "docs")]
        self.assertEqual(oversized_site, [])

    def test_06_cross_platform_scorecard_launcher_and_ps1_wrapper(self) -> None:
        import shutil
        import subprocess
        import sys

        launcher = ROOT_DIR / "scorecard.py"
        self.assertTrue(launcher.is_file(), "Missing root launcher: scorecard.py")
        for args in (
            ["--help"],
            ["docker", "--target", str(ROOT_DIR), "--mode", "byo-host", "--dry-run"],
            ["docker", "--target", str(ROOT_DIR), "--mode", "bundled-llm", "--dry-run"],
        ):
            p = subprocess.run([sys.executable, str(launcher), *args], capture_output=True, text=True, check=False)
            self.assertEqual(p.returncode, 0, f"scorecard.py {args} failed: {p.stderr}")
        if sys.platform == "win32" and shutil.which("powershell"):
            ps1 = ROOT_DIR / "src" / "scripts" / "deploy_local_stack.ps1"
            p = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1), "-Target", str(ROOT_DIR), "-Mode", "bundled-llm", "-DryRun"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(p.returncode, 0, f"deploy_local_stack.ps1 failed: {p.stderr}")


if __name__ == "__main__":
    unittest.main()
