# Example 3: Full Dual-Track Product & Enterprise Software Governance

> **Scope:** Full-product governance example demonstrating dual-track engineering, UX, reliability, and anti-inflation configuration.

## Dual-Track Governance Model

1. **Track A — Product, Domain Ruleset Fidelity & Human Experience (HX)**:
   * Unbroken 9-tier traceability pyramid: `Human Experience Vision → Personas → User Journeys → PRD → HLD → Component Specs → Atomic Work Items → Automated Tests → Rubric Score Delta`.
   * Adversarial calibration against commercial titans (*Figma, Foundry VTT, Inkarnate, Linear*) with strict anti-inflation rules (ADR-045).
2. **Track B — Traditional Software Engineering Quality & Reliability**:
   * **E1 (`financial` / `reliability`)**: Serialization & Storage Hygiene (`.world.json` snapshot size budget `< 750 KB`, IndexedDB quota fallback).
   * **E2 (`user-experience`)**: Accessibility (`Escape`-to-close modal discipline, `role="dialog" aria-modal="true"`).
   * **E3 (`engineering-design`)**: SOLID Multi-Shard Catalog Taxonomy (`manifest.json` + dynamic shard loading without TypeScript import edits).
   * **E4 (`financial`)**: Bundle Performance & Code Splitting (`< 325 KB` chunks, zero Vite `> 500 KB` warnings).
   * **E5 (`quality`)**: Automated Testing, Headless Permutations & Seeded Chaos E2E Specs.
   * **E6 (`reliability`)**: Strict TypeScript (`0` errors), ESLint (`--max-warnings 0`), and `0` runtime console errors.

## Run Evaluation

```bash
node src/node/bin/agentic-scorecard.mjs --target /path/to/your-app-repo --profile comprehensive --no-write
```
