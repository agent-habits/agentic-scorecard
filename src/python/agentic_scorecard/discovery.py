"""Canonical Out-of-the-Box Repository Discovery & Initialization Engine.

Classifies repo type, selects applicable disciplines/domains with explicit
inclusion/exclusion reasons, drafts/persists tailored configuration, and renders
coding-agent setup playbooks — reusing existing profile/archetype walkers.
"""

from __future__ import annotations

import copy, json, os, re, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .probes_extended import detect_repo_archetypes
from .repo_config import DEFAULT_IGNORE_DIRS, ensure_repo_scoring_workspace, load_repo_config, suggest_repo_config_and_integrations

DISCOVERY_SCHEMA_VERSION = "1.0.0"

_CORE_ALWAYS = (
    ("engineering-design", "Core architecture, modularity, and static structure apply to all software repos."),
    ("quality", "Testing, verification, and regression protection apply to all maintained repos."),
    ("reliability", "Security, persistence, and operational safety checks apply to all repos."),
    ("product", "Governance, prioritization, and traceability apply to all maintained repos."),
    ("financial", "Asset hygiene, dependency weight, and maintenance efficiency apply broadly."),
    ("customer-success", "Documentation, onboarding, and contributor clarity apply to all repos."),
    ("agent-habits", "Human-above-the-loop workflow habits apply to all agent-assisted repos."),
)
_CORE_IDS = {d for d, _ in _CORE_ALWAYS} | {"user-experience", "ai-agent-development"}
_UI_EXT_SET = {".html", ".htm", ".css", ".scss", ".tsx", ".jsx", ".vue", ".svelte", ".astro"}
_AI_NAME_RE = re.compile(r"(?:^|/)(?:\.agents?|\.cursor|agents\.md|claude\.md|copilot-instructions|prompts?|llm|ollama|openai|anthropic|gemini|mcp|langchain|evals?)(?:$|/|[-_.])", re.I)
_AI_DEP_RE = re.compile(r"\b(?:openai|anthropic|google-genai|google-generativeai|langchain|llamaindex|ollama|mcp|litellm|transformers|torch|vllm)\b", re.I)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _scan_discovery_signals(root: Path, prof: Dict[str, Any]) -> Dict[str, Any]:
    ui_hits: List[str] = []
    ai_hits: List[str] = []
    code_count = doc_count = 0
    manifests: List[str] = []
    for dirpath, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in sorted(dirs) if d not in DEFAULT_IGNORE_DIRS and not d.endswith(".egg-info")]
        for fn in sorted(filenames):
            fp = Path(dirpath) / fn
            rel = str(fp.relative_to(root)).replace("\\", "/")
            low, suf = rel.lower(), fp.suffix.lower()
            if suf in (".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".cs", ".rb"):
                code_count += 1
            if suf in (".md", ".rst", ".adoc"):
                doc_count += 1
            if suf in _UI_EXT_SET and not low.startswith(".repo-scoring/") and len(ui_hits) < 8:
                ui_hits.append(rel)
            if _AI_NAME_RE.search(low) and len(ai_hits) < 8:
                ai_hits.append(rel)
            if fn in ("package.json", "pyproject.toml", "requirements.txt", "Cargo.toml", "go.mod") and fp.stat().st_size <= 65536:
                try:
                    manifests.append(fp.read_text(encoding="utf-8", errors="ignore"))
                except OSError:
                    pass
    if _AI_DEP_RE.search("\n".join(manifests)) and "manifest:ai-dependency" not in ai_hits:
        ai_hits.append("manifest:ai-dependency")
    if prof.get("agentDocs") and not ai_hits:
        ai_hits.extend(prof["agentDocs"][:2])
    return {
        "hasUi": bool(ui_hits), "uiSignals": ui_hits,
        "hasAiAgents": bool(ai_hits), "aiAgentSignals": sorted(set(ai_hits))[:8],
        "hasDocsOnly": code_count == 0 and doc_count > 0,
        "codeFileCount": code_count, "docFileCount": doc_count,
    }


def _classify_repo_type(ext_discs: List[str], sig: Dict[str, Any]) -> str:
    if "gameplay-mechanics" in ext_discs or "game-development" in ext_discs:
        return "game-interactive"
    if "scientific-methodology" in ext_discs or "data-ml-ai" in ext_discs:
        return "data-ml-project"
    if sig["hasDocsOnly"] and not sig["hasUi"] and not sig["hasAiAgents"]:
        return "documentation-site"
    if sig["hasUi"] and sig["hasAiAgents"]:
        return "web-application-ai"
    if sig["hasUi"]:
        return "web-application"
    if sig["hasAiAgents"]:
        return "ai-agent-system"
    if "cli-devtools" in ext_discs or (sig["codeFileCount"] > 0 and not sig["hasUi"]):
        return "cli-or-library"
    return "general-software"


def discover_repository_setup(target_dir: str | Path = ".", *, profile: str = "comprehensive") -> Dict[str, Any]:
    """Runs fast, read-only discovery to classify repo type, select disciplines/domains, and draft config."""
    t0 = time.perf_counter()
    root = Path(target_dir).resolve()
    suggestion = suggest_repo_config_and_integrations(root)
    prof = suggestion["detectedProfile"]
    arch = detect_repo_archetypes(root, prof=prof)
    sig = _scan_discovery_signals(root, prof)
    ext_discs = list(arch.get("recommendedExtendedDisciplines") or [])
    repo_type = _classify_repo_type(ext_discs, sig)

    included: List[Dict[str, str]] = [{"id": d, "category": "core", "reason": r} for d, r in _CORE_ALWAYS]
    excluded: List[Dict[str, str]] = []
    excluded_domains: List[Dict[str, str]] = []

    if sig["hasUi"]:
        included.append({"id": "user-experience", "category": "core", "reason": f"Detected UI/web surface files ({', '.join(sig['uiSignals'][:3])})."})
    else:
        excluded.append({"id": "user-experience", "category": "core", "reason": "No HTML/CSS/frontend UI files detected (headless CLI/library/docs repo)."})
        for dom_id in ("ux.reporting-and-visualization", "ux.accessibility-and-inclusivity"):
            excluded_domains.append({"id": dom_id, "disciplineId": "user-experience", "reason": "Skipped visual/accessibility UX domains (no UI surface detected)."})

    if sig["hasAiAgents"]:
        included.append({"id": "ai-agent-development", "category": "core", "reason": f"Detected AI/agent files or dependencies ({', '.join(sig['aiAgentSignals'][:3])})."})
    else:
        excluded.append({"id": "ai-agent-development", "category": "core", "reason": "No AI/LLM/agent SDK dependencies, prompts, or agent instruction files detected."})

    for ext_id in ext_discs:
        included.append({"id": ext_id, "category": "extended", "reason": f"Activated by archetype detection ({repo_type})."})

    discovery_block = {
        "schemaVersion": DISCOVERY_SCHEMA_VERSION, "mode": "auto", "repoType": repo_type,
        "archetypes": list(arch.get("archetypes") or []),
        "includedDisciplines": [d["id"] for d in included],
        "excludedDisciplines": [d["id"] for d in excluded],
        "excludedDomains": [d["id"] for d in excluded_domains],
        "autoGenerated": True, "discoveredAt": _utc_now_iso(),
    }
    generated_cfg = copy.deepcopy(suggestion["suggestedConfig"])
    generated_cfg["extends"] = profile if profile != "full-catalog" else "comprehensive"
    generated_cfg["discovery"] = discovery_block
    target_rel = str(root).replace("\\", "/")
    agent_workflow = [
        {"step": 1, "title": "Run Discovery Setup", "command": f"python scorecard.py --discover --target {target_rel} --format md"},
        {"step": 2, "title": "Review Selected Disciplines & Exclusions", "command": "Confirm included/excluded disciplines and domains before committing root config."},
        {"step": 3, "title": "Persist Tailored Root Config (Optional)", "command": f"python scorecard.py --init-config --target {target_rel}"},
        {"step": 4, "title": "Execute Tailored Governance Scan", "command": f"python scorecard.py --target {target_rel} --feedback-report"},
    ]
    return {
        "schemaVersion": DISCOVERY_SCHEMA_VERSION, "targetRepo": target_rel, "repoName": root.name,
        "repoType": repo_type, "archetypes": discovery_block["archetypes"], "signals": sig,
        "includedDisciplines": included, "excludedDisciplines": excluded, "excludedDomains": excluded_domains,
        "discovery": discovery_block, "generatedConfig": generated_cfg, "agentWorkflow": agent_workflow,
        "configFound": suggestion["configFound"], "existingConfigPath": suggestion["existingConfigPath"],
        "discoveryMs": round((time.perf_counter() - t0) * 1000.0, 2),
    }


def render_discovery_agent_playbook(plan: Dict[str, Any]) -> str:
    """Renders a concise Markdown initialization playbook directly from a JSON discovery plan."""
    lines = [
        f"# Discovery & Initialization Plan — `{plan['repoName']}`", "",
        f"* **Detected Repo Type:** `{plan['repoType']}`",
        f"* **Archetypes:** `{', '.join(plan['archetypes']) or 'general'}`",
        f"* **Existing Config:** `{plan.get('existingConfigPath') or 'none (first-run auto-discovery)'}`",
        f"* **Discovery Time:** `{plan.get('discoveryMs', 0):.1f} ms`", "",
        "## Included Disciplines", "",
        *[f"* **`{i['id']}`** ({i['category']}): {i['reason']}" for i in (plan.get("includedDisciplines") or [])],
        "", "## Excluded Disciplines", "",
        *([f"* **`{i['id']}`**: {i['reason']}" for i in (plan.get("excludedDisciplines") or [])] or ["* None — all core disciplines apply."]),
    ]
    if plan.get("excludedDomains"):
        lines.extend(["", "## Excluded Domains", "", *[f"* **`{d['id']}`** (`{d['disciplineId']}`): {d['reason']}" for d in plan["excludedDomains"]]])
    lines.extend(["", "## Agent / Script Orchestration Steps", "", *[f"{s['step']}. **{s['title']}**: `{s['command']}`" for s in (plan.get("agentWorkflow") or [])]])
    return "\n".join(lines) + "\n"


def write_discovered_config(
    target_dir: str | Path,
    plan: Dict[str, Any],
    *,
    target_scope: str = "workspace",
    overwrite: bool = False,
) -> Dict[str, Any]:
    """Persists discovered config safely to `.repo-scoring/config.json` or root `agentic-scorecard.config.json`."""
    root = Path(target_dir).resolve()
    cfg_payload = plan.get("generatedConfig") or {}
    if target_scope == "root":
        dest = root / "agentic-scorecard.config.json"
        if dest.exists() and not overwrite:
            return {"written": False, "scope": "root", "configPath": str(dest).replace("\\", "/"), "reason": "exists-pass-force-to-overwrite"}
        dest.write_text(json.dumps(cfg_payload, indent=2) + "\n", encoding="utf-8", newline="\n")
        return {"written": True, "scope": "root", "configPath": str(dest).replace("\\", "/"), "reason": "initialized-root-config"}
    try:
        dest = Path(ensure_repo_scoring_workspace(root)["workspaceDir"]) / "config.json"
        if dest.exists() and not overwrite:
            return {"written": False, "scope": "workspace", "configPath": str(dest).replace("\\", "/"), "reason": "exists-reused"}
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(cfg_payload, indent=2) + "\n", encoding="utf-8", newline="\n")
        return {"written": True, "scope": "workspace", "configPath": str(dest).replace("\\", "/"), "reason": "auto-saved-workspace-config"}
    except OSError as exc:
        return {"written": False, "scope": "workspace", "configPath": None, "reason": f"read-only-or-unwritable: {exc}"}


def resolve_or_run_discovery(
    target_dir: str | Path = ".",
    *,
    explicit_disciplines: Optional[List[str]] = None,
    explicit_domains: Optional[List[str]] = None,
    auto_discover: bool = True,
    rediscover: bool = False,
    persist_workspace: bool = True,
    profile: str = "comprehensive",
) -> Dict[str, Any]:
    """Resolves active discipline/domain scope from CLI flags, saved config, or first-run auto-discovery."""
    root = Path(target_dir).resolve()
    if explicit_disciplines or explicit_domains:
        return {
            "configSource": "explicit-cli", "reusedSavedDiscovery": False, "repoType": None,
            "includedDisciplines": list(explicit_disciplines or []), "excludedDisciplines": [],
            "excludedDomains": [], "extendedDisciplines": [], "persisted": None, "discoveryApplied": False,
        }
    if profile == "full-catalog":
        return {
            "configSource": "explicit-full-catalog", "reusedSavedDiscovery": False, "repoType": None,
            "includedDisciplines": [], "excludedDisciplines": [], "excludedDomains": [],
            "extendedDisciplines": [], "persisted": None, "discoveryApplied": False,
        }
    if not auto_discover and not rediscover:
        return {
            "configSource": "disabled", "reusedSavedDiscovery": False, "repoType": None,
            "includedDisciplines": [], "excludedDisciplines": [], "excludedDomains": [],
            "extendedDisciplines": [], "persisted": None, "discoveryApplied": False,
        }
    cfg = load_repo_config(root)
    saved_disc = dict(cfg.get("discovery") or {})
    if cfg["configFound"] and not rediscover:
        src = "workspace-config" if (cfg.get("configPath") or "").startswith(".repo-scoring/") else "repo-config"
        inc = list(saved_disc.get("includedDisciplines") or [])
        exc_d = list(saved_disc.get("excludedDisciplines") or [])
        exc_dom = list(saved_disc.get("excludedDomains") or [])
        return {
            "configSource": src, "reusedSavedDiscovery": bool(saved_disc), "repoType": saved_disc.get("repoType"),
            "includedDisciplines": inc, "excludedDisciplines": exc_d, "excludedDomains": exc_dom,
            "extendedDisciplines": [d for d in inc if d not in _CORE_IDS], "configPath": cfg.get("configPath"),
            "persisted": None, "discoveryApplied": bool(inc or exc_d or exc_dom),
        }
    plan = discover_repository_setup(root, profile=profile)
    persisted = write_discovered_config(root, plan, target_scope="workspace", overwrite=rediscover) if persist_workspace else None
    inc = list(plan["discovery"]["includedDisciplines"])
    return {
        "configSource": "auto-discovered", "reusedSavedDiscovery": False, "repoType": plan["repoType"],
        "archetypes": plan["archetypes"], "includedDisciplines": inc,
        "excludedDisciplines": list(plan["discovery"]["excludedDisciplines"]),
        "excludedDomains": list(plan["discovery"]["excludedDomains"]),
        "extendedDisciplines": [d for d in inc if d not in _CORE_IDS],
        "discoveryMs": plan["discoveryMs"], "persisted": persisted, "discoveryApplied": True, "plan": plan,
    }


def filter_pack_by_discovery(pack: Dict[str, Any], discovery_ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Filters a rubric pack cleanly using discovery included/excluded disciplines and domains."""
    if not discovery_ctx or not discovery_ctx.get("discoveryApplied"):
        return pack
    inc = set(discovery_ctx.get("includedDisciplines") or [])
    exc = set(discovery_ctx.get("excludedDisciplines") or [])
    exc_dom = set(discovery_ctx.get("excludedDomains") or [])
    out = copy.deepcopy(pack)
    kept_discs = []
    for d in out.get("disciplines") or []:
        if d["id"] in exc or (inc and d["id"] not in inc):
            continue
        if exc_dom:
            d["domains"] = [dom for dom in (d.get("domains") or []) if dom["id"] not in exc_dom]
        if d.get("domains"):
            kept_discs.append(d)
    out["disciplines"] = kept_discs
    return out


def summarize_discovery_ctx(ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Compact summary safe to attach to CLI outputs, dossiers, and scan job results."""
    return {k: ctx.get(k) for k in ("configSource", "reusedSavedDiscovery", "repoType", "includedDisciplines", "excludedDisciplines", "excludedDomains", "extendedDisciplines", "discoveryMs", "persisted", "discoveryApplied") if k in ctx}
