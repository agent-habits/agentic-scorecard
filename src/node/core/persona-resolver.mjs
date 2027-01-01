/**
 * Persona & Context Inheritance Resolver.
 *
 * Resolves the combined agent persona, authoritative docs, best practices,
 * considerations, and evaluation methodology from:
 *   Level 1 (Discipline) -> Level 2 (Domain) -> Level 3 (Category) -> Level 4 (Criterion)
 */

function uniqueList(arrays) {
  const seen = new Set();
  const result = [];
  for (const arr of arrays) {
    if (!Array.isArray(arr)) continue;
    for (const item of arr) {
      if (!seen.has(item)) {
        seen.add(item);
        result.push(item);
      }
    }
  }
  return result;
}

export function resolveCriterionContext(rubricPack, criterionId) {
  if (!rubricPack || !Array.isArray(rubricPack.disciplines)) {
    throw new Error('Invalid rubricPack passed to resolveCriterionContext.');
  }

  for (const disc of rubricPack.disciplines) {
    for (const dom of disc.domains || []) {
      for (const cat of dom.categories || []) {
        for (const crit of cat.criteria || []) {
          if (crit.id === criterionId) {
            return {
              criterionId: crit.id,
              title: crit.title,
              lineage: [
                { level: 'discipline', id: disc.id, title: disc.title, role: disc.persona.role },
                { level: 'domain', id: dom.id, title: dom.title, role: dom.persona.role },
                { level: 'category', id: cat.id, title: cat.title, role: cat.persona.role },
                { level: 'criterion', id: crit.id, title: crit.title, role: crit.persona.role }
              ],
              effectivePersona: {
                primaryRole: crit.persona.role,
                chairChain: `${disc.persona.role} -> ${dom.persona.role} -> ${cat.persona.role} -> ${crit.persona.role}`,
                personality: crit.persona.personality || cat.persona.personality || dom.persona.personality || disc.persona.personality,
                combinedExpertise: uniqueList([
                  disc.persona.expertise,
                  dom.persona.expertise,
                  cat.persona.expertise,
                  crit.persona.expertise
                ])
              },
              docsToFollow: uniqueList([
                disc.docsToFollow,
                dom.docsToFollow,
                cat.docsToFollow,
                crit.docsToFollow
              ]),
              bestPractices: uniqueList([
                disc.bestPractices,
                dom.bestPractices,
                cat.bestPractices,
                crit.bestPractices
              ]),
              considerations: uniqueList([
                disc.considerations,
                dom.considerations,
                cat.considerations,
                crit.considerations
              ]),
              evaluationMethods: uniqueList([
                disc.evaluationMethods,
                dom.evaluationMethods,
                cat.evaluationMethods,
                crit.evaluationMethods
              ]),
              isGatekeeper: Boolean(crit.isGatekeeper),
              minRequiredScore: crit.minRequiredScore || (crit.isGatekeeper ? 8.0: 5.0),
              rubricSlots: crit.rubricSlots
            };
          }
        }
      }
    }
  }

  return null;
}

export function buildAgentJudgePrompt(rubricPack, criterionId, targetSummary = '') {
  const ctx = resolveCriterionContext(rubricPack, criterionId);
  if (!ctx) {
    throw new Error(`Criterion '${criterionId}' not found in rubric pack '${rubricPack.id}'.`);
  }

  const slotLines = ctx.rubricSlots
    .map((s) => s.isBlank
      ? `  - [${s.score}/10 - ${s.label}]: (Optional blank rank slot)`
      : `  - [${s.score}/10 - ${s.label}]: ${s.expectation} (Examples: ${s.examples.join('; ')})`)
    .join('\n');

  return [
    `# Agent Evaluation Brief: ${ctx.title} (${ctx.criterionId})`,
    `## Inherited Chair Lineage`,
    `${ctx.effectivePersona.chairChain}`,
    `## Active Persona & Tone`,
    `- **Role**: ${ctx.effectivePersona.primaryRole}`,
    `- **Personality**: ${ctx.effectivePersona.personality}`,
    `- **Expertise**: ${ctx.effectivePersona.combinedExpertise.join(', ')}`,
    `## Authoritative Docs to Follow`,
    ...ctx.docsToFollow.map((d) => `- ${d}`),
    `## Best Practices & Considerations`,
    ...ctx.bestPractices.map((b) => `- [Best Practice] ${b}`),
    ...ctx.considerations.map((c) => `- [Consideration] ${c}`),
    `## 1-10 Behavioral Rubric Slots`,
    slotLines,
    targetSummary ? `## Target Artifact Summary\n${targetSummary}`: ''
  ]
    .filter(Boolean)
    .join('\n');
}
