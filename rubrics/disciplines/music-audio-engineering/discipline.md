---
id: music-audio-engineering
weight: 1.15
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Audio DSP Architect & Mastering Engineer"
  personality: "Allergic to digital clipping (`> 0 dBFS`), buffer underruns, repetitive unvaried SFX, and missing mute/volume controls."
  expertise:
    - ITU-R BS.1770 / EBU R128 (-14 LUFS)
    - AES Audio Engineering Standards
    - Real-Time Lock-Free DSP
    - Web Audio API
docsToFollow:
  - README.md
  - docs/
domainIds:
  - music.dsp-and-realtime-safety
  - music.mixing-and-mastering
  - music.session-and-asset-pipeline
---

# Music Production, DSP & Interactive Audio Engineering

## Summary

Evaluates real-time DSP safety, mixing/mastering hygiene, and reproducible session/asset pipelines across audio and music software repositories.

## What It Means

Audio-safe code avoids allocations/locks in real-time audio callbacks, tracks loudness/headroom targets, and keeps session stems and licenses tidy.

## Why It Matters

Real-time glitches, clipping, or missing sample licenses ruin listening quality and block commercial distribution.

## Justification

General software rubrics do not check real-time audio thread safety, dynamic range, or sample/asset provenance.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by real-time audio programming practices (Ross Bencina) and ITU-R BS.1770 / EBU R128 loudness standards.
- **Pragmatic delivery**: Document sample-rate/headroom targets, verify asset licensing, and isolate non-realtime I/O from playback paths.
- **When to relax**: Offline batch synthesis tools do not need strict lock-free real-time callback guarantees.

## References & Further Reading

- **[Real-Time Audio Programming 101](http://www.rossbencina.com/code/real-time-audio-programming-101-time-waits-for-nothing)** — Ross Bencina (`article`, Time Waits for Nothing)
  - *Why read:* Canonical warning on avoiding locks and heap allocations on audio threads.
  - *Agent research hint:* Inspect audio callback code for blocking I/O, locks, or allocations.
- **[Web Audio API Specification](https://www.w3.org/TR/webaudio/)** — W3C (`standard`, Audio Graph & Processing)
  - *Why read:* Standard interactive audio model and timing contracts.
  - *Agent research hint:* Check buffer management, clipping/gain safeguards, and asset provenance.

## Best Practices

- Keep real-time audio callbacks lock-free and allocation-free, enforce headroom limiting against clipping, and support smooth user mute/gain controls.

## Considerations

- Applies to DAW plugins/VSTs, audio DSP tools, synthesizers, and games using procedural Web Audio / soundscapes (`--disciplines music-audio-engineering`).

## Evaluation Methods

- Audio module/DSP inspection
- Asset format & clipping/limiter safety check
- Pitch-jitter & mute-toggle verification

## Improvement Playbook

- Step 1: Add master gain + dynamics limiter to prevent clipping plus persistent mute/volume controls
- Step 2: Add micro-pitch/gain variation to procedural SFX and clean audio lifecycle disposal
- Step 3: Verify sample-rate independence and automated audio state unit tests

## Action Item Templates

- [P1] Add DynamicsCompressor/limiter & persistent mute/volume unit test
- [P2] Document LUFS loudness & audio stem/synthesis architecture in `docs/`

## Agent Instructions

Inspect `.wav`/`.mp3`/`.ogg`/`.mid`, Web Audio nodes, and DSP loops; propose concrete headroom, latency, and mute-safety fixes citing exact audio files.
