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
    out.push({ id: 'mark-na', label: 'Dismiss (N/A)', kind: 'triage', action: 'dismiss', requiresReason: true });
  }

  out.push({ id: 'accept-risk', label: 'Accept risk', kind: 'triage', action: 'accept_risk', requiresReason: true });
  if (finding.type !== 'operational_gap') {
    out.push({ id: 'dismiss', label: 'Dismiss', kind: 'triage', action: 'dismiss', requiresReason: true });
  }
  return out;
}

export type GroupByKey = 'none' | 'repo' | 'discipline' | 'severity';

export function groupFindings(items: Finding[], groupBy: GroupByKey): Array<{ key: string; label: string; items: Finding[] }> {
  if (groupBy === 'none') return [{ key: 'all', label: '', items }];
  const map = new Map<string, Finding[]>();
  for (const f of items) {
    const k =
      groupBy === 'repo' ? f.repo
        : groupBy === 'discipline' ? (f.disciplineId || 'unassigned')
          : f.severity;
    const arr = map.get(k) ?? [];
    arr.push(f);
    map.set(k, arr);
  }
  return Array.from(map.entries()).map(([key, list]) => ({
    key,
    label: groupBy === 'severity' ? key.charAt(0).toUpperCase() + key.slice(1) : key,
    items: list,
  }));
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
