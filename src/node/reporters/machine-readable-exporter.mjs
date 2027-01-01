/**
 * Machine-Readable Scoring Report Exporters for Node.js Companion CLI.
 * Zero external runtime dependencies: emits UTF-8 LF JSON, 2-space YAML,
 * pure numeric scoring CSV (`scores-csv`, 15 columns), and criterion scorecard CSV (`csv`, 18 columns).
 */

import fs from 'node:fs';
import path from 'node:path';

const SAFE_KEY_RE = /^[A-Za-z0-9_.-]+$/;
const NEED_QUOTE_RE = /[:#[\]{}&*!|>'"%@`]|^\s|\s$|^[-?]\s|^$|\n|\r|\t/;
const RESERVED_SCALARS = new Set(['true', 'True', 'TRUE', 'false', 'False', 'FALSE', 'null', 'Null', 'NULL', '~']);
const NUM_RE = /^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$/;

export const SCORES_CSV_HEADERS = [
  'RepoName', 'Profile', 'Strictness', 'Level', 'ParentID', 'ID', 'Title',
  'Weight', 'MinRequired', 'IsGatekeeper', 'GatekeeperPassed',
  'Score', 'FutureScore', 'Delta', 'Status'
];

export const SCORECARD_CSV_HEADERS = [
  'DisciplineID', 'Discipline', 'DomainID', 'Domain', 'CategoryID', 'Category',
  'CriterionID', 'Criterion', 'Weight', 'MinRequired', 'IsGatekeeper', 'GatekeeperPassed',
  'PresentScore', 'FutureScore', 'PotentialDelta', 'Status', 'RecommendedAction', 'IndustryStandards'
];

function fmtScalar(val) {
  if (val === null || val === undefined) return 'null';
  if (typeof val === 'boolean') return val ? 'true' : 'false';
  if (typeof val === 'number') return Number.isFinite(val) ? String(val) : 'null';
  if (Array.isArray(val) && val.length === 0) return '[]';
  if (typeof val === 'object' && Object.keys(val).length === 0) return '{}';
  const s = String(val);
  if (RESERVED_SCALARS.has(s) || NUM_RE.test(s) || NEED_QUOTE_RE.test(s)) return JSON.stringify(s);
  return s;
}

function fmtKey(key) {
  const k = String(key);
  return SAFE_KEY_RE.test(k) && !RESERVED_SCALARS.has(k) ? k : JSON.stringify(k);
}

function dumpNode(data, indent) {
  const pad = ' '.repeat(indent);
  if (Array.isArray(data) && data.length > 0) {
    const out = [];
    for (const item of data) {
      if (item && typeof item === 'object' && !Array.isArray(item) && Object.keys(item).length > 0) {
        Object.entries(item).forEach(([k, v], idx) => {
          const pfx = idx === 0 ? `${pad}- ` : `${pad}  `;
          const fk = fmtKey(k);
          const nested = (Array.isArray(v) && v.length > 0) || (v && typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length > 0);
          if (nested) { out.push(`${pfx}${fk}:`); out.push(...dumpNode(v, indent + 4)); }
          else out.push(`${pfx}${fk}: ${fmtScalar(v)}`);
        });
      } else if (Array.isArray(item) && item.length > 0) {
        out.push(`${pad}-`); out.push(...dumpNode(item, indent + 2));
      } else {
        out.push(`${pad}- ${fmtScalar(item)}`);
      }
    }
    return out;
  }
  if (data && typeof data === 'object' && !Array.isArray(data) && Object.keys(data).length > 0) {
    const out = [];
    for (const [k, v] of Object.entries(data)) {
      const fk = fmtKey(k);
      const nested = (Array.isArray(v) && v.length > 0) || (v && typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length > 0);
      if (nested) { out.push(`${pad}${fk}:`); out.push(...dumpNode(v, indent + 2)); }
      else out.push(`${pad}${fk}: ${fmtScalar(v)}`);
    }
    return out;
  }
  return [`${pad}${fmtScalar(data)}`];
}

export function toYaml(value, headerComment = '') {
  const lines = [];
  if (headerComment) {
    for (const ln of String(headerComment).trim().split('\n')) lines.push(ln ? `# ${ln}` : '#');
    lines.push('');
  }
  lines.push(...dumpNode(value, 0));
  return `${lines.join('\n')}\n`;
}

function csvCell(v) {
  const s = v === null || v === undefined ? '' : String(v);
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

function rowStatus(score, isGk = false, gkPass = true, explicit = '') {
  if (explicit) return explicit;
  if (isGk && !gkPass) return 'FAIL_GATE';
  return score >= 8.5 ? 'PASS' : score >= 7.0 ? 'NEEDS_WORK' : 'ACTION_REQUIRED';
}

function numTriple(node) {
  const pres = Number(Number(node?.presentScore ?? node?.score ?? 0).toFixed(2));
  const fut = node?.futureScore != null ? Number(Number(node.futureScore).toFixed(2)) : pres;
  const delta = node?.potentialDelta != null ? Number(Number(node.potentialDelta).toFixed(2)) : Number(Math.max(0, fut - pres).toFixed(2));
  return [pres, fut, delta];
}

export function renderPureScoresCsv(report) {
  const name = report?.targetRepo?.name || 'repo';
  const profile = report?.profile || '';
  const strict = report?.calibration?.strictness || '';
  const s = report?.summary || {};
  const sp = Number(Number(s.finalScore ?? 0).toFixed(2));
  const sf = s.projectedFutureScore != null ? Number(Number(s.projectedFutureScore).toFixed(2)) : sp;
  const sd = s.potentialGain != null ? Number(Number(s.potentialGain).toFixed(2)) : Number(Math.max(0, sf - sp).toFixed(2));
  const rows = [
    SCORES_CSV_HEADERS,
    [name, profile, strict, 'summary', '', name, `${name} Composite`, 1.0, '', false, Boolean(s.gatekeepersPassed ?? true), sp, sf, sd, s.tier || rowStatus(sp)]
  ];
  for (const d of report?.disciplines || []) {
    const [dp, df, dd] = numTriple(d);
    rows.push([name, profile, strict, 'discipline', name, d.id, d.title || d.id, d.weight ?? 1.0, '', false, true, dp, df, dd, rowStatus(dp, false, true, d.status || '')]);
    for (const dm of d.domains || []) {
      const [mp, mf, md] = numTriple(dm);
      rows.push([name, profile, strict, 'domain', d.id, dm.id, dm.title || dm.id, dm.weight ?? 1.0, '', false, true, mp, mf, md, rowStatus(mp, false, true, dm.status || '')]);
      for (const cat of dm.categories || []) {
        const [cp, cf, cd] = numTriple(cat);
        rows.push([name, profile, strict, 'category', dm.id, cat.id, cat.title || cat.id, cat.weight ?? 1.0, '', false, true, cp, cf, cd, rowStatus(cp, false, true, cat.status || '')]);
        for (const cr of cat.criteria || []) {
          const [rp, rf, rd] = numTriple(cr);
          const isGk = Boolean(cr.isGatekeeper);
          const gkOk = Boolean(cr.gatekeeperPassed ?? true);
          rows.push([name, profile, strict, 'criterion', cat.id, cr.id, cr.title || cr.id, cr.weight ?? 1.0, cr.minRequiredScore ?? 5.0, isGk, gkOk, rp, rf, rd, rowStatus(rp, isGk, gkOk, cr.status || '')]);
        }
      }
    }
  }
  return `${rows.map((r) => r.map(csvCell).join(',')).join('\n')}\n`;
}

export function renderScorecardCsv(report) {
  const rows = [SCORECARD_CSV_HEADERS];
  for (const d of report?.disciplines || []) {
    for (const dm of d.domains || []) {
      for (const cat of dm.categories || []) {
        for (const cr of cat.criteria || []) {
          const [rp, rf, rd] = numTriple(cr);
          const isGk = Boolean(cr.isGatekeeper);
          const gkOk = Boolean(cr.gatekeeperPassed ?? true);
          const rec = cr.recommendedAction || (cr.nextSteps?.[0]?.action ?? '');
          const stds = Array.isArray(cr.industryStandards) ? cr.industryStandards.join('; ') : '';
          rows.push([d.id, d.title || d.id, dm.id, dm.title || dm.id, cat.id, cat.title || cat.id, cr.id, cr.title || cr.id, cr.weight ?? 1.0, cr.minRequiredScore ?? 5.0, isGk, gkOk, rp, rf, rd, rowStatus(rp, isGk, gkOk, cr.status || ''), rec, stds]);
        }
      }
    }
  }
  return `${rows.map((r) => r.map(csvCell).join(',')).join('\n')}\n`;
}

export function resolveNodeFormat(format, outputPath) {
  const raw = String(format || '').trim().toLowerCase();
  if (raw === 'yml') return 'yaml';
  if (raw) return raw;
  if (outputPath && outputPath !== '-') {
    const ext = path.extname(outputPath).toLowerCase();
    if (ext === '.json') return 'json';
    if (ext === '.yaml' || ext === '.yml') return 'yaml';
    if (ext === '.csv') return 'scores-csv';
  }
  return 'text';
}

export function formatNodeReport(report, format) {
  const eff = resolveNodeFormat(format, null);
  if (eff === 'json') return `${JSON.stringify(report, null, 2)}\n`;
  if (eff === 'yaml') return toYaml(report, `Agentic Scorecard Report — ${report?.targetRepo?.name || 'repo'}`);
  if (eff === 'scores-csv') return renderPureScoresCsv(report);
  if (eff === 'csv') return renderScorecardCsv(report);
  throw new Error(`Unsupported Node report format '${format}'. Use: text, json, yaml, csv, scores-csv`);
}

export function emitNodeFormattedReport(report, { format, outputPath } = {}) {
  const eff = resolveNodeFormat(format, outputPath);
  if (eff === 'text') return false;
  const rendered = formatNodeReport(report, eff);
  if (outputPath && outputPath !== '-') {
    const outP = path.resolve(outputPath);
    fs.mkdirSync(path.dirname(outP), { recursive: true });
    fs.writeFileSync(outP, rendered, 'utf8');
    console.log(JSON.stringify({ targetRepo: report?.targetRepo?.path || '.', outputPath: outP.replace(/\\/g, '/'), format: eff, finalScore: report?.summary?.finalScore ?? 0, tier: report?.summary?.tier ?? '' }, null, 2));
  } else {
    process.stdout.write(rendered);
  }
  return true;
}
