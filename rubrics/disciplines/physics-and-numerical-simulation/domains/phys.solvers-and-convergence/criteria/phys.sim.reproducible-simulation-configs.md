---
id: phys.sim.reproducible-simulation-configs
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:phys.sim.reproducible-simulation-configs
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "FAIR Research Software"
  - "Versioned Config Practices"
persona:
  role: "Reproducible Simulation Configurations Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Reproducible Simulation Configurations"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Reproducible Simulation Configurations against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Reproducible Simulation Configurations

## Summary

Checks whether simulation inputs, boundary conditions, solver parameters, and seeds live in versioned configs.

## What It Means

Eliminates undocumented manual edits when launching simulations.

## Why It Matters

Enables exact peer review and replication of physical runs.

## Justification

Derived from reproducible computational science standards.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in FAIR Research Software expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[FAIR4RS Principles](https://www.rd-alliance.org/groups/fair-research-software-fair4rs-wg)** — RDA (`standard`, Reusable Software)
  - *Why read:* Frames reproducible scientific code artifacts.
  - *Agent research hint:* Inspect config files capturing boundary conditions and seeds.
- **[NeurIPS Reproducibility](https://neurips.cc/public/guides/ReproducibilityChecklist)** — NeurIPS (`standard`, Compute & Config Disclosure)
  - *Why read:* Clear run provenance checklist.
  - *Agent research hint:* Verify output folders record input config snapshots.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for reproducible simulation configurations.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Parameters are hardcoded across scripts without snapshots.
- **5**: Main scenario parameters live in one readable config file. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Boundary conditions, tolerances, and random seeds are saved with outputs. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Versioned scenario presets reproduce key figures in one command. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Full provenance manifests enable bit-reproducible or tolerance-verified reruns.

## Best Practices

- Document explicit expectations and evidence sources for `phys.sim.reproducible-simulation-configs`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
