#!/usr/bin/env node
/**
 * Zero-Dependency Automated Test Runner for agentic-scorecard.
 * Validates both code execution and repository structural discipline.
 */

import { runSchemaValidatorTests } from './node/schema-validator.test.mjs';
import { runPersonaResolverTests } from './node/persona-resolver.test.mjs';
import { runRollupEngineTests } from './node/rollup-engine.test.mjs';
import { runTrendAnalyzerTests } from './node/trend-analyzer.test.mjs';
import { runAdversarialAuditorTests } from './node/adversarial-auditor.test.mjs';
import { runPrioritizationEngineTests } from './node/prioritization-engine.test.mjs';
import { runRoutinesAndScopedConfigTests } from './node/routines-and-scoped-config.test.mjs';
import { runEvidenceTracksAndAiDisciplineTests } from './node/evidence-tracks-and-ai-discipline.test.mjs';
import { runVersionMigrationAndAdoptionTests } from './node/version-migration.test.mjs';
import { runStructuralDisciplineTests } from './node/structural-discipline.test.mjs';
import { runSelfScoringGateTests } from './node/self-scoring-gate.test.mjs';
import { runMvpProposalsAndPortfolioTests } from './node/mvp-proposals-and-portfolio.test.mjs';
import { runPolyglotPackagingAndBundlesTests } from './node/polyglot-packaging-and-bundles.test.mjs';
import { runStaticAnalyzersProvenanceAndLlmOrchestratorTests } from './node/static-analyzers-provenance-and-llm-orchestrator.test.mjs';
import { runDotEnvAndLiveEndpointCompatibilityTests } from './node/dotenv-and-live-endpoint-compatibility.test.mjs';
import { runRubricCompilerAndExtensionsTests } from './node/rubric-compiler-and-extensions.test.mjs';
import { runReportersTests } from './node/reporters.test.mjs';

const suites = [
  { name: 'Suite 01: 4-Level Rubric & Report Schema Validator', fn: runSchemaValidatorTests },
  { name: 'Suite 02: Inherited Agent Persona & Context Resolver', fn: runPersonaResolverTests },
  { name: 'Suite 03: Mathematical Rollup, Ceiling & Gatekeeper Engine', fn: runRollupEngineTests },
  { name: 'Suite 04: Longitudinal Trend Analyzer & Degradation Blocker', fn: runTrendAnalyzerTests },
  { name: 'Suite 05: Adversarial Meta-Scoring & Evidence Cross-Examination', fn: runAdversarialAuditorTests },
  { name: 'Suite 06: SDLC Stage, Maturity & Risk-Weighted Prioritization', fn: runPrioritizationEngineTests },
  { name: 'Suite 07: Scoring Routines, Ticket Intent, Collateral Impact & Scoped Modules', fn: runRoutinesAndScopedConfigTests },
  { name: 'Suite 08: Dual-Track Evidence (Internal Repo vs External Operational) & AI Governance', fn: runEvidenceTracksAndAiDisciplineTests },
  { name: 'Suite 09: Versioned Schemas, Operational Templates, Agent Habits & Migration Engine', fn: runVersionMigrationAndAdoptionTests },
  { name: 'Suite 10: Human-Led Process, PM Hierarchy & Orthogonal Scope/Depth', fn: runStructuralDisciplineTests },
  { name: 'Suite 11: Self-Scoring S-Tier Dogfooding Gate', fn: runSelfScoringGateTests },
  { name: 'Suite 12: Collaborative Governance Loop, MVP Improvement Proposals & Portfolio Benchmark', fn: runMvpProposalsAndPortfolioTests },
  { name: 'Suite 13: Polyglot Packaging (npm, Python, GitHub Action) & Downloadable Bundles Dogfooding', fn: runPolyglotPackagingAndBundlesTests },
  { name: 'Suite 14: Static Code Analyzers, Methodical Provenance Ledger, Scripted LLM Endpoints & Sliding Scale', fn: runStaticAnalyzersProvenanceAndLlmOrchestratorTests },
  { name: 'Suite 15: Git-Ignored .env Config, Universal Endpoint Compatibility & Live Ollama/CI Artifact Dogfooding', fn: runDotEnvAndLiveEndpointCompatibilityTests },
  { name: 'Suite 16: Single-Source Markdown Rubric Compiler, Plan-Lock Auditor & User Extension Hooks', fn: runRubricCompilerAndExtensionsTests },
  { name: 'Suite 17: Markdown, HTML Dashboard & Static Site Reporters', fn: runReportersTests }
];

let passed = 0;
let failed = 0;
const start = Date.now();

console.log('==============================================================');
console.log(' AGENTIC-SCORECARD — AUTOMATED GOVERNANCE & UNIT TEST HARNESS');
console.log('==============================================================');

for (const suite of suites) {
  try {
    suite.fn();
    passed++;
    console.log(`  ✅ PASS: ${suite.name}`);
  } catch (err) {
    failed++;
    console.error(`  ❌ FAIL: ${suite.name}`);
    console.error(`     ${err.message}`);
  }
}

const elapsed = Date.now() - start;
console.log('--------------------------------------------------------------');
console.log(`Suites: ${passed} passed, ${failed} failed, ${suites.length} total (${elapsed} ms)`);
console.log('==============================================================');

if (failed > 0) {
  process.exit(1);
}
