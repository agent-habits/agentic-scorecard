/**
 * Memory-Managed Lazy YAML Rubric Orchestrator, Extension Manifest Merger & Disk Cache.
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { CALIBRATION_ANCHORS, TIER_THRESHOLDS, buildSlots } from '../presets/rubric-builders.mjs';
import { parseRubricMarkdown } from './rubric-md.mjs';
import { parseYaml, stringifyYaml } from './yaml-codec.mjs';

const ALL_TIERS = ['lite', 'standard', 'comprehensive'];

function readData(fp, sourcePath = null) {
  const raw = fs.readFileSync(fp, 'utf8');
  const lower = fp.toLowerCase();
  if (lower.endsWith('.md')) return parseRubricMarkdown(raw, sourcePath);
  return lower.endsWith('.json') ? JSON.parse(raw) : parseYaml(raw);
}

function resolveShard(baseNoExt) {
  for (const ext of ['.md', '.yaml', '.json']) {
    const cand = `${baseNoExt}${ext}`;
    if (fs.existsSync(cand)) return cand;
  }
  return `${baseNoExt}.yaml`;
}

function hydrateCriterionSlots(cr) {
  const out = { ...cr };
  const anchors = out.slotAnchors;
  delete out.slotAnchors;
  if (anchors && !out.rubricSlots) {
    out.rubricSlots = buildSlots(
      out.title,
      anchors.msp || '',
      anchors.benchmark || '',
      anchors.aaa || '',
      anchors.low || '',
      anchors.high || ''
    );
  }
  return out;
}

export function applyExtensionManifests(pack, manifestPaths = []) {
  const out = JSON.parse(JSON.stringify(pack));
  const discs = out.disciplines || [];
  for (const mp of manifestPaths) {
    if (!fs.existsSync(mp)) continue;
    const mdata = readData(mp);
    if (!mdata || typeof mdata !== 'object') continue;
    for (const nd of mdata.addDisciplines || []) {
      const hyd = JSON.parse(JSON.stringify(nd));
      for (const dom of hyd.domains || []) {
        for (const cat of dom.categories || []) {
          cat.criteria = (cat.criteria || []).map((cr) => hydrateCriterionSlots(cr));
        }
      }
      discs.push(hyd);
    }
    for (const item of mdata.addCriteria || []) {
      const discObj = discs.find((d) => d.id === item.targetDisciplineId);
      const domObj = discObj?.domains?.find((dm) => dm.id === item.targetDomainId);
      const catObj = domObj?.categories?.find((c) => c.id === item.targetCategoryId);
      if (catObj) catObj.criteria.push(hydrateCriterionSlots(item.criterion));
    }
    const overrides = mdata.overrideWeights || {};
    const disabled = new Set(mdata.disableCriteria || []);
    for (const d of discs) {
      if (Object.prototype.hasOwnProperty.call(overrides, d.id)) d.weight = Number(overrides[d.id]);
      for (const dm of d.domains || []) {
        for (const c of dm.categories || []) {
          c.criteria = (c.criteria || []).filter((cr) => !disabled.has(cr.id));
          for (const cr of c.criteria) {
            if (Object.prototype.hasOwnProperty.call(overrides, cr.id)) cr.weight = Number(overrides[cr.id]);
          }
        }
      }
    }
  }
  out.disciplines = discs;
  return out;
}

export class RubricStore {
  constructor(rootDir, options = {}) {
    this.root = path.resolve(rootDir);
    this.maxCached = Math.max(1, Number(options.maxCachedDisciplines || 4));
    this.cacheDir = options.cacheDir ? path.resolve(options.cacheDir): path.join(this.root, '.repo-scoring', 'cache');
    this._lru = new Map();
    this._registry = null;
    this._calibration = null;
    this.stats = { cacheHits: 0, cacheMisses: 0, evictions: 0, diskCacheHits: 0 };
  }

  _regPath() {
    return resolveShard(path.join(this.root, 'rubrics', 'registry'));
  }

  get isHierarchical() {
    return fs.existsSync(this._regPath());
  }

  registry() {
    if (!this._registry) this._registry = readData(this._regPath());
    return this._registry;
  }

  calibration() {
    if (!this._calibration) {
      let calPath = path.join(this.root, this.registry().calibrationPath || 'rubrics/calibration.yaml');
      if (!fs.existsSync(calPath)) calPath = resolveShard(path.join(this.root, 'rubrics', 'calibration'));
      this._calibration = fs.existsSync(calPath) ? readData(calPath): { calibrationAnchors: CALIBRATION_ANCHORS, tierThresholds: TIER_THRESHOLDS };
    }
    return this._calibration;
  }

  tierManifest(tier) {
    const tp = resolveShard(path.join(this.root, 'rubrics', 'tiers', `${tier}.manifest`));
    if (!fs.existsSync(tp)) throw new Error(`Missing tier manifest: ${tp}`);
    return readData(tp);
  }

  loadDiscipline(discId, tier = 'comprehensive', hydrateSlots = true) {
    const key = `${discId}::${tier}`;
    if (this._lru.has(key)) {
      const hit = this._lru.get(key);
      this._lru.delete(key);
      this._lru.set(key, hit);
      this.stats.cacheHits++;
      return JSON.parse(JSON.stringify(hit));
    }
    this.stats.cacheMisses++;
    const ddir = path.join(this.root, 'rubrics', 'disciplines', discId);
    const dFp = resolveShard(path.join(ddir, 'discipline'));
    const discMeta = readData(dFp, fs.existsSync(dFp) ? path.relative(this.root, dFp).replace(/\\/g, '/') : null);
    const activeTier = tier === 'full-catalog' ? 'comprehensive': tier;
    const domains = [];

    for (const domId of discMeta.domainIds || []) {
      const domDir = path.join(ddir, 'domains', domId);
      const dmFp = resolveShard(path.join(domDir, 'domain'));
      const domRaw = readData(dmFp, fs.existsSync(dmFp) ? path.relative(this.root, dmFp).replace(/\\/g, '/') : null);
      if (ALL_TIERS.includes(activeTier) && !(domRaw.tiers || ALL_TIERS).includes(activeTier)) continue;
      const cats = [];
      for (const catRaw of domRaw.categories || []) {
        if (ALL_TIERS.includes(activeTier) && !(catRaw.tiers || ALL_TIERS).includes(activeTier)) continue;
        const crits = [];
        for (const cid of catRaw.criteriaIds || []) {
          const crFp = resolveShard(path.join(domDir, 'criteria', cid));
          const crRaw = readData(crFp, fs.existsSync(crFp) ? path.relative(this.root, crFp).replace(/\\/g, '/') : null);
          if (ALL_TIERS.includes(activeTier) && !(crRaw.tiers || ALL_TIERS).includes(activeTier)) continue;
          crits.push(hydrateSlots ? hydrateCriterionSlots(crRaw): crRaw);
        }
        if (crits.length > 0) {
          const catObj = { ...catRaw, criteria: crits };
          delete catObj.criteriaIds;
          cats.push(catObj);
        }
      }
      if (cats.length > 0) domains.push({ ...domRaw, categories: cats });
    }

    const discObj = { ...discMeta, domains };
    delete discObj.domainIds;
    if (this._lru.size >= this.maxCached) {
      this._lru.delete(this._lru.keys().next().value);
      this.stats.evictions++;
    }
    this._lru.set(key, discObj);
    return JSON.parse(JSON.stringify(discObj));
  }

  unloadDiscipline(discId = null) {
    if (!discId) {
      const n = this._lru.size;
      this._lru.clear();
      return n;
    }
    let removed = 0;
    for (const k of [...this._lru.keys()]) {
      if (k.startsWith(`${discId}::`)) { this._lru.delete(k); removed++; }
    }
    return removed;
  }

  withDiscipline(discId, fn, tier = 'comprehensive') {
    try { return fn(this.loadDiscipline(discId, tier)); } finally { this.unloadDiscipline(discId); }
  }

  _cacheKey(tier) {
    const regBuf = fs.readFileSync(this._regPath());
    const tierBuf = fs.readFileSync(resolveShard(path.join(this.root, 'rubrics', 'tiers', `${tier}.manifest`)));
    return crypto.createHash('sha256').update(regBuf).update('\n').update(tierBuf).digest('hex').slice(0, 12);
  }

  loadTierPack(tier = 'comprehensive', useDiskCache = true) {
    const tmanifest = this.tierManifest(tier);
    const cacheFile = path.join(this.cacheDir, `rubric-${tier}-${this._cacheKey(tier)}.json`);
    if (useDiskCache && fs.existsSync(cacheFile)) {
      this.stats.diskCacheHits++;
      return JSON.parse(fs.readFileSync(cacheFile, 'utf8'));
    }
    const cal = this.calibration();
    const discs = [];
    for (const did of tmanifest.disciplineIds || []) {
      this.withDiscipline(did, (loaded) => {
        if ((loaded.domains || []).length > 0) discs.push(loaded);
      }, tier);
    }
    const pack = {
      id: tmanifest.id, name: tmanifest.name, schemaVersion: tmanifest.schemaVersion || '1.2.0',
      version: tmanifest.version || '1.0.0', profile: tier,
      description: `Loaded on demand via RubricStore for tier ${tier} (${discs.length} disciplines).`,
      calibrationAnchors: cal.calibrationAnchors, tierThresholds: cal.tierThresholds,
      disciplines: discs, sourceManifest: this.buildSourceManifest(tier)
    };
    if (useDiskCache) {
      try { fs.mkdirSync(this.cacheDir, { recursive: true }); fs.writeFileSync(cacheFile, JSON.stringify(pack), 'utf8'); } catch { /* best-effort */ }
    }
    return pack;
  }

  buildSourceManifest(limitTier = null) {
    const reg = this.registry();
    const regRel = path.relative(this.root, this._regPath()).replace(/\\/g, '/');
    const paths = [regRel, reg.calibrationPath || 'rubrics/calibration.yaml'];
    if (limitTier) {
      const tp = resolveShard(path.join(this.root, 'rubrics', 'tiers', `${limitTier}.manifest`));
      paths.push(path.relative(this.root, tp).replace(/\\/g, '/'));
      paths.push(...(this.tierManifest(limitTier).criteriaPaths || []));
    } else {
      for (const e of reg.disciplines || []) paths.push(e.path);
    }
    return paths
      .filter((rel) => fs.existsSync(path.join(this.root, rel)))
      .map((rel) => {
        const raw = Buffer.from(fs.readFileSync(path.join(this.root, rel), 'utf8').replace(/\r\n/g, '\n'), 'utf8');
        return { path: rel, sha256: crypto.createHash('sha256').update(raw).digest('hex'), bytes: raw.length, origin: 'core' };
      });
  }

  rebuildTierManifests(fingerprintFn) {
    const reg = this.registry();
    const tiersDir = path.join(this.root, 'rubrics', 'tiers');
    fs.mkdirSync(tiersDir, { recursive: true });
    const out = {};
    for (const tier of ['lite', 'standard', 'comprehensive', 'full-catalog']) {
      const targetDiscs = (reg.disciplines || [])
        .filter((e) => tier === 'full-catalog' || (e.origin !== 'extended' && (e.tiers || []).includes(tier)))
        .map((e) => e.id);
      const packDiscs = [];
      const cpaths = [];
      for (const did of targetDiscs) {
        this.withDiscipline(did, (loaded) => {
          if ((loaded.domains || []).length > 0) {
            packDiscs.push(loaded);
            for (const dom of loaded.domains) {
              for (const cat of dom.categories) {
                for (const cr of cat.criteria) {
                  const cfp = resolveShard(path.join(this.root, 'rubrics', 'disciplines', did, 'domains', dom.id, 'criteria', cr.id));
                  cpaths.push(path.relative(this.root, cfp).replace(/\\/g, '/'));
                }
              }
            }
          }
        }, tier);
      }
      const tman = {
        id: `agent-habits-${tier}`, name: `Agent Habits ${tier} Governance Rubric`, profile: tier,
        schemaVersion: '1.2.0', version: '1.0.0', rubricFingerprint: fingerprintFn({ disciplines: packDiscs }),
        disciplineIds: packDiscs.map((d) => d.id), disciplineCount: packDiscs.length,
        criteriaCount: cpaths.length, criteriaPaths: cpaths
      };
      const hdr = `Tier Manifest: ${tier}\nAuto-generated from rubrics/disciplines/**/*.yaml — run --compile-rubrics to refresh.`;
      fs.writeFileSync(path.join(tiersDir, `${tier}.manifest.yaml`), stringifyYaml(tman, hdr), 'utf8');
      out[tier] = tman;
    }
    return out;
  }
}
