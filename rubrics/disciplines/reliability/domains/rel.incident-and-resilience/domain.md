---
id: rel.incident-and-resilience
weight: 0.85
origin: core
tiers:
  - comprehensive
persona:
  role: "Production Operations & Incident Resilience Auditor"
  personality: Insists on measuring real CI flake rates and incident recovery rather than guessing reliability from static files alone.
  expertise:
    - CI Stability Telemetry
    - External Operational Connectors
    - Recovery SLAs
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/templates/operational/ci-test-telemetry-api.template.json
categories:
  - id: rel.ops.ci-and-incident-telemetry
    title: "Live CI Stability, Flake Rate & Recovery Telemetry"
    weight: 1.0
    tiers:
      - comprehensive
    origin: core
    persona:
      role: "CI & Production Reliability Telemetry Judge"
      personality: Evaluates empirical workflow pass rates and MTTR from external systems.
      expertise:
        - GitHub Actions Telemetry
        - Flake Rate Tracking
    docsToFollow:
      - docs/templates/operational/ci-test-telemetry-api.template.json
    bestPractices:
      - Ingest real CI run history and test flake telemetry via external adapters or signed JSON payloads.
    considerations:
      - Strictly external-operational evidence track.
    evaluationMethods:
      - Check external CI telemetry connector or payload ingestion
    criteriaIds:
      - rel.ops.external-ci-stability-and-slas
      - rel.resil.graceful-degradation-and-timeouts
---

# External CI Stability & Operational SLAs

## Summary

Assesses graceful degradation when external dependencies fail, explicit timeout bounds, and operational CI/SLA stability evidence.

## What It Means

If Ollama or GitHub API is offline, a resilient tool reports clearly and continues deterministic scoring instead of crashing or hanging forever.

## Why It Matters

Keeps everyday developer workflows reliable despite flaky networks, rate limits, or temporarily unavailable AI endpoints.

## Justification

External dependencies always fail eventually; resilience determines whether that failure is a minor note or a hard outage.

## Perspectives & Trade-offs

- **Canonical origin**: Rooted in Michael Nygard's Release It! stability patterns (timeouts, circuit breakers, graceful fallbacks).
- **Pragmatic delivery**: Put explicit timeouts on every network/subprocess call and provide clean offline fallback behavior.
- **When to relax**: Internal pure-computation modules with zero external I/O do not need circuit-breaker machinery.

## References & Further Reading

- **[Google SRE Workbook — Managing Incidents](https://sre.google/workbook/table-of-contents/)** — Google SRE (`book`, Degradation & Recovery)
  - *Why read:* Operational playbook for staying calm and resilient under dependency failures.
  - *Agent research hint:* Check timeout parameters and offline/rate-limit fallback handling.
- **[Twelve-Factor App: Disposability](https://12factor.net/disposability)** — Adam Wiggins (`guide`, IX. Disposability)
  - *Why read:* Covers fast startup, graceful shutdown, and crash safety.
  - *Agent research hint:* Verify background jobs cancel cleanly and external CI tracks stability.

## Best Practices

- Separate external CI stability telemetry (`external-operational`) from offline static scans.

## Considerations

- External operational criteria must never break offline local PR checks when network APIs are unavailable.

## Evaluation Methods

- External operational CI telemetry connector or human attestation ingestion
