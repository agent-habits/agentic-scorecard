/**
 * Rubric Builder Helpers for generating calibrated 1-10 slot tables and criterion nodes.
 */

export const CALIBRATION_ANCHORS = {
  '1': 'Broken / Hostile: Crashes, corrupts state, violates security boundaries, or completely absent.',
  '2': 'Barebones Concept: Rudimentary stub or placeholder; frequent failures; zero validation.',
  '3': 'Early Rough Draft: Works on a single happy path via monolithic hacks; high technical debt; zero tests.',
  '4': 'Serviceable Prototype: Functional mechanics operate, but flat, fragile, or inconsistent.',
  '5': 'Minimum Shippable Product (MSP): Clean functional baseline, zero known bugs, basic test coverage.',
  '6': 'Competent Commercial Standard: Deliberate structure, consistent patterns, good error handling, solid docs.',
  '7': 'High-Quality Benchmark: Exemplary modularity, edge-case resilience, automated drift checks.',
  '8': 'Polished Standout: Deep systemic synergy, self-validating pipelines, rich observability, zero friction.',
  '9': 'Masterwork: Industry-leading craftsmanship; architectural elegance where every constraint is enforced by design.',
  '10': 'AAA / Reference Standard: Canonical reference implementation; mathematically/empirically verified, zero debt.'
};

export const TIER_THRESHOLDS = [
  { tier: 'S', label: 'S-Tier (Exemplar)', minScore: 9.0, maxScore: 10.0, gateAction: 'PASS (Auto-Merge Eligible)' },
  { tier: 'A', label: 'A-Tier (Production Grade)', minScore: 8.0, maxScore: 8.99, gateAction: 'PASS (Auto-Merge Eligible)' },
  { tier: 'B', label: 'B-Tier (Release Candidate)', minScore: 7.0, maxScore: 7.99, gateAction: 'PASS WITH ADVISORY' },
  { tier: 'C', label: 'C-Tier (MSP / Technical Debt)', minScore: 5.5, maxScore: 6.99, gateAction: 'HOLD (Requires Remediation Plan)' },
  { tier: 'D', label: 'D-Tier (Deficient / Broken)', minScore: 1.0, maxScore: 5.49, gateAction: 'BLOCKED (Escalated to Human)' }
];

export function buildSlots(topic, mspDesc, benchmarkDesc, aaaDesc, lowExample, highExample) {
  return [
    {
      score: 1,
      label: 'Broken / Hostile',
      expectation: `${topic} is completely missing, broken, or actively hostile to system integrity.`,
      examples: [`Missing or broken ${topic.toLowerCase()} causing immediate failure.`, lowExample]
    },
    {
      score: 2,
      label: 'Barebones Concept',
      expectation: `Only a minimal placeholder exists for ${topic.toLowerCase()}; unverified and prone to failure.`,
      examples: [`Untested stub file or empty configuration for ${topic.toLowerCase()}.`]
    },
    {
      score: 3,
      label: 'Early Rough Draft',
      expectation: `Ad-hoc implementation of ${topic.toLowerCase()} with monolithic or copy-pasted patterns and zero automated verification.`,
      examples: [lowExample, 'Ad-hoc implementation with no structure or tests.']
    },
    {
      score: 4,
      label: 'Serviceable Prototype',
      expectation: `${topic} functions on the primary happy path, but contains rough edges, partial coverage, or manual steps.`,
      examples: [`Partial ${topic.toLowerCase()} covering < 50% of modules without CI enforcement.`]
    },
    {
      score: 5,
      label: 'Minimum Shippable Product (MSP)',
      expectation: mspDesc,
      examples: [`Functional baseline ${topic.toLowerCase()} meeting core specification with zero critical bugs.`]
    },
    {
      score: 6,
      label: 'Competent Commercial Standard',
      expectation: `Deliberate, well-structured ${topic.toLowerCase()} applied consistently across core modules with documented conventions.`,
      examples: [`Consistent ${topic.toLowerCase()} documented in docs/ and followed by primary modules.`]
    },
    {
      score: 7,
      label: 'High-Quality Benchmark',
      expectation: benchmarkDesc,
      examples: [`Automated verification of ${topic.toLowerCase()} integrated into local test runner.`]
    },
    {
      score: 8,
      label: 'Polished Standout',
      expectation: `Comprehensive ${topic.toLowerCase()} with proactive edge-case handling, clear telemetry, and zero architectural friction.`,
      examples: [highExample, `Proactive drift and boundary checks enforcing ${topic.toLowerCase()}.`]
    },
    {
      score: 9,
      label: 'Masterwork',
      expectation: `Exquisite execution of ${topic.toLowerCase()} where constraints are enforced by architecture and self-validating tests.`,
      examples: [`Self-enforcing ${topic.toLowerCase()} with 100% module compliance and rich diagnostics.`]
    },
    {
      score: 10,
      label: 'AAA / Reference Standard',
      expectation: aaaDesc,
      examples: [highExample, `Canonical reference implementation of ${topic.toLowerCase()} verified by CI gates.`]
    }
  ];
}

export function makeCriterion({
  id,
  title,
  weight = 1.0,
  isGatekeeper = false,
  minRequiredScore = 5.0,
  evidenceSource = 'internal-repo',
  externalConnector = null,
  probeId,
  role,
  expertise,
  docs,
  bestPractices,
  considerations,
  evalMethods,
  mspDesc,
  benchmarkDesc,
  aaaDesc,
  lowExample,
  highExample
}) {
  const node = {
    id,
    title,
    weight,
    isGatekeeper,
    minRequiredScore: isGatekeeper ? Math.max(8.0, minRequiredScore): minRequiredScore,
    evidenceSource,
    probeId,
    persona: {
      role,
      personality: 'Unsparing, evidence-driven, anti-inflationary, and constructive.',
      expertise
    },
    docsToFollow: docs,
    bestPractices,
    considerations,
    evaluationMethods: evalMethods,
    rubricSlots: buildSlots(title, mspDesc, benchmarkDesc, aaaDesc, lowExample, highExample)
  };
  if (externalConnector) {
    node.externalConnector = externalConnector;
  }
  return node;
}
