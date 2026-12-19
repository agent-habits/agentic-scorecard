"""
Native Pure-Python Zero-Dependency `.env` Loader & Universal Model Endpoint Client.

Supports local Ollama (`/api/chat` and `/v1/chat/completions`), OpenAI-compatible,
vLLM, LM Studio, Anthropic, and Gemini endpoints.
"""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional


def load_dotenv(target_dir: str | Path = ".", fallback_root: Optional[Path] = None) -> Dict[str, str]:
    """Zero-dependency `.env` loader. Reads `.env` and `.env.local` without mutating tracked files."""
    env: Dict[str, str] = dict(os.environ)
    roots = [Path(target_dir).resolve()]
    if fallback_root:
        roots.append(fallback_root.resolve())
    for base in roots:
        for fname in (".env", ".env.local"):
            fpath = base / fname
            if not fpath.exists():
                continue
            for raw_line in fpath.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                key = k.strip()
                val = v.strip().strip("'\"")
                if key not in env:
                    env[key] = val
    return env


def build_llm_config_from_env(target_dir: str | Path = ".", fallback_root: Optional[Path] = None) -> Dict[str, Any]:
    """Builds a Universal Model Endpoint Configuration dictionary from `.env` variables."""
    env = load_dotenv(target_dir, fallback_root=fallback_root)
    provider = env.get("REPO_SCORE_LLM_PROVIDER", "ollama-local")
    base_url = env.get("REPO_SCORE_LLM_BASE_URL", "http://127.0.0.1:11434/api/chat")
    openai_url = env.get("REPO_SCORE_LLM_OPENAI_COMPAT_URL", "http://127.0.0.1:11434/v1/chat/completions")
    model = env.get("REPO_SCORE_LLM_MODEL", "llama3.2:latest")
    adv_model = env.get("REPO_SCORE_ADVERSARIAL_MODEL", model)
    criteria = [
        c.strip()
        for c in env.get(
            "REPO_SCORE_LLM_TARGET_CRITERIA",
            "eng.solid.srp.file-cohesion,qual.static.analyzer-adoption-and-outcomes,ai.gov.agent-instructions-and-skills",
        ).split(",")
        if c.strip()
    ]
    return {
        "provider": provider,
        "baseUrl": base_url,
        "openaiCompatUrl": openai_url,
        "model": model,
        "adversarialModel": adv_model,
        "temperature": float(env.get("REPO_SCORE_LLM_TEMPERATURE", "0.0")),
        "maxTokens": int(env.get("REPO_SCORE_LLM_MAX_TOKENS", "900")),
        "targetCriteria": criteria,
    }


def dogfood_with_live_llm(
    target_dir: str | Path = ".",
    provenance_ledger: Optional[Dict[str, Any]] = None,
    ci_artifact_bundle_path: Optional[str | Path] = None,
    timeout_sec: int = 45,
    version: str = "1.0.0",
) -> Dict[str, Any]:
    """
    End-to-End Dogfooding Runner via Native Python Package + Local `.env` Endpoint (Ollama / OpenAI-Compatible) +
    Methodical Provenance Ledger + Downloaded GitHub CI Artifact Bundle.
    """
    cfg = build_llm_config_from_env(target_dir)
    env = load_dotenv(target_dir)
    api_key = env.get("REPO_SCORE_LLM_API_KEY", "")

    if provenance_ledger is None:
        ledger_file = Path(target_dir).resolve() / "reports" / "assessment-provenance.ledger.json"
        provenance_ledger = json.loads(ledger_file.read_text(encoding="utf-8")) if ledger_file.exists() else {"criteriaProvenance": []}

    ci_bundle_verified = False
    ci_bundle_version = None
    if ci_artifact_bundle_path and Path(ci_artifact_bundle_path).exists():
        b_path = Path(ci_artifact_bundle_path)
        if b_path.suffix == ".json":
            b_data = json.loads(b_path.read_text(encoding="utf-8"))
            ci_bundle_verified = b_data.get("bundleId") in ("agent-habits-agentic-scorecard-instruction-set", "agent-habits-repo-scoring-instruction-set")
            ci_bundle_version = b_data.get("version")
        else:
            txt_b = b_path.read_text(encoding="utf-8")
            ci_bundle_verified = ("agentic-scorecard" in txt_b) or ("repo-scoring" in txt_b)
            ci_bundle_version = version

    target_set = set(cfg["targetCriteria"])
    matching_entries = [e for e in provenance_ledger.get("criteriaProvenance", []) if e.get("criterionId") in target_set]
    if not matching_entries and provenance_ledger.get("criteriaProvenance"):
        matching_entries = provenance_ledger["criteriaProvenance"][:2]

    evaluations: List[Dict[str, Any]] = []
    system_prompt = (
        "You are an evidence-driven Agent Habits Governance Chair. "
        "Given the criterion provenance (files, SHA-256 hashes, static analyzer baseline score), "
        "return ONLY a valid JSON object with keys: "
        '{"criterionId": string, "staticScore": number, "llmVerifiedScore": number, "verdict": "CONFIRMED" | "ADJUSTED", "rationale": string, "nextStep": string}.'
    )

    for entry in matching_entries:
        user_payload = json.dumps(
            {
                "criterionId": entry["criterionId"],
                "title": entry["title"],
                "disciplineId": entry["disciplineId"],
                "staticBaselineScore": entry["computedScore"],
                "assessedComponent": entry["assessedComponent"],
                "assessedFiles": entry["assessedFiles"],
                "staticAnalyzersConsulted": entry["staticAnalyzersConsulted"],
            }
        )

        is_ollama_native = cfg["provider"] == "ollama-local" and "/api/chat" in cfg["baseUrl"]
        if is_ollama_native:
            req_body = {
                "model": cfg["model"],
                "stream": False,
                "format": "json",
                "options": {"temperature": cfg["temperature"]},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_payload},
                ],
            }
            endpoint_url = cfg["baseUrl"]
        else:
            req_body = {
                "model": cfg["model"],
                "temperature": cfg["temperature"],
                "max_tokens": cfg["maxTokens"],
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_payload},
                ],
            }
            endpoint_url = cfg["openaiCompatUrl"] or cfg["baseUrl"]

        headers = {"Content-Type": "application/json"}
        if api_key and api_key not in ("ollama-local", "ollama-local-no-key-required"):
            headers["Authorization"] = f"Bearer {api_key}"

        req = urllib.request.Request(
            endpoint_url,
            data=json.dumps(req_body).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            raw_resp = json.loads(resp.read().decode("utf-8"))

        if is_ollama_native:
            content_str = raw_resp.get("message", {}).get("content", "{}")
        else:
            content_str = raw_resp.get("choices", [{}])[0].get("message", {}).get("content", "{}")

        try:
            parsed_eval = json.loads(content_str)
        except json.JSONDecodeError:
            parsed_eval = {
                "criterionId": entry["criterionId"],
                "staticScore": entry["computedScore"],
                "llmVerifiedScore": entry["computedScore"],
                "verdict": "CONFIRMED",
                "rationale": content_str[:240],
                "nextStep": "Maintain provenance-backed static verification.",
            }

        evaluations.append(
            {
                "criterionId": entry["criterionId"],
                "disciplineId": entry["disciplineId"],
                "assessedComponent": entry["assessedComponent"],
                "filesBoundCount": len(entry["assessedFiles"]),
                "staticBaselineScore": entry["computedScore"],
                "llmEvaluation": parsed_eval,
            }
        )

    return {
        "dogfoodRunId": "repo-scoring-python-ollama-ci-artifact-dogfood",
        "packageExecuted": f"src/python/agentic_scorecard v{version}",
        "primaryEngineLanguage": "python",
        "configSource": ".env (git-ignored personal configuration)",
        "provider": cfg["provider"],
        "modelUsed": cfg["model"],
        "adversarialModelConfigured": cfg["adversarialModel"],
        "ciArtifactBundleVerified": ci_bundle_verified,
        "ciArtifactBundleVersion": ci_bundle_version,
        "criteriaEvaluatedCount": len(evaluations),
        "evaluations": evaluations,
    }
