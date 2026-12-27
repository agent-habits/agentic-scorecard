export interface ScorecardCriterion {
  id: string;
  title?: string;
  score?: number;
  weight?: number;
  isGatekeeper?: boolean;
  evidenceSource?: string;
}

export interface ScorecardCategory {
  id: string;
  title?: string;
  criteria?: ScorecardCriterion[];
}

export interface ScorecardDomain {
  id: string;
  title?: string;
  score?: number;
  categories?: ScorecardCategory[];
}

export interface ScorecardDiscipline {
  id: string;
  title?: string;
  score?: number;
  weight?: number;
  domains?: ScorecardDomain[];
}

export function filterScorecardTree(
  disciplines: ScorecardDiscipline[],
  opts: { disciplineFilter?: string; belowThresholdOnly?: boolean; threshold?: number } = {},
): ScorecardDiscipline[] {
  const discFilter = (opts.disciplineFilter ?? '').trim();
  const thr = opts.threshold ?? 6.5;
  const below = Boolean(opts.belowThresholdOnly);

  const out: ScorecardDiscipline[] = [];
  for (const d of disciplines) {
    if (discFilter && d.id !== discFilter) continue;
    const domains: ScorecardDomain[] = [];
    for (const dom of d.domains ?? []) {
      const categories: ScorecardCategory[] = [];
      for (const cat of dom.categories ?? []) {
        const criteria = (cat.criteria ?? []).filter((cr) => {
          if (!below) return true;
          const sc = cr.score ?? 10;
          return sc < thr;
        });
        if (criteria.length > 0) categories.push({ ...cat, criteria });
      }
      if (categories.length > 0) domains.push({ ...dom, categories });
    }
    if (domains.length > 0 || !below) out.push({ ...d, domains });
  }
  return out;
}

export interface ConfigFormState {
  profile: string;
  scoringStrictness: string;
  planningHorizon: string;
  minimumPassScore: number;
  maxFileLines: number;
  excludePathsText: string;
  disabledDisciplinesText: string;
}

export function configToFormState(cfg: Record<string, unknown>): ConfigFormState {
  const excludes = Array.isArray(cfg.excludePaths) ? cfg.excludePaths.map(String) : [];
  const disabled = Array.isArray(cfg.disabledDisciplines) ? cfg.disabledDisciplines.map(String) : [];
  return {
    profile: String(cfg.profile ?? 'comprehensive'),
    scoringStrictness: String(cfg.scoringStrictness ?? 'enterprise-strict'),
    planningHorizon: String(cfg.planningHorizon ?? 'next-step'),
    minimumPassScore: Number(cfg.minimumPassScore ?? 6.5),
    maxFileLines: Number(cfg.maxFileLines ?? 350),
    excludePathsText: excludes.join('\n'),
    disabledDisciplinesText: disabled.join('\n'),
  };
}

export function formStateToConfigUpdates(form: ConfigFormState): Record<string, unknown> {
  const splitLines = (raw: string) =>
    raw
      .split(/\r?\n|,/)
      .map((s) => s.trim())
      .filter(Boolean);
  return {
    profile: form.profile,
    scoringStrictness: form.scoringStrictness,
    planningHorizon: form.planningHorizon,
    minimumPassScore: Number(form.minimumPassScore),
    maxFileLines: Math.max(50, Number(form.maxFileLines)),
    excludePaths: splitLines(form.excludePathsText),
    disabledDisciplines: splitLines(form.disabledDisciplinesText),
  };
}
