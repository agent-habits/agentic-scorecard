import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const schemaDir = path.resolve(__dirname, '../../api-schema');
const outFile = path.resolve(__dirname, '../src/api/types.ts');

function tsType(prop) {
  if (!prop) return 'unknown';
  if (prop.$ref) {
    const refName = String(prop.$ref).replace('.schema.json', '');
    if (refName === 'finding') return 'Finding';
    if (refName === 'envelope') return 'ApiEnvelope';
    return 'Record<string, unknown>';
  }
  if (Array.isArray(prop.enum)) {
    return prop.enum.map((v) => JSON.stringify(v)).join(' | ');
  }
  if (Array.isArray(prop.type)) {
    return prop.type.map((t) => tsType({ ...prop, type: t })).join(' | ');
  }
  if (prop.type === 'string') return 'string';
  if (prop.type === 'integer' || prop.type === 'number') return 'number';
  if (prop.type === 'boolean') return 'boolean';
  if (prop.type === 'null') return 'null';
  if (prop.type === 'array') return `Array<${tsType(prop.items)}>`;
  if (prop.type === 'object') return 'Record<string, unknown>';
  return 'unknown';
}

function renderInterface(name, schema, extendsBase = '') {
  const req = new Set(schema.required || []);
  const props = schema.properties || {};
  const lines = [`export interface ${name}${extendsBase ? ` extends ${extendsBase}` : ''} {`];
  for (const [k, v] of Object.entries(props)) {
    const opt = req.has(k) ? '' : '?';
    lines.push(`  ${k}${opt}: ${tsType(v)};`);
  }
  lines.push('}');
  return lines.join('\n');
}

const read = (fn) => JSON.parse(fs.readFileSync(path.join(schemaDir, fn), 'utf8'));

const blocks = [
  '/* Auto-generated from src/portal/api-schema/*.schema.json via `npm run gen:types`. Do not edit manually. */',
  renderInterface('ApiEnvelope', read('envelope.schema.json')),
  renderInterface('HealthResponse', read('health.schema.json'), 'ApiEnvelope'),
  renderInterface('Finding', read('finding.schema.json')),
  renderInterface('FindingsListResponse', read('findings-list.schema.json'), 'ApiEnvelope'),
  renderInterface('PortfolioResponse', read('portfolio.schema.json'), 'ApiEnvelope'),
  renderInterface('RepoSummaryResponse', read('repo-summary.schema.json'), 'ApiEnvelope'),
  renderInterface('ScanJob', read('scan-job.schema.json')),
  renderInterface('GateRunResponse', read('gate-run.schema.json'), 'ApiEnvelope'),
  [
    'export interface VerdictInfo {',
    "  verdict: 'pass' | 'pass_advisory' | 'hold' | 'block' | 'not_scanned' | 'stale';",
    '  label: string;',
    "  band: 'pass' | 'hold' | 'block' | 'not_scanned';",
    '  score: number | null;',
    '  threshold: number;',
    '  reasons: string[];',
    '  isStale: boolean;',
    '}',
  ].join('\n'),
  [
    'export interface RepoListItem {',
    '  repoName: string;',
    '  path: string;',
    '  verdict: VerdictInfo;',
    '  score: number | null;',
    '  delta?: number | null;',
    '  trendScores?: number[];',
    '  severityCounts?: { critical: number; high: number; medium: number; low: number };',
    '  tier?: string | null;',
    '  lastScannedAt?: string | null;',
    '  openFindings: number;',
    '  highOrCriticalFindings: number;',
    '  componentCount: number;',
    '  anomalyCount: number;',
    '  rubricFingerprint: string;',
    '}',
  ].join('\n'),
];

fs.mkdirSync(path.dirname(outFile), { recursive: true });
fs.writeFileSync(outFile, blocks.join('\n\n') + '\n', 'utf8');
console.log(`[gen-api-types] Wrote ${path.relative(process.cwd(), outFile)} (${blocks.length - 1} interfaces)`);
