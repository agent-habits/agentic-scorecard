"""Grouped argparse builder for `agentic-scorecard` (`python scorecard.py --help`).

Purpose:
  Organizes all CLI flags into 6 readable sections with cross-platform copy-paste
  examples so humans can understand every mode directly from `--help` without
  reading source files.

Outputs:
  Configured `argparse.ArgumentParser` preserving 100% of existing flag names,
  choices, defaults, aliases, and `dest` bindings.
"""

from __future__ import annotations

import argparse

_EXAMPLES_EPILOG = """Cross-Platform Examples (Windows PowerShell, CMD, macOS, Linux):
  python scorecard.py modes
  python scorecard.py --target . --feedback-report
  python scorecard.py --target . --profile standard --format yaml -o report.yaml
  python scorecard.py --target . --profile standard --format scores-csv -o scores.csv
  python scorecard.py --target . --export-agent-report AGENT_BRIEF.yaml --agent-report-format yaml
  python scorecard.py --serve-portal . --port 8765
  python scorecard.py --llm-live
  python scorecard.py --export-zip
  python scorecard.py docker --target . --mode byo-host
  python scorecard.py docker --target . --mode bundled-llm
  python scorecard.py docker --action down
  python scorecard.py --lint-rubrics --check
  python scorecard.py --lint-structure --check
"""


def build_cli_parser(version: str) -> argparse.ArgumentParser:
    """Builds the grouped CLI parser for `python scorecard.py` and `agentic-scorecard`."""
    parser = argparse.ArgumentParser(
        prog="agentic-scorecard",
        description=(
            "Agentic Scorecard (Python Primary Engine) — 4-Level Hierarchical Governance & Scoring Framework.\n"
            "Run `python scorecard.py modes` for a compact copy-paste table of every execution mode."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=_EXAMPLES_EPILOG,
    )
    parser.add_argument("--version", action="version", version=f"agentic-scorecard (Python Primary) {version}")

    # 1. Quickstart & Core Scoring
    core = parser.add_argument_group("1. Quickstart & Core Scoring")
    core.add_argument("--discover", action="store_true", help="Run read-only discovery/init setup detecting repo type and applicable disciplines/domains")
    core.add_argument("--init-config", action="store_true", help="Run discovery and write tailored agentic-scorecard.config.json to target root")
    core.add_argument("--rediscover", action="store_true", help="Force fresh discovery even when a saved config already exists")
    core.add_argument("--no-discover", action="store_true", help="Bypass default first-run auto-discovery and evaluate fixed preset")
    core.add_argument("--format", dest="output_format", default=None, choices=["text", "json", "yaml", "yml", "csv", "scores-csv", "md", "agent-md", "agent-json", "agent-yaml", "backlog-md", "backlog-json", "backlog-yaml"], help="Output format for scoring, --discover, --feedback-report --out-dir -, --export-agent-report, or --export-backlog")
    core.add_argument("-o", "--output", dest="output_path", metavar="OUT_PATH", help="Write formatted scoring report to OUT_PATH (format auto-detected from .json/.yaml/.csv/.md if --format is omitted)")
    core.add_argument("--force", action="store_true", help="Allow --init-config to overwrite an existing agentic-scorecard.config.json")
    core.add_argument("--self", action="store_true", help="Evaluate agentic-scorecard against itself")
    core.add_argument("--target", default=".", help="Target repository directory to evaluate")
    core.add_argument("--profile", default="comprehensive", choices=["lite", "standard", "comprehensive", "full-catalog"])
    core.add_argument("--mode", default="once", choices=["once", "periodic", "pr-diff", "ticket-intent"])
    core.add_argument("--evidence-track", default="internal", choices=["internal", "external", "combined"])
    core.add_argument("--disciplines", help="Comma-separated list of Discipline IDs to evaluate")
    core.add_argument("--domains", help="Comma-separated list of Domain IDs to evaluate")
    core.add_argument("--static-only", "--no-llm", action="store_true", dest="static_only", help="Run 100%% deterministic non-LLM static scoring")
    core.add_argument("--llm-live", action="store_true", help="Execute live LLM scoring using personal .env endpoint (Ollama / OpenAI-compatible)")
    core.add_argument("--ollama-url", metavar="URL", help="Override local Ollama / OpenAI-compatible URL (defaults to .env REPO_SCORE_LLM_BASE_URL)")
    core.add_argument("--ollama-model", metavar="MODEL", help="Override local Ollama model name (defaults to .env REPO_SCORE_LLM_MODEL)")
    core.add_argument("--max-batches", default="6", help="Max LLM context batches to run ('6', 'all', etc.)")
    core.add_argument("--scan-strategy", choices=["file-first", "discipline-first", "dual-cross"], help="Override full-content scan pass strategy")
    core.add_argument("--feedback-report", action="store_true", help="Generate full external/self repo feedback dossier with improvement items & suggested config")
    core.add_argument("--out-dir", metavar="DIR", help="Optional output directory to save feedback report .html/.md/.json")
    core.add_argument("--write-report", action="store_true", help="Persist live Ollama scoring report to docs/LIVE_OLLAMA_SCORING_REPORT.md")
    core.add_argument("--min-score", type=float, default=6.5, help="Minimum required passing score (1.0 - 10.0)")
    core.add_argument("--check", action="store_true", help="Enforce gatekeepers, adversarial audit, and min-score")

    # 2. Rubric Compilation, Plan Lock & Linting
    rub = parser.add_argument_group("2. Rubric Compilation, Plan Lock & Linting")
    rub.add_argument("--compile-rubrics", action="store_true", help="Refresh hierarchical rubrics/registry.json and rubrics/tiers/*.manifest.json")
    rub.add_argument("--lock-plan", action="store_true", help="Write auditable SHA-256 evaluation plan lock (rubrics/evaluation-plan.lock.json & docs/EVALUATION_PLAN_LOCK.md)")
    rub.add_argument("--audit-plan", metavar="LOCK_PATH", help="Verify zero drift between a saved plan lock and current Markdown rubric sources")
    rub.add_argument("--lint-structure", action="store_true", help="Run pure-Python repo structure, file-size, JSON, and AST lint audit")
    rub.add_argument("--lint-rubrics", action="store_true", help="Lint YAML rubric corpus formatting, schema, refs, and cleanliness")
    rub.add_argument("--human-readability", action="store_true", help="Report L1/L2/L4 narrative completeness and readability score (standalone or with --lint-rubrics)")
    rub.add_argument("--migrate-rubric-md", metavar="PATH_OR_ALL", help="Deterministically convert .yaml rubric shards to .md with round-trip verification ('--all' or path)")
    rub.add_argument("--apply", action="store_true", help="Write changes to disk for --migrate-rubric-md (default is dry-run)")
    rub.add_argument("--remove-yaml", action="store_true", help="Remove source .yaml files after verified --migrate-rubric-md --apply")
    rub.add_argument("--scaffold-criterion", metavar="DISC/DOM/CRIT", help="Scaffold a human-first .md criterion template under rubrics/disciplines/")
    rub.add_argument("--title", metavar="TITLE", help="Optional human title for --scaffold-criterion")
    rub.add_argument("--score-rubrics", action="store_true", help="Self-score the rubrics/ component across 6 quality dimensions")
    rub.add_argument("--score-components", action="store_true", help="Score discovered/declared subsystems independently with auto-tags and anomalies")
    rub.add_argument("--rollup-report", action="store_true", help="Print hierarchical component tree and 30/70 composite rollup report as JSON")
    rub.add_argument("--scaffold-rubric", metavar="DISCIPLINE_ID", help="Scaffold a starter custom discipline rubric in <target>/.repo-scoring/rubrics/")
    rub.add_argument("--extensions", help="Comma-separated custom Markdown rubric files/directories to merge")
    rub.add_argument("--print-preset", action="store_true", help="Print the selected rubric preset metadata as JSON")
    rub.add_argument("--print-rubric-catalog", action="store_true", help="Print interactive rubric catalog & suggested diffs as JSON")

    # 3. Web Command Center Portal & Local API
    web = parser.add_argument_group("3. Web Command Center Portal & Local API")
    web.add_argument("--serve-portal", metavar="PATHS", help="Serve Multi-Repo Visual Portfolio Portal for comma-separated repo paths")
    web.add_argument("--portal", default="next", choices=["next", "legacy"], help="Portal UI shell mode ('next' default Vite/Preact console, or deprecated 'legacy' HTML)")
    web.add_argument("--serve-self", action="store_true", help="After --feedback-report, launch interactive local src/portal for --target")
    web.add_argument("--serve-api", action="store_true", help="Serve local SQLite Scoring Query & PR Gate HTTP API")
    web.add_argument("--serve-mcp", action="store_true", help="Serve JSON-RPC 2.0 MCP server over stdio powered by connected Ollama")
    web.add_argument("--serve-report", metavar="DIR", help="Serve generated HTML/MD reports locally on 127.0.0.1")
    web.add_argument("--port", type=int, default=8765, help="Local preview HTTP port for --serve-portal / --serve-report / --serve-api")
    web.add_argument("--audit-ui-e2e", action="store_true", help="Run zero-dep headless Chrome interactive click-through UX audit across Portal, Report & Docs Site")

    # 4. Air-Gapped Exports, Plugins & Badges
    exp = parser.add_argument_group("4. Air-Gapped Exports, Plugins & Badges")
    exp.add_argument("--export-bundle", "--init", metavar="DEST_DIR", dest="export_bundle", help="Export Agent Instruction Set Bundle to directory")
    exp.add_argument("--export-zip", nargs="?", const=".repo-scoring/exports/agentic-scorecard-offline-kit.zip", metavar="OUT_ZIP", help="Export air-gapped on-demand offline rubric + skill .zip payload")
    exp.add_argument("--zip-tier", default="full-catalog", choices=["lite", "standard", "comprehensive", "full-catalog"], help="Rubric tier scope for --export-zip")
    exp.add_argument("--zip-disciplines", default="", help="Optional comma-separated disciplines for --export-zip")
    exp.add_argument("--zip-no-agents", action="store_true", help="Exclude .agents/ files from --export-zip")
    exp.add_argument("--zip-no-templates", action="store_true", help="Exclude docs/templates/ and rubric templates from --export-zip")
    exp.add_argument("--zip-no-docs", action="store_true", help="Exclude architecture/catalog docs from --export-zip")
    exp.add_argument("--install-plugin", metavar="TARGET_REPO", help="Install agentic-scorecard as a drop-in Agent Plugin & Governance Kit into TARGET_REPO")
    exp.add_argument("--plugin-score", metavar="TARGET_REPO", help="Score an external repository as a plugin using static probes + live local Ollama")
    exp.add_argument("--export-backlog", metavar="OUT_PATH", help="Generate portable BACKLOG_EXPORT.md for --target to bring items into another repo")
    exp.add_argument("--export-agent-report", nargs="?", const="-", metavar="OUT_PATH", help="Export a coding-agent-ready action brief with reasoning, why, and Agent Habits context links ('-' prints to stdout)")
    exp.add_argument("--agent-report-format", default=None, choices=["md", "json", "yaml", "yml", "csv", "scores-csv"], help="Format for --export-agent-report ('md' default, 'json', 'yaml', 'csv', or 'scores-csv')")
    exp.add_argument("--export-badge", nargs="?", const="-", metavar="OUT_PATH", help="Export branded Agentic Scorecard SVG posture badge")
    exp.add_argument("--ci-artifact-bundle", metavar="PATH", help="Optional path to downloaded CI instruction bundle JSON/MD to verify during --llm-live")

    # 5. Operational PR Gates, History & Sync
    ops = parser.add_argument_group("5. Operational PR Gates, History & Sync")
    ops.add_argument("--pr-gate", action="store_true", help="Run standalone/baseline PR non-regression gate on --target")
    ops.add_argument("--base-branch", default="main", help="Baseline branch name for --pr-gate")
    ops.add_argument("--db-path", metavar="PATH", help="SQLite ScoreStore DB path (defaults to <target>/.repo-scoring/scores.db)")
    ops.add_argument("--init-workspace", action="store_true", help="Initialize <target>/.repo-scoring/ workspace and add to .gitignore")
    ops.add_argument("--workspace-repos", metavar="PATHS", help="Comma-separated local repo paths to evaluate into each repo's .repo-scoring/")
    ops.add_argument("--compare-runs", nargs=2, metavar=("PREV_JSON", "CURR_JSON"), help="Compare two saved feedback JSON runs with cross-version migration")
    ops.add_argument("--plan-feedback-sync", action="store_true", help="Generate dry-run config & draft GitHub issue sync plan in .repo-scoring/sync-plan/")
    ops.add_argument("--no-ops-live", action="store_true", help="Skip live read-only GitHub Actions/PR/Issue operational queries")
    ops.add_argument("--triage-action", metavar="ACTION:PATH", help="Apply headless component triage (register|allow-dip|exclude):<path>")

    # 6. Calibration, Extensibility & Diagnostics
    diag = parser.add_argument_group("6. Calibration, Extensibility & Diagnostics")
    diag.add_argument("--strictness", choices=["enterprise-strict", "balanced", "lenient"], help="Scoring strictness preset (default: enterprise-strict)")
    diag.add_argument("--horizon", choices=["conservative", "next-step", "quarterly", "aaa-north-star"], help="Backlog/target planning horizon preset (default: next-step)")
    diag.add_argument("--run-custom-hooks", action="store_true", help="Execute opt-in local customTools/customTests shell hooks from repo config")
    diag.add_argument("--sre-report", action="store_true", help="Run SRE observability, phase latency, ms/file, and directory coverage report")
    diag.add_argument("--suggest-config", action="store_true", help="Suggest tailored repo-score.config.json and missing operational integrations")
    diag.add_argument("--model-advisor", action="store_true", help="Inspect installed Ollama models and print role assignments & pull suggestions")
    diag.add_argument("--route-model", action="store_true", help="Select dynamic Proposer/Prosecutor/Arbiter models by VRAM, repo size & discipline")
    diag.add_argument("--vram-gb", type=float, help="Optional host VRAM ceiling in GB for --route-model")
    diag.add_argument("--print-provenance", action="store_true", help="Print Assessment Provenance Ledger summary as JSON")
    diag.add_argument("--print-proposals", action="store_true", help="Print ranked MVP Improvement Proposals as JSON")
    diag.add_argument("--audit-loop-only", action="store_true", help="Run pure-Python 8-stage collaborative loop audit")
    diag.add_argument("--print-integrations", action="store_true", help="Print CI, config, LLM & planned stub integrations as JSON")
    diag.add_argument("--config", dest="config_action", choices=["explain", "export-yaml", "presets"], help="Inspect config provenance (`explain`), export compact commented `scorecard.yaml` (`export-yaml`), or list presets (`presets`)")
    diag.add_argument("--component", metavar="COMPONENT_ID", default=None, help="Target component ID or path for --config explain/export-yaml, scoped scoring, or agent report export")

    return parser
