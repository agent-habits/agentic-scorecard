export interface FqlBuildInput {
  repo: string[];
  component: string[];
  directory: string[];
  file: string[];
  discipline: string[];
  domain: string[];
  criterion: string[];
  severity: string[];
  effortTier: string[];
  valueBand: string[];
  deltaPreset: string;
  ftype: string[];
  status: string[];
  label: string[];
  actionGroup: string[];
  actionSub: string[];
  q: string;
}

export function parseMulti(raw?: string | null): string[] {
  if (!raw) return [];
  const out: string[] = [];
  const seen = new Set<string>();
  for (const part of raw.split(',')) {
    const val = part.trim();
    if (val && !seen.has(val)) {
      seen.add(val);
      out.push(val);
    }
  }
  return out;
}

export function serializeMulti(values: string[]): string {
  const seen = new Set<string>();
  const out: string[] = [];
  for (const raw of values) {
    const val = raw.trim();
    if (val && !seen.has(val)) {
      seen.add(val);
      out.push(val);
    }
  }
  return out.join(',');
}

function quoteFqlValue(val: string): string {
  if (/^[A-Za-z0-9_.-]+$/.test(val)) return val;
  return `"${val.replace(/\\/g, '\\\\').replace(/"/g, '\\"')}"`;
}

function listClause(field: string, values: string[]): string | null {
  if (values.length === 0) return null;
  if (values.length === 1) return `${field} = ${quoteFqlValue(values[0])}`;
  return `${field} IN (${values.map(quoteFqlValue).join(', ')})`;
}

export function buildFqlFromFilters(state: FqlBuildInput, repoScope?: string): string {
  const parts: string[] = [];
  const push = (clause: string | null) => { if (clause) parts.push(clause); };
  if (!repoScope) push(listClause('repo', state.repo));
  push(listClause('severity', state.severity));
  push(listClause('value', state.valueBand));
  push(listClause('effort', state.effortTier));
  push(listClause('area', state.actionGroup));
  push(listClause('action', state.actionSub));
  push(listClause('discipline', state.discipline));
  push(listClause('domain', state.domain));
  push(listClause('criterion', state.criterion));
  push(listClause('component', state.component));
  push(listClause('dir', state.directory));
  push(listClause('file', state.file));
  push(listClause('label', state.label));
  push(listClause('type', state.ftype));
  push(listClause('status', state.status));
  if (state.deltaPreset.startsWith('delta:')) parts.push(`delta >= ${state.deltaPreset.slice(6)}`);
  if (state.deltaPreset.startsWith('gain:')) parts.push(`gain >= ${state.deltaPreset.slice(5)}`);
  if (state.q.trim()) parts.push(`text ~ ${quoteFqlValue(state.q.trim())}`);
  return parts.join(' AND ');
}

export const FQL_EXAMPLES: Array<{ label: string; query: string }> = [
  { label: 'Critical & High quick wins', query: 'severity IN (critical, high) AND value = quick_win' },
  { label: 'Simple fixes (gain ≥ 0.2)', query: 'effort = simple AND gain >= 0.2' },
  { label: 'AI guardrails OR CI delivery', query: 'area = "action:ai-guardrails" OR area = "action:ci-delivery"' },
  { label: 'High impact, not rewrite', query: 'severity IN (critical, high) AND effort != rewrite' },
];

export const FQL_CHEATSHEET: Array<{ syntax: string; note: string }> = [
  { syntax: 'severity IN (critical, high)', note: 'Match any listed value' },
  { syntax: 'effort != rewrite', note: 'Exclude a value (or NOT IN (...))' },
  { syntax: 'title ~ "secret"', note: 'Case-insensitive substring (!~ excludes)' },
  { syntax: 'delta >= 1.0 · gain > 0.2 · roi >= 2', note: 'Numeric comparisons (<, <=, >, >=)' },
  { syntax: 'A AND (B OR NOT C)', note: 'Boolean logic & parentheses' },
  { syntax: 'repo, severity, effort, value, area, action', note: 'Primary field names' },
  { syntax: 'discipline, domain, criterion, label, status, type', note: 'Taxonomy & lifecycle fields' },
  { syntax: 'component, dir, file, score, text', note: 'Location & full-text fields' },
];
