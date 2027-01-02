---
id: mobile.sec.permissions-and-secure-storage
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:mobile.sec.permissions-and-secure-storage"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full minimal permissions & encrypted local storage with strict evidence verification."
persona:
  role: Mobile AppSec Reviewer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Mobile AppSec Reviewer
    - OWASP MASVS
docsToFollow:
  - SECURITY.md
slotAnchors:
  msp: App requests only permissions needed for active features.
  benchmark: Tokens stored in OS keychain/keystore with clear permission prompts.
  aaa: OWASP MASVS verified with zero plaintext secret leakage.
  low: Broad unused permissions and plaintext tokens in local preferences.
  high: Least-privilege runtime permissions and OS-backed secret storage.
---

# Minimal Permissions & Encrypted Local Storage

## Summary

Evaluates minimal permissions & encrypted local storage within Offline Resilience & Secure Storage (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Tokens stored in OS keychain/keystore with clear permission prompts. Weak posture looks like: Broad unused permissions and plaintext tokens in local preferences.

## Why It Matters

Meeting this bar strengthens offline resilience & secure storage outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because minimal permissions & encrypted local storage represents a distinct, verifiable capability inside Mobile, PWA & Interactive Client Applications that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP MASVS, Platform Security Guides.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Tokens stored in OS keychain/keystore with clear permission prompts.
- **When to relax**: Apply proportionally — Verify concrete evidence for minimal permissions & encrypted local storage rather than aspirational prose.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Evaluate `mobile.sec.permissions-and-secure-storage` (internal-repo) against: Tokens stored in OS keychain/keystore with clear permission prompts.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Tokens stored in OS keychain/keystore with clear permission prompts.

## Considerations

- Verify concrete evidence for minimal permissions & encrypted local storage rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Establish measurable baseline checks for minimal permissions & encrypted local storage
- Step 2: Automate verification aligned with OWASP MASVS inside CI
