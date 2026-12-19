/**
 * Longitudinal Score Trend Analyzer & Degradation Blocker (Habit 4: Defers Irreversibility).
 *
 * Compares a newly generated Score Report against historical ledger snapshots,
 * detects discipline and criterion score deltas, and flags regressions that must
 * block automated PR merging.
 */

function round2(n) {
  return Math.round(n * 100) / 100;
}

export function compareScoreReports(previousReport, currentReport, options = {}) {
  const tolerance = typeof options.regressionTolerance === 'number' ? options.regressionTolerance: 0.05;

  if (!previousReport || !previousReport.summary) {
    return {
      hasBaseline: false,
      versionBasisChanged: false,
      basisChangeReasons: [],
      overallDelta: 0,
      overlapNormalizedDelta: 0,
      percentageDelta: 0,
      regressionDetected: false,
      regressions: [],
      improvements: [],
      disciplineDeltas: (currentReport.disciplines || []).map((d) => ({
        id: d.id,
        title: d.title,
        previousScore: null,
        currentScore: d.score,
        delta: 0,
        status: 'baseline'
      }))
    };
  }

  const prevVer = previousReport.versionMetadata || {};
  const currVer = currentReport.versionMetadata || {};
  const basisChangeReasons = [];

  if (prevVer.frameworkSchemaVersion && currVer.frameworkSchemaVersion && prevVer.frameworkSchemaVersion !== currVer.frameworkSchemaVersion) {
    basisChangeReasons.push(`Framework Schema Version changed (${prevVer.frameworkSchemaVersion} -> ${currVer.frameworkSchemaVersion})`);
  }
  if (prevVer.rubricFingerprint && currVer.rubricFingerprint && prevVer.rubricFingerprint !== currVer.rubricFingerprint) {
    basisChangeReasons.push(`Rubric Structure Fingerprint changed (${prevVer.rubricFingerprint} -> ${currVer.rubricFingerprint})`);
  }
  if (prevVer.customConfigVersion && currVer.customConfigVersion && prevVer.customConfigVersion !== currVer.customConfigVersion) {
    basisChangeReasons.push(`Custom Config Version changed (${prevVer.customConfigVersion} -> ${currVer.customConfigVersion})`);
  }
  if (
    prevVer.customInstructionsFingerprint &&
    currVer.customInstructionsFingerprint &&
    prevVer.customInstructionsFingerprint !== currVer.customInstructionsFingerprint
  ) {
    basisChangeReasons.push(
      `Custom Instructions/Config Fingerprint changed (${prevVer.customInstructionsFingerprint} -> ${currVer.customInstructionsFingerprint})`
    );
  }

  const prevFinal = previousReport.summary.finalScore;
  const currFinal = currentReport.summary.finalScore;
  const overallDelta = round2(currFinal - prevFinal);
  const percentageDelta = round2(
    currentReport.summary.normalizedPercentage - previousReport.summary.normalizedPercentage
  );

  const prevDiscMap = new Map((previousReport.disciplines || []).map((d) => [d.id, d]));
  const regressions = [];
  const improvements = [];
  const disciplineDeltas = [];
  const sharedDeltas = [];

  if (overallDelta < -tolerance) {
    regressions.push({
      scope: 'repository',
      id: 'master-score',
      title: 'Master Repository Score',
      previousScore: prevFinal,
      currentScore: currFinal,
      delta: overallDelta
    });
  } else if (overallDelta > tolerance) {
    improvements.push({
      scope: 'repository',
      id: 'master-score',
      title: 'Master Repository Score',
      previousScore: prevFinal,
      currentScore: currFinal,
      delta: overallDelta
    });
  }

  for (const disc of currentReport.disciplines || []) {
    const prevDisc = prevDiscMap.get(disc.id);
    if (!prevDisc) {
      disciplineDeltas.push({
        id: disc.id,
        title: disc.title,
        previousScore: null,
        currentScore: disc.score,
        delta: 0,
        status: 'new'
      });
      continue;
    }

    const delta = round2(disc.score - prevDisc.score);
    sharedDeltas.push(delta);
    let status = 'unchanged';
    if (delta < -tolerance) {
      status = 'regressed';
      regressions.push({
        scope: 'discipline',
        id: disc.id,
        title: disc.title,
        previousScore: prevDisc.score,
        currentScore: disc.score,
        delta
      });
    } else if (delta > tolerance) {
      status = 'improved';
      improvements.push({
        scope: 'discipline',
        id: disc.id,
        title: disc.title,
        previousScore: prevDisc.score,
        currentScore: disc.score,
        delta
      });
    }

    disciplineDeltas.push({
      id: disc.id,
      title: disc.title,
      previousScore: prevDisc.score,
      currentScore: disc.score,
      delta,
      status
    });
  }

  const overlapNormalizedDelta =
    sharedDeltas.length > 0
      ? round2(sharedDeltas.reduce((a, b) => a + b, 0) / sharedDeltas.length)
     : overallDelta;

  const prevIds = (previousReport.disciplines || []).map((d) => d.id);
  const currIds = (currentReport.disciplines || []).map((d) => d.id);
  const unionIds = new Set([...prevIds, ...currIds]);
  const sharedIds = currIds.filter((id) => prevDiscMap.has(id));
  const droppedDisciplines = prevIds.filter((id) => !currIds.includes(id));
  const addedDisciplines = currIds.filter((id) => !prevDiscMap.has(id));
  const overlapRatio = unionIds.size > 0 ? Math.round((sharedIds.length / unionIds.size) * 1000) / 1000: 1;
  const minOverlap = typeof options.minOverlapRatio === 'number' ? options.minOverlapRatio: 0.5;
  const basisChanged = basisChangeReasons.length > 0;
  let comparability = 'DIRECT';
  if (basisChanged || droppedDisciplines.length > 0 || addedDisciplines.length > 0) {
    comparability = overlapRatio >= minOverlap && sharedIds.length > 0 ? 'OVERLAP_NORMALIZED': 'NON_COMPARABLE_ACCEPTABLE_LOSS';
  }
  const dipComps = (options.intentionalDipComponents || []).filter((c) => c && (c.allowScoreDip || c.maturity === 'experimental' || c.maturity === 'beta'));
  const intentionalFeatureDip = comparability !== 'NON_COMPARABLE_ACCEPTABLE_LOSS' && overlapNormalizedDelta < -tolerance && dipComps.length > 0;
  const suppressRegression = comparability === 'NON_COMPARABLE_ACCEPTABLE_LOSS' || intentionalFeatureDip;

  return {
    hasBaseline: true,
    versionBasisChanged: basisChanged,
    basisChangeReasons,
    comparability,
    overlapRatio,
    droppedDisciplines,
    addedDisciplines,
    intentionalFeatureDip,
    previousScore: prevFinal,
    currentScore: currFinal,
    overallDelta,
    overlapNormalizedDelta,
    percentageDelta,
    regressionDetected: suppressRegression ? false: regressions.length > 0,
    regressions: suppressRegression ? []: regressions,
    improvements,
    disciplineDeltas
  };
}

export function appendToHistoryLedger(historyLedger = [], currentReport, commitLabel = 'latest') {
  const entries = Array.isArray(historyLedger) ? [...historyLedger]: [];
  const snapshot = {
    timestamp: currentReport.generatedAt,
    commitLabel,
    profile: currentReport.profile,
    versionMetadata: currentReport.versionMetadata || null,
    finalScore: currentReport.summary.finalScore,
    normalizedPercentage: currentReport.summary.normalizedPercentage,
    tier: currentReport.summary.tier,
    gatekeepersPassed: currentReport.summary.gatekeepersPassed,
    disciplineScores: Object.fromEntries(
      (currentReport.disciplines || []).map((d) => [d.id, d.score])
    )
  };

  // Avoid duplicate identical consecutive entries if score and profile haven't changed
  const last = entries[entries.length - 1];
  if (
    last &&
    last.profile === snapshot.profile &&
    last.finalScore === snapshot.finalScore &&
    JSON.stringify(last.disciplineScores) === JSON.stringify(snapshot.disciplineScores)
  ) {
    entries[entries.length - 1] = snapshot;
    return entries;
  }

  entries.push(snapshot);
  return entries;
}
