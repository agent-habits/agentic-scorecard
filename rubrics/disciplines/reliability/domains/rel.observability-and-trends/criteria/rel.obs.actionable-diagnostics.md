---
id: rel.obs.actionable-diagnostics
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.0
evidenceSource: internal-repo
probeId: "probe:actionable-diagnostics"
component: diagnostic-reporters
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies the repository emits clear error messages, structured logs, and contextual diagnostics when failures occur.
  comprehensive: Audits structured error handling, contextual logging, correlation/request IDs, and troubleshooting documentation across application and tooling code.
persona:
  role: "Reliability & Diagnostics Engineer"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Root-Cause Attribution
    - "Structured Logging & Error Handling"
    - Troubleshooting Diagnostics
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/EVALUATION_PLAN_LOCK.md
industryStandards:
  - OpenTelemetry Structured Event Diagnostics
  - Root Cause Analysis (RCA) Citation Standards
  - Twelve-Factor App Logging Guidelines
slotAnchors:
  msp: Errors print readable messages with basic context or logging in key modules.
  benchmark: Structured logging and consistent error shapes include root-cause context and troubleshooting pointers.
  aaa: End-to-end structured diagnostics with error codes, correlation IDs, redaction, and linked runbooks across backend and UI.
  low: "Silent catch blocks or bare error strings like \"Something went wrong\" with no context."
  high: Consistent structured logging, actionable error messages, request correlation IDs, and troubleshooting docs.
---

# Actionable Error Diagnostics & Structured Logging

## Summary

Requires every finding, error, and score check to include clear plain-English explanation, verifiable evidence, detractors, and concrete next steps.

## What It Means

Good: 'Found 0/5 guardrail signals in `repo`; add a concise root `AGENTS.md` defining test commands.' Bad: 'Check failed: exit code 1' or opaque numeric codes with no remediation hint.

## Why It Matters

Slashes debugging time and prevents users from dismissing governance alerts they do not understand.

## Justification

Diagnostics that cannot be understood or acted upon create alert fatigue and erode trust in scoring.

## Perspectives & Trade-offs

- **Canonical origin**: Aligned with Google SRE actionable alerting and NN/g constructive error-message heuristics.
- **Pragmatic delivery**: Always pair what failed, exact file/line evidence, why it matters, and the simplest next action.
- **When to relax**: Low-level machine logs may stay compact as long as human-facing surfaces translate them cleanly.

## References & Further Reading

- **[Google SRE — Practical Alerting](https://sre.google/sre-book/practical-alerting/)** — Google SRE (`book`, Actionability)
  - *Why read:* Explains why every alert must point to real user impact and next steps.
  - *Agent research hint:* Audit error payloads and findings for plain-English context and citations.
- **[NN/g: Error-Message Guidelines](https://www.nngroup.com/articles/error-message-guidelines/)** — Jakob Nielsen (`article`, Constructive Recovery)
  - *Why read:* Practical rules for clear, blame-free, actionable diagnostics.
  - *Agent research hint:* Check whether outputs avoid cryptic internal jargon and suggest safe fixes.

## Best Practices

- Emit structured error logs with clear messages, context, and error codes rather than silent failures or raw stack traces.

## Considerations

- Helps developers and operators diagnose runtime failures quickly without guessing.

## Evaluation Methods

- Inspect error handlers, logging configuration, structured diagnostic modules, and troubleshooting documentation.

## Improvement Playbook

- Step 1: Replace bare exceptions and generic error strings with specific error messages and context
- Step 2: Adopt structured logging (JSON or key-value fields) across runtime and CLI entrypoints
- Step 3: Document common failure modes and recovery steps in README or troubleshooting docs
