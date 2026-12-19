"""Thin-Client Content-Addressed Delta Push CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR / "src" / "python") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard.hybrid_ingestion import push_repo_delta_to_service  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Push .gitignore-aware SHA-256 delta payload to external Agentic Scorecard service.")
    parser.add_argument("--target", default=".", help="Target repository directory")
    parser.add_argument("--service-url", default="http://127.0.0.1:8780", help="Scoring API base URL")
    parser.add_argument("--profile", default="comprehensive", choices=["lite", "standard", "comprehensive", "full-catalog"])
    parser.add_argument("--json", action="store_true", help="Print full JSON response")
    args = parser.parse_args(argv)

    res = push_repo_delta_to_service(args.target, args.service_url, profile=args.profile)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        st = res.get("clientDeltaStats") or {}
        print(
            f"[push_repo_delta] Repo={res['repoName']} | Run={res.get('runId')} | "
            f"Uploaded={st.get('uploadedFiles')}/{st.get('totalFiles')} ({st.get('compressedBytes')}B gz) | "
            f"Score={res.get('finalScore')}/10 ({res.get('tier')}-Tier)"
        )
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
