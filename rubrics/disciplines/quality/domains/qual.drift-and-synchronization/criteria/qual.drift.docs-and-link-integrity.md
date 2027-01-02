---
id: qual.drift.docs-and-link-integrity
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:qual.drift.docs-and-link-integrity"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Audits baseline documentation & relative link integrity."
  comprehensive: "Audits full documentation & relative link integrity with strict evidence verification."
persona:
  role: Documentation QA Lead
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Documentation QA Lead
    - Docs-as-Code
docsToFollow:
  - README.md
  - docs/wiki/Home.md
slotAnchors:
  msp: Primary README and navigation links resolve cleanly.
  benchmark: Automated tests verify zero broken relative Markdown links across docs and wiki.
  aaa: Full link, anchor, and code-snippet verification runs continuously in CI.
  low: Multiple broken relative links pointing to renamed or deleted files.
  high: Zero broken links verified across every Markdown file on every commit.
---

# Documentation & Relative Link Integrity

## Summary

Evaluates documentation & relative link integrity within Cross-Artifact Drift & Version Synchronization (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Automated tests verify zero broken relative Markdown links across docs and wiki. Weak posture looks like: Multiple broken relative links pointing to renamed or deleted files.

## Why It Matters

Meeting this bar strengthens cross-artifact drift & version synchronization outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because documentation & relative link integrity represents a distinct, verifiable capability inside Quality, Testing & Verification that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Docs-as-Code, Automated Link Verification.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Automated tests verify zero broken relative Markdown links across docs and wiki.
- **When to relax**: Apply proportionally — Verify concrete evidence for documentation & relative link integrity rather than aspirational prose.

## References & Further Reading

- **[Software Engineering at Google — Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters, Tom Manshreck, Hyrum Wright (`book`, Ch. 11 Testing Overview)
  - *Why read:* Explains test sizes, flakiness budgets, and why testing public behavior beats brittle internal assertions.
  - *Agent research hint:* Evaluate `qual.drift.docs-and-link-integrity` (internal-repo) against: Automated tests verify zero broken relative Markdown links across docs and wiki.
- **[DORA Capability: Continuous Integration](https://dora.dev/capabilities/continuous-integration/)** — Google Cloud / DORA (`guide`, Research & Capabilities)
  - *Why read:* Links automated build/test feedback loops directly to software delivery stability and speed.
  - *Agent research hint:* Verify every pull request triggers fast deterministic checks and that failures block bad merges.

## Best Practices

- Automated tests verify zero broken relative Markdown links across docs and wiki.

## Considerations

- Verify concrete evidence for documentation & relative link integrity rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Add relative Markdown link scanner to unit tests
- Step 2: Fix stale links immediately during refactors
