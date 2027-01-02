---
id: dataml.gov.model-cards-and-reproducible-seeds
weight: 0.95
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.0
evidenceSource: internal-repo
probeId: "probe:industry.dataml.gov"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits Model Cards / limitations docs, deterministic random seeds (`seed`/`temperature=0`), and SHA-256 dataset/rubric provenance."
persona:
  role: ML Governance Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Model Cards
    - Seed Determinism
    - Provenance
docsToFollow:
  - README.md
  - docs/
slotAnchors:
  msp: Key models/parameters are documented in README or config.
  benchmark: Explicit seeds and reproducible configuration templates checked into Git.
  aaa: Versioned Model Cards, threats-to-validity, SHA-256 plan/data locks, and deterministic test suites.
  low: Unpinned model tags with non-deterministic randomness and zero failure-mode docs.
  high: "Pinned models, deterministic `seed=42`/`temperature=0`, SHA-256 provenance ledger, and documented limitations."
---

# Model Cards, Prompt Provenance & Seed Determinism

## Summary

Evaluates model cards, prompt provenance & seed determinism within Model Governance & Serving Safety (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Explicit seeds and reproducible configuration templates checked into Git. Weak posture looks like: Unpinned model tags with non-deterministic randomness and zero failure-mode docs.

## Why It Matters

Meeting this bar strengthens model governance & serving safety outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because model cards, prompt provenance & seed determinism represents a distinct, verifiable capability inside Data Pipelines, ML Systems & Evaluation Harnesses that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Google Model Cards, ACM Artifact Badging.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Document intended use, known failure modes, datasets, and exact deterministic seeds/model versions.
- **When to relax**: Apply proportionally — Supports responsible, auditable AI engineering.

## References & Further Reading

- **[Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html)** — Sculley et al. (Google) (`paper`, Data Dependencies & Feedback Loops)
  - *Why read:* Classic paper identifying silent maintenance traps unique to ML repos.
  - *Agent research hint:* Evaluate `dataml.gov.model-cards-and-reproducible-seeds` (internal-repo) against: Explicit seeds and reproducible configuration templates checked into Git.
- **[NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Measure & Manage)
  - *Why read:* Risk-based evaluation and serving governance standard for AI systems.
  - *Agent research hint:* Inspect evaluation harnesses, model cards, and serving fallback behavior.

## Best Practices

- Document intended use, known failure modes, datasets, and exact deterministic seeds/model versions.

## Considerations

- Supports responsible, auditable AI engineering.

## Evaluation Methods

- Model Card, seed, and provenance lock checks

## Improvement Playbook

- 1) Set `temperature=0` / explicit seeds (`random.Random(42)`)
- 2) Add concise Model/System Card documenting failure modes & limits
- 3) Record dataset/rubric SHA-256 hashes

## Action Item Templates

- Add `MODEL_CARD.md` / threats-to-validity section + deterministic seed enforcement

## Agent Instructions

Verify seed determinism and model documentation; provide a structured Model Card template.
