""" verification for universal agent skill, BYO-LLM presets, and Docker Compose bundle."""

from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import install_plugin_to_repo  # noqa: E402


class UniversalSkillAndByoLlmTests(unittest.TestCase):
    """Verifies synchronized SKILL.md docs, BYO-LLM .env presets, Docker runtime & plugin install."""

    def test_01_skill_guides_exist_without_duplication(self) -> None:
        agents_skill = ROOT_DIR / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md"
        self.assertTrue(agents_skill.exists())
        self.assertFalse((ROOT_DIR / "skills").exists(), "Duplicate root skills/ folder should not exist")
        text_a = agents_skill.read_text(encoding="utf-8")
        for token in (
            "lite",
            "standard",
            "comprehensive",
            "full-catalog",
            "--install-plugin",
            "--export-bundle",
            "npx",
            "pipx",
            "LM Studio",
            "openai-compatible",
            "anthropic",
            "gemini",
            "bundled-llm",
            "byo-host",
            "--serve",
        ):
            self.assertIn(token, text_a)

    def test_02_env_example_and_docker_docs_cover_byo_and_bundled_profiles_without_secrets(self) -> None:
        env_text = (ROOT_DIR / ".env.example").read_text(encoding="utf-8")
        for token in ("ollama-local", "openai-compatible", "1234", "anthropic", "gemini", "PORTAL_PORT"):
            self.assertIn(token, env_text)
        # Ensure zero accidental real credential prefixes in .env.example
        for secret_pat in (r"sk-[A-Za-z0-9]{16,}", r"AIza[A-Za-z0-9_-]{20,}", r"ghp_[A-Za-z0-9]{20,}"):
            self.assertIsNone(re.search(secret_pat, env_text), f"Unexpected token match: {secret_pat}")

        docker_readme = (ROOT_DIR / "docker" / "README.md").read_text(encoding="utf-8")
        self.assertIn("bundled-llm", docker_readme)
        self.assertIn("byo-host", docker_readme)
        self.assertIn("LM Studio", docker_readme)
        compose = (ROOT_DIR / "docker" / "docker-compose.yml").read_text(encoding="utf-8")
        self.assertIn("bundled-llm", compose)
        self.assertIn("scoring-service", compose)

    def test_03_install_plugin_kit_isolated_smoke_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = install_plugin_to_repo(tmp)
            self.assertGreater(res.get("installedFilesCount", 0), 0)
            self.assertTrue((Path(tmp) / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md").exists())
            self.assertTrue((Path(tmp) / ".agents" / "plugins" / "agentic-scorecard" / "plugin.json").exists())
            self.assertTrue((Path(tmp) / ".env.agentic-scorecard.example").exists())


if __name__ == "__main__":
    unittest.main()
