/**
 * Dedicated Agent Habits Review Section for Static Documentation Site (`docs/site/index.html`).
 *
 * Presents all 7 Agent Habits verbatim with attribution and links to https://agent-habits.github.io/,
 * plus a domain-by-domain scorecard breakdown distinguishing `INTERNAL REPO` checks from
 * `EXTERNAL / OPERATIONAL` evidence that cannot be verified from static repo files alone.
 */

export const AGENT_HABITS_VERBATIM = [
  {
    number: 1,
    title: 'Clearly Bounded Role',
    domainId: 'habits.h1-clearly-bounded-role',
    url: 'https://agent-habits.github.io/habits/habit-1/',
    lead: 'Effective agents serve a narrowly defined function within a larger system.',
    description: 'They are designed to reduce ambiguity in a specific domain, not to own outcomes end to end. A bounded role limits blast radius, clarifies expectations, and makes failures observable rather than mysterious.'
  },
  {
    number: 2,
    title: 'Embedded in Workflows',
    domainId: 'habits.h2-embedded-in-workflows',
    url: 'https://agent-habits.github.io/habits/habit-2/',
    lead: 'Agents create the most value when they operate inside existing workflows rather than above or outside them.',
    description: 'They translate unstructured input into structured signals that downstream systems, automation, or humans can act on. They do not replace pipelines, policies, or execution engines.'
  },
  {
    number: 3,
    title: 'Explicit Constraints',
    domainId: 'habits.h3-explicit-constraints',
    url: 'https://agent-habits.github.io/habits/habit-3/',
    lead: 'Effective agents operate under clearly defined permissions, limitations, and escalation paths.',
    description: 'Constraints are part of the interface. They define what the agent may do directly, what requires approval, and what is explicitly forbidden. Without constraints, autonomy becomes ambiguity.'
  },
  {
    number: 4,
    title: 'Defers Irreversibility',
    domainId: 'habits.h4-defers-irreversibility',
    url: 'https://agent-habits.github.io/habits/habit-4/',
    lead: 'Agents can propose, recommend, summarize, and explain.',
    description: 'They defer irreversible actions to humans or policy-controlled systems, especially when uncertainty is high or impact is large. Deferral is treated as a design feature, not a weakness.'
  },
  {
    number: 5,
    title: 'Optimizes for System Outcomes',
    domainId: 'habits.h5-optimizes-for-system-outcomes',
    url: 'https://agent-habits.github.io/habits/habit-5/',
    lead: 'Effective agents are evaluated on system-level impact, not local intelligence.',
    description: 'Success is measured in reduced cognitive load, improved handoffs, faster resolution, and increased reliability. Clever behavior that degrades the system is not progress.'
  },
  {
    number: 6,
    title: 'Progress Through Structure',
    domainId: 'habits.h6-progress-through-structure',
    url: 'https://agent-habits.github.io/habits/habit-6/',
    lead: 'As agentic systems mature, structure increases rather than decreases.',
    description: 'Interfaces narrow, permissions tighten, playbooks become explicit, and responsibilities become clearer. Progress looks like predictability, not freedom.'
  },
  {
    number: 7,
    title: 'Visible Accountability',
    domainId: 'habits.h7-visible-accountability',
    url: 'https://agent-habits.github.io/habits/habit-7/',
    lead: 'Well-designed agentic systems make ownership clearer, not fuzzier.',
    description: 'For meaningful actions, it should be possible to understand why a decision was made, what information was used, and who ultimately owned the outcome. When accountability decreases, the system is regressing.'
  }
];

export function renderAgentHabitsReviewSection(report, esc) {
  const habitDisc = (report?.disciplines || []).find((d) => d.id === 'agent-habits');
  const domainMap = new Map((habitDisc?.domains || []).map((dm) => [dm.id, dm]));
  const discScore = habitDisc ? Number(habitDisc.score || 0).toFixed(2) : '—';

  const cardsHtml = AGENT_HABITS_VERBATIM.map((h) => {
    const dm = domainMap.get(h.domainId);
    const dmScore = dm ? Number(dm.score || 0).toFixed(2) : '—';
    const criteria = (dm?.categories || []).flatMap((c) => c.criteria || []);
    const criteriaItems = criteria.map((cr) => {
      const isExt = cr.evidenceSource === 'external-operational';
      const badgeCls = isExt ? 'pill' : 'pill pill-blue';
      const trackLabel = isExt ? 'EXTERNAL / OPERATIONAL' : 'INTERNAL REPO';
      const note = cr.operationalNote ? `<div style="font-size:11.5px;color:var(--muted);margin-top:3px">${esc(cr.operationalNote)}</div>` : '';
      return `<li style="margin-bottom:6px"><code>${esc(cr.id)}</code> &mdash; <strong>${Number(cr.score || 0).toFixed(2)}/10</strong> <span class="${badgeCls}">${trackLabel}</span><div>${esc(cr.title)}</div>${note}</li>`;
    }).join('') || '<li style="color:var(--muted)">Enable comprehensive tier to evaluate all Habit domain criteria.</li>';

    return `
          <article class="card" style="margin:0;background:var(--surface-alt)">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:6px">
              <div>
                <span class="pill">Habit ${h.number}</span>
                <h3 style="margin:6px 0 2px;font-size:1.02rem"><a href="${esc(h.url)}" target="_blank" rel="noopener">${esc(h.title)}</a></h3>
              </div>
              <span class="pill pill-blue">${dmScore} / 10</span>
            </div>
            <blockquote style="margin:6px 0;padding-left:10px;border-left:2px solid var(--accent);font-style:italic;color:var(--text)">${esc(h.lead)}</blockquote>
            <p style="margin:6px 0 8px;color:var(--muted);font-size:12.5px">${esc(h.description)}</p>
            <div style="font-size:11.5px;color:var(--muted);margin-bottom:6px">Domain: <code>${esc(h.domainId)}</code></div>
            <ul style="margin:0;padding-left:18px;font-size:12px">${criteriaItems}</ul>
          </article>`;
  }).join('');

  return `
      <section id="agent-habits-review" class="card" aria-labelledby="agent-habits-heading">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:8px">
          <h2 id="agent-habits-heading" style="margin:0">5. Agent Habits Review &mdash; The Seven Habits Applied in Practice (<code>${discScore} / 10</code>)</h2>
          <a class="pill" href="https://agent-habits.github.io/" target="_blank" rel="noopener">Attribution: Agent Habits (agent-habits.github.io) &nearr;</a>
        </div>
        <p style="color:var(--muted);margin-top:0">
          Verbatim principles from <a href="https://agent-habits.github.io/" target="_blank" rel="noopener"><strong>The Seven Habits of Highly Effective Agents</strong></a>, modeled 1:1 as 7 governance domains under the <code>agent-habits</code> discipline. Static checks verify <code>INTERNAL REPO</code> guardrails directly from repository files, while <code>EXTERNAL / OPERATIONAL</code> criteria flag runtime behaviors (production incident ownership, live human-in-the-loop deferral compliance, and system throughput) that cannot be proven from static code alone without operational telemetry feeds.
        </p>
        <div class="grid-2">${cardsHtml}</div>
      </section>`;
}
