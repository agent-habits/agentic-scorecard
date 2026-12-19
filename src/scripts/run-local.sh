#!/usr/bin/env bash
set -euo pipefail

# Run local dev agentic-scorecard from inside ANY repository directory (targets local repo, not GitHub).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_SCORING_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
export PYTHONPATH="$REPO_SCORING_ROOT/src/python${PYTHONPATH:+:$PYTHONPATH}"

TARGET="${1:-$PWD}"
shift || true
exec python3 -m agentic_scorecard --target "$TARGET" --feedback-report "$@"
