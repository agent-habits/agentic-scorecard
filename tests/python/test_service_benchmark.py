"""Unit Tests for Local Service Architecture Benchmark Spike."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import render_service_benchmark_markdown, run_service_architecture_benchmark  # noqa: E402


class TestServiceBenchmark(unittest.TestCase):
    def test_01_benchmark_option_a_b_c_and_platform_tradeoffs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "bench-demo"
            (repo / "src").mkdir(parents=True)
            (repo / "docs").mkdir(parents=True)
            (repo / "README.md").write_text("# Bench Demo\n\nOverview.\n", encoding="utf-8")
            for idx in range(6):
                (repo / "src" / f"mod_{idx}.py").write_text(
                    f'"""Module {idx}."""\ndef fn_{idx}(x: int) -> int:\n    return x + {idx}\n',
                    encoding="utf-8",
                )

            rep = run_service_architecture_benchmark(repo, include_docker_probe=False)
            opt_b = rep["optionBHostDirect"]
            opt_a = rep["optionAHttpUpload"]
            opt_c = rep["optionCHybridRoMount"]

            self.assertEqual(opt_b["transferBytes"], 0)
            self.assertGreaterEqual(opt_b["filesScanned"], 7)
            self.assertGreater(opt_a["coldPayloadBytes"], 0)
            self.assertGreater(opt_a["compressedPayloadBytes"], 0)
            self.assertLess(opt_a["warmDeltaBytes"], opt_a["coldPayloadBytes"])
            self.assertGreater(opt_c["metadataTransferBytes"], 0)
            self.assertEqual(rep["recommendation"]["recommendedOption"], "option-c-hybrid-compose-ro-mount")

            tradeoffs = rep["platformTradeoffs"]
            for key in ("linux-native", "windows-wsl2", "macos-apple-silicon"):
                self.assertIn(key, tradeoffs)
            self.assertIn("Metal", tradeoffs["macos-apple-silicon"]["gpuAcceleration"])
            self.assertIn("WSL2", tradeoffs["windows-wsl2"]["bindMountIo"])

            md = render_service_benchmark_markdown(rep)
            self.assertIn("Option A", md)
            self.assertIn("Option B", md)
            self.assertIn("Option C", md)
            self.assertIn("macOS Apple Silicon", md)
            self.assertNotIn(str(tmp), md)


if __name__ == "__main__":
    unittest.main()
