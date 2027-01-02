/**
 * Arbitrary-Depth Component Tree, Co-Located YAML Discovery & Longest-Prefix Ownership.
 * Synchronized pure-Node companion to `src/python/agentic_scorecard/component_tree.py`.
 */

import fs from 'node:fs';
import path from 'node:path';
import { loadRepoConfigFile, normalizeHumanConfig } from './config-loader.mjs';
import { parseYaml } from './yaml-codec.mjs';

export const COLOCATED_CONFIG_FILES = [
  'scorecard.yaml',
  'scorecard.yml',
  'agentic-scorecard.config.yaml',
  'agentic-scorecard.config.yml',
  '.repo-score.json'
];
export const MANIFEST_MARKERS = ['pyproject.toml', 'package.json', 'Cargo.toml', 'go.mod', 'Dockerfile', 'pom.xml'];
export const VALID_ROLLUP_MODES = ['weighted', 'isolated', 'excluded'];
export const VALID_MATURITIES = ['production', 'beta', 'experimental', 'deprecated', 'unclassified'];

const DEFAULT_IGNORE = new Set([
  'node_modules', '.git', 'dist', 'build', '.next', '.astro', 'playwright-report',
  'test-results', '__pycache__', '.venv', 'venv', '.pytest_cache', '.mypy_cache',
  '.ruff_cache', 'tmp-ci-artifact', '.repo-scoring', 'docker-data', 'local-exports', 'tmp', '.tmp'
]);
const WRAPPER_DIRS = new Set(['src', 'python', 'packages', 'apps', 'services', 'js']);
const INHERIT_KEYS = [
  'preset', 'maturity', 'weight', 'allowScoreDip', 'rollupMode', 'scoreIndependently',
  'disciplines', 'disabledDisciplines', 'disabledCriteria', 'criterionOverrides', 'standards'
];

function normRelPath(raw, base = '') {
  let s = String(raw || '').trim().replace(/\\/g, '/');
  if (!s || s === '.') return { path: base || '.', escaped: false };
  if (s.startsWith('/') || /^[A-Za-z]:[/\\]/.test(s)) return { path: s, escaped: true };
  if (base && base !== '.' && !s.startsWith(`${base}/`)) s = `${base}/${s}`;
  const parts = [];
  for (const seg of s.split('/')) {
    if (!seg || seg === '.') continue;
    if (seg === '..') {
      if (parts.length === 0) return { path: s, escaped: true };
      parts.pop();
      continue;
    }
    parts.push(seg);
  }
  return { path: parts.length ? parts.join('/') : '.', escaped: false };
}

function dedupeStrs(items = []) {
  return [...new Set((items || []).map((x) => String(x || '').trim()).filter(Boolean))];
}

function isExcluded(relPath, excludePaths = []) {
  const rel = relPath.replace(/\\/g, '/').replace(/^\.\//, '');
  for (const rawPat of excludePaths) {
    const pat = String(rawPat || '').replace(/\\/g, '/').replace(/^\.\//, '');
    if (!pat) continue;
    if (pat.startsWith('**/') && pat.endsWith('/**')) {
      const tok = pat.slice(3, -3).replace(/^\/|\/$/g, '');
      if (tok && (`/${rel}`.includes(`/${tok}/`) || rel.startsWith(`${tok}/`))) return true;
    } else if (pat.endsWith('/**')) {
      const pre = pat.slice(0, -3).replace(/\/$/, '');
      if (rel === pre || rel.startsWith(`${pre}/`)) return true;
    } else if (rel === pat) {
      return true;
    }
  }
  return false;
}

function parseConfigFile(cfgPath) {
  try {
    const txt = fs.readFileSync(cfgPath, 'utf8').replace(/^\uFEFF/, '');
    const parsed = /\.(yaml|yml)$/i.test(cfgPath) ? parseYaml(txt) : JSON.parse(txt);
    return parsed && typeof parsed === 'object' ? normalizeHumanConfig(parsed) : {};
  } catch {
    return {};
  }
}

export function discoverColocatedConfigs(rootDir, ignoreDirs = DEFAULT_IGNORE, excludePaths = []) {
  const root = path.resolve(rootDir);
  const found = [];
  function walk(dir) {
    let entries = [];
    try { entries = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name)); } catch { return; }
    const fileNames = new Set(entries.filter((e) => e.isFile()).map((e) => e.name));
    if (dir !== root) {
      const relDir = path.relative(root, dir).replace(/\\/g, '/');
      if (isExcluded(relDir, excludePaths)) return;
      const cfgName = COLOCATED_CONFIG_FILES.find((c) => fileNames.has(c));
      if (cfgName) {
        const cfgPath = path.join(dir, cfgName);
        found.push({ relDir, cfgPath, data: parseConfigFile(cfgPath) });
      }
    }
    for (const e of entries) {
      if (!e.isDirectory()) continue;
      if (ignoreDirs.has(e.name) || e.name.endsWith('.egg-info')) continue;
      if (e.name.startsWith('.') && e.name !== '.github') continue;
      walk(path.join(dir, e.name));
    }
  }
  walk(root);
  return found.sort((a, b) => (a.relDir.split('/').length - b.relDir.split('/').length) || a.relDir.localeCompare(b.relDir));
}

export function validateComponentTree(entries = []) {
  const errors = [];
  const seenIds = new Map();
  const byId = new Map();
  for (const e of entries) {
    const cid = String(e.id || '');
    const cpath = String(e.path || '');
    if (e._pathEscaped) errors.push({ code: 'PATH_OUTSIDE_REPO', componentId: cid, path: cpath, message: `Component \`${cid}\` path \`${cpath}\` escapes repository root.` });
    if (seenIds.has(cid) && seenIds.get(cid) !== cpath) {
      errors.push({ code: 'DUPLICATE_COMPONENT_ID', componentId: cid, path: cpath, message: `Duplicate component id \`${cid}\` for \`${seenIds.get(cid)}\` and \`${cpath}\`.` });
    } else { seenIds.set(cid, cpath); byId.set(cid, e); }
    const w = e.weight ?? 1.0;
    if (typeof w !== 'number' || Number.isNaN(w) || w < 0) errors.push({ code: 'INVALID_WEIGHT', componentId: cid, path: cpath, message: `Component \`${cid}\` has invalid weight \`${w}\` (must be >= 0).` });
    if (e.rollupMode != null && !VALID_ROLLUP_MODES.includes(e.rollupMode)) errors.push({ code: 'INVALID_ROLLUP_MODE', componentId: cid, path: cpath, message: `Component \`${cid}\` has invalid rollupMode \`${e.rollupMode}\`.` });
  }
  for (const e of entries) {
    const pid = e._explicitParentId;
    if (pid && !byId.has(pid)) errors.push({ code: 'DANGLING_PARENT_ID', componentId: e.id, path: e.path, message: `Component \`${e.id}\` references unknown parent \`${pid}\`.` });
  }
  const state = new Map();
  const reported = new Set();
  function dfs(cid) {
    state.set(cid, 1);
    const pid = byId.get(cid)?._explicitParentId;
    if (pid && byId.has(pid)) {
      if (state.get(pid) === 1 && !reported.has(cid)) {
        reported.add(cid);
        errors.push({ code: 'COMPONENT_CYCLE', componentId: cid, path: byId.get(cid).path, message: `Cycle detected involving component \`${cid}\` and parent \`${pid}\`.` });
      } else if (!state.get(pid)) dfs(pid);
    }
    state.set(cid, 2);
  }
  for (const cid of [...byId.keys()].sort()) if (!state.get(cid)) dfs(cid);
  return errors;
}

function defaultNode(id, relPath, source) {
  return {
    id, path: relPath, parentId: null, ancestors: [], depth: 0, childrenIds: [],
    maturity: 'unclassified', tags: [], weight: 1.0, allowScoreDip: null, rollupMode: null,
    scoreIndependently: true, preset: null, disciplines: [], disabledDisciplines: [],
    disabledCriteria: [], criterionOverrides: {}, standards: {}, source, sources: [source],
    configPath: null, declaredInConfig: false, declaredInArchitecture: false,
    _explicitParentId: null, _pathEscaped: false
  };
}

function mergeEntry(byPath, raw, source, opts = {}) {
  const rawP = raw.path !== undefined ? raw.path : raw.id;
  const { path: relPath, escaped } = normRelPath(rawP || '.', opts.basePath || '');
  if (escaped) {
    if (opts.escapedList) opts.escapedList.push({ id: String(raw.id || relPath), path: String(rawP || ''), _pathEscaped: true, weight: raw.weight ?? 1.0, rollupMode: raw.rollupMode });
    return null;
  }
  const cid = String(raw.id || (relPath !== '.' ? relPath.replace(/\//g, '-') : 'root')).trim();
  let cur = byPath.get(relPath);
  if (!cur) { cur = defaultNode(cid, relPath, source); byPath.set(relPath, cur); } else {
    if (raw.id) cur.id = String(raw.id).trim();
    cur.source = source;
    if (!cur.sources.includes(source)) cur.sources.push(source);
  }
  if (opts.configPath) cur.configPath = opts.configPath;
  if (source === 'root-config' || source === 'colocated-yaml') cur.declaredInConfig = true;
  if (source === 'architecture-doc') cur.declaredInArchitecture = true;
  const par = raw.parentId || raw.parent || opts.explicitParent;
  if (par) cur._explicitParentId = String(par).trim();
  if (raw.tags) cur.tags = [...new Set([...cur.tags, ...dedupeStrs(raw.tags)])].sort();
  for (const k of INHERIT_KEYS) {
    if (raw[k] === undefined || raw[k] === null) continue;
    if ((k === 'criterionOverrides' || k === 'standards') && typeof raw[k] === 'object') cur[k] = { ...cur[k], ...raw[k] };
    else if (['disciplines', 'disabledDisciplines', 'disabledCriteria'].includes(k)) cur[k] = dedupeStrs(raw[k]);
    else cur[k] = raw[k];
  }
  return relPath;
}

function flattenConfigItems(byPath, items, source, basePath, explicitParent, configPath, escapedList) {
  for (const item of items || []) {
    if (!item || typeof item !== 'object') continue;
    const rel = mergeEntry(byPath, item, source, { basePath, explicitParent, configPath, escapedList });
    if (rel !== null && Array.isArray(item.children)) flattenConfigItems(byPath, item.children, source, rel, byPath.get(rel).id, configPath, escapedList);
  }
}

function autoDiscoverDirs(root, ignoreDirs, excludePaths) {
  const found = new Map();
  function walk(dir) {
    let entries = [];
    try { entries = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name)); } catch { return; }
    const fileNames = new Set(entries.filter((e) => e.isFile()).map((e) => e.name));
    if (dir !== root) {
      const rel = path.relative(root, dir).replace(/\\/g, '/');
      if (isExcluded(rel, excludePaths)) return;
      const parentName = path.basename(path.dirname(dir)).toLowerCase();
      if (path.dirname(dir) === root) found.set(rel, rel);
      else if (WRAPPER_DIRS.has(parentName) && rel.split('/').length === 2) found.set(rel, rel.replace(/\//g, '-'));
      else if (MANIFEST_MARKERS.some((m) => fileNames.has(m))) found.set(rel, rel.replace(/\//g, '-'));
    }
    for (const e of entries) {
      if (!e.isDirectory() || ignoreDirs.has(e.name) || e.name.endsWith('.egg-info')) continue;
      if (e.name.startsWith('.') && e.name !== '.github') continue;
      walk(path.join(dir, e.name));
    }
  }
  walk(root);
  return [...found.entries()].sort((a, b) => a[0].localeCompare(b[0])).map(([rel, id]) => ({ id, path: rel }));
}

export function buildComponentTree(targetDir = '.', cfg = null, opts = {}) {
  const root = path.resolve(targetDir);
  const active = cfg || loadRepoConfigFile(root);
  const ignoreDirs = new Set([...DEFAULT_IGNORE, ...(active.ignoreDirs || [])]);
  const excludes = Array.isArray(active.excludePaths) ? active.excludePaths : [];
  const byPath = new Map();
  const escapedEntries = [];
  if (opts.autoDiscover !== false) for (const d of autoDiscoverDirs(root, ignoreDirs, excludes)) mergeEntry(byPath, d, 'auto-discovered');
  for (const ae of opts.archEntries || []) mergeEntry(byPath, ae, 'architecture-doc', { escapedList: escapedEntries });
  flattenConfigItems(byPath, active.moduleScopes || [], 'root-config', '', null, active.configPath || null, escapedEntries);
  flattenConfigItems(byPath, active.components || [], 'root-config', '', null, active.configPath || null, escapedEntries);
  const colocated = discoverColocatedConfigs(root, ignoreDirs, excludes);
  for (const { relDir, cfgPath, data } of colocated) {
    const relCfg = path.relative(root, cfgPath).replace(/\\/g, '/');
    const patch = { ...data, path: relDir }; delete patch.children; delete patch.components;
    mergeEntry(byPath, patch, 'colocated-yaml', { configPath: relCfg, escapedList: escapedEntries });
    const kids = Array.isArray(data.children) ? data.children : (Array.isArray(data.components) ? data.components : []);
    if (kids.length) flattenConfigItems(byPath, kids, 'colocated-yaml', relDir, byPath.get(relDir).id, relCfg, escapedEntries);
  }
  const rawEntries = [...byPath.values()];
  const errors = validateComponentTree([...rawEntries, ...escapedEntries]);
  const byIdRaw = new Map(rawEntries.map((n) => [n.id, n]));
  const cyclicIds = new Set(errors.filter((e) => e.code === 'COMPONENT_CYCLE').map((e) => e.componentId));
  for (const n of rawEntries) {
    const ep = n._explicitParentId;
    if (ep && byIdRaw.has(ep) && !cyclicIds.has(n.id) && ep !== n.id) n.parentId = ep;
    else if (!ep && n.path !== '.') {
      const anc = [...byPath.keys()].filter((p) => p !== n.path && (p === '.' || n.path.startsWith(`${p}/`))).sort((a, b) => b.length - a.length);
      if (anc.length) n.parentId = byPath.get(anc[0]).id;
    }
  }
  const nodes = rawEntries.sort((a, b) => (a.path.split('/').length - b.path.split('/').length) || a.path.localeCompare(b.path)).map((n) => {
    const mat = VALID_MATURITIES.includes(String(n.maturity || '').toLowerCase()) ? String(n.maturity).toLowerCase() : 'unclassified';
    const dip = n.allowScoreDip !== null ? Boolean(n.allowScoreDip) : mat === 'experimental';
    const rm = n.rollupMode !== null ? n.rollupMode : (dip ? 'isolated' : 'weighted');
    const out = {}; for (const [k, v] of Object.entries(n)) if (!k.startsWith('_')) out[k] = v;
    return { ...out, maturity: mat, allowScoreDip: dip, rollupMode: rm };
  });
  const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const byPathObj = Object.fromEntries(nodes.map((n) => [n.path, n]));
  for (const n of nodes) if (n.parentId && byId[n.parentId]) byId[n.parentId].childrenIds.push(n.id);
  for (const n of nodes) n.childrenIds.sort();
  for (const n of nodes) {
    const anc = []; const seen = new Set([n.id]); let p = n.parentId;
    while (p && byId[p] && !seen.has(p)) { seen.add(p); anc.push(p); p = byId[p].parentId; }
    anc.reverse(); n.ancestors = anc; n.depth = anc.length;
  }
  const toTree = (n) => ({ ...n, children: n.childrenIds.filter((c) => byId[c]).map((c) => toTree(byId[c])) });
  const roots = nodes.filter((n) => !n.parentId || !byId[n.parentId]).sort((a, b) => a.path.localeCompare(b.path));
  const ordered = [];
  const preorder = (n) => { ordered.push(n); for (const c of n.childrenIds) if (byId[c]) preorder(byId[c]); };
  for (const r of roots) preorder(r);
  return {
    tree: roots.map(toTree), nodes: ordered, byId, byPath: byPathObj,
    maxDepth: Math.max(0, ...nodes.map((n) => n.depth)),
    colocatedConfigCount: colocated.length, valid: errors.length === 0, validationErrors: errors
  };
}

export function resolveFileOwner(relPath, nodes = []) {
  const { path: norm, escaped } = normRelPath(relPath);
  if (escaped) return null;
  let best = null; let bestLen = -1;
  for (const n of nodes) {
    const np = n.path || '';
    if (np === '.') { if (bestLen < 0) { best = n; bestLen = 0; } }
    else if (norm === np || norm.startsWith(`${np}/`)) { if (np.length > bestLen) { best = n; bestLen = np.length; } }
  }
  return best;
}

export function assignFilesToComponents(relPaths = [], nodes = []) {
  const fileToComponent = {}; const owned = {}; const subtree = {}; const unowned = [];
  for (const n of nodes) { owned[n.id] = []; subtree[n.id] = []; }
  for (const rp of [...relPaths].sort()) {
    const owner = resolveFileOwner(rp, nodes);
    if (!owner) { unowned.push(rp); continue; }
    fileToComponent[rp] = owner.id; owned[owner.id].push(rp); subtree[owner.id].push(rp);
    for (const aid of owner.ancestors || []) if (subtree[aid]) subtree[aid].push(rp);
  }
  return { fileToComponent, ownedFilesByComponent: owned, subtreeFilesByComponent: subtree, unownedFiles: unowned };
}
