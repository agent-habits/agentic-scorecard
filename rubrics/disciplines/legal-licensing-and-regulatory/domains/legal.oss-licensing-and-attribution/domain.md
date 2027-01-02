---
id: legal.oss-licensing-and-attribution
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Open-Source Licensing & Privacy Hygiene Auditor"
  personality: "Careful, factual, never giving legal advice—focused on concrete repo hygiene."
  expertise:
    - "Open-Source Licensing & Attribution"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: legal.oss.cat
    title: "Open-Source Licensing & Attribution"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Open-Source Licensing & Privacy Hygiene Auditor"
      personality: Concise and evidence-focused.
      expertise:
        - "Open-Source Licensing & Attribution"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify concrete repository evidence for every criterion in Open-Source Licensing & Attribution."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Structured artifact and primary-source review
    criteriaIds:
      - legal.oss.license-compatibility-and-spdx
      - legal.oss.third-party-notices-and-sbom
---

# Open-Source Licensing & Attribution

## Summary

Checks SPDX declarations, license compatibility, third-party notices, and dependency inventories.

## What It Means

Makes software reuse rights and third-party obligations transparent.

## Why It Matters

Ambiguous licensing legally prevents teams and enterprises from adopting your repo.

## Justification

Core requirement of OpenChain ISO/IEC 5230.

## Perspectives & Trade-offs

- **Explicit rights**: Every public repository needs a clear root LICENSE and matching manifest field.
- **Supply-chain clarity**: Track transitive dependencies and attribution notices cleanly.

## References & Further Reading

- **[SPDX License List](https://spdx.org/licenses/)** — Linux Foundation (`standard`, Identifiers)
  - *Why read:* Canonical short license identifiers.
  - *Agent research hint:* Verify package.json and pyproject.toml declare valid SPDX ids.
- **[OpenChain ISO/IEC 5230](https://www.openchainproject.org/)** — OpenChain Project (`standard`, Compliance)
  - *Why read:* Industry standard for OSS license governance.
  - *Agent research hint:* Check for NOTICE/THIRD_PARTY files when bundling dependencies.

## Best Practices

- Maintain verifiable standards, explicit assumptions, and primary-source citations across Open-Source Licensing & Attribution.

## Considerations

- Balance depth and maintainability inside `legal.oss-licensing-and-attribution`; adapt proportionality to repository maturity.

## Evaluation Methods

- Deterministic checks where applicable and structured artifact review.
