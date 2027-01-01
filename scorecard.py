#!/usr/bin/env python3
"""Universal zero-setup launcher for Agentic Scorecard (Windows, macOS, Linux).

Purpose:
  Bootstraps `src/python` onto `sys.path` automatically so every scoring, portal,
  export, lint, and Docker mode runs with plain `python scorecard.py ...` — no
  `PYTHONPATH=`, no `pip install -e .`, and no platform-specific shell scripts.

Dispatch Rules:
  - `python scorecard.py modes` (or `help-modes`) -> prints copy-paste mode table.
  - `python scorecard.py docker ...`              -> `src/scripts/deploy_local_stack.py`.
  - Any other flags                               -> `agentic_scorecard.cli:main`.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SRC_PY = str(ROOT_DIR / "src" / "python")
SCRIPTS_DIR = str(ROOT_DIR / "src" / "scripts")
if SRC_PY not in sys.path:
    sys.path.insert(0, SRC_PY)

_MODES_TABLE = """Agentic Scorecard — Cross-Platform Modes (Windows PowerShell, CMD, macOS, Linux)

  Mode                         Command
  ---------------------------  -----------------------------------------------------------------
  Static Score + 5-Tab Report  python scorecard.py --target . --feedback-report
  Machine-Readable Reports     python scorecard.py --target . --format json|yaml|scores-csv -o out
  Coding-Agent Brief (MD/YAML) python scorecard.py --target . --export-agent-report brief.yaml
  Live LLM (Ollama / .env)     python scorecard.py --llm-live
  Local Web Command Center     python scorecard.py --serve-portal . --port 8765
  Docker Stack (host Ollama)   python scorecard.py docker --target . --mode byo-host
  Docker Stack (bundled LLM)   python scorecard.py docker --target . --mode bundled-llm
  Stop Docker Stack            python scorecard.py docker --action down
  Offline Air-Gapped ZIP Kit   python scorecard.py --export-zip
  PR Non-Regression Gate       python scorecard.py --pr-gate --target .
  Component & Maturity Audit   python scorecard.py --score-components
  Rubric YAML Corpus Lint      python scorecard.py --lint-rubrics --check
  Structure & Markdown Lint    python scorecard.py --lint-structure --check
  Companion Node.js CLI        node src/node/bin/agentic-scorecard.mjs --profile standard

More help:
  python scorecard.py --help
  python scorecard.py docker --help
"""


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    # Friendly shortcut for humans who want a single copy-paste overview of all modes.
    if args and args[0] in ("modes", "help-modes"):
        print(_MODES_TABLE)
        return 0
    # Route `docker ...` directly to the cross-platform Compose bootstrapper.
    if args and args[0] == "docker":
        if SCRIPTS_DIR not in sys.path:
            sys.path.insert(0, SCRIPTS_DIR)
        from deploy_local_stack import main as docker_main  # noqa: E402

        return int(docker_main(args[1:]))
    # Default: dispatch all scoring/portal/lint/export flags to the Python CLI.
    from agentic_scorecard.cli import main as cli_main  # noqa: E402

    return int(cli_main(args))


if __name__ == "__main__":
    sys.exit(main())
