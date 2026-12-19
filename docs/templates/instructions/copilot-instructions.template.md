# Drop-In GitHub Copilot Instructions Template (`.github/copilot-instructions.md`)

Copy this into `.github/copilot-instructions.md` in any repository using **Agentic Scorecard**:

```markdown
# AI Coding Agent & Copilot Governance Instructions

- **Governance Engine**: `@agent-habits/agentic-scorecard` (`Disciplines -> Domains -> Categories -> Criteria`).
- **Four Scoring Routines**:
  - Point-in-time audit: `node src/node/bin/agentic-scorecard.mjs --mode once --profile standard`
  - Periodic trend snapshot: `node src/node/bin/agentic-scorecard.mjs --mode periodic --cadence weekly`
  - PR regression gate: `node src/node/bin/agentic-scorecard.mjs --mode pr-diff --check`
  - Ticket brief verification: `node src/node/bin/agentic-scorecard.mjs --mode ticket-intent --ticket <ID> --check`
- **Adversarial Justification Standard**: Every score claim >= 8.0/10 must cite concrete file paths, line counts, or test outputs.
```
