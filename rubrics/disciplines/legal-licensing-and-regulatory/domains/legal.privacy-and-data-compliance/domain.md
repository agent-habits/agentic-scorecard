---
id: legal.privacy-and-data-compliance
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Open-Source Licensing & Privacy Hygiene Auditor"
  personality: "Careful, factual, never giving legal advice—focused on concrete repo hygiene."
  expertise:
    - "Privacy, Data Minimization & PII Hygiene"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: legal.priv.cat
    title: "Privacy, Data Minimization & PII Hygiene"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Open-Source Licensing & Privacy Hygiene Auditor"
      personality: Concise and evidence-focused.
      expertise:
        - "Privacy, Data Minimization & PII Hygiene"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify concrete repository evidence for every criterion in Privacy, Data Minimization & PII Hygiene."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Structured artifact and primary-source review
    criteriaIds:
      - legal.priv.data-minimization-and-retention
      - legal.priv.consent-and-pii-handling
---

# Privacy, Data Minimization & PII Hygiene

## Summary

Checks local-first storage, minimal data collection, secret/PII redaction, and retention controls.

## What It Means

Ensures tools do not quietly collect, log, or leak personal or confidential information.

## Why It Matters

Privacy and path-leak incidents destroy user trust and create regulatory liability.

## Justification

Operationalizes GDPR Article 5 data minimization engineering principles.

## Perspectives & Trade-offs

- **Data minimization**: Avoid storing personal data when local stateless execution works.
- **Leak prevention**: Scan exports, logs, and reports automatically for secrets and workstation paths.

## References & Further Reading

- **[GDPR Article 5](https://gdpr-info.eu/art-5-gdpr/)** — EU GDPR (`standard`, Data Minimization)
  - *Why read:* Foundational privacy principle for software design.
  - *Agent research hint:* Review logs and state stores for unnecessary personal fields.
- **[OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)** — OWASP (`guide`, Sensitive Data Exclusion)
  - *Why read:* Prevents leaking tokens or PII into logs.
  - *Agent research hint:* Inspect error handlers and export sanitizers.

## Best Practices

- Maintain verifiable standards, explicit assumptions, and primary-source citations across Privacy, Data Minimization & PII Hygiene.

## Considerations

- Balance depth and maintainability inside `legal.privacy-and-data-compliance`; adapt proportionality to repository maturity.

## Evaluation Methods

- Deterministic checks where applicable and structured artifact review.
