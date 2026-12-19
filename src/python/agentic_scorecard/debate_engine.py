"""
3-Agent Adversarial Debate Orchestrator & SQLite Batch Cache.

Executes structured 3-chair governance debate per repository file batch:
  1. Proposer Chair (`primaryModel`) — evaluates code quality & proposes improvement.
  2. Adversarial Prosecutor (`adversarialModel`, distinct family) — challenges score & evidence.
  3. Chief Arbiter (`arbiterModel`) — synthesizes both views into `CONFIRMED | ADJUSTED | ESCALATED`.

Caches verified 3-agent debate results in `SQLiteScoreStore` keyed by batch content SHA-256
and `(primary, prosecutor, arbiter)` model triple so repeated evaluations resume cleanly.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from .orchestrator import build_provider_envelope
from .score_store import SQLiteScoreStore


def post_json(url: str, body: Dict[str, Any], api_key: str, timeout_sec: int = 120) -> Dict[str, Any]:
    """Posts a JSON request to an Ollama or OpenAI/Anthropic/Gemini compatible endpoint."""
    headers = {"Content-Type": "application/json"}
    if api_key and api_key not in ("ollama-local", "ollama-local-no-key-required"):
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_model_json(provider: str, base_url: str, raw_resp: Dict[str, Any]) -> Dict[str, Any]:
    """Extracts structured JSON from provider response payloads, stripping optional code fences."""
    if provider == "ollama-local" and "/api/chat" in (base_url or ""):
        txt = raw_resp.get("message", {}).get("content", "{}")
    elif provider == "anthropic":
        txt = (raw_resp.get("content") or [{}])[0].get("text", "{}")
    elif provider == "gemini":
        txt = (((raw_resp.get("candidates") or [{}])[0].get("content") or {}).get("parts") or [{}])[0].get("text", "{}")
    else:
        txt = (raw_resp.get("choices") or [{}])[0].get("message", {}).get("content", "{}")
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", str(txt).strip(), flags=re.IGNORECASE)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"rawText": str(txt)[:260]}


def _clamp_score(raw_val: Any, fallback: float) -> float:
    try:
        val = float(raw_val if raw_val is not None else fallback)
    except (TypeError, ValueError):
        val = fallback
    if val > 10.0:
        val = val / 10.0
    return round(min(10.0, max(1.0, val)), 2)


def _token_stats(provider: str, base_url: str, raw_resp: Dict[str, Any]) -> Tuple[int, int, str, Dict[str, Any]]:
    usage = raw_resp.get("usage") or {}
    ptok = int(raw_resp.get("prompt_eval_count") or usage.get("prompt_tokens") or 0)
    otok = int(raw_resp.get("eval_count") or usage.get("completion_tokens") or 0)
    done = str(raw_resp.get("done_reason") or "stop")
    return ptok, otok, done, extract_model_json(provider, base_url, raw_resp)


def _call_with_fallback(
    cfg: Dict[str, Any],
    model: str,
    fallback_model: str,
    sys_prompt: str,
    usr_payload: str,
    knobs: Dict[str, Any],
    api_key: str,
    poster: Callable[..., Dict[str, Any]],
) -> Tuple[Dict[str, Any], Dict[str, Any], bool]:
    req = build_provider_envelope(cfg["provider"], model, cfg["baseUrl"], sys_prompt, usr_payload, knobs=knobs)
    try:
        raw = poster(req["url"], req["body"], api_key, timeout_sec=120)
        return raw, extract_model_json(cfg["provider"], cfg["baseUrl"], raw), False
    except Exception as exc:
        fb_req = build_provider_envelope(cfg["provider"], fallback_model, cfg["baseUrl"], sys_prompt, usr_payload, knobs=knobs)
        raw = poster(fb_req["url"], fb_req["body"], api_key, timeout_sec=120)
        parsed = extract_model_json(cfg["provider"], cfg["baseUrl"], raw)
        parsed["fallbackNote"] = f"Model {model} failed ({exc}); fell back to {fallback_model}."
        return raw, parsed, True


def run_three_agent_debate_batch(
    root: Path,
    batch: Dict[str, Any],
    cfg: Dict[str, Any],
    knobs: Dict[str, Any],
    api_key: str,
    excerpt_lines: int,
    static_fallback_score: float,
    store: Optional[SQLiteScoreStore] = None,
    arbiter_model: Optional[str] = None,
    poster: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Executes cached 3-agent Proposer -> Adversarial Prosecutor -> Chief Arbiter debate for one batch."""
    send = poster or post_json
    primary = cfg["model"]
    prosecutor = cfg["adversarialModel"]
    arbiter = arbiter_model or cfg.get("arbiterModel") or primary
    num_ctx = int(knobs.get("numCtx", 8192))

    file_snippets: List[Dict[str, Any]] = []
    if batch.get("units"):
        file_snippets = [
            {
                "file": u["file"],
                "lineCount": u["totalLines"],
                "span": f"L{u['startLine']}-L{u['endLine']}",
                "chunk": f"{u['chunkIndex'] + 1}/{u['totalChunks']}",
                "symbolOutline": u.get("symbolOutline", []),
                "content": u["content"],
            }
            for u in batch["units"]
        ]
    else:
        for fpath in batch["filePaths"]:
            full = root / fpath
            if full.exists():
                txt = full.read_text(encoding="utf-8", errors="ignore")
                file_snippets.append({"file": fpath, "lineCount": len(txt.splitlines()), "span": "1-end", "chunk": "1/1", "content": txt})
    whole_cnt = sum(1 for s in file_snippets if s.get("chunk") == "1/1")
    chunked_cnt = len(file_snippets) - whole_cnt

    batch_sha = hashlib.sha256(json.dumps({"group": batch["group"], "files": file_snippets}, sort_keys=True).encode("utf-8")).hexdigest()
    model_triple = f"{primary}|{prosecutor}|{arbiter}"
    if store is not None:
        cached = store.get_cached_chunk(batch_sha, 0, model_triple, "debate-3agent")
        if cached is not None:
            cached = json.loads(json.dumps(cached))
            cached["inferenceMs"] = 0.0
            cached.setdefault("telemetry", {})["cacheHit"] = True
            return cached

    t0 = time.perf_counter()
    chair_sys = (
        "You are Agent 1 (Proposer Chair) in Agent Habits Governance. Evaluate modularity, clarity, testability, and adherence. "
        'Respond ONLY with JSON: {"group": string, "batchScore": number, "strengths": string[], "detractors": string[], "proposedChange": string}.'
    )
    chair_usr = json.dumps({"repository": root.name, "batchId": batch["batchId"], "directoryGroup": batch["group"], "files": file_snippets})
    chair_req = build_provider_envelope(cfg["provider"], primary, cfg["baseUrl"], chair_sys, chair_usr, knobs=knobs)
    raw_chair = send(chair_req["url"], chair_req["body"], api_key)
    c_ptok, c_otok, c_done, chair_json = _token_stats(cfg["provider"], cfg["baseUrl"], raw_chair)

    adv_sys = (
        "You are Agent 2 (Adversarial Prosecutor). Challenge the Proposer Chair's batchScore and demand file-level evidence. "
        'Respond ONLY with JSON: {"verdict": "CONFIRMED" | "CHALLENGED", "adversarialNote": string, "calibratedScore": number}.'
    )
    adv_usr = json.dumps({"batchId": batch["batchId"], "group": batch["group"], "proposerChair": chair_json, "filePaths": batch["filePaths"]})
    raw_adv, adv_json, adv_fb = _call_with_fallback(cfg, prosecutor, primary, adv_sys, adv_usr, knobs, api_key, send)
    a_ptok, a_otok, a_done, adv_json = _token_stats(cfg["provider"], cfg["baseUrl"], raw_adv) if not adv_fb else (*_token_stats(cfg["provider"], cfg["baseUrl"], raw_adv)[:3], adv_json)

    arb_sys = (
        "You are Agent 3 (Chief Arbiter). Weigh the Proposer Chair and Adversarial Prosecutor arguments and issue the final score. "
        'Respond ONLY with JSON: {"verdict": "CONFIRMED" | "ADJUSTED" | "ESCALATED", "arbiterScore": number, "consensusRationale": string, "concreteAction": string}.'
    )
    arb_usr = json.dumps({"batchId": batch["batchId"], "group": batch["group"], "proposerChair": chair_json, "adversarialProsecutor": adv_json})
    arb_fb = False
    try:
        arb_req = build_provider_envelope(cfg["provider"], arbiter, cfg["baseUrl"], arb_sys, arb_usr, knobs=knobs)
        raw_arb = send(arb_req["url"], arb_req["body"], api_key, timeout_sec=120)
        b_ptok, b_otok, b_done, arb_json = _token_stats(cfg["provider"], cfg["baseUrl"], raw_arb)
    except Exception as exc:
        arb_fb = True
        b_ptok, b_otok, b_done = 0, 0, "fallback"
        fallback_sc = _clamp_score(adv_json.get("calibratedScore"), _clamp_score(chair_json.get("batchScore"), static_fallback_score))
        arb_json = {
            "verdict": "ADJUSTED" if adv_json.get("verdict") == "CHALLENGED" else "CONFIRMED",
            "arbiterScore": fallback_sc,
            "consensusRationale": f"Synthesized Chair + Prosecutor after arbiter call fallback ({exc}).",
            "concreteAction": str(chair_json.get("proposedChange") or "Tighten module cohesion and regression tests."),
        }

    t1 = time.perf_counter()
    chair_sc = _clamp_score(chair_json.get("batchScore"), static_fallback_score)
    pros_sc = _clamp_score(adv_json.get("calibratedScore"), chair_sc)
    final_sc = _clamp_score(arb_json.get("arbiterScore"), round((chair_sc + pros_sc) / 2.0, 2))
    ctx_warn = max(c_ptok, a_ptok, b_ptok) >= int(0.85 * num_ctx)
    out_hit = "length" in (c_done, a_done, b_done)
    parse_ok = all("rawText" not in obj for obj in (chair_json, adv_json, arb_json))

    result = {
        "batchId": batch["batchId"],
        "group": batch["group"],
        "filesEvaluated": batch["filePaths"],
        "batchSha256": batch_sha,
        "inferenceMs": round((t1 - t0) * 1000.0, 1),
        "primaryModel": primary,
        "primaryChair": chair_json,
        "adversarialModel": prosecutor,
        "adversarialProsecutor": adv_json,
        "arbiterModel": arbiter,
        "chiefArbiter": arb_json,
        "calibratedBatchScore": final_sc,
        "telemetry": {
            "configuredNumCtx": num_ctx,
            "estimatedPromptTokens": round(len(chair_sys + chair_usr) / 4),
            "primaryPromptTokens": c_ptok,
            "primaryOutputTokens": c_otok,
            "primaryDoneReason": c_done,
            "prosecutorPromptTokens": a_ptok,
            "prosecutorOutputTokens": a_otok,
            "prosecutorDoneReason": a_done,
            "arbiterPromptTokens": b_ptok,
            "arbiterOutputTokens": b_otok,
            "arbiterDoneReason": b_done,
            "filesTruncatedInBatch": 0,
            "llmLinesDropped": 0,
            "wholeFilesInBatch": whole_cnt,
            "chunkedUnitsInBatch": chunked_cnt,
            "contextLimitWarning": ctx_warn,
            "outputLimitHit": out_hit,
            "jsonParseOk": parse_ok,
            "adversarialFallbackUsed": adv_fb or arb_fb,
            "cacheHit": False,
        },
    }
    if store is not None and parse_ok:
        store.put_cached_chunk(batch_sha, 0, 1, model_triple, "debate-3agent", f"batch:{batch['group']}", 1, max(1, len(batch["filePaths"])), batch.get("totalChars", 0), result)
    return result
