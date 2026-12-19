/**
 * Script-Controlled LLM Endpoint Orchestrator, Zero-Dependency `.env` Loader &
 * 5-Gear Adaptive Sliding-Scale Engine.
 *
 * Ensures LLM scoring is NEVER "setting an LLM loose on markdowns", but rather a
 * deterministic, script-controlled pipeline that:
 *   1. Loads personal endpoint settings from a git-ignored `.env` file (`loadDotEnvConfig`).
 *   2. Adapts along a 5-Gear Sliding Scale (`instant-static-lite` -> `heavy-enterprise-comprehensive`).
 *   3. Validates user-configured LLM endpoints (`ollama-local`, `openai-compatible`, `anthropic`, `gemini`).
 *   4. Feeds each endpoint a structured, repeatable JSON envelope bound to the Provenance Ledger's
 *      exact `assessedFiles` and pre-computed Static Code Analysis outcomes.
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { buildAgentJudgePrompt } from './persona-resolver.mjs';

export const SLIDING_SCALE_GEARS = {
  'gear-1-instant-static-lite': {
    gear: 1,
    id: 'gear-1-instant-static-lite',
    label: 'Gear 1: Fast & Lite Static-Only (Zero LLM)',
    profile: 'lite',
    useStaticAnalyzers: true,
    useLlmEndpoints: false,
    recordFullProvenanceLedger: false,
    runAdversarialCrossExam: false,
    targetLatencyClass: '< 80 ms'
  },
  'gear-2-standard-static': {
    gear: 2,
    id: 'gear-2-standard-static',
    label: 'Gear 2: Balanced Standard Static-Only (Zero LLM)',
    profile: 'standard',
    useStaticAnalyzers: true,
    useLlmEndpoints: false,
    recordFullProvenanceLedger: true,
    runAdversarialCrossExam: true,
    targetLatencyClass: '< 150 ms'
  },
  'gear-3-comprehensive-static': {
    gear: 3,
    id: 'gear-3-comprehensive-static',
    label: 'Gear 3: Comprehensive Static & Provenance Audit (Zero LLM)',
    profile: 'comprehensive',
    useStaticAnalyzers: true,
    useLlmEndpoints: false,
    recordFullProvenanceLedger: true,
    runAdversarialCrossExam: true,
    targetLatencyClass: '< 300 ms'
  },
  'gear-4-hybrid-scripted-standard': {
    gear: 4,
    id: 'gear-4-hybrid-scripted-standard',
    label: 'Gear 4: Hybrid Static Analyzers + Scoped Scripted LLM Endpoints',
    profile: 'standard',
    useStaticAnalyzers: true,
    useLlmEndpoints: true,
    recordFullProvenanceLedger: true,
    runAdversarialCrossExam: true,
    targetLatencyClass: '2 - 8 s'
  },
  'gear-5-heavy-comprehensive-governed': {
    gear: 5,
    id: 'gear-5-heavy-comprehensive-governed',
    label: 'Gear 5: Full Comprehensive Static + Multi-Chair Scripted LLM + Adversarial Prosecutor',
    profile: 'comprehensive',
    useStaticAnalyzers: true,
    useLlmEndpoints: true,
    recordFullProvenanceLedger: true,
    runAdversarialCrossExam: true,
    targetLatencyClass: '15 - 45 s'
  }
};

/**
 * Zero-dependency `.env` parser. Reads `.env` or `.env.local` without mutating
 * tracked files, merging with `process.env`.
 */
export function loadDotEnvConfig(rootDir) {
  const envVars = { ...process.env };
  for (const fileName of ['.env', '.env.local']) {
    const fullPath = path.join(path.resolve(rootDir), fileName);
    if (!fs.existsSync(fullPath)) continue;
    const raw = fs.readFileSync(fullPath, 'utf8');
    for (const line of raw.split(/\r?\n/)) {
      const trimmed = line.trim();
      if (!trimmed || trimmed.startsWith('#')) continue;
      const eqIdx = trimmed.indexOf('=');
      if (eqIdx <= 0) continue;
      const key = trimmed.slice(0, eqIdx).trim();
      const val = trimmed.slice(eqIdx + 1).trim().replace(/^['"]|['"]$/g, '');
      if (!(key in process.env)) {
        envVars[key] = val;
      }
    }
  }
  return envVars;
}

/**
 * Synthesizes a valid `llmEndpoints` configuration object directly from `.env` variables.
 */
export function buildLlmEndpointConfigFromEnv(rootDir) {
  const env = loadDotEnvConfig(rootDir);
  if (!env.REPO_SCORE_LLM_PROVIDER && !env.REPO_SCORE_LLM_BASE_URL && !env.REPO_SCORE_LLM_MODEL) {
    return null;
  }
  const provider = env.REPO_SCORE_LLM_PROVIDER || 'ollama-local';
  const baseUrl = env.REPO_SCORE_LLM_BASE_URL || 'http://127.0.0.1:11434/api/chat';
  const model = env.REPO_SCORE_LLM_MODEL || 'llama3.2:latest';
  const targetCriteria = (env.REPO_SCORE_LLM_TARGET_CRITERIA || 'eng.solid.srp.file-cohesion,qual.static.analyzer-adoption-and-outcomes')
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean);

  return {
    schemaVersion: '1.2.0',
    source: '.env',
    targetCriteria,
    endpoints: [
      {
        id: 'dotenv-primary-chair',
        role: 'proposer-chair',
        provider,
        baseUrl,
        openaiCompatUrl: env.REPO_SCORE_LLM_OPENAI_COMPAT_URL || null,
        model,
        apiKeyEnvVar: 'REPO_SCORE_LLM_API_KEY',
        temperature: Number(env.REPO_SCORE_LLM_TEMPERATURE ?? 0.0),
        maxTokens: Number(env.REPO_SCORE_LLM_MAX_TOKENS ?? 900)
      },
      {
        id: 'dotenv-adversarial-prosecutor',
        role: 'adversarial-prosecutor',
        provider: env.REPO_SCORE_ADVERSARIAL_PROVIDER || provider,
        baseUrl: env.REPO_SCORE_ADVERSARIAL_BASE_URL || baseUrl,
        model: env.REPO_SCORE_ADVERSARIAL_MODEL || model,
        apiKeyEnvVar: 'REPO_SCORE_LLM_API_KEY',
        temperature: 0.0,
        maxTokens: 900
      }
    ]
  };
}

export function resolveSlidingScaleGear(profile = 'comprehensive', options = {}) {
  const noLlm = Boolean(options.noLlm);
  const hasLlmEndpoints = Boolean(options.hasLlmEndpoints) && !noLlm;

  if (profile === 'lite') {
    return SLIDING_SCALE_GEARS['gear-1-instant-static-lite'];
  }
  if (profile === 'standard') {
    return hasLlmEndpoints
      ? SLIDING_SCALE_GEARS['gear-4-hybrid-scripted-standard']
     : SLIDING_SCALE_GEARS['gear-2-standard-static'];
  }
  return hasLlmEndpoints
    ? SLIDING_SCALE_GEARS['gear-5-heavy-comprehensive-governed']
   : SLIDING_SCALE_GEARS['gear-3-comprehensive-static'];
}

export function validateLlmEndpointConfig(llmConfig) {
  const errors = [];
  if (!llmConfig || typeof llmConfig !== 'object') {
    return { valid: false, errors: ['llmConfig must be a valid configuration object.'] };
  }
  const endpoints = Array.isArray(llmConfig.endpoints) ? llmConfig.endpoints: [];
  if (endpoints.length === 0) {
    errors.push('llmConfig.endpoints must contain at least one configured endpoint.');
  }
  const validProviders = ['openai-compatible', 'anthropic', 'gemini', 'ollama-local', 'deterministic-scripted-contract'];
  for (const ep of endpoints) {
    if (!ep.id) errors.push('Each LLM endpoint must declare an "id".');
    if (!validProviders.includes(ep.provider)) {
      errors.push(`Endpoint '${ep.id || 'unknown'}' has unsupported provider '${ep.provider}'.`);
    }
    if (!ep.model) errors.push(`Endpoint '${ep.id || 'unknown'}' must specify a "model".`);
    if (ep.apiKey && String(ep.apiKey).length > 0) {
      errors.push(`Endpoint '${ep.id}' must use "apiKeyEnvVar" instead of hardcoding a raw "apiKey" secret.`);
    }
  }
  return { valid: errors.length === 0, errors };
}

/**
 * Formats a provider-agnostic HTTP payload for Ollama (`/api/chat`) or OpenAI-compatible (`/v1/chat/completions`)
 * endpoints.
 */
export function buildCompatibleHttpRequestPayload(envelope) {
  const systemPrompt =
    'You are an evidence-driven Agent Habits Governance Chair. Evaluate the criterion strictly using the provided Static Analysis Baseline and Provenance File Manifest. Respond ONLY with a compact JSON object: {"criterionId": string, "score": number, "rationale": string, "nextStep": string}.';
  const userMessage = JSON.stringify({
    criterionId: envelope.criterionId,
    disciplineId: envelope.disciplineId,
    staticBaselineScore: envelope.staticBaselineScore,
    boundProvenance: envelope.boundProvenance
  });

  if (envelope.provider === 'ollama-local' && String(envelope.baseUrl || '').includes('/api/chat')) {
    return {
      url: envelope.baseUrl,
      body: {
        model: envelope.model,
        stream: false,
        format: 'json',
        options: { temperature: envelope.temperature ?? 0.0 },
        messages: [
          { role: 'system', content: systemPrompt },
          { role: 'user', content: userMessage }
        ]
      }
    };
  }

  return {
    url: envelope.baseUrl || 'http://127.0.0.1:11434/v1/chat/completions',
    body: {
      model: envelope.model,
      temperature: envelope.temperature ?? 0.0,
      max_tokens: envelope.maxTokens ?? 900,
      response_format: { type: 'json_object' },
      messages: [
        { role: 'system', content: systemPrompt },
        { role: 'user', content: userMessage }
      ]
    }
  };
}

export function orchestrateScriptedLlmScoring(rubricPack, provenanceLedger, probeResults, llmConfig, options = {}) {
  const validation = validateLlmEndpointConfig(llmConfig);
  if (!validation.valid) {
    throw new Error(`Invalid LLM Endpoint Configuration: ${validation.errors.join('; ')}`);
  }

  const primaryEndpoint = llmConfig.endpoints[0];
  const adversarialEndpoint = llmConfig.endpoints.find((e) => e.role === 'adversarial-prosecutor') || primaryEndpoint;
  const targetCriteriaFilter =
    Array.isArray(llmConfig.targetCriteria) && llmConfig.targetCriteria.length > 0
      ? new Set(llmConfig.targetCriteria)
     : null;

  const criteriaEnvelopes = [];

  for (const entry of provenanceLedger.criteriaProvenance || []) {
    if (targetCriteriaFilter && !targetCriteriaFilter.has(entry.criterionId)) continue;

    const judgePrompt = buildAgentJudgePrompt(rubricPack, entry.criterionId);
    const promptDigest = crypto.createHash('sha256').update(judgePrompt).digest('hex').slice(0, 12);

    const requestEnvelope = {
      schemaVersion: '1.2.0',
      criterionId: entry.criterionId,
      disciplineId: entry.disciplineId,
      endpointId: primaryEndpoint.id,
      adversarialEndpointId: adversarialEndpoint.id,
      provider: primaryEndpoint.provider,
      baseUrl: primaryEndpoint.baseUrl,
      model: primaryEndpoint.model,
      temperature: primaryEndpoint.temperature ?? 0.0,
      maxTokens: primaryEndpoint.maxTokens ?? 900,
      promptDigest,
      staticBaselineScore: entry.computedScore,
      boundProvenance: {
        assessedComponent: entry.assessedComponent,
        assessedFiles: entry.assessedFiles.map((f) => ({
          path: f.path,
          exists: f.exists,
          lineCount: f.lineCount,
          sha256Prefix: f.sha256Prefix
        })),
        assessedToolReports: entry.assessedToolReports,
        staticAnalyzersConsulted: entry.staticAnalyzersConsulted
      },
      expectedResponseSchema: {
        requiredFields: ['criterionId', 'score', 'evidence', 'detractors', 'nextSteps']
      }
    };

    criteriaEnvelopes.push(requestEnvelope);
  }

  return {
    orchestratorMode: options.liveNetwork ? 'live-http-endpoint': 'deterministic-scripted-envelope',
    slidingScaleProfile: rubricPack.profile || 'comprehensive',
    primaryEndpointId: primaryEndpoint.id,
    adversarialEndpointId: adversarialEndpoint.id,
    totalEnvelopesGenerated: criteriaEnvelopes.length,
    criteriaEnvelopes
  };
}
