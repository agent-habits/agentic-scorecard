---
id: music.prod.stem-organization-and-reproducibility
weight: 0.9
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.0
evidenceSource: internal-repo
probeId: "probe:industry.music.prod"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits deterministic preset/synth patch schemas, sample-rate documentation (`44.1/48 kHz`), stem naming, and asset license attribution."
persona:
  role: Music Production Librarian
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Stem Metadata
    - Asset Provenance
    - MIDI Standards
docsToFollow:
  - README.md
slotAnchors:
  msp: Audio files or synth patches reside cleanly in structured repo folders.
  benchmark: Declarative SFX/preset definitions cleanly separated from rendering logic.
  aaa: Complete BPM/key/sample-rate metadata, verified lossless stems or deterministic procedural patches, and full license provenance.
  low: "Mystery `sound1.mp3` dumped at root with unknown copyright and sample clipping."
  high: "Declarative `audio-presets.json` / organized stems + clear CC0/MIT audio attribution."
---

# Stems, Presets, Sample Rate & Licensing Provenance

## Summary

Evaluates stems, presets, sample rate & licensing provenance within Session Reproducibility & Rights Hygiene (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Declarative SFX/preset definitions cleanly separated from rendering logic. Weak posture looks like: Mystery `sound1.mp3` dumped at root with unknown copyright and sample clipping.

## Why It Matters

Meeting this bar strengthens session reproducibility & rights hygiene outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because stems, presets, sample rate & licensing provenance represents a distinct, verifiable capability inside Music Production, DSP & Interactive Audio Engineering that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in AES Studio Metadata, MIDI 2.0.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Track sample attribution/licenses, consistent BPM/key metadata, and deterministic preset JSON/YAML definitions.
- **When to relax**: Apply proportionally — Prevents binary bloat and unclear sample licensing before release.

## References & Further Reading

- **[Real-Time Audio Programming 101](http://www.rossbencina.com/code/real-time-audio-programming-101-time-waits-for-nothing)** — Ross Bencina (`article`, Time Waits for Nothing)
  - *Why read:* Canonical warning on avoiding locks and heap allocations on audio threads.
  - *Agent research hint:* Evaluate `music.prod.stem-organization-and-reproducibility` (internal-repo) against: Declarative SFX/preset definitions cleanly separated from rendering logic.
- **[Web Audio API Specification](https://www.w3.org/TR/webaudio/)** — W3C (`standard`, Audio Graph & Processing)
  - *Why read:* Standard interactive audio model and timing contracts.
  - *Agent research hint:* Check buffer management, clipping/gain safeguards, and asset provenance.

## Best Practices

- Track sample attribution/licenses, consistent BPM/key metadata, and deterministic preset JSON/YAML definitions.

## Considerations

- Prevents binary bloat and unclear sample licensing before release.

## Evaluation Methods

- Inspect audio asset directories, preset configs, and attribution docs

## Improvement Playbook

- 1) Organize stems/assets consistently under `assets/audio/`
- 2) Store synth/SFX patches in declarative JSON
- 3) Document audio licenses in `ASSETS.md`/`README.md`

## Action Item Templates

- Add audio patch schema validation and asset license checklist

## Agent Instructions

Verify whether binary stems vs declarative patches are documented cleanly and propose lightweight metadata hygiene.
