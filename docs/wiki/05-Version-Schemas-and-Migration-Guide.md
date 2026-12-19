# 05 — Version Schemas, Instruction Fingerprinting & Migration Guide

## 1. Why Version Provenance Matters

As your project matures, both the **`agentic-scorecard` framework schema** (`1.0.0 -> 1.1.0 -> 1.2.0`) and your **custom repository instructions** (`agentic-scorecard.config.json`, `AGENTS.md`, `.repo-score.json`) evolve.

Every Score Report includes a `versionMetadata` envelope:

```json
{
  "frameworkSchemaVersion": "1.2.0",
  "frameworkEngineVersion": "1.0.0",
  "rubricId": "agent-habits-comprehensive-internal",
  "rubricVersion": "1.0.0",
  "rubricFingerprint": "a1b2c3d4e5f6",
  "customConfigVersion": "1.0.0",
  "customInstructionsFingerprint": "9f8e7d6c5b4a"
}
```

When comparing two reports across time, `compareScoreReports()` automatically detects if `versionBasisChanged === true`, lists the exact `basisChangeReasons[]`, and computes an **Overlap-Normalized Score Delta (`overlapNormalizedDelta`)** across the shared disciplines that existed in both versions.

---

## 2. Backward-Compatible Schema Migration (`--migrate`)

To upgrade a legacy custom rubric pack or `agentic-scorecard.config.json` to the latest schema (`1.2.0`) while preserving all custom overrides:

```bash
node src/node/bin/agentic-scorecard.mjs --migrate path/to/custom-rubric-or-config.json
```

Programmatic migration functions (`migrateRubricPack`, `migrateOwnerConfig`) are also exported from `src/node/index.mjs`.
