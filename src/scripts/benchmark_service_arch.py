"""CLI runner for Local Service Architecture Benchmark Spike."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR / "src" / "python") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard.service_benchmark import (  # noqa: E402
    render_service_benchmark_markdown,
    run_service_architecture_benchmark,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark Option A (HTTP Upload), Option B (Host CLI), and Option C (Hybrid:ro Mount).")
    parser.add_argument("--target", default=str(ROOT_DIR), help="Target repository directory to benchmark")
    parser.add_argument("--write-doc", action="store_true", help="Write docs/LOCAL_SERVICE_ARCHITECTURE_BENCHMARK.md")
    parser.add_argument("--no-docker-probe", action="store_true", help="Skip invoking `docker version` subprocess")
    parser.add_argument("--json", action="store_true", help="Print full JSON report")
    args = parser.parse_args(argv)

    rep = run_service_architecture_benchmark(args.target, include_docker_probe=not args.no_docker_probe)
    if args.write_doc:
        out = Path(args.target).resolve() / "docs" / "LOCAL_SERVICE_ARCHITECTURE_BENCHMARK.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_service_benchmark_markdown(rep), encoding="utf-8")

    if args.json or not args.write_doc:
        print(json.dumps(rep, indent=2))
    else:
        c = rep["optionCHybridRoMount"]
        b = rep["optionBHostDirect"]
        a = rep["optionAHttpUpload"]
        print(
            f"[bl80-benchmark] Files={b['filesScanned']} | OptionB={b['totalMs']}ms | "
            f"OptionC={c['totalMs']}ms ({c['speedupVsOptionACold']}x vs OptionA cold {a['coldTotalMs']}ms) | "
            f"DeltaWarm={a['warmDeltaBytes']}B"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
