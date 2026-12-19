# 03 — Four Scoring Routines, Ticket Intent & Multi-Dimensional Collateral Protection

## 1. The Four Canonical Routines (`--mode`)

| Routine Mode | CLI Flag | Purpose |
|:--- |:--- |:--- |
| **Point-in-Time (`once`)** | `--mode once` | Immediate baseline scorecard, maturity level, detractors, and SDLC-prioritized next steps. |
| **Periodic Cadence (`periodic`)** | `--mode periodic --cadence daily\|weekly\|release` | Appends snapshots to `reports/*.history.json` and computes longitudinal velocity and drift. |
| **PR Diff Gate (`pr-diff`)** | `--mode pr-diff --check` | Compares candidate changes against baseline and blocks PRs (`PR_BLOCKED`) that degrade scores. |
| **Ticket Intent (`ticket-intent`)** | `--mode ticket-intent --ticket-file <json>` | Verifies a PR fulfilled its originating ticket brief (*what* + *how*) with zero collateral damage. |

---

## 2. Multi-Dimensional Collateral Impact Protection

When an engineer or agent works on a feature ticket targeting `product` or `gameplay-mechanics`, `analyzeMultiDimensionalCollateralImpact()` simultaneously monitors all **Orthogonal Watchdog Disciplines** (`security`, `reliability`, `engineering-design`, `quality`, `financial`). If adding a feature introduces a security flaw or an oversized 900-line file, `COLLATERAL_DAMAGE_DETECTED` blocks the submission before merge.
