import type { Finding } from '../api/types';

export interface TypeActionDescriptor {
  id: string;
  label: string;
  kind: 'link' | 'triage' | 'config_preview' | 'export_issue' | 'copy_cmd';
  href?: string;
  action?: string;
  requiresReason?: boolean;
  command?: string;
}

export function getTypeSpecificActions(finding: Finding): TypeActionDescriptor[] {
  const repoEnc = encodeURIComponent(finding.repo);
  const ruleEnc = encodeURIComponent(finding.ruleId);
  const out: TypeActionDescriptor[] = [];

  if (finding.type === 'required_check') {
    out.push({ id: 'recheck', label: 'Copy re-check command', kind: 'copy_cmd', command: `python scorecard.py --target . --pr-gate --check` });
    out.push({ id: 'open-criterion', label: 'Open rule', kind: 'link', href: `/repos/${repoEnc}/scorecard/${ruleEnc}` });
  } else if (finding.type === 'criterion_gap') {
    out.push({ id: 'open-criterion', label: 'Open criterion', kind: 'link', href: `/repos/${repoEnc}/scorecard/${ruleEnc}` });
    out.push({ id: 'export-issue', label: 'Draft issue', kind: 'export_issue' });
  } else if (finding.type === 'component_anomaly') {
    if (finding.path) {
      out.push({ id: 'preview-config', label: 'Preview config fix', kind: 'config_preview' });
    }
    out.push({ id: 'open-components', label: 'Open components', kind: 'link', href: `/repos/${repoEnc}/components` });
  } else if (finding.type === 'structural_lint') {
    out.push({ id: 'draft-refactor', label: 'Draft refactor issue', kind: 'export_issue' });
    out.push({ id: 'config-limit', label: 'Raise limit for path (diff)', kind: 'config_preview' });
  } else if (finding.type === 'operational_gap') {
    out.push({ id: 'open-integrations', label: 'Open integration setup', kind: 'link', href: '/settings/integrations' });
    out.push({ id: 'mark-na', label: 'Not applicable', kind: 'triage', action: 'not_applicable', requiresReason: true });
  }

  if (finding.status !== 'open') {
    out.push({ id: 'reopen', label: 'Reopen', kind: 'triage', action: 'reopen', requiresReason: false });
  } else {
    out.push({ id: 'resolve', label: 'Mark resolved', kind: 'triage', action: 'resolve', requiresReason: false });
    out.push({ id: 'hide', label: 'Hide', kind: 'triage', action: 'hide', requiresReason: false });
    out.push({ id: 'accept-risk', label: 'Accept risk', kind: 'triage', action: 'accept_risk', requiresReason: true });
    if (finding.type !== 'operational_gap') {
      out.push({ id: 'mark-na', label: 'Not applicable', kind: 'triage', action: 'not_applicable', requiresReason: true });
      out.push({ id: 'dismiss', label: 'Dismiss', kind: 'triage', action: 'dismiss', requiresReason: true });
    }
  }
  return out;
}

export const STATUS_FILTER_OPTIONS = [
  { value: '', label: 'Active statuses' },
  { value: 'open', label: 'Open' },
  { value: 'resolved', label: 'Resolved' },
  { value: 'hidden', label: 'Hidden' },
  { value: 'dismissed', label: 'Dismissed' },
  { value: 'accepted_risk', label: 'Accepted risk' },
  { value: 'not_applicable', label: 'Not applicable' },
];

export type GroupByKey = 'none' | 'repo' | 'component' | 'directory' | 'discipline' | 'domain' | 'severity' | 'effort' | 'value';

const EFFORT_LABELS: Record<string, string> = {
  simple: 'Simple fix',
  moderate: 'Moderate fix',
  complicated: 'Complicated fix',
  rewrite: 'Complete rewrite',
  S: 'Simple fix',
  M: 'Moderate fix',
  L: 'Complicated fix',
};

const VALUE_LABELS: Record<string, string> = {
  quick_win: 'Quick win',
  high: 'High value',
  medium: 'Medium value',
  low: 'Low value',
};

export function formatEffortTier(tier?: string | null, fallbackEffort?: string | null): string {
  return EFFORT_LABELS[String(tier || '')] || EFFORT_LABELS[String(fallbackEffort || '')] || String(fallbackEffort || 'Moderate fix');
}

export function formatValueBand(band?: string | null): string {
  return VALUE_LABELS[String(band || '')] || 'Medium value';
}

export function effortTone(tier?: string | null): string {
  if (tier === 'simple') return 'pass';
  if (tier === 'moderate') return 'advisory';
  if (tier === 'complicated') return 'hold';
  if (tier === 'rewrite') return 'block';
  return 'neutral';
}

export function valueTone(band?: string | null): string {
  if (band === 'quick_win') return 'pass';
  if (band === 'high') return 'advisory';
  if (band === 'medium') return 'neutral';
  return 'neutral';
}

export function groupFindings(items: Finding[], groupBy: GroupByKey): Array<{ key: string; label: string; items: Finding[] }> {
  if (groupBy === 'none') return [{ key: 'all', label: '', items }];
  const map = new Map<string, { label: string; items: Finding[] }>();
  for (const f of items) {
    let k = 'all';
    let label = '';
    if (groupBy === 'repo') { k = f.repo; label = f.repo; }
    else if (groupBy === 'component') { k = f.component || '(repo-wide)'; label = k; }
    else if (groupBy === 'directory') { k = f.directory || '(repo-wide)'; label = k; }
    else if (groupBy === 'discipline') { k = f.disciplineId || 'unassigned'; label = f.disciplineTitle || k; }
    else if (groupBy === 'domain') { k = f.domainId || 'unassigned'; label = f.domainTitle || k; }
    else if (groupBy === 'effort') { k = f.effortTier || f.effort || 'moderate'; label = formatEffortTier(f.effortTier, f.effort); }
    else if (groupBy === 'value') { k = f.valueBand || 'medium'; label = formatValueBand(f.valueBand); }
    else { k = f.severity; label = f.severity.charAt(0).toUpperCase() + f.severity.slice(1); }
    const entry = map.get(k) ?? { label, items: [] };
    entry.items.push(f);
    map.set(k, entry);
  }
  return Array.from(map.entries()).map(([key, val]) => ({ key, label: val.label, items: val.items }));
}

export function formatFindingType(ftype: string): string {
  return ftype.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase());
}

export function downloadTextFile(filename: string, content: string, mime = 'text/plain;charset=utf-8'): void {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
