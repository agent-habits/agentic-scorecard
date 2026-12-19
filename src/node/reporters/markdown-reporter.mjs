/**
 * Markdown Scoring Register Generator.
 *
 * Renders a 4-level evaluated Score Report into an executive, GitHub-native
 * Markdown Scoring Register complete with League Tables, Trend Deltas,
 * Detractors ("what is bringing the score down"), and Next Steps ("how to raise the score").
 */

export function generateScoringRegisterMarkdown(report, trendComparison = null) {
  const { summary, disciplines, topDetractors, prioritizedNextSteps, targetRepo } = report;

  const lines = [
    `# Master Repository Scoring Register — \`${targetRepo.name}\``,
    ``,
    `> **Rubric Pack**: ${report.rubricName} (\`${report.rubricId}@${report.rubricVersion}\`)`,
    `> **Schema & Provenance Fingerprints**: Schema \`v${report.versionMetadata?.frameworkSchemaVersion || '1.2.0'}\` · Rubric Hash \`${report.versionMetadata?.rubricFingerprint || 'n/a'}\` · Custom Instructions Hash \`${report.versionMetadata?.customInstructionsFingerprint || 'n/a'}\` (\`config v${report.versionMetadata?.customConfigVersion || '1.0.0'}\`)`,
    `> **Adoption Profile**: \`${report.profile}\``,
    `> **Master Score**: **${summary.finalScore.toFixed(2)} / 10.00 (${summary.normalizedPercentage.toFixed(1)}%)**`,
    `> **Quality Tier**: **${summary.tierLabel}**`,
    `> **SDLC Maturity Stage**: **${summary.maturityLabel || 'Level 5: Optimizing Exemplar'}** (\`stage: ${summary.sdlcStage || 'evolution'}\`)`,
    `> **Adversarial Justification Audit**: ${
      summary.adversarialAuditPassed
        ? `✅ Passed (${((summary.averageEvidenceStrength ?? 1) * 100).toFixed(0)}% Evidence Strength, 0 Unsubstantiated Claims)`
       : `⚠️ ${summary.adversarialChallengesCount} Challenge(s) Flagged (${((summary.averageEvidenceStrength ?? 0) * 100).toFixed(0)}% Evidence Strength)`
    }`,
    `> **Governance Gate**: \`${summary.gateAction}\``,
    `> **Gatekeepers Passed**: ${summary.gatekeepersPassed ? '✅ Yes (All Mandatory Gatekeepers Satisfied)': `❌ No (${summary.failedGatekeepers.length} Failed)`}`,
    ``,
    `---`,
    ``,
    `## 1. Executive ${disciplines.length}-Discipline League Table (Level 1 Rollup)`,
    ``,
    `| Discipline ID | Discipline Title | Chair Persona | Weight | Score (/10) | Normalized (%) | Tier | Trend Delta |`,
    `|:--- |:--- |:--- |:---: |:---: |:---: |:---: |:---: |`
  ];

  const deltaMap = new Map(
    (trendComparison?.disciplineDeltas || []).map((d) => [d.id, d])
  );

  for (const disc of disciplines) {
    const dTrend = deltaMap.get(disc.id);
    let trendStr = 'Baseline';
    if (dTrend && dTrend.previousScore !== null) {
      const sign = dTrend.delta > 0 ? '+': '';
      trendStr = dTrend.delta === 0 ? '0.00 (Stable)': `${sign}${dTrend.delta.toFixed(2)}`;
    }
    lines.push(
      `| **\`${disc.id}\`** | **${disc.title}** | ${disc.personaRole} | \`${disc.weight}x\` | **${disc.score.toFixed(2)}** | **${disc.normalizedPercentage.toFixed(1)}%** | **${disc.tier}** | ${trendStr} |`
    );
  }

  lines.push(
    `| **MASTER** | **Rolled-Up Repository Score** | *Human-Above-the-Loop Governor* | — | **${summary.finalScore.toFixed(2)}** | **${summary.normalizedPercentage.toFixed(1)}%** | **${summary.tierLabel}** | ${
      trendComparison && trendComparison.hasBaseline
        ? `${trendComparison.overallDelta >= 0 ? '+': ''}${trendComparison.overallDelta.toFixed(2)}`
       : 'Baseline'
    } |`,
    ``,
    `### Hierarchy Coverage Telemetry`,
    ``,
    `* **Level 1 (Disciplines)**: ${summary.totalDisciplines}`,
    `* **Level 2 (Domains)**: ${summary.totalDomains}`,
    `* **Level 3 (Categories)**: ${summary.totalCategories}`,
    `* **Level 4 (Atomic Criteria)**: ${summary.totalCriteria}`,
    ``,
    `---`,
    ``,
    `## 2. Actionable Governance Summary: Detractors & Next Steps`,
    ``,
    `### 2.1 Active Score Detractors (*What is bringing the score down*)`,
    ``
  );

  if (topDetractors.length === 0) {
    lines.push(
      `> ✅ **Zero Active Detractors Detected.** All ${summary.totalCriteria} atomic criteria achieved their target reference benchmark (**10.00 / 10.00**).`
    );
  } else {
    lines.push(
      `| Criterion ID | Severity | Issue / Detractor Description | Impact (pts) |`,
      `|:--- |:---: |:--- |:---: |`
    );
    for (const d of topDetractors) {
      lines.push(`| \`${d.criterionId}\` | \`${d.severity.toUpperCase()}\` | ${d.issue} | \`-${d.impactPoints.toFixed(2)}\` |`);
    }
  }

  lines.push(``, `### 2.2 Prioritized Next Steps (*How to raise the score*)`, ``);

  if (prioritizedNextSteps.length === 0) {
    lines.push(
      `> 🌟 **S-Tier Reference Benchmark Achieved.** Maintain continuous verification via \`npm test\`, \`npm run score:self\`, and \`npm run validate:drift\`, or review expansion tracks in [\`docs/FRAMEWORKS.md\`](FRAMEWORKS.md).`
    );
  } else {
    lines.push(
      `| Priority Index | Horizon & Risk Category | Criterion ID | Actionable Engineering Directive | Expected Delta | Target Score |`,
      `|:---: |:--- |:--- |:--- |:---: |:---: |`
    );
    for (const n of prioritizedNextSteps) {
      lines.push(
        `| **\`${(n.priorityIndex ?? n.expectedDelta).toFixed(2)}\`** | ${n.horizon || 'Sprint'} (\`${n.riskCategory || 'core'}\`) | \`${n.criterionId}\` | ${n.action} | \`+${n.expectedDelta.toFixed(2)}\` | **${n.targetScore.toFixed(1)} / 10** |`
      );
    }
  }

  lines.push(
    ``,
    `---`,
    ``,
    `## 3. Routine Execution Verdict, Ticket Intent & Scoped Module Reporting Lines`,
    ``
  );

  if (report.routine) {
    lines.push(
      `### 3.1 Active Scoring Routine (\`mode: ${report.routine.mode}\`${report.routine.cadence ? `, \`cadence: ${report.routine.cadence}\``: ''})`,
      ``,
      `* **Routine Verdict**: **\`${report.routine.verdict}\`**`,
      `* **Routine Summary**: ${report.routine.summaryText}`,
      `* **Multi-Dimensional Collateral Impact**: ${
        report.routine.collateralImpact?.collateralDamageDetected
          ? `⚠️ Collateral Damage Detected (${report.routine.collateralImpact.collateralWarnings.join('; ')})`
         : '✅ Zero Negative Collateral Impact across Orthogonal Watchdog Disciplines'
      }`,
      ``
    );
  }

  if (Array.isArray(report.moduleReports) && report.moduleReports.length > 0) {
    lines.push(
      `### 3.2 Scoped Module & Subdirectory Reporting Lines`,
      ``,
      `| Module / Subdir | Scoped Owner Role | Local Override | Max File Lines (Obs / Limit) | Files | Score (/10) | Status |`,
      `|:--- |:--- |:---: |:---: |:---: |:---: |:---: |`
    );
    for (const m of report.moduleReports) {
      lines.push(
        `| **\`${m.path}\`** | ${m.ownerRole} | ${m.hasLocalConfigFile ? '✅ `.repo-score.json`': 'Root Config'} | \`${m.maxObservedLines} / ${m.maxFileLinesLimit}\` | ${m.filesScanned} | **${m.score.toFixed(2)}** | **${m.status}** |`
      );
    }
    lines.push(``);
  }

  if (Array.isArray(report.connectedEvidenceTracks) && report.connectedEvidenceTracks.length > 0) {
    lines.push(
      `### 3.3 Dual-Track Evidence Separation: Internal Repo vs. External Operational`,
      ``,
      `> Atomic Criteria ($L_4$) are strictly either \`internal-repo\` (evaluated locally in \`docs/reports/self-score.report.json\`) or \`external-operational\` (logically separated in \`docs/reports/external-operational.report.json\` via API query or human report ingestion), connected by the shared Discipline groupings below:`,
      ``,
      `| Discipline ID | Discipline Title | Grouping Type | Internal Repo Score (/10) | External Operational Score (/10) | Connected Score (/10) |`,
      `|:--- |:--- |:---: |:---: |:---: |:---: |`
    );
    for (const g of report.connectedEvidenceTracks) {
      lines.push(
        `| **\`${g.disciplineId}\`** | ${g.title} | ${g.isSplitTrack ? '🔀 **Split (Internal + External)**': '📁 Internal Repo Only'} | ${g.internalRepoScore !== null ? `**${g.internalRepoScore.toFixed(2)}**`: '—'} | ${g.externalOperationalScore !== null ? `**${g.externalOperationalScore.toFixed(2)}**`: '—'} | **${g.combinedGroupingScore.toFixed(2)}** |`
      );
    }
    lines.push(``);
  }

  lines.push(
    `---`,
    ``,
    `## 4. Granular 4-Level Hierarchy Drilldown (Disciplines → Domains → Categories → Criteria)`,
    ``
  );

  for (const disc of disciplines) {
    lines.push(
      `### Discipline: ${disc.title} (\`${disc.id}\`) — **${disc.score.toFixed(2)} / 10.00 (${disc.normalizedPercentage.toFixed(1)}%)**`,
      ``,
      `* **Chair Persona**: *${disc.personaRole}* | **Weight**: \`${disc.weight}x\` | **Tier**: **${disc.tierLabel}**`,
      ``
    );

    for (const dom of disc.domains) {
      lines.push(
        `#### Domain: ${dom.title} (\`${dom.id}\`) — **${dom.score.toFixed(2)} / 10.00 (${dom.normalizedPercentage.toFixed(1)}%)**`,
        ``,
        `* **Domain Chair**: *${dom.personaRole}*`,
        ``
      );

      for (const cat of dom.categories) {
        lines.push(
          `##### Category: ${cat.title} (\`${cat.id}\`) — **${cat.score.toFixed(2)} / 10.00**`,
          ``
        );

        for (const crit of cat.criteria) {
          lines.push(
            `* **Criterion \`${crit.id}\` — ${crit.title}** [\`${crit.evidenceSource || 'internal-repo'}\`]: **${crit.score.toFixed(2)} / 10.00**${
              crit.isGatekeeper ? ` *(Gatekeeper $\\ge ${crit.minRequiredScore}$: ${crit.gatekeeperPassed ? 'PASS': 'FAIL'})*`: ''
            }`,
            `  * *Evaluating Persona*: ${crit.personaRole}`,
            `  * *Matched Rubric Slot [${crit.matchedSlot.score}/10 — ${crit.matchedSlot.label}]*: ${crit.matchedSlot.expectation}`,
            `  * *Verified Evidence*: ${crit.evidence.join(' ')}`
          );
          if (crit.detractors.length > 0) {
            lines.push(`  * *Detractors*: ${crit.detractors.map((d) => d.issue).join('; ')}`);
          }
          if (crit.nextSteps.length > 0) {
            lines.push(`  * *Next Steps*: ${crit.nextSteps.map((n) => `${n.action} (+${n.expectedDelta})`).join('; ')}`);
          }
        }
        lines.push(``);
      }
    }
  }

  return lines.join('\n') + '\n';
}
