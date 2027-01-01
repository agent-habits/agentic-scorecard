# Reproducible Sample Outputs & CLI Walkthroughs

All examples below can be reproduced directly from the repository root with zero external runtime dependencies.

## 1. Fast Tiered Assessment (`lite` vs `standard` vs `comprehensive` vs `full-catalog`)

```bash
# 1. Instant PR gatekeeper check (9 core anchor criteria)
PYTHONPATH=src/python python -m agentic_scorecard --target examples/lightweight-starter --profile lite

# 2. Balanced everyday evaluation (39 criteria)
PYTHONPATH=src/python python -m agentic_scorecard --target . --profile standard --check --min-score 6.5

# 3. Calibrated self-scoring dogfooding across all 9 Core Disciplines (61 criteria)
node src/node/bin/agentic-scorecard.mjs --self --strictness enterprise-strict --horizon next-step --no-write
```

Sample calibrated self-evaluation summary (`comprehensive` profile, 61 criteria):

```text
@agent-habits/agentic-scorecard — Calibrated Self-Evaluation Summary
  Strictness: enterprise-strict
  Planning  : next-step (focus on next incremental improvement)
  Composite : 7.18 / 10.00 (71.8% | Quality Tier B — PASS WITH ADVISORY)
  Gates     : Zero failing gatekeepers
  Breakdown : engineering-design (7.52), reliability (7.49), product (7.54),
              quality (7.02), user-experience (6.93), financial (6.78),
              customer-success (6.48), ai-agent-development (7.22), agent-habits (6.95)
```

## 2. All 4 Scoring Modes (`once`, `periodic`, `pr-diff`, `ticket-intent`)

```bash
# Once (point-in-time snapshot)
node src/node/bin/agentic-scorecard.mjs --target . --mode once --profile standard --no-write

# Periodic (weekly trend snapshot)
node src/node/bin/agentic-scorecard.mjs --target . --mode periodic --cadence weekly --no-write

# PR-Diff regression gate
node src/node/bin/agentic-scorecard.mjs --target . --mode pr-diff --check --min-score 6.5 --no-write

# Ticket-Intent deliverable & methodology audit
node src/node/bin/agentic-scorecard.mjs --target . --mode ticket-intent --ticket TASK-01 --no-write
```

## 3. Structural Hygiene & Corpus Audit (`--json`)

```bash
PYTHONPATH=src/python python -m agentic_scorecard --lint-structure --check
python src/scripts/audit_rubric_corpus.py --target . --json
```

```json
{
  "auditId": "bl110-rubric-corpus-and-tier-audit",
  "passed": true,
  "disciplineCount": 20,
  "totalCriteria": 94,
  "monotonicTiers": true,
  "tierCounts": {
    "lite": 9,
    "standard": 39,
    "comprehensive": 61,
    "fullCatalog": 94
  },
  "disciplineGaps": [],
  "criterionGaps": []
}
```

## 4. Custom Extension Plan Lock & Interactive Portal

```bash
# Lock custom extension rubric pack with SHA-256 verification
PYTHONPATH=src/python python -m agentic_scorecard \
  --extensions examples/custom-rubric-extension/custom-rubric.md \
  --lock-plan \
  --profile comprehensive

# Serve interactive Command Center Portal for any local repository
PYTHONPATH=src/python python -m agentic_scorecard --target . --serve-self --port 8765
```

## 5. Docker Compose Local Stack Preview (`--dry-run`)

```bash
python src/scripts/deploy_local_stack.py --target . --mode bundled-llm --dry-run --json
```

```json
{
  "mode": "bundled-llm",
  "targetRepoMountedReadOnly": true,
  "portalUrl": "http://127.0.0.1:8765/",
  "apiHealthUrl": "http://127.0.0.1:8780/v1/health"
}
```

## 6. Machine-Readable Scoring Reports (`json`, `yaml`, `scores-csv`, `csv`)

See [`docs/MACHINE_READABLE_REPORT_FORMATS.md`](../docs/MACHINE_READABLE_REPORT_FORMATS.md) for complete schemas and [`examples/machine-readable-reports/`](machine-readable-reports/README.md) for validated reference outputs.

```bash
# Python primary CLI — JSON, YAML, and pure hierarchical scoring CSV
python scorecard.py --target examples/lightweight-starter --profile lite --format json
python scorecard.py --target examples/lightweight-starter --profile lite --format yaml -o report.yaml
python scorecard.py --target examples/lightweight-starter --profile lite --format scores-csv -o scores.csv
python scorecard.py --target examples/lightweight-starter --export-agent-report agent-brief.yaml

# Companion Node.js CLI — identical 15-column scores-csv & 18-column csv
node src/node/bin/agentic-scorecard.mjs --target examples/lightweight-starter --profile lite --no-llm --no-write --format yaml
node src/node/bin/agentic-scorecard.mjs --target examples/lightweight-starter --profile lite --no-llm --no-write --format scores-csv
```
