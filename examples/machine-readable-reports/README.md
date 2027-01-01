# Machine-Readable Report Examples

These sanitized reference files are generated directly from the `Agentic Scorecard` formatters using a neutral `demo-service` fixture (no local paths or private repository data).

| File | Format ID | Contents |
| :--- | :---: | :--- |
| [`sample-agent-brief.json`](sample-agent-brief.json) | `agent-json` | Coding-agent action brief (`schemaVersion: "1.0"`) with ranked actions, reasoning, evidence, and Agent Habits links |
| [`sample-agent-brief.yaml`](sample-agent-brief.yaml) | `agent-yaml` | Identical coding-agent action brief in strict 2-space LF YAML |
| [`sample-scores.csv`](sample-scores.csv) | `scores-csv` | Pure hierarchical numeric scoring data (15 RFC 4180 columns, zero prose) |
| [`sample-scorecard.csv`](sample-scorecard.csv) | `csv` | Full criterion scorecard (18 columns including recommended action & standards) |

## Regenerate Against Any Repository

```bash
python scorecard.py --target . --profile standard --format scores-csv -o scores.csv
python scorecard.py --target . --profile standard --format csv -o scorecard.csv
python scorecard.py --target . --export-agent-report agent-brief.json
python scorecard.py --target . --export-agent-report agent-brief.yaml
```

See [`docs/MACHINE_READABLE_REPORT_FORMATS.md`](../../docs/MACHINE_READABLE_REPORT_FORMATS.md) for the complete schema reference.
