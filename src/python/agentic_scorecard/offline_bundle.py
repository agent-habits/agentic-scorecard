"""Air-Gapped On-Demand Offline Markdown Kit (.zip) Builder for Enterprise On-Prem Environments."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

_AGENT_FILES = (
    ".agents/skills/agentic-scorecard/SKILL.md",
    ".agents/rules/agentic-scorecard-governance.md",
    ".agents/agents/scorecard-chair.md",
)
_TEMPLATE_FILES = (
    "docs/templates/instructions/AGENTS.template.md",
    "docs/templates/instructions/copilot-instructions.template.md",
    "rubrics/templates/CUSTOM_DISCIPLINE_TEMPLATE.yaml",
)
_DOC_FILES = (
    "rubrics/source/RUBRIC_FORMAT_SPEC.md",
    "docs/FRAMEWORK_ARCHITECTURE.md",
    "docs/DISCIPLINE_AND_DOMAIN_CATALOG.md",
    "docs/AGENT_HABITS_ALIGNMENT.md",
    "docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md",
)
_QUICKSTART_MD = """# Agentic Scorecard — Air-Gapped Offline Markdown Kit

Zero network access, zero npm/PyPI downloads, and zero external dependencies required.

## Quick Use Inside Any Internal / On-Prem Repository

1. Extract this `.zip` into an `.agentic-scorecard-kit/` directory inside your repository (or merge `.agents/` and `rubrics/` directly).
2. Copy `agentic-scorecard.config.json` to your repository root and adjust `projectName`, `primaryLanguage`, `components[]`, and thresholds.
3. Point your local coding agent (or local Ollama / air-gapped LLM endpoint) at `.agents/skills/agentic-scorecard/SKILL.md` and `rubrics/disciplines/<id>/`.
4. Populate `docs/templates/operational/` JSON files for offline CI/ticket/attestation scoring without network telemetry calls.

Verify integrity anytime against `MANIFEST.json` SHA-256 digests.
"""
_VALID_TIERS = ("lite", "standard", "comprehensive", "full-catalog")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _resolve_tier_scope(
    root: Path, tier: str, disciplines: Optional[List[str]]
) -> tuple[str, List[str], Optional[Set[str]]]:
    norm_tier = tier if tier in _VALID_TIERS else "full-catalog"
    manifest_p = root / "rubrics" / "tiers" / f"{norm_tier}.manifest.json"
    tier_discs: List[str] = []
    allowed_crit_paths: Optional[Set[str]] = None
    if manifest_p.is_file():
        mdata = json.loads(manifest_p.read_text(encoding="utf-8"))
        tier_discs = [str(d) for d in (mdata.get("disciplineIds") or [])]
        if norm_tier != "full-catalog":
            allowed_crit_paths = {str(p).replace("\\", "/") for p in (mdata.get("criteriaPaths") or [])}
    elif (root / "rubrics" / "disciplines").is_dir():
        tier_discs = sorted(d.name for d in (root / "rubrics" / "disciplines").iterdir() if d.is_dir())

    if disciplines:
        req = [d.strip() for d in disciplines if d.strip()]
        selected = req
        if allowed_crit_paths is not None:
            allowed_crit_paths = {
                p for p in allowed_crit_paths
                if p.split("/")[2] in set(selected)
            }
    else:
        selected = tier_discs
    return norm_tier, selected, allowed_crit_paths


def _collect_payload_files(
    root: Path,
    target_cfg: Optional[Dict[str, Any]] = None,
    tier: str = "full-catalog",
    disciplines: Optional[List[str]] = None,
    include_agents: bool = True,
    include_templates: bool = True,
    include_docs: bool = True,
) -> tuple[Dict[str, bytes], Dict[str, Any]]:
    """Collects verified configurable rubrics, agent kits, docs, and operational templates."""
    norm_tier, selected_discs, allowed_crit_paths = _resolve_tier_scope(root, tier, disciplines)
    files: Dict[str, bytes] = {}
    selected_set = set(selected_discs)

    starter = root / "examples" / "lightweight-starter" / "repo-score.config.json"
    if starter.is_file():
        files["agentic-scorecard.config.json"] = starter.read_bytes()
    if target_cfg is not None:
        files["agentic-scorecard.config.json"] = (json.dumps(target_cfg, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    optional_groups = (
        (include_agents, _AGENT_FILES),
        (include_templates, _TEMPLATE_FILES),
        (include_docs, _DOC_FILES),
    )
    for enabled, rel_list in optional_groups:
        if not enabled:
            continue
        for rel in rel_list:
            src = root / rel
            if src.is_file():
                files[rel] = src.read_bytes()

    if include_templates:
        ops_dir = root / "docs" / "templates" / "operational"
        if ops_dir.is_dir():
            for fp in sorted(ops_dir.iterdir()):
                if fp.is_file():
                    files[f"docs/templates/operational/{fp.name}"] = fp.read_bytes()

    for meta_rel in ("rubrics/registry.yaml", "rubrics/calibration.yaml"):
        mp = root / meta_rel
        if mp.is_file():
            files[meta_rel] = mp.read_bytes()
    tiers_dir = root / "rubrics" / "tiers"
    if tiers_dir.is_dir():
        for fp in sorted(tiers_dir.glob("*.manifest.yaml")):
            if norm_tier == "full-catalog" or fp.name == f"{norm_tier}.manifest.yaml":
                files[f"rubrics/tiers/{fp.name}"] = fp.read_bytes()

    disc_root = root / "rubrics" / "disciplines"
    if disc_root.is_dir():
        for ddir in sorted(disc_root.iterdir()):
            if not ddir.is_dir() or (selected_set and ddir.name not in selected_set):
                continue
            for fp in sorted(list(ddir.rglob("*.md")) + list(ddir.rglob("*.yaml"))):
                rel_p = str(fp.relative_to(root)).replace("\\", "/")
                if allowed_crit_paths is not None and "/criteria/" in rel_p and rel_p not in allowed_crit_paths:
                    continue
                files[rel_p] = fp.read_bytes()

    files["OFFLINE_QUICKSTART.md"] = _QUICKSTART_MD.encode("utf-8")
    options = {
        "tier": norm_tier,
        "disciplines": selected_discs,
        "includeAgents": include_agents,
        "includeTemplates": include_templates,
        "includeDocs": include_docs,
    }
    return files, options


def build_offline_markdown_zip(
    out_path: str | Path | None = None,
    repo_root: Optional[str | Path] = None,
    target_repo: Optional[str | Path] = None,
    tier: str = "full-catalog",
    disciplines: Optional[List[str]] = None,
    include_agents: bool = True,
    include_templates: bool = True,
    include_docs: bool = True,
) -> Dict[str, Any]:
    """Generates an on-demand air-gapped Markdown + rubric + skill `.zip` payload with toggles."""
    root = Path(repo_root).resolve() if repo_root else Path(__file__).resolve().parents[3]
    dest = Path(out_path).resolve() if out_path else (root / ".repo-scoring" / "exports" / "agentic-scorecard-offline-kit.zip")
    dest.parent.mkdir(parents=True, exist_ok=True)

    target_cfg: Optional[Dict[str, Any]] = None
    if target_repo:
        tr = Path(target_repo).resolve()
        for name in ("agentic-scorecard.config.json", "repo-score.config.json", ".repo-score.json"):
            cand = tr / name
            if cand.is_file():
                try:
                    target_cfg = json.loads(cand.read_text(encoding="utf-8-sig"))
                except json.JSONDecodeError:
                    target_cfg = None
                break

    payload, options = _collect_payload_files(
        root,
        target_cfg=target_cfg,
        tier=tier,
        disciplines=disciplines,
        include_agents=include_agents,
        include_templates=include_templates,
        include_docs=include_docs,
    )
    safe_keys = sorted(k for k in payload if not k.startswith(("private/", ".git/", ".repo-scoring/")))
    checksums = {k: _sha256_bytes(payload[k]) for k in safe_keys}
    lock_file = root / "rubrics" / "evaluation-plan.lock.yaml"
    rubric_fp = "compiled"
    if lock_file.is_file():
        from .yaml_codec import loads_yaml
        rubric_fp = str((loads_yaml(lock_file.read_text(encoding="utf-8")) or {}).get("rubricFingerprint", "compiled"))

    manifest = {
        "bundleId": "agentic-scorecard-offline-markdown-kit",
        "version": "1.0.0",
        "airGapped": True,
        "externalRuntimeDependencies": 0,
        "rubricFingerprint": rubric_fp,
        "bundleOptions": options,
        "filesCount": len(safe_keys) + 1,
        "checksums": checksums,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in safe_keys:
            zi = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, payload[rel])
        mzi = zipfile.ZipInfo("MANIFEST.json", date_time=(2026, 1, 1, 0, 0, 0))
        mzi.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(mzi, manifest_bytes)

    return {
        "zipPath": str(dest).replace("\\", "/"),
        "bytes": dest.stat().st_size,
        "filesCount": len(safe_keys) + 1,
        "disciplineRubricsCount": sum(1 for k in safe_keys if k.startswith("rubrics/disciplines/") and (k.endswith("/discipline.yaml") or k.endswith("/discipline.md"))),
        "rubricFingerprint": rubric_fp,
        "bundleOptions": options,
    }
