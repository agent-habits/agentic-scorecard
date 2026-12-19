# 04 — Internal vs. External Operational Evidence & The `agent-habits` Discipline

## 1. Atomic Criterion Evidence Source Invariant

Every Level 4 Criterion is strictly typed as one of two mutually exclusive evidence sources:

* **`"internal-repo"`**: Verified directly from files inside the Git repository (`src/`, `docs/`, `tests/`, `package.json`). Runs offline in milliseconds during local coding and PR checks.
* **`"external-operational"`**: Fetched from external systems (Ticket APIs, Cloud CI history, APM observability, FinOps billing) or ingested from human operational attestations (`--external-data <file>`). Emitted into a logically separated report (`docs/reports/external-operational.report.json`) connected by the exact same `Discipline → Domain → Category` IDs.

---

## 2. Operational Registration Templates (`docs/templates/operational/`)

Use the 5 templates in [`docs/templates/operational/`](../../docs/templates/operational/README.md) to register external feeds:

1. `ticket-system-api.template.json` (GitHub Issues, Linear, Jira)
2. `ci-test-telemetry-api.template.json` (GitHub Actions, Playwright Cloud, TestRail)
3. `observability-and-finops-api.template.json` (Datadog, Sentry, PagerDuty, Cloud/Token Billing)
4. `custom-operational-provider.template.mjs` (Custom Node.js / Webhook / MCP adapter)
5. `human-operational-attestation.template.json` (Human governor operational report)

---

## 3. The Dedicated `agent-habits` Discipline

Tied directly to **[`agent-habits.github.io`](https://agent-habits.github.io)**, the `agent-habits` discipline evaluates a project across four pillars:

1. **Configuration Evidence (`internal-repo`)**: Bounded role configs & explicit permission rules (Habits 1 & 3).
2. **Governance Evidence (`internal-repo`)**: Deferral policies, escalation paths & verbatim accountability (Habits 4 & 7).
3. **Codified Evidence (`internal-repo`)**: Executable workflow routines, formal schemas & CI gates (Habits 2, 5 & 6).
4. **Operational Evidence (`external-operational`)**: Live operational telemetry confirming 100% deferral compliance and system-level outcomes.
