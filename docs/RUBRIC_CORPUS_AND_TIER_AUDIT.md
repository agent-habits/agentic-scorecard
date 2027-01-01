# 21-Discipline Rubric Corpus & Tier Experience Audit

> **Verdict:** `PASS` · **Disciplines:** `21/21` · **Total Criteria:** `179` · **Monotonic Tiers:** `True` · **Gaps:** `0` discipline / `0` criterion

---

## 1. Progressive 4-Tier Evaluation Experience (`lite` → `full-catalog`)

| Profile (`--profile`) | Disciplines | Criteria Evaluated | Intended Onboarding & Workflow Fit |
|:--- |:---: |:---: |:--- |
| **`lite`** | 9 | 10 | Rapid $0 baseline PR/prototype check (core gatekeepers only). |
| **`standard`** | 9 | 58 | Balanced sprint check across architecture, tests, and workflows. |
| **`comprehensive`** | 9 | 97 | Full 9-discipline software & Agent Habits governance audit. |
| **`full-catalog`** | 21 | 179 | All 21 core + industry disciplines (Security, SaaS, SDK, Mobile, Game, GameDev, ML, Science, etc.). |

```bash
# Quickstart progression on any local repository
python -m agentic_scorecard --target /path/to/repo --profile lite
python -m agentic_scorecard --target /path/to/repo --profile standard
python -m agentic_scorecard --target /path/to/repo --profile comprehensive
python -m agentic_scorecard --target /path/to/repo --profile full-catalog
```

---

## 2. All 21 Disciplines Coverage Matrix

| Discipline ID | Scope | Domains | Criteria | Standards & Playbook Depth | Agent Instructions |
|:--- |:---: |:---: |:---: |:---: |:---: |
| `engineering-design` | `core` | 4 | 14 | 4 std / 3 steps | Yes |
| `quality` | `core` | 4 | 11 | 4 std / 3 steps | Yes |
| `reliability` | `core` | 4 | 11 | 3 std / 3 steps | Yes |
| `user-experience` | `core` | 4 | 12 | 3 std / 3 steps | Yes |
| `product` | `core` | 3 | 8 | 3 std / 3 steps | Yes |
| `financial` | `core` | 3 | 7 | 3 std / 3 steps | Yes |
| `customer-success` | `core` | 3 | 8 | 3 std / 3 steps | Yes |
| `ai-agent-development` | `core` | 3 | 10 | 4 std / 3 steps | Yes |
| `agent-habits` | `core` | 7 | 16 | 3 std / 3 steps | Yes |
| `gameplay-mechanics` | `extended` | 3 | 12 | 4 std / 3 steps | Yes |
| `narrative-writing` | `extended` | 3 | 7 | 3 std / 3 steps | Yes |
| `artistic-audiovisual` | `extended` | 3 | 7 | 3 std / 3 steps | Yes |
| `scientific-methodology` | `extended` | 3 | 6 | 3 std / 3 steps | Yes |
| `academic-scholarship` | `extended` | 3 | 6 | 3 std / 3 steps | Yes |
| `security-compliance` | `extended` | 3 | 6 | 5 std / 3 steps | Yes |
| `saas-cloud-platform` | `extended` | 3 | 6 | 4 std / 3 steps | Yes |
| `developer-tools-sdk` | `extended` | 3 | 6 | 5 std / 3 steps | Yes |
| `mobile-client-apps` | `extended` | 3 | 6 | 5 std / 3 steps | Yes |
| `music-audio-engineering` | `extended` | 3 | 6 | 4 std / 3 steps | Yes |
| `data-ml-engineering` | `extended` | 3 | 6 | 4 std / 3 steps | Yes |
| `game-development` | `extended` | 4 | 8 | 3 std / 3 steps | Yes |
