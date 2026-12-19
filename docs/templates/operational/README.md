# Operational Data Registration Templates (`docs/templates/operational/`)

While **`internal-repo`** criteria are evaluated directly from files visible in the Git repository, **`external-operational`** criteria evaluate operational telemetry from external systems (Ticket Trackers, Cloud CI/Test Runners, APM/Observability, Cloud/Token Billing, or Human Operational Reports).

This directory provides **5 standardized registration templates** showing the different ways a project can register and ingest operational data into `agentic-scorecard`:

| Template File | Registration Interface Type | External Systems Covered | How to Use |
|:--- |:--- |:--- |:--- |
| **[`ticket-system-api.template.json`](ticket-system-api.template.json)** | REST / GraphQL API Connector | GitHub Issues/Projects, Linear, Jira | Register ticket velocity, backlog cycle time, and brief-to-PR closure rate. |
| **[`ci-test-telemetry-api.template.json`](ci-test-telemetry-api.template.json)** | CI / Cloud Test API Connector | GitHub Actions API, Playwright Cloud, TestRail, Codecov | Register historical CI pass rates, test flake percentages, and build duration SLAs. |
| **[`observability-and-finops-api.template.json`](observability-and-finops-api.template.json)** | APM, Incident & FinOps API Connector | Datadog, Sentry, PagerDuty, AWS/GCP Billing, LLM Token Spend | Register uptime SLAs (`99.95%`), MTTR, error budgets, and monthly agent token cost. |
| **[`custom-operational-provider.template.mjs`](custom-operational-provider.template.mjs)** | Programmable JS / Webhook / MCP Adapter | Custom internal dashboards, SQL queries, MCP servers | Implement `fetchOperationalEvidence()` in Node.js to output normalized criteria scores. |
| **[`human-operational-attestation.template.json`](human-operational-attestation.template.json)** | Human Operational Report & Attestation | Executive reviews, incident postmortems, manual QA audits | Pass directly via `node src/node/bin/agentic-scorecard.mjs --evidence-track external --external-data <file>`. |
