---
id: ux.dx.cross-platform-and-error-recovery
weight: 0.85
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux-cross-platform"
component: cli-ergonomics
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Evaluates Windows PowerShell + POSIX (`pathlib`/`node:path` normalization, forward-slash report paths, `.ps1` + `.sh` installers) and human-readable remediation messages on CLI failures."
persona:
  role: Cross-Platform DX Inspector
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Windows/POSIX Path Normalization
    - Installer Parity
    - Clear Error Copy
docsToFollow:
  - docs/PACKAGING_AND_DISTRIBUTION.md
  - src/python/agentic_scorecard/probes.py
slotAnchors:
  msp: Works cleanly on primary developer OS.
  benchmark: "Path-normalized Python/Node code plus both `.sh` and `.ps1` installers tested on Windows and Linux CI."
  aaa: Verified Windows, macOS, and Linux CI matrix parity with self-healing remediation hints on every error path.
  low: "Hardcoded `/tmp/` bash shell calls crashing with cryptic errors on Windows."
  high: "Pure `pathlib.Path` / `node:path` + `install-agentic-scorecard.{sh,ps1}` + actionable error messages on missing Ollama or gate failures."
---

# Cross-Platform Portability & Actionable Error Recovery

## Summary

Evaluates cross-platform portability & actionable error recovery within CLI Ergonomics, Dials & Agent Prompt Tooling (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Path-normalized Python/Node code plus both `.sh` and `.ps1` installers tested on Windows and Linux CI. Weak posture looks like: Hardcoded `/tmp/` bash shell calls crashing with cryptic errors on Windows.

## Why It Matters

Meeting this bar strengthens cli ergonomics, dials & agent prompt tooling outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because cross-platform portability & actionable error recovery represents a distinct, verifiable capability inside User Experience (UX), Visualization & Developer Ergonomics (DX) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Cross-Platform POSIX + Windows PowerShell Parity, Actionable Error Message Design.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Normalize backslashes cleanly, avoid bash-only subprocess assumptions in core Python/Node code, and ship both `.sh` and `.ps1` installers.
- **When to relax**: Apply proportionally — Repo runs smoothly across Windows developer workstations and Linux GitHub Actions runners.

## References & Further Reading

- **[Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Perceivable, Operable, Understandable, Robust)
  - *Why read:* Global baseline for contrast, keyboard operability, semantic landmarks, and inclusive design.
  - *Agent research hint:* Evaluate `ux.dx.cross-platform-and-error-recovery` (internal-repo) against: Path-normalized Python/Node code plus both `.sh` and `.ps1` installers tested on Windows and Linux CI.
- **[10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, System Status, Plain Language & Error Recovery)
  - *Why read:* Timeless checklist for visibility of system status, match to human mental models, and safe error handling.
  - *Agent research hint:* Evaluate whether controls explain their effects in plain English and provide reversible undo/reset paths.

## Best Practices

- Normalize backslashes cleanly, avoid bash-only subprocess assumptions in core Python/Node code, and ship both `.sh` and `.ps1` installers.

## Considerations

- Repo runs smoothly across Windows developer workstations and Linux GitHub Actions runners.

## Evaluation Methods

- Verify path normalization and multi-shell installer bundle scripts.

## Improvement Playbook

- Step 1: Normalize all file paths with `pathlib.Path` / `node:path` and UTF-8 encoding
- Step 2: Test CLI and installers cleanly on Linux, macOS, and Windows PowerShell 5.1
- Step 3: Emit specific remediation commands whenever local LLM or config paths fail
