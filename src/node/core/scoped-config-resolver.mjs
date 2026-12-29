/**
 * 3-Tier Hierarchical Rubric Customization & Scoped Module/Subdirectory Override Resolver.
 *
 * Merges:
 *   Tier 1: General Industry Baseline Rubric Pack (`rubrics/presets/*.rubric.json`)
 *   Tier 2: Repository Owner Root Config (`repo-score.config.json`)
 *   Tier 3: Scoped Module / Subdirectory Overrides (`pathOverrides` & local `.repo-score.json` files)
 *
 * Also evaluates per-module / subdirectory reporting lines against their tailored instructions.
 */

import fs from 'node:fs';
import path from 'node:path';
import { parseRubricMarkdown, mergeRubricExtensions } from './rubric-compiler.mjs';

function round2(n) {
  return Math.round(n * 100) / 100;
}

function mergeUniqueStrings(baseArr = [], extraArr = []) {
  return [...new Set([...(baseArr || []), ...(extraArr || [])])];
}

function applyGuidanceOverrides(node, override = {}) {
  if (!override) return node;
  const updated = { ...node };
  if (typeof override.weight === 'number' && override.weight > 0) {
    updated.weight = override.weight;
  }
  if (typeof override.isGatekeeper === 'boolean') {
    updated.isGatekeeper = override.isGatekeeper;
  }
  if (typeof override.minRequiredScore === 'number') {
    updated.minRequiredScore = override.minRequiredScore;
  }
  if (override.persona) {
    updated.persona = {
      ...updated.persona,
      ...override.persona,
      expertise: mergeUniqueStrings(updated.persona?.expertise, override.persona?.expertise)
    };
  }
  if (override.docsToFollow) {
    updated.docsToFollow = mergeUniqueStrings(updated.docsToFollow, override.docsToFollow);
  }
  if (override.bestPractices) {
    updated.bestPractices = mergeUniqueStrings(updated.bestPractices, override.bestPractices);
  }
  if (override.considerations) {
    updated.considerations = mergeUniqueStrings(updated.considerations, override.considerations);
  }
  return updated;
}

/**
 * Applies Tier-2 Repository Owner Customizations (`repo-score.config.json`) onto a Tier-1 Industry Preset Pack,
 * merging any `customRubricPaths` Markdown extensions and `customComponents` definitions.
 */
export function applyRepoOwnerCustomizations(rubricPack, ownerConfig = {}, rootDir = '.') {
  if (!ownerConfig || typeof ownerConfig !== 'object') return rubricPack;

  let baseDisciplines = rubricPack.disciplines || [];
  const customPaths = ownerConfig.customRubricPaths || ownerConfig.extensions || [];
  let customComponents = Array.isArray(ownerConfig.customComponents) ? ownerConfig.customComponents: [];
  if (customPaths.length > 0) {
    const absRoot = path.resolve(rootDir);
    const extDocs = customPaths.flatMap((ep) => {
      const p = path.isAbsolute(ep) ? ep: path.join(absRoot, ep);
      if (!fs.existsSync(p)) return [];
      const files = fs.statSync(p).isDirectory() ? fs.readdirSync(p).filter((f) => f.endsWith('.md')).map((f) => path.join(p, f)): [p];
      return files.map((xf) => parseRubricMarkdown(fs.readFileSync(xf, 'utf8'), path.relative(absRoot, xf).replace(/\\/g, '/'), 'user-extension'));
    });
    const res = mergeRubricExtensions(baseDisciplines, extDocs, ownerConfig);
    baseDisciplines = res.disciplines;
    customComponents = res.customComponents;
  }

  const disciplineWeights = ownerConfig.disciplineWeights || {};
  const nodeOverrides = ownerConfig.nodeOverrides || {};
  const ownerDocs = ownerConfig.ownerDocsToFollow || [];
  const ownerBestPractices = ownerConfig.ownerBestPractices || [];

  const disc = (ownerConfig.discovery && typeof ownerConfig.discovery === 'object') ? ownerConfig.discovery : {};
  const incDisc = Array.isArray(disc.includedDisciplines) && disc.includedDisciplines.length > 0 ? new Set(disc.includedDisciplines) : null;
  const excDisc = new Set(Array.isArray(disc.excludedDisciplines) ? disc.excludedDisciplines : []);
  const excDom = new Set(Array.isArray(disc.excludedDomains) ? disc.excludedDomains : []);

  const customizedDisciplines = baseDisciplines
    .filter((discItem) => !excDisc.has(discItem.id) && (!incDisc || incDisc.has(discItem.id)))
    .map((disc) => {
    let d = applyGuidanceOverrides(disc, {
      weight: disciplineWeights[disc.id],
      docsToFollow: ownerDocs,
      bestPractices: ownerBestPractices,
      ...(nodeOverrides[disc.id] || {})
    });

    d.domains = (d.domains || []).filter((dm) => !excDom.has(dm.id)).map((dom) => {
      let dm = applyGuidanceOverrides(dom, nodeOverrides[dom.id]);
      dm.categories = (dm.categories || []).map((cat) => {
        let ct = applyGuidanceOverrides(cat, nodeOverrides[cat.id]);
        ct.criteria = (ct.criteria || []).map((crit) =>
          applyGuidanceOverrides(crit, nodeOverrides[crit.id])
        );
        return ct;
      });
      return dm;
    });

    return d;
  }).filter((disc) => (disc.domains || []).length > 0);

  const out = {
    ...rubricPack,
    disciplines: customizedDisciplines,
    ownerCustomizationApplied: true
  };
  if (customComponents.length > 0) out.customComponents = customComponents;
  return out;
}

/**
 * Discovers root `repo-score.config.json` and any subdirectory `.repo-score.json` files,
 * and evaluates per-module / subdirectory reporting lines.
 */
export function evaluateScopedModules(targetDir, ownerConfig = {}) {
  const root = path.resolve(targetDir);
  const rootConfigPath = fs.existsSync(path.join(root, 'agentic-scorecard.config.json'))
    ? path.join(root, 'agentic-scorecard.config.json')
   : path.join(root, 'repo-score.config.json');
  const loadedRootConfig =
    Object.keys(ownerConfig).length > 0
      ? ownerConfig
     : fs.existsSync(rootConfigPath)
      ? JSON.parse(fs.readFileSync(rootConfigPath, 'utf8'))
     : {};

  const configuredScopes = Array.isArray(loadedRootConfig.moduleScopes)
    ? loadedRootConfig.moduleScopes
   : [
        {
          id: 'src/node/core',
          path: 'src/node/core',
          ownerRole: 'Core Engine & Rollup Architect',
          maxFileLines: 320,
          requiredDocs: ['docs/FRAMEWORK_ARCHITECTURE.md'],
          customInstructions: 'Core engine modules must remain 100% pure, deterministic, and <= 320 lines.'
        },
        {
          id: 'src/node/presets',
          path: 'src/node/presets',
          ownerRole: 'Taxonomy & Rubric Preset Curator',
          maxFileLines: 350,
          requiredDocs: ['docs/DISCIPLINE_AND_DOMAIN_CATALOG.md'],
          customInstructions: 'Preset builders must separate core, reliability/UX, governance, and extended industry catalogs.'
        },
        {
          id: 'src/node/probes',
          path: 'src/node/probes',
          ownerRole: 'Deterministic Probe & Safety Engineer',
          maxFileLines: 350,
          requiredDocs: ['docs/AGENT_HABITS_ALIGNMENT.md'],
          customInstructions: 'Probes must be strictly read-only on target repositories with zero dynamic eval.'
        },
        {
          id: 'src/node/reporters',
          path: 'src/node/reporters',
          ownerRole: 'Governance Visualization & Accessibility Lead',
          maxFileLines: 350,
          requiredDocs: ['docs/FRAMEWORK_ARCHITECTURE.md'],
          customInstructions: 'Reporters must output executive Markdown and zero-CDN WCAG-accessible HTML.'
        },
        {
          id: 'tests',
          path: 'tests',
          ownerRole: 'Principal Verification & Structural CI Engineer',
          maxFileLines: 350,
          requiredDocs: ['CONTRIBUTING.md'],
          customInstructions: 'Test suites must verify both code invariants and human-led PM structural discipline.'
        }
      ];

  const moduleReports = [];

  for (const scope of configuredScopes) {
    const scopeDir = path.join(root, scope.path);
    if (!fs.existsSync(scopeDir)) continue;

    // Check if the subdirectory has its own local `.repo-score.json` override
    const localOverridePath = path.join(scopeDir, '.repo-score.json');
    const localOverride = fs.existsSync(localOverridePath)
      ? JSON.parse(fs.readFileSync(localOverridePath, 'utf8'))
     : {};

    const effectiveMaxLines = localOverride.maxFileLines || scope.maxFileLines || 350;
    const effectiveInstructions =
      localOverride.customInstructions || scope.customInstructions || 'Standard repository guidelines.';
    const effectiveRole = localOverride.ownerRole || scope.ownerRole || 'Module Custodian';

    const files = fs
      .readdirSync(scopeDir, { withFileTypes: true })
      .filter((e) => e.isFile() && /\.(py|mjs|js|ts|tsx)$/.test(e.name));

    let maxObservedLines = 0;
    let largestFile = 'none';
    const violations = [];

    for (const f of files) {
      const full = path.join(scopeDir, f.name);
      const lineCount = fs.readFileSync(full, 'utf8').split(/\r?\n/).length;
      if (lineCount > maxObservedLines) {
        maxObservedLines = lineCount;
        largestFile = `${scope.path}/${f.name}`;
      }
      if (lineCount > effectiveMaxLines) {
        violations.push(`${scope.path}/${f.name} (${lineCount} lines > ${effectiveMaxLines} scoped limit)`);
      }
    }

    const score = violations.length === 0 ? 10.0: round2(Math.max(5.0, 10.0 - violations.length * 1.5));

    moduleReports.push({
      moduleId: scope.id,
      path: scope.path,
      ownerRole: effectiveRole,
      maxFileLinesLimit: effectiveMaxLines,
      maxObservedLines,
      largestFile,
      filesScanned: files.length,
      customInstructions: effectiveInstructions,
      hasLocalConfigFile: fs.existsSync(localOverridePath),
      score,
      status: violations.length === 0 ? 'PASS': 'VIOLATION',
      violations
    });
  }

  return moduleReports;
}
