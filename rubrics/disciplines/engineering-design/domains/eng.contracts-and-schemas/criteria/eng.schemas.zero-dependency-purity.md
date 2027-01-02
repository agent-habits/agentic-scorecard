---
id: eng.schemas.zero-dependency-purity
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:dependency-hygiene"
component: polyglot-packages
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies package.json and pyproject.toml declare zero external runtime dependencies.
  comprehensive: "Audits both manifests and source imports to confirm 100% Python 3.9+ stdlib and Node.js >= 18 ESM purity plus lockfile/SBOM supply-chain hygiene."
persona:
  role: "Supply-Chain & Runtime Footprint Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Zero-Dependency Architecture
    - "Stdlib & ESM Portability"
    - Supply-Chain Hygiene
docsToFollow:
  - pyproject.toml
  - package.json
  - AGENTS.md
industryStandards:
  - Minimal Supply-Chain Surface (SLSA)
  - Python Stdlib-First Design
  - Node Built-In ESM Platform APIs
slotAnchors:
  msp: Reasonable dependency footprint without redundant or deprecated packages.
  benchmark: Minimal dependencies (< 3 runtime packages) with clean manifest hygiene.
  aaa: Zero external runtime dependencies in Python and Node, verified clean imports across all modules, and signed SBOM/release provenance.
  low: 500MB node_modules or heavyweight Python dependency tree required just to lint a markdown table.
  high: "Zero runtime dependencies in pyproject.toml and package.json; pure native Python stdlib & Node ESM modules."
---

# Zero-Bloat Runtime Dependency Purity

## Summary

Keeps core runtime packages free of unnecessary third-party dependencies, favoring standard library modules where practical.

## What It Means

Good: Python and Node scoring engines run using 100% stdlib with instant install and zero transitive CVE churn. Bad: pulling 40 packages just to parse simple YAML or format dates.

## Why It Matters

Eliminates supply-chain risk, speeds up CI/offline deployment, and prevents breaking upgrades across language versions.

## Justification

Every runtime dependency is an ongoing security and maintenance liability inherited permanently by all downstream users.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects supply-chain minimization (OpenSSF/SLSA) and stdlib-first engineering discipline.
- **Pragmatic delivery**: Keep runtime engines minimal; isolate optional build/test devDependencies (like Vite/Playwright) cleanly from shipped runtime code.
- **When to relax**: Complex primitives (TLS/cryptography, browsers, databases, ML tensors) should use mature, audited libraries rather than hand-rolled code.

## References & Further Reading

- **[Software Engineering at Google — Dependencies](https://abseil.io/resources/swe-book/html/ch21.html)** — Titus Winters et al. (`book`, Ch. 21)
  - *Why read:* Analyzes the true lifetime cost of every external dependency.
  - *Agent research hint:* Audit runtime vs devDependencies in `pyproject.toml` and `package.json`.
- **[OpenSSF Scorecard — Pinned Dependencies](https://scorecard.dev/)** — OpenSSF (`guide`, Supply Chain Hygiene)
  - *Why read:* Highlights why lean, pinned dependency trees cut supply-chain exposure.
  - *Agent research hint:* Flag unpinned, unused, or trivial runtime dependencies.

## Best Practices

- Prefer native Python stdlib and Node platform APIs over heavy third-party dependency trees.

## Considerations

- Keep cold-start execution instantaneous and immune to third-party transitive breakage.

## Evaluation Methods

- Inspect pyproject.toml dependencies, package.json dependencies, and runtime imports.

## Improvement Playbook

- Step 1: Inspect `pyproject.toml` and `package.json` for unnecessary runtime packages
- Step 2: Replace utility wrappers with stdlib (`sqlite3`, `urllib`, `ast`, `node:test`)
- Step 3: Assert 0 external runtime dependencies in CI
