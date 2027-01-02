---
id: music.dsp.denormal-and-sample-rate-resilience
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:music.dsp.denormal-and-sample-rate-resilience"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full sample-rate resilience & denormal protection with strict evidence verification."
persona:
  role: DSP Stability Engineer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - DSP Stability Engineer
    - Real-Time Audio Programming
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Audio code avoids hardcoded single sample-rate assumptions.
  benchmark: Handles 44.1/48/96 kHz transitions cleanly with denormal guards.
  aaa: Automated DSP fuzz tests verify zero NaN/Inf or clicks across rates.
  low: Filters explode or detune when sample rate changes from 44.1 kHz.
  high: Parameterized sample-rate math with verified numeric stability.
---

# Sample-Rate Resilience & Denormal Protection

## Summary

Evaluates sample-rate resilience & denormal protection within Real-Time DSP & Thread Safety (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Handles 44.1/48/96 kHz transitions cleanly with denormal guards. Weak posture looks like: Filters explode or detune when sample rate changes from 44.1 kHz.

## Why It Matters

Meeting this bar strengthens real-time dsp & thread safety outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because sample-rate resilience & denormal protection represents a distinct, verifiable capability inside Music Production, DSP & Interactive Audio Engineering that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Real-Time Audio Programming, VST3 / AUv3 Specs.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Handles 44.1/48/96 kHz transitions cleanly with denormal guards.
- **When to relax**: Apply proportionally — Verify concrete evidence for sample-rate resilience & denormal protection rather than aspirational prose.

## References & Further Reading

- **[Real-Time Audio Programming 101](http://www.rossbencina.com/code/real-time-audio-programming-101-time-waits-for-nothing)** — Ross Bencina (`article`, Time Waits for Nothing)
  - *Why read:* Canonical warning on avoiding locks and heap allocations on audio threads.
  - *Agent research hint:* Evaluate `music.dsp.denormal-and-sample-rate-resilience` (internal-repo) against: Handles 44.1/48/96 kHz transitions cleanly with denormal guards.
- **[Web Audio API Specification](https://www.w3.org/TR/webaudio/)** — W3C (`standard`, Audio Graph & Processing)
  - *Why read:* Standard interactive audio model and timing contracts.
  - *Agent research hint:* Check buffer management, clipping/gain safeguards, and asset provenance.

## Best Practices

- Handles 44.1/48/96 kHz transitions cleanly with denormal guards.

## Considerations

- Verify concrete evidence for sample-rate resilience & denormal protection rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Establish measurable baseline checks for sample-rate resilience & denormal protection
- Step 2: Automate verification aligned with Real-Time Audio Programming inside CI
