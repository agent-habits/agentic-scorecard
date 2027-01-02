"""Unit tests for `rubric_authoring.py`: serializer, migrator, readability auditor & scaffolder."""
from __future__ import annotations

import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from agentic_scorecard.cli import main as cli_main
from agentic_scorecard.rubric_authoring import (
    audit_rubric_human_readability,
    dump_rubric_markdown,
    migrate_yaml_to_markdown,
    scaffold_criterion_markdown,
)
from agentic_scorecard.rubric_md import lint_rubric_markdown, parse_rubric_markdown, validate_narrative_fields
from agentic_scorecard.yaml_codec import loads_yaml

ROOT_DIR = Path(__file__).resolve().parents[2]


class TestRubricAuthoringAndMigration(unittest.TestCase):
    def test_round_trip_representative_built_in_shards(self) -> None:
        disc_root = ROOT_DIR / "rubrics" / "disciplines"
        samples = [
            "rubrics/disciplines/engineering-design/discipline.yaml",
            "rubrics/disciplines/engineering-design/domains/eng.solid-principles/domain.yaml",
            "rubrics/disciplines/engineering-design/domains/eng.solid-principles/criteria/eng.solid.srp.file-cohesion.yaml",
        ]
        # Resolve any migrated `.md` sample gracefully (or pick remaining `.yaml` shards)
        resolved: list[tuple[str, dict]] = []
        for rel in samples:
            fp_y = ROOT_DIR / rel
            fp_m = fp_y.with_suffix(".md")
            if fp_y.is_file():
                resolved.append((rel, loads_yaml(fp_y.read_text(encoding="utf-8"))))
            elif fp_m.is_file():
                resolved.append((str(fp_m.relative_to(ROOT_DIR)).replace("\\", "/"), parse_rubric_markdown(fp_m.read_text(encoding="utf-8"), source_path=str(fp_m.relative_to(ROOT_DIR)).replace("\\", "/"))))
        ext_hit = next((p for p in sorted(disc_root.rglob("*.yaml")) if "/criteria/" in str(p).replace("\\", "/") and "externalConnector:" in p.read_text(encoding="utf-8", errors="ignore")), None)
        if ext_hit:
            rel_e = str(ext_hit.relative_to(ROOT_DIR)).replace("\\", "/")
            resolved.append((rel_e, loads_yaml(ext_hit.read_text(encoding="utf-8"))))
        rg_blank_hit = next((p for p in sorted(disc_root.rglob("*.yaml")) if "/criteria/" in str(p).replace("\\", "/") and '""' in p.read_text(encoding="utf-8", errors="ignore")), None)
        if rg_blank_hit:
            rel_b = str(rg_blank_hit.relative_to(ROOT_DIR)).replace("\\", "/")
            resolved.append((rel_b, loads_yaml(rg_blank_hit.read_text(encoding="utf-8"))))

        for rel, orig in resolved:
            with self.subTest(file=rel):
                md_text = dump_rubric_markdown(orig)
                rel_md = rel.rsplit(".", 1)[0] + ".md"
                self.assertEqual(lint_rubric_markdown(md_text, rel_md), [])
                parsed = parse_rubric_markdown(md_text, source_path=rel_md)
                for k, v in orig.items():
                    if k in ("sourceDoc", "rankGuide") or v is None:
                        continue
                    self.assertEqual(parsed.get(k), v, msg=f"Field `{k}` mismatch in {rel}")

    def test_full_corpus_dry_run_migration_zero_loss(self) -> None:
        res = migrate_yaml_to_markdown(ROOT_DIR, "--all", apply=False)
        failures = [f for f in res["files"] if not f["verified"]]
        self.assertEqual(res["failedCount"], 0, msg=f"Failed migrations: {failures[:5]}")
        self.assertEqual(res["verifiedCount"], res["totalFiles"])
        self.assertEqual(res["migratedCount"], 0)
        self.assertTrue(res["passed"])

    def test_apply_and_remove_yaml_in_temp_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            dst = troot / "rubrics" / "disciplines" / "engineering-design" / "domains" / "eng.solid-principles" / "criteria" / "eng.solid.sample.yaml"
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(
                "id: eng.solid.sample\ntitle: Sample Check\nweight: 1.0\ntiers:\n  - lite\n"
                "evidenceSource: internal-repo\nprobeId: \"probe:sample\"\n"
                "slotAnchors:\n  low: Low\n  msp: MSP\n  benchmark: Bench\n  high: High\n  aaa: AAA\n"
                "improvementPlaybook:\n  - Step 1\n  - Step 2\n"
                "industryStandards:\n  - Std 1\n  - Std 2\n",
                encoding="utf-8", newline="\n",
            )

            res = migrate_yaml_to_markdown(troot, "--all", apply=True, remove_yaml=True)
            self.assertTrue(res["passed"])
            self.assertEqual(res["migratedCount"], 1)
            self.assertEqual(res["removedYamlCount"], 1)
            self.assertFalse(dst.exists())
            md_path = dst.with_suffix(".md")
            self.assertTrue(md_path.is_file())
            self.assertEqual(lint_rubric_markdown(md_path.read_text(encoding="utf-8"), "test.md"), [])

    def test_human_readability_audit_synthetic_and_real(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            # Complete scaffolded criterion
            sc = scaffold_criterion_markdown(troot, "engineering-design/eng.solid-principles/eng.solid.sample-check", title="Sample Check")
            self.assertTrue(sc["lintPassed"])
            # Incomplete criterion
            bad = troot / "rubrics" / "disciplines" / "engineering-design" / "domains" / "eng.solid-principles" / "criteria" / "eng.solid.bare.yaml"
            bad.write_text("id: eng.solid.bare\ntitle: Bare\nweight: 1.0\ntiers:\n  - lite\n", encoding="utf-8", newline="\n")

            rep = audit_rubric_human_readability(troot)
            self.assertEqual(rep["totalItems"], 2)
            self.assertEqual(rep["markdownItems"], 1)
            self.assertEqual(rep["levels"]["criteria"]["completeCount"], 1)
            self.assertEqual(rep["levels"]["criteria"]["completenessPct"], 50.0)
            self.assertEqual(rep["readabilityScore"], 5.0)
            self.assertEqual(len(rep["missingItems"]), 1)
            self.assertEqual(rep["missingItems"][0]["id"], "eng.solid.bare")

        real = audit_rubric_human_readability(ROOT_DIR)
        self.assertGreater(real["totalItems"], 250)
        self.assertIn("disciplines", real["levels"])
        self.assertIn("domains", real["levels"])
        self.assertIn("criteria", real["levels"])

    def test_scaffold_criterion_passes_all_validators(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            out = scaffold_criterion_markdown(troot, "ux-and-dx/ux.clarity/ux.clarity.example", title="Clarity Example")
            self.assertTrue(out["written"])
            self.assertTrue(out["lintPassed"])
            fp = troot / out["path"]
            raw = fp.read_text(encoding="utf-8")
            self.assertNotIn("\r\n", raw)
            parsed = parse_rubric_markdown(raw, source_path=out["path"])
            self.assertEqual(validate_narrative_fields(parsed, out["path"]), [])
            self.assertEqual(len(parsed.get("perspectives") or []), 3)
            self.assertEqual(len(parsed.get("references") or []), 2)
            with self.assertRaises(FileExistsError):
                scaffold_criterion_markdown(troot, "ux-and-dx/ux.clarity/ux.clarity.example")

    def test_cli_readability_and_migrate_smoke(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["--target", str(ROOT_DIR), "--lint-rubrics", "--human-readability"])
        self.assertEqual(rc, 0)
        payload = json.loads(buf.getvalue())
        self.assertTrue(payload["passed"])
        self.assertIn("humanReadability", payload)

        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            sy = troot / "sample.yaml"
            sy.write_text("id: sample.disc\ntitle: Sample Disc\nweight: 1.0\ntiers:\n  - lite\ndomainIds:\n  - sample.dom\n", encoding="utf-8", newline="\n")
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc2 = cli_main(["--target", str(troot), "--migrate-rubric-md", str(sy)])
            self.assertEqual(rc2, 0)
            mig = json.loads(buf2.getvalue())
            self.assertEqual(mig["mode"], "dry-run")
            self.assertEqual(mig["totalFiles"], 1)
            self.assertTrue(mig["passed"])


if __name__ == "__main__":
    unittest.main()
