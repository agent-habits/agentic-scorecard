/**
 * Zero-Dependency Schema Validator for 4-Level Rubric Packs and Score Reports.
 * Enforces structural completeness, 1-10 slot presence, agent persona guidance,
 * and unique IDs across Disciplines -> Domains -> Categories -> Criteria.
 */

const VALID_PROFILES = new Set(['lite', 'standard', 'comprehensive', 'full-catalog', 'custom']);
const VALID_EVIDENCE_SOURCES = new Set(['internal-repo', 'external-operational']);
const VALID_TIERS = new Set(['lite', 'standard', 'comprehensive']);

function validateTiersField(node, pathLabel, errors) {
  if (node.tiers === undefined) return;
  if (!Array.isArray(node.tiers) || node.tiers.length === 0) {
    errors.push(`[${pathLabel}] 'tiers' must be a non-empty array when specified.`);
    return;
  }
  for (const t of node.tiers) {
    if (!VALID_TIERS.has(t)) {
      errors.push(`[${pathLabel}] Invalid tier '${t}' in 'tiers'.`);
    }
  }
}

function validateTierEvaluationField(crit, critPath, errors) {
  if (crit.tierEvaluation === undefined) return;
  if (!crit.tierEvaluation || typeof crit.tierEvaluation !== 'object' || Array.isArray(crit.tierEvaluation)) {
    errors.push(`[${critPath}] 'tierEvaluation' must be an object.`);
    return;
  }
  for (const [k, v] of Object.entries(crit.tierEvaluation)) {
    if (!VALID_TIERS.has(k) || typeof v !== 'string' || v.trim().length === 0) {
      errors.push(`[${critPath}] Invalid 'tierEvaluation.${k}' directive.`);
    }
  }
}

function validateAgentGuidance(node, pathLabel, errors) {
  if (!node.persona || typeof node.persona !== 'object') {
    errors.push(`[${pathLabel}] Missing 'persona' object.`);
  } else {
    if (!node.persona.role || typeof node.persona.role !== 'string') {
      errors.push(`[${pathLabel}] Missing 'persona.role'.`);
    }
    if (!node.persona.personality || typeof node.persona.personality !== 'string') {
      errors.push(`[${pathLabel}] Missing 'persona.personality'.`);
    }
    if (!Array.isArray(node.persona.expertise) || node.persona.expertise.length === 0) {
      errors.push(`[${pathLabel}] 'persona.expertise' must be a non-empty array.`);
    }
  }

  for (const field of ['docsToFollow', 'bestPractices', 'considerations', 'evaluationMethods']) {
    if (!Array.isArray(node[field]) || node[field].length === 0) {
      errors.push(`[${pathLabel}] '${field}' must be a non-empty array.`);
    }
  }
}

function validateRubricSlots(slots, pathLabel, errors) {
  if (!Array.isArray(slots) || slots.length !== 10) {
    errors.push(`[${pathLabel}] 'rubricSlots' must contain exactly 10 slots (scores 1 through 10).`);
    return;
  }

  const seenScores = new Set();
  for (const slot of slots) {
    if (typeof slot.score !== 'number' || slot.score < 1 || slot.score > 10) {
      errors.push(`[${pathLabel}] Invalid slot score '${slot.score}' (must be 1..10).`);
    } else {
      seenScores.add(slot.score);
    }
    if (!slot.label || typeof slot.label !== 'string') {
      errors.push(`[${pathLabel} slot ${slot.score}] Missing 'label'.`);
    }
    if (!slot.isBlank) {
      if (!slot.expectation || typeof slot.expectation !== 'string' || slot.expectation.length < 15) {
        errors.push(`[${pathLabel} slot ${slot.score}] 'expectation' must be a clear explanation (>= 15 chars).`);
      }
      if (!Array.isArray(slot.examples) || slot.examples.length === 0) {
        errors.push(`[${pathLabel} slot ${slot.score}] 'examples' must be a non-empty array.`);
      }
    }
  }

  for (let s = 1; s <= 10; s++) {
    if (!seenScores.has(s)) {
      errors.push(`[${pathLabel}] Missing rubric slot for score ${s}.`);
    }
  }
}

export function validateRubricPack(pack) {
  const errors = [];
  if (!pack || typeof pack !== 'object') {
    return { valid: false, errors: ['Rubric pack must be a non-null object.'] };
  }

  for (const req of ['id', 'name', 'version', 'profile', 'description']) {
    if (!pack[req] || typeof pack[req] !== 'string') {
      errors.push(`[root] Missing or invalid '${req}'.`);
    }
  }

  if (pack.profile && !VALID_PROFILES.has(pack.profile)) {
    errors.push(`[root] Invalid profile '${pack.profile}'.`);
  }

  if (!pack.calibrationAnchors || typeof pack.calibrationAnchors !== 'object') {
    errors.push(`[root] Missing 'calibrationAnchors'.`);
  } else {
    for (let s = 1; s <= 10; s++) {
      if (!pack.calibrationAnchors[String(s)]) {
        errors.push(`[root] Missing calibrationAnchor for score '${s}'.`);
      }
    }
  }

  if (!Array.isArray(pack.tierThresholds) || pack.tierThresholds.length === 0) {
    errors.push(`[root] 'tierThresholds' must be a non-empty array.`);
  }

  if (!Array.isArray(pack.disciplines) || pack.disciplines.length === 0) {
    errors.push(`[root] 'disciplines' must be a non-empty array.`);
    return { valid: errors.length === 0, errors };
  }

  const seenIds = new Set();
  for (const disc of pack.disciplines) {
    const dPath = `Discipline:${disc.id || 'unknown'}`;
    if (!disc.id || seenIds.has(disc.id)) {
      errors.push(`[${dPath}] Missing or duplicate ID '${disc.id}'.`);
    }
    seenIds.add(disc.id);
    if (typeof disc.weight !== 'number' || disc.weight <= 0) {
      errors.push(`[${dPath}] 'weight' must be a positive number.`);
    }
    validateAgentGuidance(disc, dPath, errors);
    validateTiersField(disc, dPath, errors);

    if (!Array.isArray(disc.domains) || disc.domains.length === 0) {
      errors.push(`[${dPath}] Must contain at least 1 domain.`);
      continue;
    }

    for (const dom of disc.domains) {
      const domPath = `${dPath} -> Domain:${dom.id || 'unknown'}`;
      if (!dom.id || seenIds.has(dom.id)) {
        errors.push(`[${domPath}] Missing or duplicate ID '${dom.id}'.`);
      }
      seenIds.add(dom.id);
      if (typeof dom.weight !== 'number' || dom.weight <= 0) {
        errors.push(`[${domPath}] 'weight' must be a positive number.`);
      }
      validateAgentGuidance(dom, domPath, errors);
      validateTiersField(dom, domPath, errors);

      if (!Array.isArray(dom.categories) || dom.categories.length === 0) {
        errors.push(`[${domPath}] Must contain at least 1 category.`);
        continue;
      }

      for (const cat of dom.categories) {
        const catPath = `${domPath} -> Category:${cat.id || 'unknown'}`;
        if (!cat.id || seenIds.has(cat.id)) {
          errors.push(`[${catPath}] Missing or duplicate ID '${cat.id}'.`);
        }
        seenIds.add(cat.id);
        if (typeof cat.weight !== 'number' || cat.weight <= 0) {
          errors.push(`[${catPath}] 'weight' must be a positive number.`);
        }
        validateAgentGuidance(cat, catPath, errors);
        validateTiersField(cat, catPath, errors);

        if (!Array.isArray(cat.criteria) || cat.criteria.length === 0) {
          errors.push(`[${catPath}] Must contain at least 1 criterion.`);
          continue;
        }

        for (const crit of cat.criteria) {
          const critPath = `${catPath} -> Criterion:${crit.id || 'unknown'}`;
          if (!crit.id || seenIds.has(crit.id)) {
            errors.push(`[${critPath}] Missing or duplicate ID '${crit.id}'.`);
          }
          seenIds.add(crit.id);
          if (typeof crit.weight !== 'number' || crit.weight <= 0) {
            errors.push(`[${critPath}] 'weight' must be a positive number.`);
          }
          if (typeof crit.isGatekeeper !== 'boolean') {
            errors.push(`[${critPath}] 'isGatekeeper' must be a boolean.`);
          }
          if (!crit.evidenceSource || !VALID_EVIDENCE_SOURCES.has(crit.evidenceSource)) {
            errors.push(
              `[${critPath}] 'evidenceSource' must be either 'internal-repo' or 'external-operational'.`
            );
          }
          if (!crit.probeId || typeof crit.probeId !== 'string') {
            errors.push(`[${critPath}] 'probeId' must be a non-empty string.`);
          }
          validateAgentGuidance(crit, critPath, errors);
          validateTiersField(crit, critPath, errors);
          validateTierEvaluationField(crit, critPath, errors);
          validateRubricSlots(crit.rubricSlots, critPath, errors);
        }
      }
    }
  }

  return { valid: errors.length === 0, errors };
}

export function validateScoreReport(report) {
  const errors = [];
  if (!report || typeof report !== 'object') {
    return { valid: false, errors: ['Score report must be an object.'] };
  }
  for (const field of ['reportVersion', 'generatedAt', 'rubricId', 'profile', 'summary', 'disciplines']) {
    if (!report[field]) {
      errors.push(`[report] Missing required field '${field}'.`);
    }
  }
  if (report.summary) {
    if (typeof report.summary.finalScore !== 'number' || report.summary.finalScore < 1 || report.summary.finalScore > 10) {
      errors.push(`[report.summary] Invalid finalScore '${report.summary.finalScore}'.`);
    }
  }
  return { valid: errors.length === 0, errors };
}
