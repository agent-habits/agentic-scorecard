#!/usr/bin/env bash
# One-command POSIX bootstrapper for Agentic Scorecard (@agent-habits/agentic-scorecard)
set -euo pipefail
TARGET_DIR="${1:-.}"
echo "[agentic-scorecard] Bootstrapping Agent Habits Agentic Scorecard into $TARGET_DIR..."
TMP_DIR="$(mktemp -d)"
git clone --depth 1 https://github.com/agent-habits/agentic-scorecard.git "$TMP_DIR/agentic-scorecard"
node "$TMP_DIR/agentic-scorecard/src/node/bin/agentic-scorecard.mjs" --export-bundle "$TARGET_DIR"
rm -rf "$TMP_DIR"
echo "[agentic-scorecard] Done!"
