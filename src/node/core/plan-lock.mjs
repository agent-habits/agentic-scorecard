/**
 * Auditable Evaluation Plan-Lock & Drift Verification Engine.
 */

import fs from 'node:fs';
import path from 'node:path';

export function buildEvaluationPlanLockWithCompiler(rootDir, compileFn, fingerprintFn, options = {}) {
  const root = path.resolve(rootDir);
  const tier = options.tier || 'comprehensive';
  const evidenceTrack = options.evidenceTrack || 'combined';
  const compiled = compileFn(root, options);
  const hasDisciplineFilter = Array.isArray(options.disciplines) && options.disciplines.length > 0;
  const base = (hasDisciplineFilter || tier === 'full-catalog') ? compiled.fullCatalogPack: compiled.comprehensivePack;
  const selD = new Set(options.disciplines || []);
  const selDom = new Set(options.domains || []);
  const activeTier = tier === 'full-catalog' ? 'comprehensive': tier;
  const included = [];
  const excluded = [];
  const filtered = [];

  for (const disc of base.disciplines) {
    if (selD.size > 0 && !selD.has(disc.id)) continue;
    const doms = [];
    for (const dom of disc.domains) {
      if (selDom.size > 0 && !selDom.has(dom.id)) continue;
      const cats = [];
      for (const cat of dom.categories) {
        const crits = [];
        for (const cr of cat.criteria) {
          const srcOk = evidenceTrack === 'combined' || cr.evidenceSource === (evidenceTrack === 'external' ? 'external-operational': 'internal-repo');
          if ((cr.tiers || []).includes(activeTier) && srcOk) {
            crits.push(cr);
            included.push({
              id: cr.id,
              disciplineId: disc.id,
              domainId: dom.id,
              categoryId: cat.id,
              probeId: cr.probeId,
              evidenceSource: cr.evidenceSource,
              isGatekeeper: cr.isGatekeeper,
              tiers: cr.tiers,
              activeTierEvaluation: cr.tierEvaluation?.[activeTier] || ''
            });
          } else {
            excluded.push(cr.id);
          }
        }
        if (crits.length > 0) cats.push({ ...cat, criteria: crits });
      }
      if (cats.length > 0) doms.push({ ...dom, categories: cats });
    }
    if (doms.length > 0) filtered.push({ ...disc, domains: doms });
  }

  const lockedPack = { ...base, disciplines: filtered };
  return {
    lockId: 'repo-scoring-evaluation-plan-lock',
    tier,
    evidenceTrack,
    rubricFingerprint: fingerprintFn(lockedPack),
    includedCount: included.length,
    excludedCount: excluded.length,
    includedCriteria: included,
    excludedByTierOrScopeIds: excluded,
    sourceManifest: compiled.sourceManifest,
    customExtensionsApplied: compiled.sourceManifest.filter((e) => e.origin === 'user-extension').map((e) => e.path),
    customComponents: compiled.customComponents,
    scopeFilter: { disciplines: [...selD].sort(), domains: [...selDom].sort() }
  };
}

export function auditEvaluationPlanLockWithCompiler(rootDir, lockPath, compileFn, fingerprintFn) {
  const root = path.resolve(rootDir);
  const absLock = path.isAbsolute(lockPath) ? lockPath: path.join(root, lockPath);
  const existing = JSON.parse(fs.readFileSync(absLock, 'utf8'));
  const rebuilt = buildEvaluationPlanLockWithCompiler(root, compileFn, fingerprintFn, {
    tier: existing.tier,
    disciplines: existing.scopeFilter?.disciplines,
    domains: existing.scopeFilter?.domains,
    evidenceTrack: existing.evidenceTrack,
    extensionPaths: existing.customExtensionsApplied
  });
  const diffs = [];
  if (existing.rubricFingerprint !== rebuilt.rubricFingerprint) {
    diffs.push(`Fingerprint mismatch: locked=${existing.rubricFingerprint?.slice(0, 16)} != current=${rebuilt.rubricFingerprint.slice(0, 16)}`);
  }
  if (JSON.stringify(existing.sourceManifest) !== JSON.stringify(rebuilt.sourceManifest)) {
    diffs.push('Source Markdown manifest SHA-256 hashes or file list changed since lock.');
  }
  return {
    passed: diffs.length === 0,
    status: diffs.length === 0 ? 'DRIFT_FREE': 'DRIFT_DETECTED',
    diffs,
    lockedFingerprint: existing.rubricFingerprint,
    currentFingerprint: rebuilt.rubricFingerprint
  };
}
