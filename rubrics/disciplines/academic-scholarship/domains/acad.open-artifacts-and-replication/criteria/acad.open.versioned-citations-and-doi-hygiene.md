---
id: acad.open.versioned-citations-and-doi-hygiene
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:acad.open.versioned-citations-and-doi-hygiene"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full versioned citations & attribution hygiene with strict evidence verification."
persona:
  role: Bibliographic Integrity Reviewer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Bibliographic Integrity Reviewer
    - CFF Citation Standard
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - README.md
slotAnchors:
  msp: Upstream frameworks and authors are credited clearly.
  benchmark: Outbound links and schema versions stay accurate and properly attributed.
  aaa: Automated citation metadata (CITATION.cff / DOI) validated in CI.
  low: Unattributed borrowed ideas or dead reference links in core docs.
  high: Clear author, ecosystem, and framework attribution with live links.
---

# Versioned Citations & Attribution Hygiene

## Summary

Evaluates versioned citations & attribution hygiene within Open Artifacts, Licensing & Citation Hygiene (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Outbound links and schema versions stay accurate and properly attributed. Weak posture looks like: Unattributed borrowed ideas or dead reference links in core docs.

## Why It Matters

Meeting this bar strengthens open artifacts, licensing & citation hygiene outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because versioned citations & attribution hygiene represents a distinct, verifiable capability inside Academic Scholarship, Citations & Pedagogical Clarity that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in CFF Citation Standard, Scholarly Attribution.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Outbound links and schema versions stay accurate and properly attributed.
- **When to relax**: Apply proportionally — Verify concrete evidence for versioned citations & attribution hygiene rather than aspirational prose.

## References & Further Reading

- **[ACM Artifact Review and Badging](https://www.acm.org/publications/policies/artifact-review-and-badging-current)** — ACM (`standard`, Evaluated & Reproducible)
  - *Why read:* Clear definitions for functional, reusable, and reproducible research artifacts.
  - *Agent research hint:* Evaluate `acad.open.versioned-citations-and-doi-hygiene` (internal-repo) against: Outbound links and schema versions stay accurate and properly attributed.
- **[Diátaxis Explanation Mode](https://diataxis.fr/explanation/)** — Daniele Procida (`guide`, Conceptual Clarity)
  - *Why read:* Helps distinguish explanatory pedagogy from raw technical reference.
  - *Agent research hint:* Check whether concepts, assumptions, and worked examples teach clearly.

## Best Practices

- Outbound links and schema versions stay accurate and properly attributed.

## Considerations

- Verify concrete evidence for versioned citations & attribution hygiene rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Maintain explicit attribution links to upstream ecosystems
- Step 2: Audit reference links automatically in unit tests
