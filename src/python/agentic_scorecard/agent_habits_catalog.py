"""Verbatim 7 Agent Habits Catalog & Domain Review Helper for the Command Center Portal."""
from __future__ import annotations

import html
from typing import Any, Dict, List

AGENT_HABITS_VERBATIM = (
    (1, "Clearly Bounded Role", "habits.h1-clearly-bounded-role", "https://agent-habits.github.io/habits/habit-1/", "Effective agents serve a narrowly defined function within a larger system. They are designed to reduce ambiguity in a specific domain, not to own outcomes end to end. A bounded role limits blast radius, clarifies expectations, and makes failures observable rather than mysterious."),
    (2, "Embedded in Workflows", "habits.h2-embedded-in-workflows", "https://agent-habits.github.io/habits/habit-2/", "Agents create the most value when they operate inside existing workflows rather than above or outside them. They translate unstructured input into structured signals that downstream systems, automation, or humans can act on. They do not replace pipelines, policies, or execution engines."),
    (3, "Explicit Constraints", "habits.h3-explicit-constraints", "https://agent-habits.github.io/habits/habit-3/", "Effective agents operate under clearly defined permissions, limitations, and escalation paths. Constraints are part of the interface. They define what the agent may do directly, what requires approval, and what is explicitly forbidden. Without constraints, autonomy becomes ambiguity."),
    (4, "Defers Irreversibility", "habits.h4-defers-irreversibility", "https://agent-habits.github.io/habits/habit-4/", "Agents can propose, recommend, summarize, and explain. They defer irreversible actions to humans or policy-controlled systems, especially when uncertainty is high or impact is large. Deferral is treated as a design feature, not a weakness."),
    (5, "Optimizes for System Outcomes", "habits.h5-optimizes-for-system-outcomes", "https://agent-habits.github.io/habits/habit-5/", "Effective agents are evaluated on system-level impact, not local intelligence. Success is measured in reduced cognitive load, improved handoffs, faster resolution, and increased reliability. Clever behavior that degrades the system is not progress."),
    (6, "Progress Through Structure", "habits.h6-progress-through-structure", "https://agent-habits.github.io/habits/habit-6/", "As agentic systems mature, structure increases rather than decreases. Interfaces narrow, permissions tighten, playbooks become explicit, and responsibilities become clearer. Progress looks like predictability, not freedom."),
    (7, "Visible Accountability", "habits.h7-visible-accountability", "https://agent-habits.github.io/habits/habit-7/", "Well-designed agentic systems make ownership clearer, not fuzzier. For meaningful actions, it should be possible to understand why a decision was made, what information was used, and who ultimately owned the outcome. When accountability decreases, the system is regressing."),
)


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def render_portal_agent_habits_cards(dossiers: List[Dict[str, Any]]) -> str:
    """Renders all 7 verbatim Agent Habits cards distinguishing internal-repo vs external-operational criteria."""
    dom_map: Dict[str, Dict[str, Any]] = {}
    if dossiers:
        for disc in dossiers[0].get("comprehensiveReport", {}).get("disciplines") or []:
            if disc.get("id") == "agent-habits":
                dom_map = {dm["id"]: dm for dm in disc.get("domains") or []}
                break

    cards: List[str] = []
    for num, title, dom_id, url, desc in AGENT_HABITS_VERBATIM:
        dm = dom_map.get(dom_id) or {}
        score_txt = f"{float(dm['score']):.2f}/10" if dm.get("score") is not None else "EVALUATED"
        crits = [cr for cat in dm.get("categories") or [] for cr in cat.get("criteria") or []]
        has_ops = any(cr.get("evidenceSource") == "external-operational" for cr in crits)
        crit_pills = "".join(
            f"<span class='pill {'warn' if cr.get('evidenceSource') == 'external-operational' else 'ok'}' title='{_esc(cr.get('operationalNote') or cr.get('title'))}'>"
            f"{_esc(cr['id'])} · {'EXTERNAL OPS' if cr.get('evidenceSource') == 'external-operational' else 'INTERNAL REPO'}</span>"
            for cr in crits
        )
        badge_cls = "warn" if has_ops else "ok"
        badge_txt = f"{score_txt} · MIXED REPO+OPS" if has_ops else f"{score_txt} · INTERNAL REPO"
        cards.append(
            f"<div class='habit-card'>"
            f"<h4><a href='{_esc(url)}' target='_blank' rel='noopener'>{num}. {_esc(title)}</a>"
            f"<span class='pill {badge_cls}'>{_esc(badge_txt)}</span></h4>"
            f"<p class='muted'>{_esc(desc)}</p>"
            f"<div style='display:flex;flex-wrap:wrap;gap:4px;margin-top:6px'>{crit_pills}</div>"
            f"</div>"
        )
    return "".join(cards)
