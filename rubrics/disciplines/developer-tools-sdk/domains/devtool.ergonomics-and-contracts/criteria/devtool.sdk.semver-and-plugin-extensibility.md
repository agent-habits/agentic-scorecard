---
id: devtool.sdk.semver-and-plugin-extensibility
weight: 1.0
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.devtool.sdk"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies packaged metadata (`pyproject.toml`/`package.json`), explicit exports, and `CHANGELOG.md`."
  comprehensive: Audits version-sync automation, deprecation clarity, and documented user plugin/hook APIs.
persona:
  role: "SDK & Extension Architecture Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - SemVer 2.0
    - Plugin Contracts
docsToFollow:
  - pyproject.toml
  - package.json
  - README.md
slotAnchors:
  msp: Clean package manifest with explicit version and entrypoints.
  benchmark: "Synchronized manifests, `CHANGELOG.md`, and documented extension hooks."
  aaa: CI-enforced SemVer/version drift guard, typed SDK exports, and verified user extension test harness.
  low: Mismatched versions across files and internal private helpers imported randomly.
  high: "Strict PEP 621 + npm `exports` + automated `validate-drift` + documented extension hooks."
---

# Public API Stability, SemVer & Plugin Extensibility

## Summary

Evaluates public api stability, semver & plugin extensibility within CLI Craft, SemVer & Developer Documentation (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Synchronized manifests, `CHANGELOG.md`, and documented extension hooks. Weak posture looks like: Mismatched versions across files and internal private helpers imported randomly.

## Why It Matters

Meeting this bar strengthens cli craft, semver & developer documentation outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because public api stability, semver & plugin extensibility represents a distinct, verifiable capability inside Developer Tools, CLIs, SDKs & Plugin Platforms that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in SemVer 2.0.0, PEP 621 / Node Package Exports.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Declare public exports explicitly and allow users to extend behavior via declarative hooks without forking core code.
- **When to relax**: Apply proportionally — Vital for reusable developer tools.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Evaluate `devtool.sdk.semver-and-plugin-extensibility` (internal-repo) against: Synchronized manifests, `CHANGELOG.md`, and documented extension hooks.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Declare public exports explicitly and allow users to extend behavior via declarative hooks without forking core code.

## Considerations

- Vital for reusable developer tools.

## Evaluation Methods

- Manifest, exports (`__all__`/`exports`), and extension hook check

## Improvement Playbook

- 1) Expose explicit `__all__` / `package.json` `exports`
- 2) Maintain `CHANGELOG.md` + CI version-parity check
- 3) Document extension/hook interface + starter stub

## Action Item Templates

- Add version-parity script and extension hook example in `examples/`

## Agent Instructions

Check manifest parity and propose concrete extension/hook documentation or SemVer checks.
