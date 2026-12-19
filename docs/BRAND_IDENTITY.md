# Brand Identity Guide — `Agentic Scorecard`

**Product Name:** `Agentic Scorecard` (`@agent-habits/agentic-scorecard`)
**Tagline:** *Precision Rubric Governance & Posture Telemetry*
**Ecosystem:** Member of the **[Agent Habits (`agent-habits.github.io`)](https://agent-habits.github.io)** open-source family ([Agent Habits Alignment](AGENT_HABITS_ALIGNMENT.md)).

---

## 1. Brand Positioning

* **`Agentic Scorecard` is the product** — a deterministic 4-level hierarchical rubric engine, adversarial audit suite, and posture telemetry src/portal for repositories.
* **`Agent Habits` is the parent ecosystem** — surfaces as a companion ecosystem badge (`practices-agent-habits.svg` / `Agent Habits Ecosystem`), while `Agentic Scorecard` owns the primary header mark, typography, palette, and voice across its portal, 5-tab reports, CLI output, and static site.

## 2. Visual Mark

* **Emblem:** [`docs/assets/brand/agentic-scorecard-mark.svg`](assets/brand/agentic-scorecard-mark.svg) (single canonical SVG source referenced directly by README, Portal, and static docs site).
* **Anatomy:** Hexagonal precision instrument bezel housing a calibrated 4-tier gauge arc (representing Disciplines → Domains → Categories → Criteria) and an upward Signal Emerald needle.

## 3. Unified Color System (Obsidian Telemetry & Parchment Ledger)

| Token | Dark Mode (`#090b0e`) | Light Mode (`#f6f8fa`) | Role |
|:--- |:--- |:--- |:--- |
| `--bg` | `#090b0e` | `#f6f8fa` | Deep canvas background |
| `--surf` | `#0f1318` | `#ffffff` | Primary card & panel surface |
| `--elev` | `#151a22` | `#f0f3f6` | Table headers & elevated tiles |
| `--bd` | `#222933` | `#d0d7de` | Hairline 1px borders |
| `--acc` | `#2dd4bf` | `#0f766e` | **Precision Teal** — primary `Agentic Scorecard` accent |
| `--ok` | `#3fb950` | `#1a7f37` | **Signal Emerald** — PASS & healthy posture |
| `--warn` | `#d29922` | `#9a6700` | **Amber Telemetry** — advisory & early-stage dip |
| `--bad` | `#f85149` | `#cf222e` | **Crimson Gate** — failing gatekeeper / regression |

## 4. Typography & Craft Rules

* **Tabular Numerals Everywhere:** All scores, deltas, file counts, latencies, and percentages use `font-variant-numeric: tabular-nums` and crisp monospace styling (`.mono`, `.num`).
* **Zero Jargon in UI:** Keep scores simple (`Score → Target (+Δ)`), zero external CDNs, full Print-to-PDF support, and accessible `:focus-visible` contrast rings.
