/**
 * Dual-Track Evidence Engine (`internal-repo` vs. `external-operational`).
 *
 * Enforces the architectural rule that:
 *   1. Higher-level groupings (Disciplines, Domains, Categories) may span both internal
 *      repository evidence and external operational data.
 *   2. Every atomic Level 4 Criterion is strictly one or the other:
 *        - `internal-repo`: Visible and verifiable inside the local git repository.
 *        - `external-operational`: Fetched via external APIs/queries (ticket systems, cloud test
 *          runners, production telemetry) or ingested from human operational reports.
 *   3. Local/PR scans evaluate `internal-repo` criteria cleanly without breaking when offline,
 *      while `external-operational` criteria are evaluated into a logically separated report
 *      connected by the exact same `Discipline -> Domain -> Category` grouping IDs.
 */

import fs from 'node:fs';
import path from 'node:path';
import { evaluateAndRollup } from './rollup-engine.mjs';

function round2(n) {
  return Math.round(n * 100) / 100;
}

export const VALID_EVIDENCE_TRACKS = new Set(['internal', 'external', 'combined']);

/**
 * Splits or filters a 4-level Rubric Pack by Criterion `evidenceSource`.
 * Preserves the exact same `Discipline -> Domain -> Category` grouping IDs and metadata
 * so internal and external reports connect 1:1 at every rollup level.
 *
 * @param {object} rubricPack - Full 4-level rubric pack
 * @param {'internal' | 'external' | 'combined'} track - Which evidence track to retain
 */
export function filterRubricByEvidenceTrack(rubricPack, track = 'internal') {
  if (track === 'combined') {
    return rubricPack;
  }

  const targetSource = track === 'external' ? 'external-operational': 'internal-repo';

  const filteredDisciplines = (rubricPack.disciplines || [])
    .map((disc) => {
      const domains = (disc.domains || [])
        .map((dom) => {
          const categories = (dom.categories || [])
            .map((cat) => {
              const criteria = (cat.criteria || []).filter(
                (crit) => (crit.evidenceSource || 'internal-repo') === targetSource
              );
              return { ...cat, criteria };
            })
            .filter((cat) => cat.criteria.length > 0);
          return { ...dom, categories };
        })
        .filter((dom) => dom.categories.length > 0);
      return { ...disc, domains };
    })
    .filter((disc) => disc.domains.length > 0);

  return {
    ...rubricPack,
    id: `${rubricPack.id}-${track}`,
    evidenceTrack: targetSource,
    disciplines: filteredDisciplines
  };
}

/**
 * Ingests External Operational Data from either:
 *   - A structured human operational report / API snapshot file (`externalDataPath`)
 *   - Or default workspace operational attestations (`docs/templates/instructions/external-operational-input.template.json`)
 */
export function loadExternalOperationalEvidence(targetDir, externalDataPath = null) {
  const root = path.resolve(targetDir);
  const candidatePath = externalDataPath
    ? path.resolve(externalDataPath)
   : path.join(root, 'docs', 'templates', 'instructions', 'external-operational-input.template.json');

  if (!fs.existsSync(candidatePath)) {
    return {
      sourceType: 'unconnected-default',
      sourceFile: null,
      ingestedAt: new Date().toISOString(),
      criteriaEvaluations: {}
    };
  }

  const payload = JSON.parse(fs.readFileSync(candidatePath, 'utf8'));
  const evals = {};

  for (const [critId, item] of Object.entries(payload.operationalCriteria || {})) {
    evals[critId] = {
      score: Number(item.score) || 8.0,
      evidence: [
        `[External Operational Source: ${item.sourceSystem || payload.reportingSystem || 'Human Operational Report'} (${item.ingestionMode || 'human-report-ingestion'})] ${item.explanation || item.evidenceSummary}`,
        ...(Array.isArray(item.metrics) ? item.metrics: [])
      ],
      detractors: Array.isArray(item.detractors) ? item.detractors: [],
      nextSteps: Array.isArray(item.nextSteps) ? item.nextSteps: []
    };
  }

  return {
    sourceType: payload.ingestionMode || 'human-report-ingestion',
    sourceFile: path.relative(root, candidatePath).replace(/\\/g, '/'),
    reportingSystem: payload.reportingSystem || 'External Ticket, CI & AgentOps Telemetry',
    ingestedAt: payload.reportedAt || '2026-11-22T15:55:00.000Z',
    criteriaEvaluations: evals
  };
}

/**
 * Evaluates and connects the logically separated Internal Repo Report and External Operational Report
 * across shared `Discipline -> Domain -> Category` groupings.
 */
export function evaluateConnectedEvidenceTracks(
  fullRubricPack,
  internalProbeResults,
  externalOperationalPayload,
  options = {}
) {
  const internalPack = filterRubricByEvidenceTrack(fullRubricPack, 'internal');
  const externalPack = filterRubricByEvidenceTrack(fullRubricPack, 'external');

  const internalReport = evaluateAndRollup(internalPack, internalProbeResults, {
    ...options,
    evidenceTrack: 'internal-repo'
  });
  internalReport.evidenceTrack = 'internal-repo';

  let externalReport = null;
  if (externalPack.disciplines.length > 0) {
    const mergedExternalResults = {
      ...internalProbeResults,
      ...(externalOperationalPayload?.criteriaEvaluations || {})
    };
    externalReport = evaluateAndRollup(externalPack, mergedExternalResults, {
      ...options,
      evidenceTrack: 'external-operational'
    });
    externalReport.evidenceTrack = 'external-operational';
    externalReport.externalSourceMeta = {
      sourceType: externalOperationalPayload?.sourceType || 'human-report-ingestion',
      sourceFile: externalOperationalPayload?.sourceFile || null,
      reportingSystem: externalOperationalPayload?.reportingSystem || 'External Operational Feed'
    };
  }

  // Build connected grouping bridge showing how shared Disciplines/Domains connect both reports
  const externalDiscMap = new Map(
    (externalReport?.disciplines || []).map((d) => [d.id, d])
  );

  const connectedGroupings = [];
  for (const disc of fullRubricPack.disciplines || []) {
    const intDisc = internalReport.disciplines.find((d) => d.id === disc.id);
    const extDisc = externalDiscMap.get(disc.id);

    const intScore = intDisc ? intDisc.score: null;
    const extScore = extDisc ? extDisc.score: null;
    let combinedScore = intScore ?? extScore ?? 10.0;
    if (intScore !== null && extScore !== null) {
      combinedScore = round2(intScore * 0.7 + extScore * 0.3);
    }

    connectedGroupings.push({
      disciplineId: disc.id,
      title: disc.title,
      isSplitTrack: intScore !== null && extScore !== null,
      internalRepoScore: intScore,
      externalOperationalScore: extScore,
      combinedGroupingScore: combinedScore
    });
  }

  return {
    internalReport,
    externalReport,
    connectedGroupings
  };
}
