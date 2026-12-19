/**
 * Human-Agent Collaborative Governance Loop, MVP Improvement Proposal Generator &
 * Multi-Repo Workspace Portfolio Benchmark Engine.
 *
 * Codifies the exact 8-Stage Human-Above-the-Loop Collaborative Workflow used to build
 * `repo-scoring` into an executable evaluator, generates ranked human-reviewable
 * Improvement Proposals (`PROP-01`..`PROP-08`), and benchmarks sibling repositories.
 */

import fs from 'node:fs';
import path from 'node:path';
import { evaluateAndRollup } from './rollup-engine.mjs';

export const COLLABORATIVE_LOOP_STAGES = [
  {
    stage: 1,
    id: 'verbatim-human-prompt-ledger',
    title: 'Verbatim Human Prompt & Intent Capture',
    check: (root) =>
      
      fs.existsSync(path.join(root, 'docs', 'HUMAN_PROMPT_LEDGER.md')) ||
      fs.existsSync(path.join(root, 'docs', 'VISION_AND_ORIGIN.md'))
  },
  {
    stage: 2,
    id: 'architectural-decision-records',
    title: 'Architectural Decision Records (ADR Lineage)',
    check: (root) =>
      (fs.existsSync(path.join(root, 'docs', 'adr')) &&
        fs.readdirSync(path.join(root, 'docs', 'adr')).some((f) => f.endsWith('.md'))) ||
      fs.existsSync(path.join(root, 'docs', 'FRAMEWORK_ARCHITECTURE.md'))
  },
  {
    stage: 3,
    id: 'pm-hierarchy-decomposition',
    title: 'Initiative -> Epic -> Story -> Task PM Hierarchy',
    check: (root) =>
      fs.existsSync(path.join(root, 'docs', 'PROJECT_MANAGEMENT.md')) ||
      fs.existsSync(path.join(root, 'docs', 'PACKAGING_AND_DISTRIBUTION.md')) ||
      fs.existsSync(path.join(root, 'docs', 'HUMAN_EXPERIENCE_FRAMEWORK.md'))
  },
  {
    stage: 4,
    id: 'tracked-engineering-backlog',
    title: 'Prioritized Engineering Backlog (BL-XX / TASK-XX)',
    check: (root) =>
      fs.existsSync(path.join(root, 'docs', 'BACKLOG.md')) ||
      fs.existsSync(path.join(root, 'BACKLOG.md')) ||
      fs.existsSync(path.join(root, 'src/portal', 'ROADMAP.md'))
  },
  {
    stage: 5,
    id: 'stored-execution-plans',
    title: 'Stored Step-by-Step Execution Plans',
    check: (root) =>
      (fs.existsSync(path.join(root, 'docs', 'plans')) &&
        fs.readdirSync(path.join(root, 'docs', 'plans')).some((f) => f.endsWith('.md'))) ||
      fs.existsSync(path.join(root, 'docs', 'EVALUATION_PLAN_LOCK.md'))
  },
  {
    stage: 6,
    id: 'bounded-agent-habits-and-skills',
    title: 'Bounded Agent Instructions, Skills & Rules',
    check: (root) =>
      fs.existsSync(path.join(root, 'AGENTS.md')) ||
      fs.existsSync(path.join(root, '.agents', 'skills')) ||
      fs.existsSync(path.join(root, 'principles.md'))
  },
  {
    stage: 7,
    id: 'multi-mode-scoring-and-adversarial-audit',
    title: 'Multi-Mode Self-Scoring & Adversarial Evidence Audit',
    check: (root) =>
      fs.existsSync(path.join(root, 'rubrics', 'evaluation-plan.lock.yaml')) ||
      fs.existsSync(path.join(root, 'rubrics', 'evaluation-plan.lock.json')) ||
      fs.existsSync(path.join(root, '.repo-scoring', 'reports', 'self-score.report.json')) ||
      fs.existsSync(path.join(root, 'docs', 'SCORING_REGISTER.md')) ||
      fs.existsSync(path.join(root, 'docs', 'COMPONENT_SCORING_REGISTER.md')) ||
      fs.existsSync(path.join(root, 'reports', 'self-score.report.json'))
  },
  {
    stage: 8,
    id: 'human-reviewable-improvement-proposals',
    title: 'Ranked Improvement Proposal Dossier for Human Sign-Off',
    check: (root) =>
      fs.existsSync(path.join(root, 'private', 'MVP_ASSESSMENT_AND_IMPROVEMENT_PROPOSALS.md')) ||
      fs.existsSync(path.join(root, 'examples', 'SAMPLE_OUTPUTS.md')) ||
      fs.existsSync(path.join(root, '.repo-scoring', 'reports', 'self-score.report.json')) ||
      fs.existsSync(path.join(root, 'reports', 'self-score.report.json'))
  }
];

/**
 * Deterministically audits how well a repository adheres to the 8-Stage
 * Human-Agent Collaborative Governance Loop.
 */
export function auditCollaborativeLoopCompliance(targetDir) {
  const root = path.resolve(targetDir);
  const stageResults = COLLABORATIVE_LOOP_STAGES.map((s) => ({
    stage: s.stage,
    id: s.id,
    title: s.title,
    passed: Boolean(s.check(root))
  }));
  const passedCount = stageResults.filter((s) => s.passed).length;
  const complianceRatio = +(passedCount / COLLABORATIVE_LOOP_STAGES.length).toFixed(2);
  const score = +(2.0 + complianceRatio * 8.0).toFixed(2);

  return {
    targetDir: root.replace(/\\/g, '/'),
    totalStages: COLLABORATIVE_LOOP_STAGES.length,
    passedStages: passedCount,
    complianceRatio,
    loopComplianceScore: score,
    stages: stageResults
  };
}

const PROPOSAL_ENRICHMENT_MAP = {
  'ai.ops.external-agent-and-pipeline-telemetry': {
    title: 'Live External Operational API Fetchers (GitHub Actions, Issues & Linear/Jira)',
    backlogRef: ' (TASK-28)',
    atomicTasks: [
      'Implement src/node/probes/external-api-connectors.mjs using native Node.js fetch with read-only token auth.',
      'Support automatic transformation of GitHub Actions workflow runs and Issue/PR lead-time metrics into external-operational evidence.',
      'Add offline caching and fallback to static attestation files during local disconnected PR runs.'
    ]
  },
  'eng.solid.srp.file-cohesion': {
    title: 'AST-Aware Structural Complexity & Import-Cycle Dependency Analyzer',
    backlogRef: ' (TASK-37)',
    atomicTasks: [
      'Extend probe:srp-file-bounds to parse ES module import graphs and detect circular dependencies.',
      'Compute per-function branching depth / cyclomatic complexity alongside the 320/350-line SRP ceiling.',
      'Emit exact function-level refactoring targets in detractors[] when complexity exceeds threshold.'
    ]
  },
  'qual.testing.suite-completeness': {
    title: 'Seeded Property-Based Chaos & Rollup Topology Fuzz Testing Suite',
    backlogRef: ' (TASK-38)',
    atomicTasks: [
      'Add a seeded PRNG property-based test suite generating 500+ synthetic rubric trees.',
      'Verify monotonicity, hard-ceiling clamping, and gatekeeper invariants across extreme weight and penalty combinations.',
      'Assert deterministic cross-platform report serialization under fuzz load.'
    ]
  },
  'rel.obs.longitudinal-trend-tracking': {
    title: 'Automated Scheduled CI Cron History Persistence & Branch Regression Alerting',
    backlogRef: ' (TASK-39)',
    atomicTasks: [
      'Add .github/workflows/periodic-score.yml running repo-score --mode periodic --cadence weekly.',
      'Persist longitudinal snapshots and auto-open a Governance Alert Issue if any discipline drops by >= 0.25.',
      'Render multi-snapshot SVG trend sparklines inside docs/SCORING_REGISTER.md.'
    ]
  },
  'ai.gov.agent-instructions-and-skills': {
    title: 'Automated 3-Agent Adversarial Debate Orchestrator (Proposer -> Prosecutor -> Arbiter)',
    backlogRef: ' (TASK-13)',
    atomicTasks: [
      'Build src/node/core/multi-agent-debate-runner.mjs chaining buildAgentJudgePrompt and buildAdversarialChallengePrompt.',
      'Support pluggable LLM/subagent adapters so a Proposer Chair score is cross-examined live before Arbiter sign-off.',
      'Record full 3-chair debate transcripts in reports/adversarial-debate.log.json.'
    ]
  },
  'ux.dx.cli-workflow-ergonomics': {
    title: 'Reusable GitHub Composite Action (`action.yml`) with PR Delta Comment Bot',
    backlogRef: ' (TASK-12)',
    atomicTasks: [
      'Create root action.yml packaging src/node/bin/agentic-scorecard.mjs --mode pr-diff --check as a zero-install GitHub Action.',
      'Add a Markdown PR Comment formatter posting Discipline Delta tables, Collateral Impact warnings, and Top Next Steps directly on PRs.',
      'Provide copy-paste workflow examples in docs/templates/instructions/.'
    ]
  },
  'eng.solid.ocp.declarative-extensibility': {
    title: 'On-Demand Loadable Domain Shard Packs for All 64 Cataloged Multi-Industry Domains',
    backlogRef: ' (TASK-14)',
    atomicTasks: [
      'Promote the remaining 50 cataloged domains in docs/DISCIPLINE_AND_DOMAIN_CATALOG.md into modular JSON shards under rubrics/domains/*.domain.json.',
      'Allow repo-score.config.json to dynamically compose custom domain shards without inflating core preset memory.',
      'Add schema validation for standalone domain shard plugins.'
    ]
  },
  'cs.examples.community-and-ci-templates': {
    title: 'One-Command Interactive Adopter Scaffolder (`repo-score --init`)',
    backlogRef: ' (TASK-40)',
    atomicTasks: [
      'Add --init flag to src/node/bin/agentic-scorecard.mjs that inspects an adopter repo and generates a tailored repo-score.config.json.',
      'Automatically copy .agents/skills/agentic-scorecard/SKILL.md and .agents/rules/agentic-scorecard-governance.md into the target project.',
      'Run an initial baseline scan and output the adopter onboarding checklist.'
    ]
  }
};

/**
 * Generates ranked, human-reviewable Improvement Proposals (`PROP-01`..`PROP-08`)
 * from a repository score report and its SDLC-prioritized Next Steps.
 */
export function generateMvpImprovementProposals(report) {
  const prioritized = report.prioritizedNextSteps || [];
  const criterionMetaMap = new Map();

  for (const disc of report.disciplines || []) {
    const discTitle = disc.title || disc.name || disc.id;
    for (const dom of disc.domains || []) {
      for (const cat of dom.categories || []) {
        for (const crit of cat.criteria || []) {
          criterionMetaMap.set(crit.id, {
            criterionTitle: crit.title || crit.name || crit.id,
            disciplineTitle: discTitle,
            detractor: crit.detractors && crit.detractors.length > 0 ? crit.detractors[0].issue: null
          });
        }
      }
    }
  }

  return prioritized.map((step, idx) => {
    const proposalId = `PROP-${String(idx + 1).padStart(2, '0')}`;
    const enrich = PROPOSAL_ENRICHMENT_MAP[step.criterionId] || {
      title: `Advance ${step.criterionName || step.criterionId} to Slot 10`,
      backlogRef: `BL-NEXT-${idx + 1}`,
      atomicTasks: [step.action]
    };
    const meta = criterionMetaMap.get(step.criterionId) || {};
    const detractorText =
      meta.detractor ||
      `Current MVP implementation scores ${step.currentScore.toFixed(2)}/10.00; requires production hardening to reach 10.00.`;
    const approxOverallDelta = +(step.expectedDelta / Math.max(1, report.summary.totalCriteria)).toFixed(2);

    const priorityScore = Number(step.priorityIndex ?? step.priorityScore ?? 1.0);
    const rank = idx + 1;

    return {
      proposalId,
      rank,
      title: enrich.title,
      backlogRef: enrich.backlogRef,
      disciplineId: step.disciplineId,
      disciplineName: meta.disciplineTitle || step.disciplineName || step.disciplineId,
      criterionId: step.criterionId,
      criterionName: meta.criterionTitle || step.criterionName || step.criterionId,
      riskCategory: step.riskCategory,
      priorityScore,
      currentScore: step.currentScore,
      targetScore: step.targetScore,
      expectedCriterionDelta: step.expectedDelta,
      expectedOverallDelta: Math.max(0.03, approxOverallDelta),
      whatIsBringingScoreDown: detractorText,
      proposedAction: step.action,
      rationale: step.horizon || `SDLC Stage (${step.sdlcStage || 'production'}) & Risk Category (${step.riskCategory}) priority index ${priorityScore}`,
      atomicTasks: enrich.atomicTasks,
      humanDecisionOptions: ['APPROVE_FOR_NEXT_SPRINT', 'DEFER_TO_V2_BACKLOG', 'CUSTOMIZE_SCOPE']
    };
  });
}

/**
 * Evaluates a portfolio of repositories across the workspace using the same
 * rubric pack and probe runner to produce a comparative governance matrix.
 */
export function evaluateWorkspacePortfolio(repoEntries, rubricPack, probeRunnerFn) {
  const results = [];
  for (const entry of repoEntries) {
    if (!fs.existsSync(entry.path)) continue;
    const probeResults = probeRunnerFn(entry.path);
    const report = evaluateAndRollup(rubricPack, probeResults, {
      targetRepo: { name: entry.name, path: entry.path.replace(/\\/g, '/') },
      timestamp: '2026-11-22T15:55:00.000Z'
    });
    const loopAudit = auditCollaborativeLoopCompliance(entry.path);
    results.push({
      name: entry.name,
      role: entry.role,
      path: entry.path.replace(/\\/g, '/'),
      finalScore: report.summary.finalScore,
      normalizedPercentage: report.summary.normalizedPercentage,
      tier: report.summary.tier,
      gatekeepersPassed: report.summary.gatekeepersPassed,
      maturityLevel: report.maturity ? report.maturity.level: 'L3_GOVERNED',
      collaborativeLoopStagesPassed: `${loopAudit.passedStages}/${loopAudit.totalStages}`,
      topDiscipline: [...report.disciplines].sort((a, b) => b.score - a.score)[0]?.name || 'N/A',
      primaryNextStep: report.prioritizedNextSteps?.[0]?.action || 'Maintain S-Tier baseline'
    });
  }
  return {
    evaluatedAt: '2026-11-22T15:55:00.000Z',
    totalReposEvaluated: results.length,
    averagePortfolioScore:
      results.length > 0
        ? +(results.reduce((sum, r) => sum + r.finalScore, 0) / results.length).toFixed(2)
       : 0,
    repositories: results
  };
}
