/**
 * Unit Tests: Polyglot Packaging (`npm`, Python `agentic_scorecard`, GitHub Action `action.yml`),
 * Downloadable Instruction Set Bundles (`docs/site/downloads/`), and Self-Dogfooding.
 */

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  FRAMEWORK_VERSION,
  generateInstructionSetBundles,
  exportInstructionBundleToDirectory
} from '../../src/node/index.mjs';
import { executeCli } from '../../src/node/bin/agentic-scorecard.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runPolyglotPackagingAndBundlesTests() {
  // 1. Dogfood npm package.json exports, files whitelist, and bin entrypoints
  const pkg = JSON.parse(fs.readFileSync(path.join(ROOT_DIR, 'package.json'), 'utf8'));
  assert.equal(pkg.name, '@agent-habits/agentic-scorecard');
  assert.equal(pkg.version, FRAMEWORK_VERSION);
  assert.ok(pkg.exports && pkg.exports['.'] === './src/node/index.mjs', 'Expected package.json exports["."] -> ./src/node/index.mjs');
  assert.ok(pkg.exports['./registry.yaml'] === './rubrics/registry.yaml', 'Expected package.json exports["./registry.yaml"]');
  assert.ok(pkg.exports['./tiers/*'] === './rubrics/tiers/*', 'Expected package.json exports["./tiers/*"]');
  assert.ok(Array.isArray(pkg.files) && pkg.files.includes('action.yml'), 'Expected action.yml in package.json files whitelist');

  // 2. Dogfood GitHub Composite Action (`action.yml`)
  const actionYmlPath = path.join(ROOT_DIR, 'action.yml');
  assert.ok(fs.existsSync(actionYmlPath), 'Expected root action.yml to exist');
  const actionYml = fs.readFileSync(actionYmlPath, 'utf8');
  assert.ok(actionYml.includes('using: "composite"'), 'Expected composite action definition in action.yml');
  assert.ok(
    actionYml.includes('python -m agentic_scorecard') || actionYml.includes('src/node/bin/agentic-scorecard.mjs'),
    'Expected action.yml to execute python -m agentic_scorecard (Primary Engine) or src/node/bin/agentic-scorecard.mjs'
  );

  // 3. Dogfood Downloadable Instruction Set Bundles in docs/site/downloads/
  const downloadsDir = path.join(ROOT_DIR, 'docs/site', 'downloads');
  const bundleRes = generateInstructionSetBundles(ROOT_DIR, downloadsDir);
  assert.ok(fs.existsSync(bundleRes.mdPath), 'Expected AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md in docs/site/downloads/');
  assert.ok(fs.existsSync(bundleRes.jsonPath), 'Expected agentic-scorecard-instructions-bundle.json in docs/site/downloads/');
  assert.ok(fs.existsSync(bundleRes.shPath), 'Expected install-agentic-scorecard.sh in docs/site/downloads/');
  assert.ok(fs.existsSync(bundleRes.ps1Path), 'Expected install-agentic-scorecard.ps1 in docs/site/downloads/');

  const bundleData = JSON.parse(fs.readFileSync(bundleRes.jsonPath, 'utf8'));
  assert.equal(bundleData.version, FRAMEWORK_VERSION);
  assert.ok(bundleData.files['.agents/skills/agentic-scorecard/SKILL.md'].includes('agentic-scorecard'));

  // 4. Dogfood `--export-bundle` CLI & programmatic exporter into a temporary project directory
  const tmpTarget = fs.mkdtempSync(path.join(os.tmpdir(), 'repo-scoring-dogfood-bundle-'));
  try {
    const cliExport = executeCli(['--export-bundle', tmpTarget]);
    assert.equal(cliExport.exitCode, 0);
    assert.ok(fs.existsSync(path.join(tmpTarget, '.agents', 'skills', 'agentic-scorecard', 'SKILL.md')));
    assert.ok(fs.existsSync(path.join(tmpTarget, '.agents', 'rules', 'agentic-scorecard-governance.md')));
    assert.ok(fs.existsSync(path.join(tmpTarget, 'AGENTS.agentic-scorecard.md')));
    assert.ok(fs.existsSync(path.join(tmpTarget, 'agentic-scorecard.config.json')));
  } finally {
    fs.rmSync(tmpTarget, { recursive: true, force: true });
  }

  // 5. Dogfood Python Package (`pyproject.toml` + `src/python/agentic_scorecard/`) live via Python interpreter
  const pyprojectPath = path.join(ROOT_DIR, 'pyproject.toml');
  assert.ok(fs.existsSync(pyprojectPath), 'Expected pyproject.toml to exist');
  const pyCheck = spawnSync('python', ['--version'], { encoding: 'utf8' });
  if (pyCheck.status === 0) {
    const pyScript = [
      'import sys, json',
      `sys.path.insert(0, ${JSON.stringify(path.join(ROOT_DIR, 'src', 'python'))})`,
      'import agentic_scorecard',
      `assert agentic_scorecard.__version__ == "${FRAMEWORK_VERSION}", f"Version mismatch: {agentic_scorecard.__version__}"`,
      'preset = agentic_scorecard.load_rubric_preset("comprehensive")',
      'assert len(preset["disciplines"]) == 9, f"Expected 9 core disciplines, got {len(preset[\'disciplines\'])}"',
      `loop = agentic_scorecard.audit_collaborative_loop(${JSON.stringify(ROOT_DIR)})`,
      'assert loop["passedStages"] == 8 and loop["loopComplianceScore"] == 10.0, f"Loop audit failed: {loop}"',
      'print(json.dumps({"pythonDogfoodPassed": True, "version": agentic_scorecard.__version__, "loopScore": loop["loopComplianceScore"]}))'
    ].join('; ');

    const pyRun = spawnSync('python', ['-c', pyScript], { cwd: ROOT_DIR, encoding: 'utf8' });
    assert.equal(pyRun.status, 0, `Python package dogfooding failed: ${pyRun.stderr || pyRun.stdout}`);
    const parsedPy = JSON.parse(pyRun.stdout.trim());
    assert.equal(parsedPy.pythonDogfoodPassed, true);
    assert.equal(parsedPy.loopScore, 10.0);
  }
}
