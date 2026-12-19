/**
 * Unit Tests: SDLC Stage, Maturity & Risk-Weighted Prioritization Engine
 */

import assert from 'node:assert/strict';
import {
  assessRepositoryMaturity,
  prioritizeNextSteps,
  inferRiskCategory
} from '../../src/node/core/prioritization-engine.mjs';

export function runPrioritizationEngineTests() {
  // 1. Risk category inference
  assert.equal(inferRiskCategory('rel.sec.boundary-and-secret-hygiene', 'reliability'), 'security');
  assert.equal(inferRiskCategory('qual.testing.suite-completeness', 'quality'), 'testing');
  assert.equal(inferRiskCategory('eng.solid.srp.file-cohesion', 'engineering-design'), 'architecture');

  // 2. Security Gatekeeper failure must outrank higher-delta cosmetic UX polish
  const criteriaMap = new Map([
    [
      'ux.vis.interactive-governance-dashboard',
      {
        score: 7.5,
        weight: 1.0,
        disciplineWeight: 1.0,
        isGatekeeper: false,
        gatekeeperPassed: true
      }
    ],
    [
      'rel.sec.boundary-and-secret-hygiene',
      {
        score: 6.0,
        weight: 1.0,
        disciplineWeight: 1.2,
        isGatekeeper: true,
        gatekeeperPassed: false // Failing security gatekeeper!
      }
    ]
  ]);

  const rawSteps = [
    {
      criterionId: 'ux.vis.interactive-governance-dashboard',
      disciplineId: 'user-experience',
      action: 'Add cosmetic animation to HTML dashboard',
      expectedDelta: 1.5,
      targetScore: 9.0
    },
    {
      criterionId: 'rel.sec.boundary-and-secret-hygiene',
      disciplineId: 'reliability',
      action: 'Fix failing security boundary gatekeeper and remove unsafe eval',
      expectedDelta: 1.0,
      targetScore: 8.5
    }
  ];

  const ranked = prioritizeNextSteps(rawSteps, criteriaMap, { sdlcStage: 'hardening' });
  assert.equal(
    ranked[0].criterionId,
    'rel.sec.boundary-and-secret-hygiene',
    'Expected failing Security Gatekeeper to be prioritized #1 ahead of higher raw delta UX polish.'
  );
  assert.ok(ranked[0].horizon.includes('Horizon 1'));
  assert.ok(ranked[0].priorityIndex > ranked[1].priorityIndex * 2);

  // 3. Repository Maturity Level classification
  const m1 = assessRepositoryMaturity({ finalScore: 4.5, gatekeepersPassed: false }, [{ score: 3.5 }]);
  assert.equal(m1.level, 1);
  assert.equal(m1.recommendedSdlcStage, 'inception');

  const m5 = assessRepositoryMaturity({ finalScore: 9.8, gatekeepersPassed: true }, [{ score: 9.5 }]);
  assert.equal(m5.level, 5);
  assert.equal(m5.recommendedSdlcStage, 'evolution');
}
