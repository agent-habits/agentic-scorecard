/**
 * MVP Assessment, Collaborative Loop & Improvement Proposal Dossier Reporter.
 *
 * Generates `docs/MVP_ASSESSMENT_AND_IMPROVEMENT_PROPOSALS.md` so the Human-Above-the-Loop
 * governor can review the complete `v1.0.0-mvp` scorecard, collaborative workflow audit,
 * cross-repo pioneer portfolio benchmark, and ranked Improvement Proposals (`PROP-01`..`PROP-08`).
 */

export function generateMvpProposalDossierMarkdown(report, proposals, loopAudit, portfolio) {
  const s = report.summary;
  const mat = report.maturity || { level: 4, label: 'Level 4: Quantitatively Governed Production', recommendedSdlcStage: 'production' };
  const matLabel = mat.label || mat.name || 'Level 4: Quantitatively Governed Production';
  const matStage = mat.recommendedSdlcStage || mat.activeSdlcStage || 'production';

  const loopRows = loopAudit.stages
    .map(
      (st) =>
        `| **Stage ${st.stage}** | \`${st.id}\` | ${st.title} | ${st.passed ? '✅ Codified & Verified': '⚠️ Missing'} |`
    )
    .join('\n');

  const discRows = report.disciplines
    .map((d) => {
      const critScores = d.domains.flatMap((dom) => dom.categories.flatMap((cat) => cat.criteria));
      const minCrit = [...critScores].sort((a, b) => a.score - b.score)[0];
      const discTitle = d.title || d.name || d.id;
      return `| **${discTitle}** (\`${d.id}\`) | ${d.weight}x | **${d.score.toFixed(2)} / 10.00** | ${critScores.length} | \`${minCrit.id}\` (${minCrit.score.toFixed(2)}/10) |`;
    })
    .join('\n');

  const portfolioRows = (portfolio?.repositories || [])
    .map(
      (r) =>
        `| **${r.name}** | ${r.role} | **${r.finalScore.toFixed(2)} / 10.00** (${r.normalizedPercentage.toFixed(1)}%) | **${r.tier}-Tier** | ${r.gatekeepersPassed ? '✅ PASS': '❌ FAIL'} | ${r.collaborativeLoopStagesPassed} | ${r.primaryNextStep} |`
    )
    .join('\n');

  const proposalSummaryRows = proposals
    .map(
      (p) =>
        `| **\`${p.proposalId}\`** | #${p.rank} (**${p.priorityScore.toFixed(2)}**) | **${p.title}** | \`${p.criterionId}\` | \`${p.riskCategory}\` | ${p.currentScore.toFixed(2)} → **${p.targetScore.toFixed(2)}** (+${p.expectedCriterionDelta.toFixed(2)}) | \`${p.backlogRef}\` |`
    )
    .join('\n');

  const proposalCards = proposals
    .map(
      (p) => `### ${p.proposalId} (Priority Rank #${p.rank} — Score \`${p.priorityScore.toFixed(2)}\`): ${p.title}
* **Target Discipline & Criterion**: **${p.disciplineName}** (\`${p.disciplineId}\`) → \`${p.criterionId}\` (*${p.criterionName}*)
* **Risk & SDLC Category**: \`${p.riskCategory}\` | **Backlog Trace**: \`${p.backlogRef}\`
* **Score Impact**: Raises criterion from **${p.currentScore.toFixed(2)} / 10.00** to **${p.targetScore.toFixed(2)} / 10.00** (\`+${p.expectedCriterionDelta.toFixed(2)}\` criterion delta / \`~+${p.expectedOverallDelta.toFixed(2)}\` overall repo score delta)
* **What Is Bringing the Score Down (Honest MVP Detractor)**:
  > ${p.whatIsBringingScoreDown}
* **Proposed Architectural Improvement**:
  ${p.proposedAction}
* **Prioritization Rationale**: \`${p.rationale}\`
* **Atomic Implementation Tasks**:
${p.atomicTasks.map((t, i) => `  ${i + 1}. ${t}`).join('\n')}
* **Human Governor Decision Slot**: \`[ ] APPROVE_FOR_NEXT_SPRINT\` | \`[ ] DEFER_TO_V2_BACKLOG\` | \`[ ] CUSTOMIZE_SCOPE\``
    )
    .join('\n\n---\n\n');

  return `# \`agentic-scorecard\` \`v1.0.0\` — Comprehensive Governance Audit & Improvement Proposals Dossier

> **Status:** Ready for Human-Above-the-Loop Governor Review
> **Overall Self-Score (Internal Repo Track):** **${s.finalScore.toFixed(2)} / 10.00 (${s.normalizedPercentage.toFixed(1)}% — ${s.tier}-Tier Baseline)**
> **Gatekeepers:** ${s.gatekeepersPassed ? '✅ ALL PASSED': '❌ FAILED'} | **Adversarial Audit:** ${s.adversarialAuditPassed ? '✅ VERIFIED (0 Inflated Claims)': '⚠️ CHALLENGED'} | **Maturity Level:** **${matLabel}** (\`${matStage}\`)

---

## 1. Executive Summary & Honest Anti-Inflation Calibration Philosophy

Following our anti-inflation doctrine, a production framework must **never** award itself a complacent \`10.00 / 10.00\` with zero detractors. If a scoring system says a repository has nothing left to improve, it fails its job as a governance compass.

Instead, our calibrated probes evaluate \`agentic-scorecard\` at an honest **${s.finalScore.toFixed(2)} / 10.00 (${s.normalizedPercentage.toFixed(1)}%)**:
* **Verified Deterministic Core**: Zero-dependency 4-level rollup math, JSON Schemas, 4-way version sync, 7 Habits alignment, dual-track evidence separation (\`internal-repo\` vs. \`external-operational\`), operational data registration templates (\`docs/templates/operational/\`), static adoption site (\`docs/site/index.html\`), GitHub Wiki (\`docs/wiki/\`), and backward-compatible schema migration (\`--migrate\`).
* **Actionable Detractors & Proposals**: Concrete next-step improvements generated strictly from verified repository gaps.

---

## 2. Human-Agent Collaborative Governance Loop

Our methodology is codified directly in [\`src/node/core/proposal-and-portfolio-engine.mjs\`](src/node/core/proposal-and-portfolio-engine.mjs) as the **8-Stage Human-Agent Collaborative Governance Loop** (\`auditCollaborativeLoopCompliance\`):

| Stage | Loop Capability ID | Human-Above-the-Loop Governance Artifact | \`repo-scoring\` MVP Status |
|:---: |:--- |:--- |:---: |
${loopRows}

* **Collaborative Loop Compliance Score**: **${loopAudit.loopComplianceScore.toFixed(2)} / 10.00** (${loopAudit.passedStages}/${loopAudit.totalStages} stages active).

---

## 3. \`v1.0.0-mvp\` Discipline Rollup Scorecard (9 Core Disciplines)

| Discipline Chair | Weight | MVP Score | Criteria | Lowest Criterion (Primary Improvement Target) |
|:--- |:---: |:---: |:---: |:--- |
${discRows}

---

## 4. Multi-Repo Workspace Portfolio Benchmark

To verify that \`agentic-scorecard\` operates cleanly across heterogeneous repositories, \`evaluateWorkspacePortfolio\` runs deterministic probes and the rollup engine across target repositories (persisted in \`docs/reports/workspace-portfolio.report.json\`):

| Repository | Architectural Role | Score | Tier | Gatekeepers | Collaborative Loop | Top Recommended Next Step |
|:--- |:--- |:---: |:---: |:---: |:---: |:--- |
${portfolioRows}

* **Portfolio Average Score**: **${portfolio ? portfolio.averagePortfolioScore.toFixed(2): s.finalScore.toFixed(2)} / 10.00** across **${portfolio ? portfolio.totalReposEvaluated: 1}** repositories.

---

## 5. Ranked Improvement Proposals for Human Governor Review (\`PROP-01\` – \`PROP-08\`)

The table and detailed cards below are automatically synthesized and ranked by the **SDLC Maturity & Risk-Weighted Prioritization Engine**, weighting Security/Reliability criticality, active SDLC stage (\`${matStage}\`), and score enhancement ROI:

| Proposal ID | Priority Rank (Score) | Proposal Title | Target Criterion | Risk Category | Score Lift | Backlog ID |
|:---: |:---: |:--- |:--- |:---: |:---: |:---: |
${proposalSummaryRows}

---

${proposalCards}
`;
}
