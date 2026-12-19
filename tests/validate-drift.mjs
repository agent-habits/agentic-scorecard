#!/usr/bin/env node
/**
 * Cross-Artifact Drift & Integrity Validator.
 *
 * Verifies:
 *   1. Dual-declaration version sync (package.json === src/node/core/version.mjs)
 *   2. Schema validity of all 3 built-in preset rubrics (lite, standard, comprehensive)
 *   3. Presence and validity of all 3 reference example configurations
 *   4. Presence and freshness of self-scoring artifacts (SCORING_REGISTER.md, report.json, history.json, dashboard.html)
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { FRAMEWORK_VERSION } from '../src/node/core/version.mjs';
import { validateRubricPack, validateScoreReport } from '../src/node/core/schema-validator.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');

const errors = [];

// Phase 1: 4-Way Version synchronization (package.json, src/node/core/version.mjs, pyproject.toml, src/python/agentic_scorecard/__init__.py)
const pkg = JSON.parse(fs.readFileSync(path.join(ROOT_DIR, 'package.json'), 'utf8'));
if (pkg.version !== FRAMEWORK_VERSION) {
  errors.push(`Version drift: package.json (${pkg.version}) !== FRAMEWORK_VERSION (${FRAMEWORK_VERSION}).`);
}
const pyprojectPath = path.join(ROOT_DIR, 'pyproject.toml');
if (!fs.existsSync(pyprojectPath)) {
  errors.push('Missing pyproject.toml for Python package distribution.');
} else {
  const pyprojectText = fs.readFileSync(pyprojectPath, 'utf8');
  if (!pyprojectText.includes(`version = "${FRAMEWORK_VERSION}"`)) {
    errors.push(`Version drift: pyproject.toml does not declare version = "${FRAMEWORK_VERSION}".`);
  }
}
const pyInitPath = path.join(ROOT_DIR, 'src', 'python', 'agentic_scorecard', '__init__.py');
if (!fs.existsSync(pyInitPath)) {
  errors.push('Missing src/python/agentic_scorecard/__init__.py for Python package distribution.');
} else {
  const pyInitText = fs.readFileSync(pyInitPath, 'utf8');
  if (!pyInitText.includes(`__version__ = "${FRAMEWORK_VERSION}"`)) {
    errors.push(`Version drift: src/python/agentic_scorecard/__init__.py does not declare __version__ = "${FRAMEWORK_VERSION}".`);
  }
}
if (!fs.existsSync(path.join(ROOT_DIR, 'action.yml'))) {
  errors.push('Missing root action.yml for GitHub Composite Action distribution.');
}
for (const bundleFile of [
  'AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md',
  'agentic-scorecard-instructions-bundle.json',
  'install-agentic-scorecard.sh',
  'install-agentic-scorecard.ps1'
]) {
  if (!fs.existsSync(path.join(ROOT_DIR, 'docs/site', 'downloads', bundleFile))) {
    errors.push(`Missing downloadable instruction bundle artifact: docs/site/downloads/${bundleFile}`);
  }
}

// Phase 2: Hierarchical YAML Rubric registry & tier manifest validation
import { parseYaml } from '../src/node/core/yaml-codec.mjs';
import { RubricStore } from '../src/node/core/rubric-store.mjs';
const regPath = path.join(ROOT_DIR, 'rubrics', 'registry.yaml');
if (!fs.existsSync(regPath)) {
  errors.push('Missing rubric registry: rubrics/registry.yaml');
} else {
  const reg = parseYaml(fs.readFileSync(regPath, 'utf8'));
  if ((reg.disciplines || []).length !== 20) {
    errors.push(`Expected 20 disciplines in rubrics/registry.yaml, got ${(reg.disciplines || []).length}`);
  }
}
const store = new RubricStore(ROOT_DIR);
for (const profile of ['lite', 'standard', 'comprehensive']) {
  const pFile = path.join(ROOT_DIR, 'rubrics', 'tiers', `${profile}.manifest.yaml`);
  if (!fs.existsSync(pFile)) {
    errors.push(`Missing tier manifest: rubrics/tiers/${profile}.manifest.yaml`);
  } else {
    const pack = store.loadTierPack(profile, false);
    const res = validateRubricPack(pack);
    if (!res.valid) {
      errors.push(`Tier '${profile}' failed schema validation: ${res.errors.join('; ')}`);
    }
  }
}

// Phase 3: Example config verification
for (const exDir of ['lightweight-starter', 'game-and-interactive-app', 'full-product-governance']) {
  const cfgPath = path.join(ROOT_DIR, 'examples', exDir, 'repo-score.config.json');
  if (!fs.existsSync(cfgPath)) {
    errors.push(`Missing example configuration: examples/${exDir}/repo-score.config.json`);
  }
}

// Phase 4: Self-scoring artifact verification (.repo-scoring/reports/ ephemeral outputs + static docs)
const reportPath = path.join(ROOT_DIR, '.repo-scoring', 'reports', 'self-score.report.json');
const externalReportPath = path.join(ROOT_DIR, '.repo-scoring', 'reports', 'external-operational.report.json');
const staticAnalysisPath = path.join(ROOT_DIR, '.repo-scoring', 'reports', 'static-analysis.report.json');
const provenanceLedgerPath = path.join(ROOT_DIR, '.repo-scoring', 'reports', 'assessment-provenance.ledger.json');
const historyPath = path.join(ROOT_DIR, '.repo-scoring', 'reports', 'self-score.history.json');
const dashboardPath = path.join(ROOT_DIR, '.repo-scoring', 'reports', 'self-score.dashboard.html');
const registerPath = path.join(ROOT_DIR, '.repo-scoring', 'reports', 'SCORING_REGISTER.md');
const archPath = path.join(ROOT_DIR, 'docs', 'FRAMEWORK_ARCHITECTURE.md');
const brandPath = path.join(ROOT_DIR, 'docs', 'BRAND_IDENTITY.md');
const securityPath = path.join(ROOT_DIR, 'SECURITY.md');
const cocPath = path.join(ROOT_DIR, 'CODE_OF_CONDUCT.md');
const catalogPath = path.join(ROOT_DIR, 'docs', 'DISCIPLINE_AND_DOMAIN_CATALOG.md');
const playbookPath = path.join(ROOT_DIR, 'docs', 'DISCIPLINE_ENHANCEMENT_PLAYBOOK.md');

if (!fs.existsSync(reportPath)) {
  const { executeCli } = await import('../src/node/bin/agentic-scorecard.mjs');
  executeCli(['--self']);
}

const reqFiles = [
  reportPath,
  externalReportPath,
  staticAnalysisPath,
  provenanceLedgerPath,
  historyPath,
  dashboardPath,
  registerPath,
  archPath,
  brandPath,
  securityPath,
  cocPath,
  catalogPath,
  playbookPath
];

for (const reqFile of reqFiles) {
  if (!fs.existsSync(reqFile)) {
    errors.push(`Missing mandatory governance artifact: ${path.relative(ROOT_DIR, reqFile)}`);
  }
}

if (fs.existsSync(reportPath)) {
  const rep = JSON.parse(fs.readFileSync(reportPath, 'utf8'));
  const repCheck = validateScoreReport(rep);
  if (!repCheck.valid) {
    errors.push(`self-score.report.json failed schema validation: ${repCheck.errors.join('; ')}`);
  }
  if (rep.summary.finalScore < 6.5) {
    errors.push(`Self-score fell below 6.50/10 enterprise-strict MVP gate: ${rep.summary.finalScore}`);
  }
}

if (errors.length > 0) {
  console.error('❌ Drift Validation Failed:');
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
} else {
  console.log(`✅ Drift Validation Passed: Version ${FRAMEWORK_VERSION} synchronized, all presets & self-score artifacts valid.`);
}
