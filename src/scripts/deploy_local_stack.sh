#!/usr/bin/env sh
set -eu

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
PYTHONPATH="$ROOT_DIR/python" exec python3 "$ROOT_DIR/scripts/deploy_local_stack.py" "$@"
