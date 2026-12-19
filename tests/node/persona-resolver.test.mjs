/**
 * Unit Tests: Persona & Context Inheritance Resolver (src/node/core/persona-resolver.mjs)
 */

import assert from 'node:assert/strict';
import { resolveCriterionContext, buildAgentJudgePrompt } from '../../src/node/core/persona-resolver.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';

export function runPersonaResolverTests() {
  const { comprehensivePack } = generatePresetPacks();

  const ctx = resolveCriterionContext(comprehensivePack, 'eng.solid.srp.file-cohesion');
  assert.ok(ctx, 'Expected criterion context to resolve.');
  assert.equal(ctx.lineage.length, 4, 'Expected 4-level lineage (discipline -> domain -> category -> criterion).');
  assert.equal(ctx.lineage[0].level, 'discipline');
  assert.equal(ctx.lineage[1].level, 'domain');
  assert.equal(ctx.lineage[2].level, 'category');
  assert.equal(ctx.lineage[3].level, 'criterion');

  assert.ok(
    ctx.effectivePersona.combinedExpertise.includes('SOLID Principles'),
    'Expected criterion to inherit Discipline expertise.'
  );
  assert.ok(
    ctx.effectivePersona.combinedExpertise.includes('Single Responsibility Principle'),
    'Expected criterion to include its own specialized expertise.'
  );
  assert.equal(ctx.rubricSlots.length, 10, 'Expected 10 rubric slots on resolved context.');

  const prompt = buildAgentJudgePrompt(comprehensivePack, 'eng.solid.srp.file-cohesion', 'Sample target module');
  assert.ok(prompt.includes('# Agent Evaluation Brief:'), 'Expected markdown header in judge prompt.');
  assert.ok(prompt.includes('[5/10 - Minimum Shippable Product (MSP)]'), 'Expected slot 5 MSP anchor in prompt.');
  assert.ok(prompt.includes('[10/10 - AAA / Reference Standard]'), 'Expected slot 10 AAA anchor in prompt.');
}
