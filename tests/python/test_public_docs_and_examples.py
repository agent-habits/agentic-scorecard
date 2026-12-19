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
        site_html = (ROOT_DIR / "docs" / "site" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn(".toLowerCase.", site_html)
        self.assertNotIn(".toLowerCase)", site_html)
        self.assertIn(".toLowerCase()", site_html)
        self.assertNotIn("( &amp;)", site_html)
        self.assertIn("../assets/brand/agentic-scorecard-mark.svg", site_html)
        self.assertIn("../assets/badges/practices-agent-habits.svg", site_html)
        self.assertIn("#fcfcfa", site_html)
        self.assertIn("#8a1c2e", site_html)
        self.assertIn("Source Serif 4", site_html)
        self.assertNotIn("Self-Scored across", site_html)
        for shot in ("portal-dark.png", "portal-rubrics.png", "report-tab1.png"):
            self.assertIn(f"../assets/screenshots/{shot}", site_html)
        self.assertTrue((ROOT_DIR / "docs" / "assets" / "brand" / "agentic-scorecard-mark.svg").is_file())
        self.assertTrue((ROOT_DIR / "docs" / "assets" / "badges" / "practices-agent-habits.svg").is_file())
        for title in (
            "Clearly Bounded Role", "Embedded in Workflows", "Explicit Constraints",
            "Defers Irreversibility", "Optimizes for System Outcomes",
            "Progress Through Structure", "Visible Accountability",
        ):
            self.assertIn(title, site_html)
        self.assertIn("EXTERNAL / OPERATIONAL", site_html)

    def test_04_zero_broken_relative_markdown_links(self) -> None:
        fence = "`" * 3
        link_re = re.compile(r"\[[^\]]*\]\(([^)#\s]+)")
        broken: list[str] = []
        for p in sorted(ROOT_DIR.rglob("*.md")):
            rel = str(p.relative_to(ROOT_DIR)).replace("\\", "/")
            if rel.startswith((".git/", ".repo-scoring/", "private/", "node_modules/", "docs/site/downloads/")):
                continue
            txt = re.sub(fence + r"[\s\S]*?" + fence, "", p.read_text(encoding="utf-8", errors="ignore"))
            for m in link_re.finditer(txt):
                href = m.group(1).strip()
                if href.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if not (p.parent / href).resolve().exists():
                    broken.append(f"{rel} -> {href}")
        self.assertEqual(broken, [], f"Broken relative Markdown links: {broken}")


if __name__ == "__main__":
    unittest.main()
