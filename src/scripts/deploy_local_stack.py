"""One-Command Cross-Platform Docker Compose Bootstrapper.

Purpose:
  Starts, inspects, or tears down the local Agentic Scorecard Docker stack
  (`scoring-service` portal + API, `scoring-db` volume, and optional bundled
  `llm-runtime` Ollama container) across Windows, macOS, and Linux.

Outputs:
  Executes `docker compose` (or prints the exact command/env with `--dry-run`).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR / "src" / "python") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard.docker_stack import build_compose_command, detect_host_hardware_profile  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bootstrap local Docker Compose llm-runtime, scoring-service & scoring-db.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples (Windows PowerShell, CMD, macOS, Linux):\n"
            "  python scorecard.py docker --target . --mode byo-host\n"
            "  python scorecard.py docker --target . --mode byo-host --port 8766 --api-port 8781\n"
            "  python scorecard.py docker --target . --mode bundled-llm\n"
            "  python scorecard.py docker --target . --dry-run\n"
            "  python scorecard.py docker --action down\n"
        ),
    )
    parser.add_argument("--target", default=str(ROOT_DIR), help="Target repository directory to mount:ro")
    parser.add_argument("--mode", default="auto", choices=["auto", "bundled-llm", "byo-host"])
    parser.add_argument("--gpu", default="auto", choices=["auto", "nvidia", "cpu"])
    parser.add_argument("--primary-model", default=None, help="Ollama or hf.co/... GGUF model tag")
    parser.add_argument("--adversarial-model", default=None, help="Optional cross-family adversarial model tag")
    parser.add_argument("--port", type=int, default=8765, help="Host Command Center Portal port")
    parser.add_argument("--api-port", type=int, default=8780, help="Host Scoring API port")
    parser.add_argument("--action", default="up", choices=["up", "down", "status", "config"])
    parser.add_argument("--foreground", action="store_true", help="Attach instead of `-d`")
    parser.add_argument("--dry-run", action="store_true", help="Print resolved Compose command and env without executing")
    parser.add_argument("--json", action="store_true", help="Print full JSON plan")
    args = parser.parse_args(argv)

    hw = detect_host_hardware_profile(probe_subprocesses=not args.dry_run)
    plan = build_compose_command(
        repo_root=ROOT_DIR,
        target_repo=args.target,
        mode=args.mode,
        gpu=args.gpu,
        primary_model=args.primary_model,
        adversarial_model=args.adversarial_model,
        port=args.port,
        api_port=args.api_port,
        detach=not args.foreground,
        action=args.action,
        hw_profile=hw,
    )

    if args.dry_run:
        print(json.dumps(plan, indent=2) if args.json else f"[deploy_local_stack] DRY-RUN ({plan['mode']} / {plan['gpuMode']}): {' '.join(plan['command'])}")
        return 0

    if not hw["dockerInstalled"]:
        print("[deploy_local_stack] Docker CLI not found. Install Docker Desktop / Engine or re-run with `--dry-run`.", file=sys.stderr)
        return 1

    run_env = {**os.environ, **plan["env"]}
    proc = subprocess.run(plan["command"], cwd=str(ROOT_DIR), env=run_env, check=False)
    if proc.returncode == 0 and args.action == "up":
        print(f"[deploy_local_stack] Portal: {plan['portalUrl']} | API Health: {plan['apiHealthUrl']}")
    return int(proc.returncode)


if __name__ == "__main__":
    sys.exit(main())
