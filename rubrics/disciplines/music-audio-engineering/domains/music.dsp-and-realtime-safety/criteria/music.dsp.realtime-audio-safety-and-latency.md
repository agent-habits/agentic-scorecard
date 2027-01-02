---
id: music.dsp.realtime-audio-safety-and-latency
weight: 1.0
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.0
evidenceSource: internal-repo
probeId: "probe:industry.music.dsp"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies clean AudioContext unlock/resume and non-blocking mute/toggle controls.
  comprehensive: Audits click-free node disposal, zero allocation on DSP threads, pitch randomization/ear-fatigue prevention, and latency budgets.
persona:
  role: Real-Time Audio Systems Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Web Audio API
    - Lock-Free DSP
    - Audio Ergonomics
docsToFollow:
  - README.md
slotAnchors:
  msp: Audio starts reliably after user interaction with mute toggle.
  benchmark: Clean node cleanup, persisted user mute/gain, and debounced rapid SFX triggers.
  aaa: Zero-dropout DSP buffer discipline, pitch-varied adaptive layers, and automated audio unit tests.
  low: Auto-playing blocking audio that throws browser errors and leaks oscillator nodes on every click.
  high: Gesture-unlocked Web Audio engine + pitch jitter + clean node teardown + persisted mute toggle.
---

# Glitch-Free DSP Lifecycle, Gesture Unlock & Mute Ergonomics

## Summary

Evaluates glitch-free dsp lifecycle, gesture unlock & mute ergonomics within Real-Time DSP & Thread Safety (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Clean node cleanup, persisted user mute/gain, and debounced rapid SFX triggers. Weak posture looks like: Auto-playing blocking audio that throws browser errors and leaks oscillator nodes on every click.

## Why It Matters

Meeting this bar strengthens real-time dsp & thread safety outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because glitch-free dsp lifecycle, gesture unlock & mute ergonomics represents a distinct, verifiable capability inside Music Production, DSP & Interactive Audio Engineering that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in AES Real-Time Audio Guidelines, W3C Web Audio API Spec.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Resume `AudioContext` strictly on user gesture, debounce rapid triggers, and disconnect completed nodes cleanly.
- **When to relax**: Apply proportionally — Eliminates browser autoplay console errors and memory leaks during long sessions.

## References & Further Reading

- **[Real-Time Audio Programming 101](http://www.rossbencina.com/code/real-time-audio-programming-101-time-waits-for-nothing)** — Ross Bencina (`article`, Time Waits for Nothing)
  - *Why read:* Canonical warning on avoiding locks and heap allocations on audio threads.
  - *Agent research hint:* Evaluate `music.dsp.realtime-audio-safety-and-latency` (internal-repo) against: Clean node cleanup, persisted user mute/gain, and debounced rapid SFX triggers.
- **[Web Audio API Specification](https://www.w3.org/TR/webaudio/)** — W3C (`standard`, Audio Graph & Processing)
  - *Why read:* Standard interactive audio model and timing contracts.
  - *Agent research hint:* Check buffer management, clipping/gain safeguards, and asset provenance.

## Best Practices

- Resume `AudioContext` strictly on user gesture, debounce rapid triggers, and disconnect completed nodes cleanly.

## Considerations

- Eliminates browser autoplay console errors and memory leaks during long sessions.

## Evaluation Methods

- Scan audio engine lifecycle, mute persistence, and unit tests

## Improvement Playbook

- 1) Lazy-init/resume `AudioContext` on first user gesture
- 2) Disconnect/GC nodes cleanly via `onended`
- 3) Add subtle +/-5% pitch jitter to repeated SFX

## Action Item Templates

- Add AudioContext resume safety + audio mute/volume persistence unit tests

## Agent Instructions

Inspect audio lifecycle creation/cleanup and suggest concrete memory/autoplay fixes.
