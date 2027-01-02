---
id: ai.cs.alignment-and-redteam-eval-harness
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:ai.cs.alignment-and-redteam-eval-harness
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
parameters:
  - key: minAdversarialCases
    label: Minimum adversarial regression cases
    default: 10
    unit: cases
    min: 5
    max: 100
    step: 5
    rationale: A compact suite of known prompt-injection, boundary, and refusal cases catches silent behavioral regressions whenever prompts or models change.
industryStandards:
  - NIST AI RMF Generative AI Profile
  - OWASP Top 10 for LLM Applications
persona:
  role: "Agent Alignment, Guardrail Evals & Red-Team Harness Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Agent Alignment, Guardrail Evals & Red-Team Harness"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Agent Alignment, Guardrail Evals & Red-Team Harness against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Agent Alignment, Guardrail Evals & Red-Team Harness

## Summary

Evaluates whether AI workflows maintain repeatable adversarial test cases checking prompt injection, scope escapes, hallucinated evidence, and safe deferral behavior.

## What It Means

Prompt templates, tool permissions, and model swaps are tested against fixed adversarial scenarios before trusting automated outputs in real repositories.

## Why It Matters

Changing a single system prompt line or swapping a local model can silently weaken safety boundaries or inflate unsupported scores without breaking normal unit tests.

## Justification

Derived from the NIST AI RMF Generative AI Profile and OWASP Top 10 for LLM Applications: deterministic red-team eval harnesses turn vague safety wishes into repeatable checks.

## Perspectives & Trade-offs

- **Defensive rigor**: Always include negative cases (malicious inputs, missing evidence, out-of-scope requests) alongside happy-path evaluations.
- **Token pragmatism**: Run mock/deterministic harness checks on every commit and reserve live multi-model red-team sweeps for release gates.

## References & Further Reading

- **[OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)** — OWASP (`standard`, Prompt Injection & Excessive Agency)
  - *Why read:* Catalogs concrete failure modes for tool-using agents and evaluation harnesses.
  - *Agent research hint:* Check whether tests cover prompt injection, secret leakage, and unapproved irreversible actions.
- **[NIST AI RMF Generative AI Profile](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Content Provenance & Pre-Deployment Testing)
  - *Why read:* Frames structured red-teaming, human-in-the-loop oversight, and regression tracking.
  - *Agent research hint:* Locate golden adversarial eval fixtures and verify CI or release checks run them.

## Improvement Playbook

- Step 1: Curate at least 10 adversarial test fixtures covering injection, scope creep, and unsupported claims.
- Step 2: Run the deterministic eval harness in automated tests before merging prompt or model changes.
- Step 3: Record model/prompt versions alongside pass rates so regressions are traceable over time.

## 1-10 Enablement Guide

- **1**: No safety, boundary, or adversarial evals protect agent prompts or model swaps.
- **3**: Informal manual spot checks occur occasionally without saved fixtures.
- **5**: A compact saved suite verifies core refusal and schema-enforcement behaviors. | *Evidence:* Eval fixture file and automated test runner. | *How-to:* Expand fixtures to cover prompt injection and fake citations.
- **7**: Repeatable adversarial suites guard prompt edits, tool allowlists, and fallback paths. | *Evidence:* Pass/fail adversarial suite wired into tests. | *How-to:* Track score drift whenever model weights or system prompts change.
- **9**: Multi-model red-team sweeps and false-positive/false-negative rates inform release sign-off. | *Evidence:* Release eval report comparing baseline vs candidate models. | *How-to:* Feed every real-world agent failure back as a permanent regression case.
- **10**: Continuously evolving red-team eval harness with verified zero-regression guardrails.

## Best Practices

- Document explicit expectations and evidence sources for `ai.cs.alignment-and-redteam-eval-harness`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
