---
id: acad.cite.primary-source-verification
weight: 0.9
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-academic
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies explicit primary citations (creator URLs, GitHub PR/commit SHAs, DOIs/links) rather than vague uncited borrowing.
  comprehensive: "Audits citation completeness across README, package manifests (`pyproject.toml`, `package.json`, `plugin.json`), vision docs, and static portal."
persona:
  role: "Citation & Attribution Verifier"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Primary Source Verification
    - Provenance Citations
    - Intellectual Honesty
docsToFollow:
  - docs/VISION_AND_ORIGIN.md
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: External inspirations are acknowledged by name in README.
  benchmark: Direct URLs and primary commits/DOIs cite foundational prior art across docs and manifests.
  aaa: Unbroken machine-verified citation parity across BibTeX/metadata manifests, architecture docs, and unit tests.
  low: Copying rubric architectures silently with zero creator or origin credit.
  high: "Explicit Inbar Rose (`inbarrose.com`), `agent-habits.github.io`, and `reference repositories` ecosystem attribution attribution tested in CI."
---

# Primary Source Citation Completeness & Creator Lineage Integrity

## Summary

Evaluates primary source citation completeness & creator lineage integrity within Formal Notation, Lineage Attribution & Pedagogical Clarity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Direct URLs and primary commits/DOIs cite foundational prior art across docs and manifests. Weak posture looks like: Copying rubric architectures silently with zero creator or origin credit.

## Why It Matters

Meeting this bar strengthens formal notation, lineage attribution & pedagogical clarity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because primary source citation completeness & creator lineage integrity represents a distinct, verifiable capability inside Academic Scholarship, Citations & Pedagogical Clarity that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in CRediT Contributor Attribution, DOI / Commit-Hash Primary Sourcing.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Cite exact commit SHAs, PR numbers, and author URLs consistently across package manifests and docs.
- **When to relax**: Apply proportionally — Verified automatically in unit tests (`test_01_primary_language_and_version_parity`).

## References & Further Reading

- **[ACM Artifact Review and Badging](https://www.acm.org/publications/policies/artifact-review-and-badging-current)** — ACM (`standard`, Evaluated & Reproducible)
  - *Why read:* Clear definitions for functional, reusable, and reproducible research artifacts.
  - *Agent research hint:* Evaluate `acad.cite.primary-source-verification` (internal-repo) against: Direct URLs and primary commits/DOIs cite foundational prior art across docs and manifests.
- **[Diátaxis Explanation Mode](https://diataxis.fr/explanation/)** — Daniele Procida (`guide`, Conceptual Clarity)
  - *Why read:* Helps distinguish explanatory pedagogy from raw technical reference.
  - *Agent research hint:* Check whether concepts, assumptions, and worked examples teach clearly.

## Best Practices

- Cite exact commit SHAs, PR numbers, and author URLs consistently across package manifests and docs.

## Considerations

- Verified automatically in unit tests (`test_01_primary_language_and_version_parity`).

## Evaluation Methods

- Check citation consistency across docs and manifests.

## Improvement Playbook

- Step 1: Anchor historical credits to immutable commit SHAs, PR links, and author records
- Step 2: Keep attribution synchronized across manifests, README, docs, and docs/site footers
- Step 3: Verify primary attribution presence automatically inside drift/lint suites
