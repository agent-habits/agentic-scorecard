/**
 * Dedicated Agent Habits Review Section for Static Documentation Site (`docs/site/index.html`).
 *
 * Presents all 7 Agent Habits verbatim in "The Standard" editorial register style with links
 * to https://agent-habits.github.io/, mapping each habit 1:1 to its `agent-habits` rubric domain
 * and distinguishing `INTERNAL REPO` checks from `EXTERNAL / OPERATIONAL` evidence.
 */

export const AGENT_HABITS_VERBATIM = [
  {
    number: 1,
    roman: 'I',
    title: 'Clearly Bounded Role',
    domainId: 'habits.h1-clearly-bounded-role',
    url: 'https://agent-habits.github.io/habits/habit-1/',
    lead: 'Effective agents serve a narrowly defined function within a larger system.',
    description: 'They are designed to reduce ambiguity in a specific domain, not to own outcomes end to end. A bounded role limits blast radius, clarifies expectations, and makes failures observable rather than mysterious.'
  },
  {
    number: 2,
    roman: 'II',
    title: 'Embedded in Workflows',
    domainId: 'habits.h2-embedded-in-workflows',
    url: 'https://agent-habits.github.io/habits/habit-2/',
    lead: 'Agents create the most value when they operate inside existing workflows rather than above or outside them.',
    description: 'They translate unstructured input into structured signals that downstream systems, automation, or humans can act on. They do not replace pipelines, policies, or execution engines.'
  },
  {
    number: 3,
    roman: 'III',
    title: 'Explicit Constraints',
    domainId: 'habits.h3-explicit-constraints',
    url: 'https://agent-habits.github.io/habits/habit-3/',
    lead: 'Effective agents operate under clearly defined permissions, limitations, and escalation paths.',
    description: 'Constraints are part of the interface. They define what the agent may do directly, what requires approval, and what is explicitly forbidden. Without constraints, autonomy becomes ambiguity.'
  },
  {
    number: 4,
    roman: 'IV',
    title: 'Defers Irreversibility',
    domainId: 'habits.h4-defers-irreversibility',
    url: 'https://agent-habits.github.io/habits/habit-4/',
    lead: 'Agents can propose, recommend, summarize, and explain.',
    description: 'They defer irreversible actions to humans or policy-controlled systems, especially when uncertainty is high or impact is large. Deferral is treated as a design feature, not a weakness.'
  },
  {
    number: 5,
    roman: 'V',
    title: 'Optimizes for System Outcomes',
    domainId: 'habits.h5-optimizes-for-system-outcomes',
    url: 'https://agent-habits.github.io/habits/habit-5/',
    lead: 'Effective agents are evaluated on system-level impact, not local intelligence.',
    description: 'Success is measured in reduced cognitive load, improved handoffs, faster resolution, and increased reliability. Clever behavior that degrades the system is not progress.'
  },
  {
    number: 6,
    roman: 'VI',
    title: 'Progress Through Structure',
    domainId: 'habits.h6-progress-through-structure',
    url: 'https://agent-habits.github.io/habits/habit-6/',
    lead: 'As agentic systems mature, structure increases rather than decreases.',
    description: 'Interfaces narrow, permissions tighten, playbooks become explicit, and responsibilities become clearer. Progress looks like predictability, not freedom.'
  },
  {
    number: 7,
    roman: 'VII',
    title: 'Visible Accountability',
    domainId: 'habits.h7-visible-accountability',
    url: 'https://agent-habits.github.io/habits/habit-7/',
    lead: 'Well-designed agentic systems make ownership clearer, not fuzzier.',
    description: 'For meaningful actions, it should be possible to understand why a decision was made, what information was used, and who ultimately owned the outcome. When accountability decreases, the system is regressing.'
  }
];

export function renderAgentHabitsReviewSection(catalogOrReport, esc) {
  const habitDisc = (catalogOrReport?.disciplines || []).find((d) => d.id === 'agent-habits');
  const domainMap = new Map((habitDisc?.domains || []).map((dm) => [dm.id, dm]));

  const rowsHtml = AGENT_HABITS_VERBATIM.map((h) => {
    const dm = domainMap.get(h.domainId);
    const criteria = (dm?.categories || []).flatMap((c) => c.criteria || []);
    const hasExt = criteria.some((cr) => cr.evidenceSource === 'external-operational');
    const trackLabel = hasExt ? 'EXTERNAL / OPERATIONAL' : 'INTERNAL REPO';
    const critList = criteria.map((cr) => {
      const isExt = cr.evidenceSource === 'external-operational';
      const badge = isExt ? '<span class="tag-mono seal">EXTERNAL / OPERATIONAL</span>' : '<span class="tag-mono">INTERNAL REPO</span>';
      return `<li><code>${esc(cr.id)}</code> <span>${esc(cr.title)}</span> ${badge}</li>`;
    }).join('');

    return `
          <li>
            <div class="register-row">
              <span class="reg-num">${h.roman}</span>
              <div class="reg-body">
                <a href="${esc(h.url)}" target="_blank" rel="noopener" class="reg-title">${esc(h.title)} <span aria-hidden="true">&nearr;</span></a>
                <span class="reg-lead">&ldquo;${esc(h.lead)}&rdquo;</span>
                <span class="reg-blurb">${esc(h.description)}</span>
                <details class="crit-det">
                  <summary>Domain <code>${esc(h.domainId)}</code> &mdash; ${criteria.length} rubric criteria &darr;</summary>
                  <ul class="crit-list">${critList || '<li>Evaluated in comprehensive and full-catalog tiers.</li>'}</ul>
                </details>
              </div>
              <span class="reg-cat">${hasExt ? '<span class="tag-mono seal">' + trackLabel + '</span>' : '<span class="tag-mono">' + trackLabel + '</span>'}</span>
            </div>
          </li>`;
  }).join('');

  return `
    <section id="agent-habits-review" class="front-section" aria-labelledby="agent-habits-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 4</span>
          <span class="kicker">Applied Governance Lens</span>
          <h2 id="agent-habits-heading">The Seven Agent Habits Applied in Practice</h2>
          <p>
            Verbatim principles from <a href="https://agent-habits.github.io/" target="_blank" rel="noopener"><strong>Agentic Systems Habits</strong></a>, modeled 1:1 as 7 domains inside the <code>agent-habits</code> discipline.
          </p>
          <p style="font-size:0.88rem">
            Static repository checks verify <code>INTERNAL REPO</code> guardrails directly from code and config. Runtime habits marked <code>EXTERNAL / OPERATIONAL</code> require operational telemetry feeds (ticket velocity, incident ownership, and live deferral logs).
          </p>
          <a href="https://agent-habits.github.io/" target="_blank" rel="noopener" class="btn btn-secondary">Visit Agent Habits &nearr;</a>
        </header>
        <ol class="register">${rowsHtml}
        </ol>
      </div>
    </section>`;
}
