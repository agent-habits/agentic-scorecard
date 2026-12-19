/**
 * Unit Tests: Static Code Analyzer Bridge, Methodical Assessment Provenance Ledger,
 * Script-Controlled LLM Endpoint Orchestrator & 5-Gear Adaptive Sliding Scale.
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  discoverAndEvaluateStaticAnalyzers,
  buildAssessmentProvenanceLedger,
  resolveSlidingScaleGear,
  validateLlmEndpointConfig,
  orchestrateScriptedLlmScoring,
  generatePresetPacks,
  runAllProbes
} from '../../src/node/index.mjs';
import { executeCli } from '../../src/node/bin/agentic-scorecard.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runStaticAnalyzersProvenanceAndLlmOrchestratorTests() {
  const { comprehensivePack } = generatePresetPacks();
  const probeResults = runAllProbes(ROOT_DIR);

  // 1. Static Code Analyzer Discovery & Tool Outcome Criterion (`qual.static.analyzer-adoption-and-outcomes`)
  const staticAnalysis = discoverAndEvaluateStaticAnalyzers(ROOT_DIR, probeResults);
  assert.equal(staticAnalysis.requiresLlm, false, 'Expected static analysis to require 0 LLM calls');
  assert.ok(staticAnalysis.analyzerCount >= 4, `Expected >= 4 static analyzers detected in repo-scoring, got ${staticAnalysis.analyzerCount}`);
  assert.equal(staticAnalysis.allAnalyzersPassed, true, 'Expected all static analyzers to pass with 0 errors');
  assert.ok(staticAnalysis.computedCriterionScore >= 8.0, 'Expected >= 8.0 static analyzer adoption & outcome score');

  const staticCritEval = probeResults['qual.static.analyzer-adoption-and-outcomes'];
  assert.ok(staticCritEval, 'Expected probe evaluation for qual.static.analyzer-adoption-and-outcomes');
  assert.ok(staticCritEval.score >= 8.0, `Expected >= 8.0, got ${staticCritEval.score}`);

  // 2. Methodical Assessment Provenance Ledger (`docs/reports/assessment-provenance.ledger.json`)
  const ledger = buildAssessmentProvenanceLedger(ROOT_DIR, comprehensivePack, probeResults, staticAnalysis, null);
  assert.equal(ledger.ledgerId, 'repo-scoring-assessment-provenance-ledger');
  assert.ok(ledger.summary.totalCriteriaAssessed >= 24, `Expected >= 24 criteria in provenance ledger, got ${ledger.summary.totalCriteriaAssessed}`);
  assert.equal(ledger.summary.evaluatedWithoutLlmCount, ledger.summary.totalCriteriaAssessed);
  assert.equal(ledger.summary.evaluatedWithScriptedLlmCount, 0);

  const staticCritProvenance = ledger.criteriaProvenance.find((c) => c.criterionId === 'qual.static.analyzer-adoption-and-outcomes');
  assert.ok(staticCritProvenance, 'Expected provenance entry for qual.static.analyzer-adoption-and-outcomes');
  assert.equal(staticCritProvenance.assessedComponent, 'drift-and-static-analyzers');
  assert.ok(staticCritProvenance.assessedFiles.some((f) => f.path === 'tests/validate-drift.mjs' && f.exists && f.sha256Prefix));

  // 3. 5-Gear Adaptive Sliding Scale (`lite` <-> `standard` <-> `comprehensive`)
  const gear1 = resolveSlidingScaleGear('lite', { noLlm: true });
  const gear2 = resolveSlidingScaleGear('standard', { noLlm: true });
  const gear3 = resolveSlidingScaleGear('comprehensive', { noLlm: true });
  const gear4 = resolveSlidingScaleGear('standard', { noLlm: false, hasLlmEndpoints: true });
  const gear5 = resolveSlidingScaleGear('comprehensive', { noLlm: false, hasLlmEndpoints: true });

  assert.equal(gear1.gear, 1);
  assert.equal(gear1.useLlmEndpoints, false);
  assert.equal(gear2.gear, 2);
  assert.equal(gear3.gear, 3);
  assert.equal(gear4.gear, 4);
  assert.equal(gear4.useLlmEndpoints, true);
  assert.equal(gear5.gear, 5);
  assert.equal(gear5.useLlmEndpoints, true);

  // 4. Script-Controlled LLM Endpoint Config Validation & Envelope Orchestration
  const templatePath = path.join(ROOT_DIR, 'docs', 'templates', 'instructions', 'llm-endpoints.template.json');
  assert.ok(fs.existsSync(templatePath), 'Expected docs/templates/instructions/llm-endpoints.template.json to exist');
  const llmConfig = JSON.parse(fs.readFileSync(templatePath, 'utf8'));

  const validCheck = validateLlmEndpointConfig(llmConfig);
  assert.equal(validCheck.valid, true, `Expected template LLM config to validate: ${validCheck.errors.join('; ')}`);

  // Reject hardcoded secret API keys
  const badConfig = { endpoints: [{ id: 'bad', provider: 'openai-compatible', model: 'gpt-4.1', apiKey: 'sk-hardcoded-secret' }] };
  const badCheck = validateLlmEndpointConfig(badConfig);
  assert.equal(badCheck.valid, false, 'Expected hardcoded apiKey to be rejected in favor of apiKeyEnvVar');

  const orchestrated = orchestrateScriptedLlmScoring(comprehensivePack, ledger, probeResults, llmConfig);
  assert.equal(orchestrated.totalEnvelopesGenerated, 4, 'Expected 4 target criteria envelopes generated from template config');
  assert.ok(orchestrated.criteriaEnvelopes[0].boundProvenance.assessedFiles.length >= 1, 'Expected envelope bound to exact provenance files');
  assert.ok(orchestrated.criteriaEnvelopes[0].promptDigest, 'Expected deterministic SHA-256 prompt digest on envelope');

  // 5. CLI Non-LLM Static Scoring (`--no-llm`) vs Scripted LLM Config (`--llm-config`)
  const staticCliRes = executeCli(['--target', ROOT_DIR, '--profile', 'lite', '--no-llm', '--no-write']);
  assert.equal(staticCliRes.exitCode, 0);
  assert.equal(staticCliRes.report.slidingScaleGear.gear, 1);
  assert.equal(staticCliRes.llmOrchestration, null);

  const hybridCliRes = executeCli(['--target', ROOT_DIR, '--profile', 'comprehensive', '--llm-config', templatePath, '--no-write']);
  assert.equal(hybridCliRes.exitCode, 0);
  assert.equal(hybridCliRes.report.slidingScaleGear.gear, 5);
  assert.equal(hybridCliRes.llmOrchestration.totalEnvelopesGenerated, 4);
}
