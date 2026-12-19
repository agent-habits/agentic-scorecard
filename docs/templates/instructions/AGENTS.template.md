# Drop-In Agent Instructions Template (`AGENTS.md` / `GEMINI.md`)

Copy this section into any repository's root `AGENTS.md` or `GEMINI.md` to govern AI coding agents with **Agentic Scorecard** (`@agent-habits/agentic-scorecard`):

```markdown
## Multi-Dimensional Governance & Scoring Gate (`Agentic Scorecard`)

This repository is governed by **Agentic Scorecard** (`@agent-habits/agentic-scorecard`) under a **Human-Above-the-Loop** workflow:

1. **Pre-Implementation Persona & Scoped Rules**:
   - Check root `agentic-scorecard.config.json` and any local subdirectory `.repo-score.json` before modifying files in a module.
2. **Multi-Dimensional Collateral Impact Check**:
   - Feature work must never degrade orthogonal disciplines (`Security`, `Reliability`, `Engineering Design` SRP file bounds, `Quality` test suites, `UX/Accessibility`, or `FinOps`).
3. **Mandatory Pre-PR Verification Routines**:
   - **PR Diff Gate**: Run `node src/node/bin/agentic-scorecard.mjs --target . --mode pr-diff --check` (or `PYTHONPATH=src/python python -m agentic_scorecard --target . --mode pr-diff --check`) to verify your changes do not cause a score regression.
   - **Ticket Intent Gate**: Run `node src/node/bin/agentic-scorecard.mjs --target . --mode ticket-intent --ticket <TICKET-ID> --check` to verify all brief deliverables and methodology constraints were fulfilled.
```
