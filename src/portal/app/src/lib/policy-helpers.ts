export interface PolicyCriterionItem {
  id: string;
  title?: string;
  tiers?: string[];
  evidenceSource?: string;
}

export interface PolicyDisciplineItem {
  id: string;
  title?: string;
  scope?: string;
  maturityStatus?: 'mature' | 'beta' | 'stub';
  disclaimer?: string;
  enhancementUrl?: string;
  curriculumSources?: string[];
  criteria?: PolicyCriterionItem[];
}

export function filterPolicyDisciplines(
  disciplines: PolicyDisciplineItem[],
  opts: { tier?: string; query?: string } = {},
): PolicyDisciplineItem[] {
  const tier = (opts.tier ?? '').trim();
  const q = (opts.query ?? '').trim().toLowerCase();
  const out: PolicyDisciplineItem[] = [];
  for (const d of disciplines) {
    const crits = (d.criteria ?? []).filter((cr) => {
      if (tier && tier !== 'full-catalog' && Array.isArray(cr.tiers) && !cr.tiers.includes(tier)) {
        return false;
      }
      if (!q) return true;
      return `${d.id} ${d.title ?? ''} ${cr.id} ${cr.title ?? ''}`.toLowerCase().includes(q);
    });
    if (crits.length > 0) out.push({ ...d, criteria: crits });
  }
  return out;
}

export function habitDisplayState(habit: {
  needsOperationalData?: boolean;
  repos?: Record<string, number | null>;
}): { label: string; tone: 'neutral' | 'pass' | 'hold' } {
  const vals = Object.values(habit.repos ?? {}).filter((v): v is number => typeof v === 'number');
  if (vals.length > 0) {
    const avg = vals.reduce((a, b) => a + b, 0) / vals.length;
    return avg >= 7.0 ? { label: 'Practiced', tone: 'pass' } : { label: 'Needs work', tone: 'hold' };
  }
  if (habit.needsOperationalData) {
    return { label: 'Needs operational data', tone: 'neutral' };
  }
  return { label: 'Not scored', tone: 'neutral' };
}
