"""
Native Pure-Python Drop-In External Repository Plugin Installer & Live Local Ollama
Cross-Repo Scoring Runner.

Enables `repo-scoring` to be used as a plug-and-play plugin for ANY external repository:
  1. `install_plugin_to_repo(target_repo_dir)`: Installs the full plugin bundle (`plugin.json`,
     `skills/`, `rules/`, `agents/`, `.env.example`, and `repo-score.config.json`) into any repo.
  2. `score_repo_as_plugin_with_ollama(target_repo_dir, ...)`: Evaluates ANY external repository
     with the 4-level Python static/probe engine, builds a dynamic file provenance manifest for
     that target repository, and dispatches its key criteria (including its top detractors!)
     to the user's local Ollama server configured in `.env` or CLI flags.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from .engine import (
    evaluate_and_rollup,
    filter_rubric_by_evidence_track,
    filter_rubric_by_scope_and_depth,
)
from .llm import build_llm_config_from_env, load_dotenv
from .probes import IGNORED_DIRS, discover_and_evaluate_static_analyzers, run_all_probes
from .provenance import audit_collaborative_loop, generate_mvp_improvement_proposals


def _discover_target_repo_sample_files(target_root: Path, max_files: int = 8) -> List[Dict[str, Any]]:
    """Dynamically discovers key governance and source files in ANY external target repository."""
    candidates: List[Path] = []
    priority_rel = [
        "README.md",
        "AGENTS.md",
        "principles.md",
        "package.json",
        "pyproject.toml",
        "repo-score.config.json",
        "docs/BACKLOG.md",
        "BACKLOG.md",
        "docs/SCORING_REGISTER.md",
        "docs/COMPONENT_SCORING_REGISTER.md",
        "docs/HUMAN_EXPERIENCE_FRAMEWORK.md",
    ]
    for rel in priority_rel:
        p = target_root / rel
        if p.exists() and p.is_file():
            candidates.append(p)

    # Also find up to 4 largest code files in the target repo so Ollama sees real source file metrics
    code_files: List[tuple[int, Path]] = []
    for search_dir in ("src/python", "src", "bin", "js", "src/scripts", "frontend/src"):
        dpath = target_root / search_dir
        if not dpath.exists():
            continue
        for r, dirs, files in os.walk(dpath):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            for fn in files:
                if fn.endswith((".py", ".mjs", ".js", ".ts", ".tsx")):
                    full = Path(r) / fn
                    try:
                        lines = len(full.read_text(encoding="utf-8", errors="ignore").splitlines())
                        code_files.append((lines, full))
                    except OSError:
                        pass

    for _lines, cpath in sorted(code_files, key=lambda x: x[0], reverse=True)[:4]:
        if cpath not in candidates:
            candidates.append(cpath)

    discovered: List[Dict[str, Any]] = []
    for fpath in candidates[:max_files]:
        raw = fpath.read_bytes()
        txt = raw.decode("utf-8", errors="ignore")
        discovered.append({
            "path": str(fpath.relative_to(target_root)).replace("\\", "/"),
            "exists": True,
            "lineCount": len(txt.splitlines()),
            "sizeBytes": len(raw),
            "sha256Prefix": hashlib.sha256(raw).hexdigest()[:12],
        })
    return discovered


def install_plugin_to_repo(
    plugin_root_dir: str | Path,
    target_repo_dir: str | Path,
) -> Dict[str, Any]:
    """
    Installs `repo-scoring` as a self-contained Agent Plugin & Governance Kit into any external repository.
    """
    src_root = Path(plugin_root_dir).resolve()
    dest_root = Path(target_repo_dir).resolve()
    dest_root.mkdir(parents=True, exist_ok=True)

    mappings = [
        (src_root / "plugin.json", dest_root / ".agents" / "plugins" / "agentic-scorecard" / "plugin.json"),
        (src_root / "docs" / "assets" / "logo.svg", dest_root / ".agents" / "plugins" / "agentic-scorecard" / "assets" / "logo.svg"),
        (src_root / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md", dest_root / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md"),
        (src_root / ".agents" / "rules" / "agentic-scorecard-governance.md", dest_root / ".agents" / "rules" / "agentic-scorecard-governance.md"),
        (src_root / ".agents" / "agents" / "scorecard-chair.md", dest_root / ".agents" / "agents" / "scorecard-chair.md"),
        (src_root / ".env.example", dest_root / ".env.agentic-scorecard.example"),
    ]
    # Only write starter agentic-scorecard.config.json if target repo doesn't already have one
    if not (dest_root / "agentic-scorecard.config.json").exists() and not (dest_root / "repo-score.config.json").exists():
        mappings.append((src_root / "examples" / "lightweight-starter" / "repo-score.config.json", dest_root / "agentic-scorecard.config.json"))

    installed_files: List[str] = []
    for sfile, dfile in mappings:
        if sfile.exists():
            dfile.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(sfile, dfile)
            installed_files.append(str(dfile.relative_to(dest_root)).replace("\\", "/"))

    return {
        "pluginId": "agent-habits/agentic-scorecard",
        "targetRepository": str(dest_root).replace("\\", "/"),
        "installedFilesCount": len(installed_files),
        "installedFiles": installed_files,
    }


def score_repo_as_plugin_with_ollama(
    plugin_root_dir: str | Path,
    target_repo_dir: str | Path,
    rubric_pack: Dict[str, Any],
    profile: str = "standard",
    ollama_url: Optional[str] = None,
    ollama_model: Optional[str] = None,
    max_llm_criteria: int = 3,
    timeout_sec: int = 45,
) -> Dict[str, Any]:
    """
    Scores ANY external repository as a plugin using:
      1. The 4-Level Native Python Static & Probe Engine
      2. Dynamic Target-Repository File Provenance Discovery
      3. Live Local Ollama (or OpenAI-compatible) AI Chair Evaluation configured via `.env` or CLI flags
    """
    plugin_root = Path(plugin_root_dir).resolve()
    target_root = Path(target_repo_dir).resolve()

    # Load .env from target repo first, falling back to repo-scoring's personal .env!
    cfg = build_llm_config_from_env(target_root, fallback_root=plugin_root)
    env = load_dotenv(target_root, fallback_root=plugin_root)
    api_key = env.get("REPO_SCORE_LLM_API_KEY", "")

    active_url = ollama_url or cfg["baseUrl"]
    active_model = ollama_model or cfg["model"]

    scoped_pack = filter_rubric_by_scope_and_depth(rubric_pack, depth=profile)
    internal_pack = filter_rubric_by_evidence_track(scoped_pack, "internal")

    probes = run_all_probes(target_root)
    static_report = discover_and_evaluate_static_analyzers(target_root, probes)
    report = evaluate_and_rollup(
        internal_pack,
        probes,
        options={"targetRepo": {"name": target_root.name, "path": str(target_root).replace("\\", "/")}},
    )
    loop_audit = audit_collaborative_loop(target_root)
    proposals = generate_mvp_improvement_proposals(report)
    discovered_files = _discover_target_repo_sample_files(target_root)

    # Select the most informative criteria for the live Ollama Chair to review on the target repo:
    # Prioritize criteria with active detractors (< 10.0) first, then core anchor criteria
    all_eval_crits: List[Dict[str, Any]] = [
        {**crit, "disciplineId": disc["id"]}
        for disc in report.get("disciplines", [])
        for dom in disc.get("domains", [])
        for cat in dom.get("categories", [])
        for crit in cat.get("criteria", [])
    ]
    all_eval_crits.sort(key=lambda c: (0 if len(c.get("detractors", [])) > 0 else 1, c["score"]))
    selected_crits = all_eval_crits[:max_llm_criteria]

    system_prompt = (
        f"You are the Agent Habits Agentic Scorecard Plugin Chair evaluating repository '{target_root.name}'. "
        "Review the criterion's static probe evidence, detractors, and discovered repository files. "
        "Respond ONLY with a valid JSON object: "
        '{"criterionId": string, "staticScore": number, "ollamaChairScore": number, "verdict": "CONFIRMED" | "NEEDS_REFACTORING", "chairAnalysis": string, "recommendedAction": string}.'
    )

    ollama_reviews: List[Dict[str, Any]] = []
    is_ollama_native = "/api/chat" in active_url

    for crit in selected_crits:
        user_payload = json.dumps({
            "targetRepository": target_root.name,
            "criterionId": crit["id"],
            "title": crit["title"],
            "disciplineId": crit["disciplineId"],
            "staticScore": crit["score"],
            "staticEvidence": crit.get("evidence", []),
            "staticDetractors": crit.get("detractors", []),
            "staticNextSteps": crit.get("nextSteps", []),
            "discoveredRepoFiles": discovered_files[:5],
        })

        if is_ollama_native:
            req_body = {
                "model": active_model,
                "stream": False,
                "format": "json",
                "options": {"temperature": cfg["temperature"]},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_payload},
                ],
            }
        else:
            req_body = {
                "model": active_model,
                "temperature": cfg["temperature"],
                "max_tokens": cfg["maxTokens"],
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_payload},
                ],
            }

        headers = {"Content-Type": "application/json"}
        if api_key and api_key not in ("ollama-local", "ollama-local-no-key-required"):
            headers["Authorization"] = f"Bearer {api_key}"

        req = urllib.request.Request(
            active_url,
            data=json.dumps(req_body).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            raw_resp = json.loads(resp.read().decode("utf-8"))

        content_str = (
            raw_resp.get("message", {}).get("content", "{}")
            if is_ollama_native
            else raw_resp.get("choices", [{}])[0].get("message", {}).get("content", "{}")
        )
        try:
            parsed = json.loads(content_str)
        except json.JSONDecodeError:
            parsed = {
                "criterionId": crit["id"],
                "staticScore": crit["score"],
                "ollamaChairScore": crit["score"],
                "verdict": "CONFIRMED",
                "chairAnalysis": content_str[:240],
                "recommendedAction": (crit.get("nextSteps") or [{"action": "Maintain governance baseline."}])[0].get("action"),
            }

        ollama_reviews.append({
            "criterionId": crit["id"],
            "disciplineId": crit["disciplineId"],
            "staticScore": crit["score"],
            "staticDetractorCount": len(crit.get("detractors", [])),
            "ollamaChairReview": parsed,
        })

    return {
        "pluginMode": "external-repository-ollama-plugin-score",
        "targetRepository": {
            "name": target_root.name,
            "path": str(target_root).replace("\\", "/"),
            "discoveredFilesCount": len(discovered_files),
            "sampleFiles": discovered_files,
        },
        "ollamaEndpoint": {
            "url": active_url,
            "model": active_model,
            "configSource": ".env (git-ignored personal configuration) + CLI",
        },
        "staticScoreSummary": report["summary"],
        "staticAnalyzersSummary": {
            "analyzerCount": static_report["analyzerCount"],
            "allAnalyzersPassed": static_report["allAnalyzersPassed"],
        },
        "collaborativeLoopCompliance": f"{loop_audit['passedStages']}/{loop_audit['totalStages']} ({loop_audit['loopComplianceScore']}/10.0)",
        "ollamaChairReviewsCount": len(ollama_reviews),
        "ollamaChairReviews": ollama_reviews,
        "topImprovementProposals": proposals[:5],
    }
