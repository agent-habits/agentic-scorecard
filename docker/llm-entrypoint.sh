#!/bin/sh
set -e

rm -f /tmp/llm-runtime.ready
ollama serve &
SERVER_PID=$!

ATTEMPTS=0
until ollama list >/dev/null 2>&1; do
    ATTEMPTS=$((ATTEMPTS + 1))
    if [ "$ATTEMPTS" -ge 30 ]; then
        echo "[llm-runtime] Ollama server failed to become ready in time." >&2
        exit 1
    fi
    sleep 1
done

PRIMARY="${REPO_SCORE_PRIMARY_MODEL:-qwen2.5-coder:7b}"
ADVERSARIAL="${REPO_SCORE_ADVERSARIAL_MODEL:-}"
ARBITER="${REPO_SCORE_ARBITER_MODEL:-}"
EXTRA_MODELS=$(printf '%s' "${REPO_SCORE_EXTRA_MODELS:-}" | tr ',' ' ')

for MODEL_TAG in "$PRIMARY" "$ADVERSARIAL" "$ARBITER" $EXTRA_MODELS; do
    if [ -n "$MODEL_TAG" ]; then
        if ollama list | grep -F "$MODEL_TAG" >/dev/null 2>&1; then
            echo "[llm-runtime] Model already cached: $MODEL_TAG"
        else
            echo "[llm-runtime] Pulling model into persistent volume: $MODEL_TAG"
            ollama pull "$MODEL_TAG"
        fi
    fi
done

touch /tmp/llm-runtime.ready
echo "[llm-runtime] Models ready; serving Ollama API."
wait "$SERVER_PID"
