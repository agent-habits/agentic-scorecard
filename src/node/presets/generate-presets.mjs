/**
 * Preset Rubric Generator & Orthogonal Scope/Depth Filter.
 *
 * Compiles all 20 Disciplines (9 Core + 11 Extended Multi-Industry + User Extensions)
 * from the single-source Markdown corpus (`rubrics/source/disciplines/*.md`) via `rubric-compiler.mjs`,
 * avoiding duplicated definitions across code and presets.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { FRAMEWORK_VERSION } from '../core/version.mjs';
import {
  compileRubricsFromSource,
  computeCanonicalRubricFingerprint,
  filterDisciplinesByTier
} from '../core/rubric-compiler.mjs';
import { RubricStore } from '../core/rubric-store.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../../..');

export const CORE_9_DISCIPLINE_IDS = [
  'engineering-design',
  'quality',
  'reliability',
  'user-experience',
  'product',
  'financial',
  'customer-success',
  'ai-agent-development',
  'agent-habits'
];

export function buildAllDisciplines(options = {}) {
  const rootDir = options.rootDir || ROOT_DIR;
  const compiled = compileRubricsFromSource(rootDir, {
    extensionPaths: options.extensionPaths,
    ownerConfig: options.ownerConfig
  });
  if (options.includeExtended) {
    return compiled.fullCatalogPack.disciplines;
  }
  return compiled.comprehensivePack.disciplines;
}

/**
 * Orthogonal Scope & Depth Filter:
 * Filters any Rubric Pack by `disciplines`, `domains`, and `depth` (`lite` | `standard` | `comprehensive`),
 * honoring explicit `node.tiers` arrays from single-source Markdown specs when present.
 */
export function filterRubricByScopeAndDepth(basePack, options = {}) {
  const depth = options.depth || basePack.profile || 'comprehensive';
  const selectedDisciplines =
    Array.isArray(options.disciplines) && options.disciplines.length > 0
      ? new Set(options.disciplines)
     : null;
  const selectedDomains =
    Array.isArray(options.domains) && options.domains.length > 0
      ? new Set(options.domains)
     : null;

  let disciplines = basePack.disciplines.filter((d) =>
    selectedDisciplines ? selectedDisciplines.has(d.id): true
  );

  const hasExplicitTiers = disciplines.some((d) => Array.isArray(d.tiers));
  if (hasExplicitTiers && ['lite', 'standard', 'comprehensive'].includes(depth)) {
    disciplines = filterDisciplinesByTier(disciplines, depth);
  }

  disciplines = disciplines
    .map((disc) => {
      let domains = disc.domains.filter((dom) =>
        selectedDomains ? selectedDomains.has(dom.id): true
      );

      if (!hasExplicitTiers) {
        if (depth === 'lite') {
          if (!selectedDomains && domains.length > 1) domains = [domains[0]];
          domains = domains.map((dom) => ({
            ...dom,
            categories: [{ ...dom.categories[0], criteria: [dom.categories[0].criteria[0]] }]
          }));
        } else if (depth === 'standard') {
          domains = domains.map((dom) => ({
            ...dom,
            categories: dom.categories.map((cat) => ({ ...cat, criteria: [cat.criteria[0]] }))
          }));
        }
      }

      return { ...disc, domains };
    })
    .filter((disc) => disc.domains.length > 0);

  return {
    ...basePack,
    id: `agent-habits-${depth}`,
    profile: ['lite', 'standard', 'comprehensive'].includes(depth) ? depth: 'custom',
    disciplines
  };
}

export function generatePresetPacks(options = {}) {
  const rootDir = options.rootDir || ROOT_DIR;
  return compileRubricsFromSource(rootDir, {
    extensionPaths: options.extensionPaths,
    ownerConfig: options.ownerConfig
  });
}

export function writePresetFiles(options = {}) {
  const rootDir = options.rootDir || ROOT_DIR;
  const store = new RubricStore(rootDir);
  if (store.isHierarchical) {
    const manifests = store.rebuildTierManifests(computeCanonicalRubricFingerprint);
    return {
      registryPath: path.join(rootDir, 'rubrics', 'registry.yaml'),
      tiersDir: path.join(rootDir, 'rubrics', 'tiers'),
      tiers: Object.keys(manifests),
      version: FRAMEWORK_VERSION
    };
  }
  return { rootDir, version: FRAMEWORK_VERSION };
}

if (process.argv[1] === __filename) {
  const paths = writePresetFiles();
  console.log('Generated rubric presets:', paths);
}
