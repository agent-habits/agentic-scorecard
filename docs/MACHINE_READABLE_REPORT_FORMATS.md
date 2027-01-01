# Machine-Readable Scoring Report Formats (JSON, YAML & CSV)

> **Applies To:** Python Primary CLI (`python scorecard.py`), Companion Node.js CLI (`node src/node/bin/agentic-scorecard.mjs`), Portal API v1, MCP Server, and Governance Console Export Dialog
> **Encoding & Line Endings:** UTF-8, LF (`\n`), RFC 4180 CSV, 2-space commented YAML 1.2 subset, UTC ISO-8601 timestamps

Scoring reports are no longer limited to Markdown or HTML. Coding agents, CI pipelines, dashboards, and BI/spreadsheet workflows can consume **JSON**, **YAML**, **Pure Scoring Data CSV (`scores-csv`)**, and **Full Criterion Scorecard CSV (`csv`)** directly from stdout, files, HTTP API v1, or MCP.

---

## 1. Format Selection Matrix

| Format ID | Extension | MIME Type | Contents | Best Consumer |
| :--- | :---: | :--- | :--- | :--- |
| `agent-json` | `.json` | `application/json` | Prioritized action brief, reasoning, evidence, verification commands, Agent Habits links | Coding agents, orchestration scripts |
| `agent-yaml` | `.yaml` | `application/yaml` | Same schema as `agent-json` in compact 2-space commented YAML | Token-conscious LLM agents, human+agent review |
| `agent-md` | `.md` | `text/markdown` | Self-contained Markdown coding-agent action brief (default for `--export-agent-report`) | Prompt pasting, PR comments |
| `json` | `.json` | `application/json` | Complete scoring report or feedback dossier (`comprehensiveReport`, lint, components, telemetry) | Automation, archival storage, custom tooling |
| `yaml` | `.yaml` | `application/yaml` | Same payload as `json` in clean LF 2-space YAML | Config-style inspection, Git-friendly diffs |
| `scores-csv` | `.csv` | `text/csv` | **Pure hierarchical numeric scoring data (15 columns, zero prose)** | Spreadsheets, SQL/Pandas/BI, trend charts |
| `csv` | `.csv` | `text/csv` | Full criterion scorecard (18 columns, includes recommended action & standards) | Audit tables, remediation spreadsheets |
| `backlog-json` | `.json` | `application/json` | Horizon-capped portable sprint backlog array | Jira/Linear/GitHub Issues importers |
| `backlog-yaml` | `.yaml` | `application/yaml` | `{ repoName, items: [...] }` YAML backlog | Issue automation, human review |
| `backlog-md` | `.md` | `text/markdown` | Checklist-ready Markdown backlog | Issue bodies, sprint planning docs |
| `feedback-md` | `.md` | `text/markdown` | Full prose feedback report | Human maintainers |
| `html` | `.html` | `text/html` | Offline interactive 5-tab dashboard | Browser review |

---

## 2. Schemas & Column Contracts

### 2.1 Pure Scoring Data CSV (`scores-csv` — 15 Columns)

Designed for **pure scoring telemetry** without prose, remediation guides, or Markdown. Contains one row per hierarchy node in depth-first order (`summary`, `discipline`, `domain`, `category`, `criterion`).

```text
RepoName,Profile,Strictness,Level,ParentID,ID,Title,Weight,MinRequired,IsGatekeeper,GatekeeperPassed,Score,FutureScore,Delta,Status
```

- `Level`: `summary` | `discipline` | `domain` | `category` | `criterion`
- `ParentID`: empty for `summary`, `RepoName` for `discipline`, parent node ID for `domain`/`category`/`criterion`
- `Score`, `FutureScore`, `Delta`: 2-decimal floats on the `1.00`–`10.00` scale
- `IsGatekeeper`, `GatekeeperPassed`: `True`/`False` (Python) or `true`/`false` (Node)
- `Status`: tier (`S`/`A`/`B`/`C`/`D`) on `summary`, else `PASS` | `NEEDS_WORK` | `ACTION_REQUIRED` | `FAIL_GATE`

### 2.2 Full Criterion Scorecard CSV (`csv` — 18 Columns)

One row per evaluated criterion, combining numeric scores with remediation hints and industry standards:

```text
DisciplineID,Discipline,DomainID,Domain,CategoryID,Category,CriterionID,Criterion,Weight,MinRequired,IsGatekeeper,GatekeeperPassed,PresentScore,FutureScore,PotentialDelta,Status,RecommendedAction,IndustryStandards
```

### 2.3 Coding-Agent Action Brief (`agent-json` & `agent-yaml`)

Top-level keys (identical in JSON and YAML):

- `schemaVersion`: `"1.0"`
- `reportType`: `"coding-agent-action-brief"`
- `repoName`, `targetRepo`, `generatedAt`, `archetypes`, `runContext`
- `contextLinks`: `{ agentHabits, sevenHabits, agenticScorecardSite, agenticScorecardRepo }`
- `posture`: `{ score, projectedFutureScore, potentialGain, tier, failedGatekeepers, openFindingsCount, hiddenTrivialCount, disciplines }`
- `agentOperatingGuidance`: list of branch/atomicity/verification guardrails
- `prioritizedActions`: ranked action objects (`rank`, `priorityBand`, `actionArea`, `actionSubId`, `actionTitle`, `effortLabel`, `valueLabel`, `compoundRoiScore`, `combinedEstimatedGain`, `criteriaIds`, `hasGatekeeperGap`, `whyItMatters`, `evidence`, `affectedTargets`, `steps`, `standards`, `verification`)
- `structuralViolations`, `aiDebateHighlights`, `verificationCommands`

### 2.4 Full Feedback Dossier (`json` & `yaml`) & Direct Scoring Report

- `--feedback-report` persists the complete dossier bundle inside `.repo-scoring/reports/`:
  `<repo>-feedback-report.{json,yaml,md,html}`, `<repo>-agent-brief.{md,json,yaml}`, `<repo>-scores.csv`, `<repo>-scorecard.csv`, and `<repo>-backlog-export.{md,json}`.
- Direct scoring (`python scorecard.py --target . --profile standard --format <fmt>`) outputs the structured rollup report containing `rubricId`, `profile`, `summary`, and the full `disciplines -> domains -> categories -> criteria` tree.

---

## 3. Reproducible CLI, API & MCP Recipes

### Python Primary CLI

```bash
# Direct scoring output to stdout (clean machine-readable payload, no banner)
python scorecard.py --target . --profile standard --format json
python scorecard.py --target . --profile standard --format yaml
python scorecard.py --target . --profile standard --format scores-csv

# Write formatted output to a file (format auto-detected from extension)
python scorecard.py --target . --profile comprehensive -o scores.csv
python scorecard.py --target . --profile comprehensive --format csv -o scorecard.csv
python scorecard.py --target . --profile comprehensive -o report.yaml

# Coding-agent action brief in JSON or YAML
python scorecard.py --target . --export-agent-report AGENT_BRIEF.json
python scorecard.py --target . --export-agent-report AGENT_BRIEF.yaml
python scorecard.py --target . --export-agent-report - --agent-report-format yaml

# Portable backlog & discovery outputs in YAML/JSON
python scorecard.py --target . --export-backlog BACKLOG.yaml
python scorecard.py --target . --export-backlog BACKLOG.json
python scorecard.py --discover --target . --format yaml

# Feedback dossier streamed in YAML/JSON/CSV
python scorecard.py --target . --feedback-report --out-dir - --format yaml
```

### Companion Node.js CLI

```bash
node src/node/bin/agentic-scorecard.mjs --target . --profile lite --no-llm --no-write --format json
node src/node/bin/agentic-scorecard.mjs --target . --profile lite --no-llm --no-write --format yaml
node src/node/bin/agentic-scorecard.mjs --target . --profile lite --no-llm --no-write --format scores-csv
node src/node/bin/agentic-scorecard.mjs --target . --profile lite --no-llm --no-write -o scorecard.csv --format csv
```

### Portal API v1 & MCP Server

- HTTP API: `GET /api/v1/repos/{repo}/export?format=agent-yaml&download=1` (supports all 12 format IDs; `format=scores-csv` for pure scoring telemetry).
- Scan-run export: `GET /api/v1/scans/history/{repo}/{runId}/export?format=agent-json`.
- MCP tool: `export_repo_report` with `{"repo": "<slug>", "format": "agent-yaml"}` (supports `agent-json`, `agent-yaml`, `agent-md`, `json`, `yaml`, `csv`, `scores-csv`, `backlog-json`, `backlog-yaml`, `backlog-md`).

---

## 4. Formatting & Parsing Invariants

1. **LF Line Endings (`\n`)**: Every JSON, YAML, CSV, and Markdown report uses LF across Windows, macOS, and Linux.
2. **Safe YAML Quoting**: Any scalar containing YAML metacharacters, leading/trailing spaces, tabs, newlines, or numeric/boolean-like strings is JSON-quoted so strict YAML 1.2 parsers always round-trip accurately.
3. **Zero External Runtime Dependencies**: All serializers run purely on Python 3.9+ stdlib and Node.js 18+ built-ins.
4. **Validated Examples**: See [`examples/machine-readable-reports/`](../examples/machine-readable-reports/README.md) for runnable reference payloads.
