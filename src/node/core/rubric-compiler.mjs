/**
 * Single-Source Markdown Rubric Parser, Tiered Compiler & Extension Engine.
 * Mirrors `src/python/agentic_scorecard/rubric_compiler.py` with identical SHA-256 fingerprints and slots.
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { CALIBRATION_ANCHORS, TIER_THRESHOLDS, buildSlots } from '../presets/rubric-builders.mjs';
import { buildEvaluationPlanLockWithCompiler, auditEvaluationPlanLockWithCompiler } from './plan-lock.mjs';
import { RubricStore } from './rubric-store.mjs';

const HEADING_RE = /^(#{1,4})\s+(Discipline|Domain|Category|Criterion):\s*`([^`]+)`\s*[—-]\s*(.+)$/;
const META_RE = /^-\s+\*\*([^*]+)\*\*:\s*(.+)$/;
const splitList = (val = '') => val.split('|').map((s) => s.trim()).filter(Boolean);
const splitTiers = (val = 'lite, standard, comprehensive') => val.split(',').map((s) => s.trim()).filter(Boolean);
const sha256Text = (text) => crypto.createHash('sha256').update(String(text).replace(/\r\n/g, '\n'), 'utf8').digest('hex');

export function computeCanonicalRubricFingerprint(pack) {
  const shape = (pack.disciplines || []).map((d) => ({
    id: d.id,
    w: d.weight,
    criteria: (d.domains || []).flatMap((dom) =>
      (dom.categories || []).flatMap((cat) =>
        (cat.criteria || []).map((cr) => ({
          id: cr.id, w: cr.weight, gk: cr.isGatekeeper, min: cr.minRequiredScore, src: cr.evidenceSource || 'internal-repo', tiers: cr.tiers || [], te: cr.tierEvaluation || {}
        }))
      )
    )
  }));
  return crypto.createHash('sha256').update(JSON.stringify(shape), 'utf8').digest('hex');
}

function applyGuidanceExtras(node, m) {
  for (const key of ['industryStandards', 'improvementPlaybook', 'actionItemTemplates']) {
    if (m[key]) node[key] = splitList(m[key]);
  }
  if (m.agentInstructions) node.agentInstructions = m.agentInstructions.trim();
  return node;
}

function finalizeCriterion(raw, sourceDoc, origin) {
  const m = raw.meta;
  const isGk = String(m.isGatekeeper || 'false').toLowerCase() === 'true';
  const minReq = isGk ? Math.max(8.0, Number(m.minRequiredScore || 5.0)): Number(m.minRequiredScore || 5.0);
  const crit = {
    id: raw.id, title: raw.title, weight: Number(m.weight || 1.0), isGatekeeper: isGk, minRequiredScore: minReq,
    evidenceSource: m.evidenceSource || 'internal-repo', probeId: m.probeId || `probe:custom.${raw.id}`,
    tiers: splitTiers(m.tiers), sourceDoc, origin,
    persona: { role: m['persona.role'] || 'Custom Criterion Judge', personality: m['persona.personality'] || 'Unsparing, evidence-driven, anti-inflationary, and constructive.', expertise: splitList(m['persona.expertise'] || 'Governance Verification') },
    docsToFollow: splitList(m.docsToFollow || 'AGENTS.md'), bestPractices: splitList(m.bestPractices || 'Provide verifiable empirical evidence.'),
    considerations: splitList(m.considerations || 'Maintain objective evidence grounding.'), evaluationMethods: splitList(m.evaluationMethods || 'Deterministic probe or audit check'),
    rubricSlots: buildSlots(raw.title, m['slot.msp'], m['slot.benchmark'], m['slot.aaa'], m['example.low'], m['example.high'])
  };
  const te = {};
  for (const t of ['lite', 'standard', 'comprehensive']) {
    if (m[`tierEvaluation.${t}`]) te[t] = m[`tierEvaluation.${t}`];
  }
  if (Object.keys(te).length > 0) crit.tierEvaluation = te;
  if (m.component) crit.component = m.component;
  if (m['externalConnector.system']) crit.externalConnector = { system: m['externalConnector.system'], ingestionModes: splitList(m['externalConnector.ingestionModes'] || 'human-report-ingestion') };
  if (m.parentCategoryId) crit._parentCategoryId = m.parentCategoryId;
  return applyGuidanceExtras(crit, m);
}

function baseNode(raw, sourceDoc, origin, childKey) {
  const m = raw.meta;
  const node = {
    id: raw.id, title: raw.title, weight: Number(m.weight || 1.0), tiers: splitTiers(m.tiers), sourceDoc, origin,
    persona: { role: m['persona.role'] || 'Governance Chair', personality: m['persona.personality'] || 'Evidence-driven and uncompromising.', expertise: splitList(m['persona.expertise'] || 'Governance') },
    docsToFollow: splitList(m.docsToFollow || 'AGENTS.md'), bestPractices: splitList(m.bestPractices || 'Follow explicit repository standards.'),
    considerations: splitList(m.considerations || 'Ensure auditability.'), evaluationMethods: splitList(m.evaluationMethods || 'Deterministic check'), [childKey]: []
  };
  if (m.scope) node.scope = m.scope;
  if (m.parentDisciplineId) node._parentDisciplineId = m.parentDisciplineId;
  if (m.parentDomainId) node._parentDomainId = m.parentDomainId;
  return applyGuidanceExtras(node, m);
}

export function parseRubricMarkdown(mdText, sourcePath, defaultOrigin = 'core') {
  let rawTree = { 1: null, 2: null, 3: null, 4: null };
  let curNode = null;
  const topNodes = [];
  for (const line of mdText.split(/\r?\n/)) {
    const trimmed = line.trim();
    const hm = HEADING_RE.exec(trimmed);
    if (hm) {
      const lvl = hm[1].length;
      const entry = { kind: hm[2], id: hm[3].trim(), title: hm[4].trim(), meta: {}, children: [] };
      if (lvl === 1) {
        rawTree = { 1: entry, 2: null, 3: null, 4: null };
        topNodes.push([entry.kind, entry]);
      } else {
        const parent = rawTree[lvl - 1];
        rawTree[lvl] = entry;
        for (let k = lvl + 1; k <= 4; k++) rawTree[k] = null;
        if (parent) parent.children.push(entry);
        else topNodes.push([entry.kind, entry]);
      }
      curNode = entry;
      continue;
    }
    const mm = META_RE.exec(trimmed);
    if (mm && curNode) {
      const k = mm[1].trim();
      curNode.meta[k] = mm[2].trim();
      if (['parentDisciplineId', 'parentDomainId', 'parentCategoryId'].includes(k)) {
        for (const pLvl of [1, 2, 3]) {
          const p = rawTree[pLvl];
          if (p) {
            const idx = p.children.indexOf(curNode);
            if (idx >= 0) { p.children.splice(idx, 1); topNodes.push([curNode.kind, curNode]); }
          }
        }
      }
    }
  }
  const convCat = (rc, origin) => ({ ...baseNode(rc, sourcePath, origin, 'criteria'), criteria: rc.children.map((cr) => finalizeCriterion(cr, sourcePath, origin)) });
  const convDom = (rd, origin) => ({ ...baseNode(rd, sourcePath, origin, 'categories'), categories: rd.children.map((c) => convCat(c, origin)) });
  const disciplines = [], detachedDomains = [], detachedCategories = [], detachedCriteria = [];
  for (const [kind, node] of topNodes) {
    const origin = defaultOrigin === 'user-extension' ? 'user-extension': node.meta.scope || defaultOrigin;
    if (kind === 'Discipline') { const disc = baseNode(node, sourcePath, origin, 'domains'); disc.domains = node.children.map((d) => convDom(d, origin)); disciplines.push(disc); }
    else if (kind === 'Domain') detachedDomains.push(convDom(node, defaultOrigin));
    else if (kind === 'Category') detachedCategories.push(convCat(node, defaultOrigin));
    else if (kind === 'Criterion') detachedCriteria.push(finalizeCriterion(node, sourcePath, defaultOrigin));
  }
  return { disciplines, detachedDomains, detachedCategories, detachedCriteria, sourceManifestEntry: { path: sourcePath.replace(/\\/g, '/'), sha256: sha256Text(mdText), bytes: Buffer.byteLength(mdText, 'utf8'), origin: defaultOrigin } };
}

export function mergeRubricExtensions(baseDisciplines, extensionDocs, ownerConfig = {}) {
  const merged = JSON.parse(JSON.stringify(baseDisciplines));
  const discMap = new Map(merged.map((d) => [d.id, d]));
  const domMap = new Map(), catMap = new Map(), critIds = new Set();
  const idxDom = (dom) => {
    domMap.set(dom.id, dom);
    for (const cat of dom.categories || []) { catMap.set(cat.id, cat); for (const cr of cat.criteria || []) critIds.add(cr.id); }
  };
  merged.forEach((d) => (d.domains || []).forEach(idxDom));
  for (const doc of extensionDocs) {
    for (const d of doc.disciplines || []) {
      if (discMap.has(d.id)) throw new Error(`Duplicate discipline extension ID '${d.id}'.`);
      merged.push(d); discMap.set(d.id, d); (d.domains || []).forEach(idxDom);
    }
    for (const dom of doc.detachedDomains || []) {
      const pid = dom._parentDisciplineId; delete dom._parentDisciplineId;
      if (!discMap.has(pid)) throw new Error(`Extension domain '${dom.id}' references missing parentDisciplineId '${pid}'.`);
      discMap.get(pid).domains.push(dom); idxDom(dom);
    }
    for (const cat of doc.detachedCategories || []) {
      const pid = cat._parentDomainId; delete cat._parentDomainId;
      if (!domMap.has(pid)) throw new Error(`Extension category '${cat.id}' references missing parentDomainId '${pid}'.`);
      domMap.get(pid).categories.push(cat); catMap.set(cat.id, cat); for (const cr of cat.criteria || []) critIds.add(cr.id);
    }
    for (const cr of doc.detachedCriteria || []) {
      const pid = cr._parentCategoryId; delete cr._parentCategoryId;
      if (!catMap.has(pid)) throw new Error(`Extension criterion '${cr.id}' references missing parentCategoryId '${pid}'.`);
      if (critIds.has(cr.id)) throw new Error(`Duplicate criterion extension ID '${cr.id}'.`);
      catMap.get(pid).criteria.push(cr); critIds.add(cr.id);
    }
  }
  return { disciplines: merged, customComponents: Array.isArray(ownerConfig?.customComponents) ? ownerConfig.customComponents: [] };
}

export function filterDisciplinesByTier(disciplines, tier) {
  if (!['lite', 'standard', 'comprehensive'].includes(tier)) return JSON.parse(JSON.stringify(disciplines));
  return JSON.parse(JSON.stringify(disciplines))
    .filter((d) => !d.tiers || d.tiers.includes(tier))
    .map((d) => ({
      ...d,
      domains: (d.domains || []).filter((dom) => !dom.tiers || dom.tiers.includes(tier)).map((dom) => ({
        ...dom,
        categories: (dom.categories || []).filter((cat) => !cat.tiers || cat.tiers.includes(tier)).map((cat) => ({ ...cat, criteria: (cat.criteria || []).filter((c) => !c.tiers || c.tiers.includes(tier)) })).filter((cat) => cat.criteria.length > 0)
      })).filter((dom) => dom.categories.length > 0)
    })).filter((d) => d.domains.length > 0);
}

export function compileRubricsFromSource(rootDir, options = {}) {
  const root = path.resolve(rootDir);
  const cfgPath = fs.existsSync(path.join(root, 'agentic-scorecard.config.json'))
    ? path.join(root, 'agentic-scorecard.config.json')
   : path.join(root, 'repo-score.config.json');
  const ownerConfig = options.ownerConfig ?? (fs.existsSync(cfgPath) ? JSON.parse(fs.readFileSync(cfgPath, 'utf8')): {});
  const store = new RubricStore(root);
  let coreDocs = [];
  let manifest = [];
  if (store.isHierarchical) {
    const baseFull = store.loadTierPack('full-catalog');
    coreDocs = baseFull.disciplines || [];
    manifest = [...(baseFull.sourceManifest || store.buildSourceManifest('full-catalog'))];
  } else {
    const discDir = path.join(root, 'rubrics', 'source', 'disciplines');
    for (const f of fs.readdirSync(discDir).filter((n) => n.endsWith('.md')).sort().map((n) => path.join(discDir, n))) {
      const parsed = parseRubricMarkdown(fs.readFileSync(f, 'utf8'), path.relative(root, f).replace(/\\/g, '/'), 'core');
      manifest.push(parsed.sourceManifestEntry); coreDocs.push(...parsed.disciplines);
    }
  }
  const extDocs = [];
  const seenExt = new Set();
  for (const ep of [...(ownerConfig.customRubricPaths || []), ...(options.extensionPaths || [])]) {
    const abs = path.isAbsolute(ep) ? ep: path.join(root, ep);
    const files = fs.statSync(abs).isDirectory() ? fs.readdirSync(abs).filter((n) => n.endsWith('.md')).sort().map((n) => path.join(abs, n)): [abs];
    for (const xf of files) {
      const resolvedXf = path.resolve(xf);
      if (seenExt.has(resolvedXf)) continue;
      seenExt.add(resolvedXf);
      const parsed = parseRubricMarkdown(fs.readFileSync(xf, 'utf8'), abs.startsWith(root) ? path.relative(root, xf).replace(/\\/g, '/'): xf.replace(/\\/g, '/'), 'user-extension');
      manifest.push(parsed.sourceManifestEntry); extDocs.push(parsed);
    }
  }
  const { disciplines: allDisciplines, customComponents } = mergeRubricExtensions(coreDocs, extDocs, ownerConfig);
  const coreAndUser = allDisciplines.filter((d) => d.origin !== 'extended');
  const mk = (id, name, profile, description, disciplines) => ({ ...(customComponents.length > 0 ? { customComponents }: {}), id, name, schemaVersion: '1.2.0', version: '1.0.0', profile, description, calibrationAnchors: CALIBRATION_ANCHORS, tierThresholds: TIER_THRESHOLDS, disciplines, sourceManifest: manifest });
  return {
    comprehensivePack: mk('agent-habits-comprehensive', 'Agent Habits Comprehensive Multi-Discipline Governance Rubric', 'comprehensive', 'Exhaustive depth compiled from single-source Markdown docs across all 9 Core Disciplines.', filterDisciplinesByTier(coreAndUser, 'comprehensive')),
    standardPack: mk('agent-habits-standard', 'Agent Habits Standard Depth Multi-Discipline Governance Rubric', 'standard', 'Balanced multi-domain governance compiled from single-source Markdown docs.', filterDisciplinesByTier(coreAndUser, 'standard')),
    litePack: mk('agent-habits-lite', 'Agent Habits Lightweight Fast-Depth Governance Rubric', 'lite', 'Zero-token-cost fast anchor governance compiled from single-source Markdown docs.', filterDisciplinesByTier(coreAndUser, 'lite')),
    fullCatalogPack: mk('agent-habits-full-catalog', 'Agent Habits Full 14-Discipline Multi-Industry Governance Catalog', 'full-catalog', 'All 14 compiled Disciplines (9 Core + 5 Extended Multi-Industry + User Extensions).', filterDisciplinesByTier(allDisciplines, 'comprehensive')),
    sourceManifest: manifest, customComponents
  };
}

export const buildEvaluationPlanLock = (rootDir, options = {}) => buildEvaluationPlanLockWithCompiler(rootDir, compileRubricsFromSource, computeCanonicalRubricFingerprint, options);
export const auditEvaluationPlanLock = (rootDir, lockPath) => auditEvaluationPlanLockWithCompiler(rootDir, lockPath, compileRubricsFromSource, computeCanonicalRubricFingerprint);
