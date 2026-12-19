# Wiki Chapter 06: Polyglot Packaging (`npm`, Python, GitHub Action) & Downloadable Instruction Bundles

> **Navigation:** [Home](Home.md) | [01 Quickstart](01-Quickstart-and-Adoption-Guide.md) | [02 Hierarchy](02-Four-Level-Hierarchy-and-Disciplines.md) | [03 Routines](03-Scoring-Routines-and-PR-Gating.md) | [04 Operational Data](04-Operational-Data-and-Agent-Habits.md) | [05 Versioning](05-Version-Schemas-and-Migration-Guide.md) | **06 Packaging & Downloads**

---

> **Registry Availability:** Public npm (`npx @agent-habits/agentic-scorecard`) and PyPI (`pip install agentic-scorecard`) registry packages are **Coming Soon** (not yet published). Use local clones, `pip install -e .`, `node src/node/bin/agentic-scorecard.mjs`, or the Air-Gapped Offline Markdown `.zip` Kit today.

## 1. Local & Planned `npm` Usage (`@agent-habits/agentic-scorecard`)

```bash
# Run CLI directly from a local clone (working today)
node src/node/bin/agentic-scorecard.mjs --target . --mode once --profile standard

# Export Agent Instruction Set Bundle into your repo
node src/node/bin/agentic-scorecard.mjs --export-bundle .

# Coming Soon once published to npm:
# npx @agent-habits/agentic-scorecard --target . --mode once --profile standard
```

```javascript
import { generatePresetPacks, runAllProbes, evaluateAndRollup } from './src/node/index.mjs';
```

---

## 2. Local & Planned Python Usage (`agentic-scorecard` / `import agentic_scorecard`)

```bash
# Editable install from a local clone (working today, 0 external deps)
pip install -e .
agentic-scorecard --target . --profile standard

# Or install directly via Git (or from PyPI once published):
# pip install git+https://github.com/agent-habits/agentic-scorecard.git
```

```python
import agentic_scorecard

loop = agentic_scorecard.audit_collaborative_loop(".")
rubric = agentic_scorecard.load_rubric_preset("comprehensive")
agentic_scorecard.export_instruction_bundle("./target-project")
```

---

## 3. Running as a GitHub Composite Action (`action.yml`)

```yaml
- name: Agentic Scorecard Quality & Governance Gate
  uses: ./
  with:
    target: "."
    mode: "pr-diff"
    profile: "standard"
    min-score: "6.5"
    check: "true"
```

---

## 4. Downloading the Instruction Set from the Static Site or CI Artifacts

* **Static Site & On-Demand ZIP**: Open `docs/site/index.html` (or GitHub Pages) or generate `.repo-scoring/exports/agentic-scorecard-offline-kit.zip` on demand via `python -m agentic_scorecard --export-zip --zip-tier standard --zip-disciplines agent-habits,security`:
  * [`docs/site/downloads/AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md`](../site/downloads/AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md)
  * [`docs/site/downloads/agentic-scorecard-instructions-bundle.json`](../site/downloads/agentic-scorecard-instructions-bundle.json)
  * [`docs/site/downloads/install-agentic-scorecard.sh`](../site/downloads/install-agentic-scorecard.sh) & [`docs/site/downloads/install-agentic-scorecard.ps1`](../site/downloads/install-agentic-scorecard.ps1)
* **GitHub CI Artifacts**: Every workflow run of `.github/workflows/ci.yml` publishes `agentic-scorecard-instruction-set-bundle` and `agentic-scorecard-governance-site-and-reports` via `actions/upload-artifact@v4`.
* Full guide: [`docs/PACKAGING_AND_DISTRIBUTION.md`](../PACKAGING_AND_DISTRIBUTION.md).
