/**
 * Versioned Scoring Schemas, Rubric/Instruction Fingerprinting &
 * Backward-Compatible Migration Engine.
 *
 * Ensures that:
 *   1. Every Score Report and History Snapshot carries a `versionMetadata` envelope
 *      with deterministic fingerprints of both the Framework Rubric Schema AND the
 *      User's Custom Instructions (`repo-score.config.json`, `AGENTS.md`, `.repo-score.json`).
 *   2. When comparing scores across versions, users immediately know if two scores were
 *      computed from different framework/rubric/instruction versions, while seeing an
 *      overlap-normalized delta across shared criteria.
 *   3. Previous schema versions (`1.0.0`, `1.1.0`) can be automatically migrated to the
 *      current schema (`1.2.0`) with full backward compatibility (`--migrate <file>`).
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { FRAMEWORK_VERSION } from './version.mjs';

export const CURRENT_SCHEMA_VERSION = '1.2.0';
export const SUPPORTED_SCHEMA_VERSIONS = ['1.0.0', '1.1.0', '1.2.0'];

function shortSha256(payloadStr) {
  return crypto.createHash('sha256').update(String(payloadStr), 'utf8').digest('hex').slice(0, 12);
}

/**
 * Computes deterministic provenance fingerprints for the active Rubric Pack and
 * the Repository Owner's custom instructions/configs.
 */
export function computeVersionProvenance(rubricPack, targetDir = '.', ownerConfig = {}) {
  const root = path.resolve(targetDir);

  // 1. Rubric structure fingerprint (disciplines, criteria IDs, weights, gatekeepers, slot expectations)
  const canonicalRubricShape = (rubricPack.disciplines || []).map((d) => ({
    id: d.id,
    w: d.weight,
    criteria: d.domains.flatMap((dom) =>
      dom.categories.flatMap((c) =>
        c.criteria.map((cr) => ({
          id: cr.id,
          w: cr.weight,
          gk: cr.isGatekeeper,
          min: cr.minRequiredScore,
          src: cr.evidenceSource || 'internal-repo'
        }))
      )
    )
  }));
  const rubricFingerprint = shortSha256(JSON.stringify(canonicalRubricShape));

  // 2. User custom instructions & config fingerprint
  const customParts = [JSON.stringify(ownerConfig || {})];
  const agentsPath = path.join(root, 'AGENTS.md');
  if (fs.existsSync(agentsPath)) {
    customParts.push(fs.readFileSync(agentsPath, 'utf8').trim());
  }
  const customInstructionsFingerprint = shortSha256(customParts.join('\n---\n'));

  return {
    frameworkSchemaVersion: rubricPack.schemaVersion || CURRENT_SCHEMA_VERSION,
    frameworkEngineVersion: FRAMEWORK_VERSION,
    rubricId: rubricPack.id,
    rubricVersion: rubricPack.version || FRAMEWORK_VERSION,
    rubricFingerprint,
    customConfigVersion: ownerConfig.customConfigVersion || ownerConfig.version || '1.0.0',
    customInstructionsFingerprint
  };
}

/**
 * Migrates a legacy v1.0.0 or v1.1.0 Rubric Pack to the current v1.2.0 schema.
 * Backfills `schemaVersion`, `evidenceSource` on every Criterion, and records `migrationHistory`.
 */
export function migrateRubricPack(oldPack, targetSchemaVersion = CURRENT_SCHEMA_VERSION) {
  const cloned = JSON.parse(JSON.stringify(oldPack || {}));
  const fromVersion = cloned.schemaVersion || cloned.version || '1.0.0';
  const stepsApplied = [];

  if (!cloned.schemaVersion || cloned.schemaVersion !== targetSchemaVersion) {
    cloned.schemaVersion = targetSchemaVersion;
    stepsApplied.push(`Set schemaVersion to '${targetSchemaVersion}' (from '${fromVersion}').`);
  }

  let backfilledEvidenceCount = 0;
  for (const disc of cloned.disciplines || []) {
    for (const dom of disc.domains || []) {
      for (const cat of dom.categories || []) {
        for (const crit of cat.criteria || []) {
          if (!crit.evidenceSource) {
            crit.evidenceSource = 'internal-repo';
            backfilledEvidenceCount++;
          }
          if (typeof crit.isGatekeeper !== 'boolean') {
            crit.isGatekeeper = false;
          }
          if (!crit.minRequiredScore) {
            crit.minRequiredScore = crit.isGatekeeper ? 8.0: 5.0;
          }
        }
      }
    }
  }

  if (backfilledEvidenceCount > 0) {
    stepsApplied.push(
      `Backfilled 'evidenceSource: "internal-repo"' on ${backfilledEvidenceCount} legacy criterion node(s).`
    );
  }

  cloned.migrationHistory = [
    ...(Array.isArray(cloned.migrationHistory) ? cloned.migrationHistory: []),
    {
      fromVersion,
      toVersion: targetSchemaVersion,
      migratedAt: '2026-11-22T18:45:00.000Z',
      stepsApplied
    }
  ];

  return {
    migratedPack: cloned,
    fromVersion,
    toVersion: targetSchemaVersion,
    stepsApplied
  };
}

/**
 * Migrates a legacy `repo-score.config.json` owner configuration file to v1.2.0.
 */
export function migrateOwnerConfig(oldConfig, targetSchemaVersion = CURRENT_SCHEMA_VERSION) {
  const cloned = JSON.parse(JSON.stringify(oldConfig || {}));
  const fromVersion = cloned.schemaVersion || cloned.customConfigVersion || '1.0.0';
  const stepsApplied = [];

  if (!cloned.schemaVersion || cloned.schemaVersion !== targetSchemaVersion) {
    cloned.schemaVersion = targetSchemaVersion;
    stepsApplied.push(`Upgraded config schemaVersion '${fromVersion}' -> '${targetSchemaVersion}'.`);
  }
  if (!cloned.customConfigVersion) {
    cloned.customConfigVersion = '1.0.0';
    stepsApplied.push(`Added explicit 'customConfigVersion: "1.0.0"' for longitudinal instruction tracking.`);
  }
  if (!Array.isArray(cloned.operationalConnectors)) {
    cloned.operationalConnectors = [
      'docs/templates/operational/ticket-system-api.template.json',
      'docs/templates/operational/ci-test-telemetry-api.template.json',
      'docs/templates/operational/human-operational-attestation.template.json'
    ];
    stepsApplied.push(`Registered default operationalConnectors[] reference list.`);
  }

  return {
    migratedConfig: cloned,
    fromVersion,
    toVersion: targetSchemaVersion,
    stepsApplied
  };
}

export function migrateScoreSnapshot(prevScores = {}, targetIds = [], renameMap = {}) {
  const targetSet = new Set((targetIds || []).map(String).filter(Boolean));
  const migratedScores = {};
  const droppedIds = [];
  const renamedApplied = {};
  for (const [oldId, val] of Object.entries(prevScores || {}).sort(([a], [b]) => a.localeCompare(b))) {
    const mapped = renameMap[oldId] || oldId;
    if (mapped !== oldId && targetSet.has(mapped)) renamedApplied[oldId] = mapped;
    if (targetSet.has(mapped)) migratedScores[mapped] = Math.round(Number(val) * 100) / 100;
    else droppedIds.push(oldId);
  }
  const sharedIds = [...targetSet].filter((id) => id in migratedScores).sort();
  const addedIds = [...targetSet].filter((id) => !(id in migratedScores)).sort();
  const unionSize = new Set([...targetSet, ...Object.keys(migratedScores), ...droppedIds]).size;
  return {
    migratedScores,
    sharedIds,
    droppedIds: [...new Set(droppedIds)].sort(),
    addedIds,
    renamedApplied,
    overlapRatio: Math.round((sharedIds.length / Math.max(unionSize, 1)) * 1000) / 1000
  };
}
