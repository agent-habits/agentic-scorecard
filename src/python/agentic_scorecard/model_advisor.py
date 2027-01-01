"""
Ollama Model Discovery & Role-Based Optimization Advisor.

Queries local Ollama `/api/tags`, assigns already-installed models to distinct roles
(fast file-first triage, code discipline chair, different-family adversarial prosecutor,
and deep cross-file synthesizer), and recommends optional `ollama pull` upgrades.
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

CURATED_CATALOG = [
    {"model": "qwen2.5-coder:7b", "role": "Fast Code Triage & File-First", "approxSizeGB": 4.7, "why": "Strong fast code understanding for 100% file-by-file chunk scanning."},
    {"model": "qwen2.5-coder:14b", "role": "Balanced Code Discipline Chair", "approxSizeGB": 9.0, "why": "High accuracy multi-file SOLID/security reasoning on 12-16 GB VRAM."},
    {"model": "gemma4:latest", "role": "Adversarial Prosecutor (Cross-Family)", "approxSizeGB": 9.6, "why": "Distinct Google Gemma family avoids Qwen/Llama echo-chamber bias."},
    {"model": "deepseek-r1:8b", "role": "Reasoning / Architecture Auditor", "approxSizeGB": 5.2, "why": "Explicit reasoning traces for architectural trade-offs and detractors."},
    {"model": "nomic-embed-text:latest", "role": "Semantic Cross-File Retrieval", "approxSizeGB": 0.3, "why": "Enables fast semantic similarity clustering before cross-file passes."},
]


def _param_billions(param_str: str) -> float:
    m = re.search(r"(\d+(?:\.\d+)?)\s*([BMK]?)", str(param_str or "").upper())
    if not m:
        return 0.0
    val, unit = float(m.group(1)), m.group(2)
    return val / 1000.0 if unit == "M" else val


def query_ollama_installed_models(base_url: str = "http://127.0.0.1:11434/api/chat", timeout_sec: int = 3) -> Dict[str, Any]:
    """Fetches installed models from local/remote Ollama `/api/tags` endpoint cleanly."""
    root_url = base_url.split("/api/")[0] if "/api/" in base_url else base_url.rstrip("/")
    tags_url = f"{root_url}/api/tags"
    try:
        with urllib.request.urlopen(tags_url, timeout=timeout_sec) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        models: List[Dict[str, Any]] = []
        for m in raw.get("models") or []:
            det = m.get("details") or {}
            models.append({
                "name": m.get("name", ""),
                "sizeGB": round(float(m.get("size") or 0) / 1e9, 2),
                "family": str(det.get("family") or "unknown"),
                "parameterSize": str(det.get("parameter_size") or ""),
                "paramBillions": _param_billions(str(det.get("parameter_size") or "")),
                "quantization": str(det.get("quantization_level") or ""),
            })
        models.sort(key=lambda x: x["paramBillions"])
        return {"reachable": True, "tagsUrl": tags_url, "models": models}
    except Exception as exc:
        return {"reachable": False, "tagsUrl": tags_url, "error": str(exc), "models": []}


def _is_embedding_model(name: str, family: str = "") -> bool:
    low = f"{name} {family}".lower()
    return any(tok in low for tok in ("embed", "nomic-bert", "bge-", "minilm", "e5-"))


def _root_url(base_url: str) -> str:
    return base_url.split("/api/")[0].split("/v1/")[0].rstrip("/")


def query_ollama_running_models(base_url: str = "http://127.0.0.1:11434", timeout_sec: int = 2) -> List[Dict[str, Any]]:
    """Queries Ollama `/api/ps` to report models currently loaded in VRAM/RAM."""
    try:
        with urllib.request.urlopen(f"{_root_url(base_url)}/api/ps", timeout=timeout_sec) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        return [{"name": str(m.get("name") or ""), "sizeVramGB": round(float(m.get("size_vram") or 0) / 1e9, 2)} for m in (raw.get("models") or []) if m.get("name")]
    except Exception:
        return []


def query_openai_compat_models(base_url: str, api_key: Optional[str] = None, timeout_sec: int = 3) -> Dict[str, Any]:
    """Queries an OpenAI-compatible `/v1/models` endpoint (LM Studio, vLLM, OpenAI, etc.)."""
    clean = str(base_url or "http://127.0.0.1:1234/v1").rstrip("/")
    url = f"{clean}/models" if clean.endswith("/v1") else f"{_root_url(clean)}/v1/models"
    headers = {"Accept": "application/json"}
    if api_key and api_key not in ("ollama-local", "ollama-local-no-key-required"):
        headers["Authorization"] = f"Bearer {api_key}"
    try:
        req = urllib.request.Request(url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        models = sorted(
            [{"name": str(m.get("id") or ""), "sizeGB": 0.0, "family": str(m.get("owned_by") or "openai-compat"), "parameterSize": "", "paramBillions": 0.0, "quantization": ""} for m in (raw.get("data") or []) if m.get("id")],
            key=lambda x: x["name"],
        )
        return {"reachable": True, "tagsUrl": url, "models": models}
    except Exception as exc:
        return {"reachable": False, "tagsUrl": url, "error": str(exc), "models": []}


def advise_models_from_catalog(models: List[Dict[str, Any]], reachable: bool = True, host_vram_gb: Optional[float] = None) -> Dict[str, Any]:
    """Assigns VRAM-aware chat roles (skipping embeddings) + suggests missing pulls."""
    vram_cap = float(host_vram_gb) * 0.9 if (host_vram_gb and host_vram_gb > 0) else None
    annotated = [{**m, "isEmbedding": _is_embedding_model(str(m.get("name") or ""), str(m.get("family") or "")), "fitsVram": True if vram_cap is None or float(m.get("sizeGB") or 0.0) <= 0 else float(m.get("sizeGB") or 0.0) <= vram_cap} for m in models]
    chat_models = [m for m in annotated if not m["isEmbedding"]] or annotated
    sorted_asc = sorted(chat_models, key=lambda x: (x.get("paramBillions", 0.0), x.get("sizeGB", 0.0)))
    fit_chat = [m for m in chat_models if m["fitsVram"]] or sorted_asc[:1]
    fast_triage = sorted(fit_chat, key=lambda x: (x.get("paramBillions", 0.0), x.get("sizeGB", 0.0)))[0] if fit_chat else None
    route = select_dynamic_model_route(chat_models, host_vram_gb=host_vram_gb, prefer_cross_family=True) if chat_models else None
    chair_name = route["primaryChair"] if route else "qwen2.5-coder:7b (recommended to pull)"
    pros_name = route["adversarialProsecutor"] if route else "gemma4:latest (recommended to pull)"
    arb_name = route["chiefArbiter"] if route else chair_name
    deep_synth = max(chat_models, key=lambda x: (x.get("paramBillions", 0.0), x.get("sizeGB", 0.0)))["name"] if chat_models else "qwen3-coder:30b (recommended to pull)"
    installed_bases = {m["name"].split(":")[0].lower() for m in annotated}
    installed_full = {m["name"].lower() for m in annotated}
    pull_recs = [{**rec, "command": f"ollama pull {rec['model']}"} for rec in CURATED_CATALOG if rec["model"].lower() not in installed_full and rec["model"].split(":")[0].lower() not in installed_bases]
    return {
        "ollamaReachable": reachable, "hostVramGb": host_vram_gb, "installedCount": len(annotated), "installedModels": annotated,
        "recommendedRoleAssignments": {
            "fastFileFirstTriage": fast_triage["name"] if fast_triage else "llama3.2:latest (recommended to pull)",
            "codeDisciplineChair": chair_name, "adversarialProsecutor": pros_name, "chiefArbiter": arb_name,
            "deepCrossFileSynthesizer": deep_synth,
        },
        "crossFamilyAdversarialPair": bool(route and route.get("crossFamilyVerified")),
        "pullRecommendations": pull_recs, "curatedCatalog": CURATED_CATALOG,
    }


def query_provider_models(provider: str = "ollama", base_url: str = "http://127.0.0.1:11434", api_key: Optional[str] = None, host_vram_gb: Optional[float] = None, timeout_sec: int = 3) -> Dict[str, Any]:
    """Unified dynamic model discovery for Ollama, Docker Ollama & OpenAI-compatible endpoints."""
    prv = str(provider or "ollama").strip().lower()
    is_oai = prv == "openai-compatible"
    info = query_openai_compat_models(base_url, api_key=api_key, timeout_sec=timeout_sec) if is_oai else query_ollama_installed_models(base_url=base_url, timeout_sec=timeout_sec)
    running = [] if (is_oai or not info["reachable"]) else query_ollama_running_models(base_url=base_url, timeout_sec=2)
    advice = advise_models_from_catalog(info["models"], reachable=info["reachable"], host_vram_gb=host_vram_gb)
    return {
        "reachable": bool(info["reachable"]), "provider": prv, "baseUrl": _root_url(base_url) if not is_oai else str(base_url).rstrip("/"),
        "tagsUrl": info["tagsUrl"], "installedCount": len(advice["installedModels"]), "models": advice["installedModels"],
        "runningModels": running, "recommendedRoleAssignments": advice["recommendedRoleAssignments"],
        "crossFamilyAdversarialPair": advice["crossFamilyAdversarialPair"], "pullRecommendations": advice["pullRecommendations"],
        "curatedCatalog": CURATED_CATALOG, "hostVramGb": host_vram_gb, "error": info.get("error"),
    }


def recommend_ollama_models(base_url: str = "http://127.0.0.1:11434/api/chat", timeout_sec: int = 3) -> Dict[str, Any]:
    """Queries Ollama and computes installed role assignments + missing pull recommendations."""
    info = query_ollama_installed_models(base_url=base_url, timeout_sec=timeout_sec)
    res = advise_models_from_catalog(info["models"], reachable=info["reachable"])
    res["tagsUrl"] = info["tagsUrl"]
    if not info["reachable"]:
        res["connectionNote"] = info.get("error", "Ollama server unavailable")
    return res


def _candidate_pool(models: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if models:
        return [dict(m) for m in models]
    return [
        {"name": "qwen2.5-coder:7b", "family": "qwen2", "sizeGB": 4.7, "parameterSize": "7B", "paramBillions": 7.0},
        {"name": "qwen2.5-coder:14b", "family": "qwen2", "sizeGB": 9.0, "parameterSize": "14B", "paramBillions": 14.0},
        {"name": "gemma4:latest", "family": "gemma4", "sizeGB": 9.6, "parameterSize": "12B", "paramBillions": 12.0},
        {"name": "deepseek-r1:8b", "family": "deepseek2", "sizeGB": 5.2, "parameterSize": "8B", "paramBillions": 8.0},
    ]


def select_dynamic_model_route(
    models: List[Dict[str, Any]],
    *,
    discipline: str = "engineering-design",
    total_lines: int = 0,
    host_vram_gb: Optional[float] = None,
    prefer_cross_family: bool = True,
    require_reasoning: bool = False,
) -> Dict[str, Any]:
    """Factor-aware dynamic model routing across VRAM budget, repo size, discipline & adversarial diversity."""
    pool = _candidate_pool(models)
    if host_vram_gb is not None and host_vram_gb > 0:
        cap_gb = float(host_vram_gb) * 0.85
        vram_fit = [m for m in pool if float(m.get("sizeGB") or 0.0) <= cap_gb]
        if not vram_fit:
            vram_fit = [min(pool, key=lambda x: (float(x.get("sizeGB") or 0.0), float(x.get("paramBillions") or 0.0)))]
    else:
        vram_fit = list(pool)

    asc = sorted(vram_fit, key=lambda x: (float(x.get("paramBillions") or 0.0), float(x.get("sizeGB") or 0.0)))
    desc = list(reversed(asc))
    disc_low = discipline.lower()
    reasoning_needed = require_reasoning or any(k in disc_low for k in ("security", "reliability", "scientific", "architecture", "ai-agent"))
    code_focused = any(k in disc_low for k in ("engineering", "quality", "code", "testing", "devops"))

    reasoning_cands = [m for m in desc if any(t in m["name"].lower() for t in ("r1", "reason", "gemma", "deepseek", "gpt-oss"))]
    coder_cands = [m for m in desc if any(t in m["name"].lower() for t in ("coder", "codellama", "starcoder", "devstral"))]

    if reasoning_needed and reasoning_cands:
        chair_pool = reasoning_cands
    elif code_focused and coder_cands:
        chair_pool = coder_cands
    else:
        chair_pool = desc

    if total_lines > 0 and total_lines < 5000:
        chair = sorted(chair_pool, key=lambda x: float(x.get("paramBillions") or 0.0))[0]
    elif total_lines > 50000:
        chair = sorted(chair_pool, key=lambda x: float(x.get("paramBillions") or 0.0), reverse=True)[0]
    else:
        mid_idx = max(0, len(chair_pool) // 2 - (1 if len(chair_pool) > 2 else 0))
        chair = sorted(chair_pool, key=lambda x: float(x.get("paramBillions") or 0.0), reverse=True)[mid_idx]

    chair_fam = str(chair.get("family") or "")
    other_fam = [m for m in desc if str(m.get("family") or "") != chair_fam and m["name"] != chair["name"]]
    if prefer_cross_family and other_fam:
        prosecutor = other_fam[0]
    else:
        others = [m for m in desc if m["name"] != chair["name"]]
        prosecutor = others[0] if others else chair

    pros_fam = str(prosecutor.get("family") or "")
    third_fam = [m for m in desc if str(m.get("family") or "") not in (chair_fam, pros_fam) and m["name"] not in (chair["name"], prosecutor["name"])]
    arbiter = third_fam[0] if third_fam else desc[0]
    cross_ok = bool(chair.get("family") and prosecutor.get("family") and chair.get("family") != prosecutor.get("family"))

    rationale = (
        f"Routed for discipline='{discipline}', size={total_lines} lines, vram_cap={host_vram_gb or 'unbounded'} GB: "
        f"Chair={chair['name']} ({chair.get('family')}), Prosecutor={prosecutor['name']} ({prosecutor.get('family')}), Arbiter={arbiter['name']}."
    )
    return {
        "factors": {"discipline": discipline, "totalLines": int(total_lines), "hostVramGb": host_vram_gb, "requireReasoning": reasoning_needed, "preferCrossFamily": prefer_cross_family},
        "vramFitCount": len(vram_fit),
        "primaryChair": chair["name"],
        "adversarialProsecutor": prosecutor["name"],
        "chiefArbiter": arbiter["name"],
        "crossFamilyVerified": cross_ok,
        "routingRationale": rationale,
    }


def route_models_for_repo(
    target_dir: str | Path = ".",
    *,
    discipline: str = "engineering-design",
    host_vram_gb: Optional[float] = None,
    base_url: str = "http://127.0.0.1:11434/api/chat",
    require_reasoning: bool = False,
) -> Dict[str, Any]:
    """Inspects local repo size + Ollama catalog and computes a dynamic model route."""
    root = Path(target_dir).resolve()
    ignore = {".git", "node_modules", "__pycache__", ".repo-scoring", "dist", "build", ".venv", "venv"}
    total_lines = 0
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ignore]
        for fn in fns:
            if Path(fn).suffix.lower() in {".py", ".js", ".mjs", ".ts", ".tsx", ".md"}:
                fp = Path(dp) / fn
                if fp.stat().st_size <= 262144:
                    total_lines += len(fp.read_text(encoding="utf-8", errors="ignore").splitlines())
    info = query_ollama_installed_models(base_url=base_url, timeout_sec=2)
    route = select_dynamic_model_route(info["models"], discipline=discipline, total_lines=total_lines, host_vram_gb=host_vram_gb, require_reasoning=require_reasoning)
    return {"targetRepo": str(root).replace("\\", "/"), "ollamaReachable": info["reachable"], "installedCount": len(info["models"]), **route}
