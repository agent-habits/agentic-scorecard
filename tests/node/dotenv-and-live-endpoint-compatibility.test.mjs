/**
 * Unit Tests: Git-Ignored `.env` Configuration, Universal Model Endpoint Compatibility
 * (`ollama-local`, `openai-compatible`, `anthropic`, `gemini`), and Live Ollama + CI Artifact
 * Dogfooding Report Verification.
 */

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  loadDotEnvConfig,
  buildLlmEndpointConfigFromEnv,
  buildCompatibleHttpRequestPayload,
  validateLlmEndpointConfig
} from '../../src/node/index.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runDotEnvAndLiveEndpointCompatibilityTests() {
  // 1. Verify `.env.example` is tracked and `.env` is strictly git-ignored (never committed)
  assert.ok(fs.existsSync(path.join(ROOT_DIR, '.env.example')), 'Expected tracked .env.example template');
  const gitIgnoreText = fs.readFileSync(path.join(ROOT_DIR, '.gitignore'), 'utf8');
  assert.ok(gitIgnoreText.includes('.env'), 'Expected .env in .gitignore');

  if (fs.existsSync(path.join(ROOT_DIR, '.git'))) {
    const checkIgnore = spawnSync('git', ['check-ignore', '.env'], { cwd: ROOT_DIR, encoding: 'utf8' });
    assert.equal(checkIgnore.status, 0, 'Expected git check-ignore .env to confirm .env is ignored by Git');

    const trackedFiles = spawnSync('git', ['ls-files', '.env'], { cwd: ROOT_DIR, encoding: 'utf8' });
    assert.equal(trackedFiles.stdout.trim(), '', 'Expected .env to NEVER be tracked in git ls-files');
  }

  // 2. Verify zero-dependency `.env` loader & endpoint synthesizer
  const envVars = loadDotEnvConfig(ROOT_DIR);
  assert.ok(envVars.REPO_SCORE_LLM_PROVIDER || fs.existsSync(path.join(ROOT_DIR, '.env.example')));

  const envConfig = buildLlmEndpointConfigFromEnv(ROOT_DIR);
  if (envConfig) {
    const check = validateLlmEndpointConfig(envConfig);
    assert.equal(check.valid, true, `Expected .env-derived LLM config to validate: ${check.errors.join('; ')}`);
  }

  // 3. Verify Universal Model Endpoint HTTP Payload Compatibility (Ollama /api/chat vs OpenAI /v1/chat/completions)
  const ollamaPayload = buildCompatibleHttpRequestPayload({
    criterionId: 'eng.solid.srp.file-cohesion',
    disciplineId: 'engineering-design',
    provider: 'ollama-local',
    baseUrl: 'http://127.0.0.1:11434/api/chat',
    model: 'llama3.2:latest',
    temperature: 0.0,
    staticBaselineScore: 9.2,
    boundProvenance: { assessedComponent: 'core-engine', assessedFiles: [] }
  });
  assert.equal(ollamaPayload.url, 'http://127.0.0.1:11434/api/chat');
  assert.equal(ollamaPayload.body.model, 'llama3.2:latest');
  assert.equal(ollamaPayload.body.stream, false);
  assert.equal(ollamaPayload.body.format, 'json');

  const openaiCompatPayload = buildCompatibleHttpRequestPayload({
    criterionId: 'eng.solid.srp.file-cohesion',
    disciplineId: 'engineering-design',
    provider: 'openai-compatible',
    baseUrl: 'http://127.0.0.1:11434/v1/chat/completions',
    model: 'qwen3-coder:30b',
    temperature: 0.0,
    staticBaselineScore: 9.2,
    boundProvenance: { assessedComponent: 'core-engine', assessedFiles: [] }
  });
  assert.equal(openaiCompatPayload.url, 'http://127.0.0.1:11434/v1/chat/completions');
  assert.equal(openaiCompatPayload.body.response_format.type, 'json_object');

  // 4. Verify Live Ollama + CI Artifact + Python Dogfood Report (when present in docs/reports)
  const dogfoodReportPath = fs.existsSync(path.join(ROOT_DIR, 'private', 'reports', 'live-ollama-dogfood.report.json'))
    ? path.join(ROOT_DIR, 'private', 'reports', 'live-ollama-dogfood.report.json')
   : path.join(ROOT_DIR, 'docs', 'reports', 'live-ollama-dogfood.report.json');
  if (fs.existsSync(dogfoodReportPath)) {
    const dogfood = JSON.parse(fs.readFileSync(dogfoodReportPath, 'utf8'));
    assert.equal(dogfood.dogfoodRunId, 'repo-scoring-python-ollama-ci-artifact-dogfood');
    assert.equal(dogfood.ciArtifactBundleVerified, true, 'Expected downloaded GitHub CI artifact bundle to be verified');
    assert.ok(dogfood.criteriaEvaluatedCount >= 1, 'Expected at least 1 criterion evaluated by live local Ollama model');
  }
}
