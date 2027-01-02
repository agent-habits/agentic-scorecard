---
id: music.mix.phase-coherence-and-mono-compatibility
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:music.mix.phase-coherence-and-mono-compatibility"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full phase coherence & mono compatibility with strict evidence verification."
persona:
  role: Mix Quality Reviewer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Mix Quality Reviewer
    - ITU-R BS.1770
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Masters avoid destructive clipping or hollow stereo collapse.
  benchmark: Automated correlation meter checks verify safe mono fold-down.
  aaa: Verified loudness, true-peak, and phase budgets across target devices.
  low: Severe phase cancellation erases lead elements on mono playback.
  high: Balanced stereo image passing automated loudness and mono checks.
---

# Phase Coherence & Mono Compatibility

## Summary

Evaluates phase coherence & mono compatibility within Loudness, Headroom & Translation (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Automated correlation meter checks verify safe mono fold-down. Weak posture looks like: Severe phase cancellation erases lead elements on mono playback.

## Why It Matters

Meeting this bar strengthens loudness, headroom & translation outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because phase coherence & mono compatibility represents a distinct, verifiable capability inside Music Production, DSP & Interactive Audio Engineering that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in ITU-R BS.1770, EBU R128.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Automated correlation meter checks verify safe mono fold-down.
- **When to relax**: Apply proportionally — Verify concrete evidence for phase coherence & mono compatibility rather than aspirational prose.

## References & Further Reading

- **[Real-Time Audio Programming 101](http://www.rossbencina.com/code/real-time-audio-programming-101-time-waits-for-nothing)** — Ross Bencina (`article`, Time Waits for Nothing)
  - *Why read:* Canonical warning on avoiding locks and heap allocations on audio threads.
  - *Agent research hint:* Evaluate `music.mix.phase-coherence-and-mono-compatibility` (internal-repo) against: Automated correlation meter checks verify safe mono fold-down.
- **[Web Audio API Specification](https://www.w3.org/TR/webaudio/)** — W3C (`standard`, Audio Graph & Processing)
  - *Why read:* Standard interactive audio model and timing contracts.
  - *Agent research hint:* Check buffer management, clipping/gain safeguards, and asset provenance.

## Best Practices

- Automated correlation meter checks verify safe mono fold-down.

## Considerations

- Verify concrete evidence for phase coherence & mono compatibility rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Establish measurable baseline checks for phase coherence & mono compatibility
- Step 2: Automate verification aligned with ITU-R BS.1770 inside CI
