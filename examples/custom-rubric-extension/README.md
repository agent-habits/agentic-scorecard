# Custom Rubric & Component Extension Example

This example shows how adopters can extend `agentic-scorecard` **without modifying core framework files**:

1. **Attach a criterion inside an existing built-in Category**: `custom-rubric.md` attaches `eng.solid.srp.custom-component-boundary` inside `eng.solid.srp-and-ocp` via `- **parentCategoryId**: eng.solid.srp-and-ocp`.
2. **Add a brand-new Discipline**: `custom-rubric.md` defines `# Discipline: \`custom-compliance\`` with its own domain, category, and criterion.
3. **Register custom components & probe hooks**: `agentic-scorecard.config.json` declares `customRubricPaths` and `customComponents`, while Python (`run_all_probes(..., custom_hooks=...)`) and Node (`runAllProbes(..., customHooks)`) evaluate custom hooks deterministically.

## Try It

```bash
PYTHONPATH=src/python python -m agentic_scorecard --extensions examples/custom-rubric-extension/custom-rubric.md --lock-plan --profile comprehensive
```
