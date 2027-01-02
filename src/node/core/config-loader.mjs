/**
 * Zero-Dependency Repo Config Loader (Commented `scorecard.yaml` + Presets + JSON Fallback).
 * Mirrors `src/python/agentic_scorecard/config_presets.py`.
 */

import fs from 'node:fs';
import path from 'node:path';
import { parseYaml } from './yaml-codec.mjs';

export const CONFIG_FILE_CANDIDATES = [
  'scorecard.yaml',
  'scorecard.yml',
  'agentic-scorecard.config.yaml',
  'agentic-scorecard.config.yml',
  'agentic-scorecard.config.json',
  'repo-score.config.json',
  '.repo-score.json',
  '.repo-scoring/config.json'
];

export const GOVERNANCE_PRESETS = {
  'prototype-solo': {
    id: 'prototype-solo',
    profile: 'lite',
    enforcement: 'observe-only',
    scoringStrictness: 'lenient',
    minimumPassScore: 5.0,
    blockOnRegression: false,
    standards: { idealFileLines: 750, hardCeilingLines: 1500, maxSourceFileBytes: 524288, maxJsonBytes: 1048576 }
  },
  'team-production': {
    id: 'team-production',
    profile: 'standard',
    enforcement: 'advisory',
    scoringStrictness: 'balanced',
    minimumPassScore: 6.5,
    blockOnRegression: false,
    standards: { idealFileLines: 500, hardCeilingLines: 1000, maxSourceFileBytes: 262144, maxJsonBytes: 524288 }
  },
  'enterprise-governed': {
    id: 'enterprise-governed',
    profile: 'comprehensive',
    enforcement: 'enforced',
    scoringStrictness: 'enterprise-strict',
    minimumPassScore: 7.0,
    blockOnRegression: true,
    standards: { idealFileLines: 400, hardCeilingLines: 800, maxSourceFileBytes: 262144, maxJsonBytes: 524288 }
  },
  'observe-only': {
    id: 'observe-only',
    profile: 'comprehensive',
    enforcement: 'observe-only',
    scoringStrictness: 'balanced',
    minimumPassScore: 6.5,
    blockOnRegression: false,
    standards: { idealFileLines: 500, hardCeilingLines: 1000, maxSourceFileBytes: 262144, maxJsonBytes: 524288 }
  }
};

export function normalizeHumanConfig(raw = {}) {
  const out = raw && typeof raw === 'object' ? { ...raw } : {};
  if (out.depth !== undefined && out.extends === undefined) out.extends = out.depth;
  if (out.referenceScore !== undefined && out.minimumPassScore === undefined) out.minimumPassScore = out.referenceScore;
  if (out.strictness !== undefined && out.scoringStrictness === undefined) out.scoringStrictness = out.strictness;
  if (typeof out.enforcement === 'string') {
    const enf = out.enforcement.trim().toLowerCase();
    if (['observe-only', 'advisory', 'enforced'].includes(enf)) {
      out.enforcement = enf;
      if (out.blockOnRegression === undefined) out.blockOnRegression = enf === 'enforced';
    }
  }
  if (out.sizing && typeof out.sizing === 'object') {
    const std = { ...(out.standards || {}) };
    if (out.sizing.idealLines !== undefined && std.idealFileLines === undefined) std.idealFileLines = Number(out.sizing.idealLines);
    if (out.sizing.hardCeiling !== undefined && std.hardCeilingLines === undefined) std.hardCeilingLines = Number(out.sizing.hardCeiling);
    out.standards = std;
  }
  if (out.excludePaths === undefined) {
    if (Array.isArray(out.exclude)) out.excludePaths = [...out.exclude];
    else if (Array.isArray(out.ignore)) out.excludePaths = [...out.ignore];
  }
  return out;
}

export function applyPresetDefaults(raw = {}) {
  const presetId = String(raw.preset || '').trim();
  const preset = GOVERNANCE_PRESETS[presetId];
  if (!preset) return { ...raw };
  const merged = {
    preset: presetId,
    extends: preset.profile,
    enforcement: preset.enforcement,
    scoringStrictness: preset.scoringStrictness,
    minimumPassScore: preset.minimumPassScore,
    blockOnRegression: preset.blockOnRegression,
    standards: { ...preset.standards }
  };
  for (const [k, v] of Object.entries(raw)) {
    if (k === 'standards' && v && typeof v === 'object') merged.standards = { ...merged.standards, ...v };
    else if (v !== undefined && v !== null) merged[k] = v;
  }
  return merged;
}

export function findRepoConfigFile(rootDir = '.') {
  const root = path.resolve(rootDir);
  for (const name of CONFIG_FILE_CANDIDATES) {
    const cand = path.join(root, name);
    if (fs.existsSync(cand) && fs.statSync(cand).isFile()) return cand;
  }
  return null;
}

export function loadRepoConfigFile(rootDir = '.') {
  const cfgPath = findRepoConfigFile(rootDir);
  if (!cfgPath) return {};
  const text = fs.readFileSync(cfgPath, 'utf8').replace(/^\uFEFF/, '');
  let parsed = {};
  try {
    parsed = /\.(yaml|yml)$/i.test(cfgPath) ? parseYaml(text) : JSON.parse(text);
  } catch {
    parsed = {};
  }
  if (!parsed || typeof parsed !== 'object') return {};
  return applyPresetDefaults(normalizeHumanConfig(parsed));
}
