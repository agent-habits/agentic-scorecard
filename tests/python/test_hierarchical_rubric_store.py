"""Tests for Hierarchical Rubric Directories & Lazy Memory-Managed RubricStore."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import RubricStore, compile_rubrics_from_source, compute_canonical_rubric_fingerprint  # noqa: E402


class TestHierarchicalRubricStore(unittest.TestCase):
    def test_01_hierarchical_rubric_files_are_compact_and_complete(self) -> None:
        self.assertFalse((ROOT_DIR / "rubrics" / "presets").exists(), "Monolithic rubrics/presets/ must be removed")
        self.assertFalse((ROOT_DIR / "rubrics" / "source" / "disciplines").exists(), "Large source MD slabs must be removed")
        reg = RubricStore(ROOT_DIR).registry()
        self.assertEqual(reg["disciplineCount"], 30)
        self.assertEqual(reg["totalCriteriaCount"], 217)

        all_files = list((ROOT_DIR / "rubrics" / "disciplines").rglob("*.md")) + list((ROOT_DIR / "rubrics" / "disciplines").rglob("*.yaml"))
        self.assertGreaterEqual(len(all_files), 140)
        self.assertEqual(len(list((ROOT_DIR / "rubrics" / "disciplines").rglob("*.json"))), 0, "Rubric shards must be Markdown or YAML, not JSON")
        for fp in all_files:
            lines = len(fp.read_text(encoding="utf-8").splitlines())
            self.assertLessEqual(lines, 260, f"Rubric shard too long ({lines} lines): {fp}")

    def test_02_agent_habits_has_all_seven_domains_with_track_separation(self) -> None:
        store = RubricStore(ROOT_DIR)
        ah = store.load_discipline("agent-habits", tier="full-catalog")
        self.assertEqual(len(ah["domains"]), 7)
        dom_ids = [d["id"] for d in ah["domains"]]
        self.assertIn("habits.h1-clearly-bounded-role", dom_ids)
        self.assertIn("habits.h5-optimizes-for-system-outcomes", dom_ids)
        self.assertIn("habits.h7-visible-accountability", dom_ids)
        sources = {cr["evidenceSource"] for d in ah["domains"] for cat in d["categories"] for cr in cat["criteria"]}
        self.assertEqual(sources, {"internal-repo", "external-operational"})

    def test_03_lazy_lru_eviction_and_disk_cache_reuse(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = RubricStore(ROOT_DIR, max_cached_disciplines=2, cache_dir=tmp)
            for did in ("engineering-design", "quality", "reliability"):
                loaded = store.load_discipline(did, tier="standard")
                self.assertTrue(loaded["domains"])
            self.assertEqual(store.stats["evictions"], 1)
            self.assertLessEqual(len(store.cached_discipline_ids()), 2)

            with store.discipline_scope("security-compliance", tier="comprehensive") as sc:
                self.assertEqual(sc["id"], "security-compliance")
            self.assertNotIn("security-compliance", store.cached_discipline_ids())

            p1 = store.load_tier_pack("comprehensive", use_disk_cache=True)
            p2 = store.load_tier_pack("comprehensive", use_disk_cache=True)
            self.assertEqual(store.stats["diskCacheHits"], 1)
            self.assertEqual(compute_canonical_rubric_fingerprint(p1), compute_canonical_rubric_fingerprint(p2))
            self.assertEqual(len(compile_rubrics_from_source(ROOT_DIR, write_presets=False)["fullCatalogPack"]["disciplines"]), 30)

    def test_04_yaml_extension_manifest_merging(self) -> None:
        ext = ROOT_DIR / "examples" / "custom-rubric-extension" / "extension.manifest.yaml"
        compiled = compile_rubrics_from_source(ROOT_DIR, extension_paths=[ext], write_presets=False)
        eng = next(d for d in compiled["fullCatalogPack"]["disciplines"] if d["id"] == "engineering-design")
        all_cids = {cr["id"] for dm in eng["domains"] for cat in dm["categories"] for cr in cat["criteria"]}
        self.assertIn("eng.ext.custom-manifest-check", all_cids)


if __name__ == "__main__":
    unittest.main()
