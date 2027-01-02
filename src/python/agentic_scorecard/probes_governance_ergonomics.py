"""Deterministic Read-Only Probes for Governance-Ergonomics Criteria.

Evaluates 4 human-above-the-loop governance ergonomics criteria using 100% pure-Python
read-only file inspection (zero subprocesses, zero network calls, zero third-party deps):
  - `ux.gov.human-readable-policy-and-config`
  - `prod.gov.criterion-justification-and-multi-perspective`
  - `ux.gov.control-plane-discoverability-and-safe-tuning`
  - `ai.gov.human-above-the-loop-policy-coauthoring`
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def _read(path: Path, limit: int = 80000) -> str:
    if not path.is_file():
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")[:limit]
    except OSError:
        return ""


def _score_signals(signals: List[Tuple[bool, str, str, str]]) -> Dict[str, Any]:
    hits = [s for s in signals if s[0]]
    misses = [s for s in signals if not s[0]]
    ratio = len(hits) / max(1, len(signals))
    score = round(2.2 + 7.2 * ratio, 2)
    evidence = [f"Verified {len(hits)}/{len(signals)} governance-ergonomics signals."]
    evidence.extend(f"Present: {s[1]}" for s in hits)
    detractors = [
        {"severity": "minor" if ratio >= 0.5 else "major", "issue": s[2], "impactPoints": round(7.2 / max(1, len(signals)), 2)}
        for s in misses
    ]
    next_steps = [
        {"action": s[3], "expectedDelta": round(7.2 / max(1, len(signals)), 2), "targetScore": min(9.4, round(score + 7.2 / max(1, len(signals)), 2))}
        for s in misses[:3]
    ] or [{"action": "Audit readability, preset ergonomics, and approval-gate E2E coverage on each minor release.", "expectedDelta": 0.4, "targetScore": min(10.0, round(score + 0.4, 2))}]
    return {"score": score, "evidence": evidence, "detractors": detractors, "nextSteps": next_steps}


def _probe_human_readable_policy_and_config(root: Path) -> Dict[str, Any]:
    has_yaml_cfg = any((root / name).is_file() for name in ("scorecard.yaml", "scorecard.yml", "agentic-scorecard.config.yaml", "agentic-scorecard.config.yml"))
    cfg_py = _read(root / "src" / "python" / "agentic_scorecard" / "config_presets.py")
    cfg_mjs = _read(root / "src" / "node" / "core" / "config-loader.mjs")
    has_yaml_support = has_yaml_cfg or ("scorecard.yaml" in cfg_py and "loads_yaml" in cfg_py) or ("scorecard.yaml" in cfg_mjs)
    has_presets = all(p in (cfg_py + cfg_mjs) for p in ("prototype-solo", "team-production", "enterprise-governed", "observe-only"))
    has_explain = "explain_effective_config" in cfg_py or "--config" in _read(root / "src" / "python" / "agentic_scorecard" / "cli_parser.py")
    disc_dir = root / "rubrics" / "disciplines"
    md_rubrics = list(disc_dir.rglob("*.md")) if disc_dir.is_dir() else []
    has_md_policy = len(md_rubrics) >= 1 or (root / "AGENTS.md").is_file()
    return _score_signals([
        (has_yaml_support, "Commented YAML repository config (`scorecard.yaml`) supported or present.", "Missing commented YAML config support (`scorecard.yaml`).", "Add compact commented `scorecard.yaml` support with inline explanations."),
        (has_presets, "Plain-English governance presets (`prototype-solo`..`observe-only`) available.", "Missing named starter governance presets.", "Define starter presets covering solo, team, enterprise, and observe-only postures."),
        (has_explain, "Configuration provenance explainer (`--config explain`) available.", "Missing provenance explainer showing where each setting originated.", "Expose `--config explain` reporting source layer and rationale per knob."),
        (has_md_policy, f"Human-readable Markdown policy/rubric files present ({len(md_rubrics)} rubric shards).", "Missing Markdown-authored policy or rubric documentation.", "Author human-facing policy and rubric guidance in clean Markdown."),
    ])


def _probe_criterion_justification_and_multi_perspective(root: Path) -> Dict[str, Any]:
    disc_dir = root / "rubrics" / "disciplines"
    md_files = sorted(disc_dir.rglob("*.md"))[:40] if disc_dir.is_dir() else []
    sample = "\n".join(_read(p, 12000) for p in md_files)
    adr_dir = root / "docs" / "adr"
    has_adr_narrative = (adr_dir.is_dir() and any(adr_dir.glob("*.md"))) or ("## Justification" in sample and "## What It Means" in sample)
    has_persp = "## Perspectives & Trade-offs" in sample or "When to relax" in sample
    has_refs = "*Why read:*" in sample and "*Agent research hint:*" in sample
    linter_txt = _read(root / "src" / "python" / "agentic_scorecard" / "rubric_authoring.py") + _read(root / "src" / "python" / "agentic_scorecard" / "rubric_linter.py")
    has_readability_gate = "audit_rubric_human_readability" in linter_txt and "readabilityScore" in linter_txt
    return _score_signals([
        (has_adr_narrative, "Policy/decision entries document clear meaning and justification.", "Missing plain-English justification sections in policy or ADR docs.", "Add *What It Means*, *Why It Matters*, and *Justification* to policy definitions."),
        (has_persp, "Multi-perspective trade-offs (incl. *When to relax*) documented.", "Missing competing viewpoints and *when-to-relax* trade-offs.", "Add `## Perspectives & Trade-offs` with canonical, pragmatic, and relaxation views."),
        (has_refs, "Annotated references include *Why read* and *Agent research hint* notes.", "References lack human-facing *Why read* or agent research annotations.", "Annotate reference links with why humans should read them and agent research hints."),
        (has_readability_gate, "Automated human-readability audit enforced inside rubric linter.", "Missing automated readability completeness linting.", "Add `--human-readability` auditing and a minimum score floor in the rubric linter."),
    ])


def _probe_control_plane_discoverability(root: Path) -> Dict[str, Any]:
    strip_txt = _read(root / "src" / "portal" / "app" / "src" / "components" / "PolicyControlStrip.tsx")
    cli_txt = _read(root / "src" / "python" / "agentic_scorecard" / "cli_parser.py")
    has_controls = ("Posture preset" in strip_txt and "Enforcement mode" in strip_txt) or ("add_argument_group" in cli_txt)
    has_cascade_reset = "Reset to inherited" in strip_txt and "Policy precedence cascade" in strip_txt
    sim_txt = _read(root / "src" / "python" / "agentic_scorecard" / "policy_knowledge.py")
    has_simulator = "simulate_policy_change_v1" in sim_txt and "mutated" in sim_txt
    has_rooms_and_tasks = (
        (root / "src" / "portal" / "app" / "src" / "components" / "DisciplineReadingRoom.tsx").is_file()
        and (root / "src" / "portal" / "app" / "src" / "components" / "DomainReadingRoom.tsx").is_file()
        and "AI Models & Cost Throttle" in _read(root / "src" / "portal" / "app" / "src" / "pages" / "SettingsPage.tsx")
    )
    return _score_signals([
        (has_controls, "Plain-English control strip / grouped CLI flags with inline help.", "Controls lack plain-English descriptions or logical grouping.", "Group policy controls and pair every lever with a 1-line plain-English hint."),
        (has_cascade_reset, "Visual scope cascade and 1-click *Reset to inherited* control present.", "Missing inheritance cascade visualization or 1-click reset control.", "Display the full override cascade and offer a 1-click reset to inherited defaults."),
        (has_simulator, "Non-mutating policy impact simulator (`POST /api/v1/policy/simulate`) present.", "Missing dry-run impact preview before saving policy changes.", "Add a strictly read-only simulator estimating score and finding deltas."),
        (has_rooms_and_tasks, "Dedicated Discipline/Domain Reading Rooms and task-grouped Settings present.", "Missing dedicated Reading Rooms or task-grouped Settings tabs.", "Organize Settings by human tasks and link disciplines/domains to Reading Rooms."),
    ])


def _probe_human_policy_coauthoring(root: Path) -> Dict[str, Any]:
    co_txt = _read(root / "src" / "python" / "agentic_scorecard" / "assistant_policy_coauthor.py")
    eng_txt = _read(root / "src" / "python" / "agentic_scorecard" / "assistant_engine.py")
    ui_txt = _read(root / "src" / "portal" / "app" / "src" / "components" / "CopilotApprovalsPanel.tsx")
    has_validator = "validate_policy_diff_params" in co_txt and "propose_policy_diff" in eng_txt
    has_approval_gate = "approved is not True" in co_txt and "PermissionError" in co_txt
    has_diff_card = "Policy diff proposal" in ui_txt and "Approve & apply" in ui_txt and "impactPreview" in co_txt
    has_offline_mode = "static-only" in _read(root / "src" / "python" / "agentic_scorecard" / "cli_parser.py") and "assistant disabled" in eng_txt.lower()
    return _score_signals([
        (has_validator, "Strict allowlist validator for AI-proposed policy diffs present.", "Missing strict schema/allowlist validation on AI policy proposals.", "Validate every AI-proposed policy key and bound before creating an approval."),
        (has_approval_gate, "Non-bypassable human approval gate (`PermissionError` when unapproved).", "AI policy mutations lack a fail-closed human approval gate.", "Require explicit `approved=True` before applying any AI policy diff."),
        (has_diff_card, "Structured Policy Diff Card UI with *Before -> After* and impact preview.", "Missing reviewable diff card with simulated impact before approval.", "Render *Before -> After* table, reasoning, and estimated impact on approval cards."),
        (has_offline_mode, "Graceful offline/disabled fallback when no LLM provider is reachable.", "Missing clean deterministic fallback when LLM endpoints are offline.", "Keep governance usable offline and disable AI co-authoring gracefully."),
    ])


def evaluate_governance_ergonomics_probes(root_dir: str | Path, cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Dict[str, Any]]:
    """Evaluates all 4 governance-ergonomics criteria deterministically without external deps."""
    _ = cfg
    root = Path(root_dir).resolve()
    return {
        "ux.gov.human-readable-policy-and-config": _probe_human_readable_policy_and_config(root),
        "prod.gov.criterion-justification-and-multi-perspective": _probe_criterion_justification_and_multi_perspective(root),
        "ux.gov.control-plane-discoverability-and-safe-tuning": _probe_control_plane_discoverability(root),
        "ai.gov.human-above-the-loop-policy-coauthoring": _probe_human_policy_coauthoring(root),
    }


__all__ = ["evaluate_governance_ergonomics_probes"]
