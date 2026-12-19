# SRE Observability, Latency Telemetry & Repository Coverage Report

> **Telemetry Scope:** Phase Latency, Coverage Breakdown & Throughput Metrics (`src/python/agentic_scorecard/sre_observability.py`)
> **Profile Evaluated:** `comprehensive` | **Composite Score:** **8.45 / 10.00** (57 criteria, 15 active MVP detractors)

---

## 1. Why Was It So Fast? (Execution Architecture)

> Static Gear ran 100% in-memory using Python 3 stdlib (os.walk + ast.parse + json.loads) across 392 files (6647.4 KB) with 0 subprocess spawns and 0 network/LLM round-trips (avg 6.577 ms/file, 152.0 files/sec).

| Pipeline Phase | Wall-Clock Latency |
|:--- |:---: |
| **1. File Discovery & Coverage Inventory (`os.walk`)** | `143.87 ms` |
| **2. 57 Deterministic Repository Probes** | `969.94 ms` |
| **3. Static Code Analyzer Outcomes** | `2.3 ms` |
| **4. Python AST (`ast.parse`), Line-Bound & JSON Lint** | `1423.13 ms` |
| **5. 4-Level Rollup, Adversarial Audit & Prioritization** | `38.88 ms` |
| **Total End-to-End Pipeline Latency** | **`2578.12 ms`** |

* **Per-File Throughput**: **`6.577 ms / file`** (`152.0 files / sec` across `6647.41 KB`, peak traced memory: `5781.06 KB`).
* *(Note: When `--llm-live` is enabled for semantic AI Chair review, latency shifts from milliseconds to ~`2–15 seconds` depending on the local or remote model endpoint and batch count.)*

---

## 2. Repository Coverage Breakdown (`96.08%` — `392 / 408` Files)

| Directory | Files Evaluated / Total | Coverage | Size Scanned |
|:--- |:---: |:---: |:---: |
| `private` | 132 / 132 | **100.0%** | 470.4 KB |
| `src` | 95 / 95 | **100.0%** | 998.7 KB |
| `docs` | 52 / 64 | **81.2%** | 2391.3 KB |
| `tests` | 45 / 45 | **100.0%** | 214.9 KB |
| `rubrics` | 28 / 28 | **100.0%** | 2490.3 KB |
| `(root)` | 14 / 16 | **87.5%** | 40.6 KB |
| `examples` | 11 / 11 | **100.0%** | 16.4 KB |
| `.github` | 8 / 8 | **100.0%** | 9.0 KB |
| `docker` | 4 / 6 | **66.7%** | 7.6 KB |
| `.agents` | 3 / 3 | **100.0%** | 8.3 KB |
