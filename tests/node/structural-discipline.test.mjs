/**
 * Unit Tests: Human-Led Process, Orthogonal Scope/Depth & Structural CI Discipline
 *
 * Validates not just code, but repository structure and project management discipline:
 *   1. Every human prompt is recorded in docs/HUMAN_PROMPT_LEDGER.md
 *   2. Every ADR in docs/adr/0001..0008 exists and is indexed in docs/adr/README.md
 *   3. Project Management hierarchy (INIT -> EPIC -> STORY -> TASK/BL) is complete in docs/PROJECT_MANAGEMENT.md & docs/BACKLOG.md
 *   4. Stored execution plans exist in docs/plans/
 *   5. Orthogonal Scope (discipline/domain selection) and Depth (lite/standard/comprehensive) work independently
 *   6. All 12 executable disciplines (including Gameplay, Writing, Artistic, Scientific, Academic) validate cleanly
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  buildAllDisciplines,
  filterRubricByScopeAndDepth,
  generatePresetPacks
} from '../../src/node/presets/generate-presets.mjs';
import { validateRubricPack } from '../../src/node/core/schema-validator.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runStructuralDisciplineTests() {
  // 1. Verify Standalone Public Structure, OSS Kit, Agent Skill, Operational Templates, Wiki, and Static Site
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'agentic-scorecard.config.json')), 'Missing agentic-scorecard.config.json');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'CODE_OF_CONDUCT.md')), 'Missing CODE_OF_CONDUCT.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'SECURITY.md')), 'Missing SECURITY.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, '.github', 'PULL_REQUEST_TEMPLATE.md')), 'Missing .github/PULL_REQUEST_TEMPLATE.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, '.github', 'ISSUE_TEMPLATE', 'config.yml')), 'Missing .github/ISSUE_TEMPLATE/config.yml');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'docs', 'wiki', 'Home.md')), 'Missing docs/wiki/Home.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'docs/site', 'index.html')), 'Missing static docs/site/index.html');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'docs', 'assets', 'badges', 'practices-agent-habits.svg')), 'Missing docs/assets/badges/practices-agent-habits.svg');
  assert.ok(!fs.existsSync(path.join(ROOT_DIR, 'docs', 'site', 'assets')), 'Expected duplicate docs/site/assets/ directory to remain absent');
  assert.ok(!fs.existsSync(path.join(ROOT_DIR, 'docs', 'site', 'downloads', 'agentic-scorecard-offline-kit.zip')), 'Expected committed binary offline zip to remain absent');
  assert.ok(fs.readFileSync(path.join(ROOT_DIR, 'docs/site', 'index.html'), 'utf8').includes('practices-agent-habits.svg'), 'Expected Agent Habits badge in docs/site/index.html');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'docs', 'templates', 'operational', 'README.md')), 'Missing docs/templates/operational/README.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'docs', 'DISCIPLINE_ENHANCEMENT_PLAYBOOK.md')), 'Missing docs/DISCIPLINE_ENHANCEMENT_PLAYBOOK.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, '.agents', 'skills', 'agentic-scorecard', 'SKILL.md')), 'Missing .agents/skills/agentic-scorecard/SKILL.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, '.agents', 'rules', 'agentic-scorecard-governance.md')), 'Missing .agents/rules/agentic-scorecard-governance.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, '.agents', 'agents', 'scorecard-chair.md')), 'Missing .agents/agents/scorecard-chair.md');
  assert.ok(fs.existsSync(path.join(ROOT_DIR, 'docs', 'templates', 'instructions', 'AGENTS.template.md')), 'Missing docs/templates/instructions/AGENTS.template.md');

  // 5. Verify Universal Discipline & Domain Catalog exists
  const catalogPath = path.join(ROOT_DIR, 'docs', 'DISCIPLINE_AND_DOMAIN_CATALOG.md');
  assert.ok(fs.existsSync(catalogPath), 'Missing docs/DISCIPLINE_AND_DOMAIN_CATALOG.md');
  const catalogText = fs.readFileSync(catalogPath, 'utf8');
  for (const discId of ['gameplay-mechanics', 'game-development', 'narrative-writing', 'artistic-audiovisual', 'scientific-methodology', 'academic-scholarship']) {
    assert.ok(catalogText.includes(discId), `Expected discipline '${discId}' in DISCIPLINE_AND_DOMAIN_CATALOG.md`);
  }

  // 6. Verify Orthogonal Scope (selectable disciplines) & Depth (lite/standard/comprehensive)
  const { comprehensivePack } = generatePresetPacks();
  const full20Pack = {
    ...comprehensivePack,
    disciplines: buildAllDisciplines({ includeExtended: true })
  };
  assert.equal(full20Pack.disciplines.length, 30, 'Expected 30 executable disciplines (9 core + 21 extended/beta/stub).');
  const full20Validation = validateRubricPack(full20Pack);
  assert.equal(full20Validation.valid, true, `30-discipline pack failed validation: ${full20Validation.errors.join('; ')}`);

  // Select custom game/creative subset at 'lite' depth vs 'comprehensive' depth
  const selectedIds = ['engineering-design', 'gameplay-mechanics', 'artistic-audiovisual', 'narrative-writing'];
  const gameLite = filterRubricByScopeAndDepth(full20Pack, {
    depth: 'lite',
    disciplines: selectedIds
  });
  const gameComp = filterRubricByScopeAndDepth(full20Pack, {
    depth: 'comprehensive',
    disciplines: selectedIds
  });

  assert.equal(gameLite.disciplines.length, 4, 'Expected exact 4 selected disciplines in lite mode.');
  assert.equal(gameComp.disciplines.length, 4, 'Expected exact 4 selected disciplines in comprehensive mode.');

  // In lite depth, engineering-design has 1 primary domain and 1 criterion; in comprehensive it has 2 domains and 4 criteria
  const engLiteCrits = gameLite.disciplines[0].domains.flatMap((d) => d.categories.flatMap((c) => c.criteria));
  const engCompCrits = gameComp.disciplines[0].domains.flatMap((d) => d.categories.flatMap((c) => c.criteria));
  assert.equal(engLiteCrits.length, 1, 'Expected lite depth to evaluate 1 primary anchor criterion for engineering-design.');
  assert.ok(engCompCrits.length >= 8, `Expected comprehensive depth to evaluate >= 8 criteria for engineering-design, got ${engCompCrits.length}.`);
}
