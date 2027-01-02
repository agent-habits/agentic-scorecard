## Summary

<!-- Describe the single intent of this Pull Request and why it is needed. -->

## Blast Radius & Changed Behavior

<!-- State what behavior changed, which modules/configs/users are affected, and what stays untouched. -->

## Rollback Path

<!-- How can a reviewer safely revert or disable this change without opening prompt history? (e.g., `git revert <sha>`, feature toggle, config flag.) -->

## Type of Change

- [ ] Bug fix (`fix:`)
- [ ] Feature or rubric capability (`feat:`)
- [ ] Documentation, examples, or wiki improvement (`docs:`)
- [ ] Tests, verification, or CI hardening (`test:`)
- [ ] Refactoring or SRP cohesion cleanup (`refactor:`)

## Agent Habits & Governance Checklist

- [ ] **Atomic Scope**: Changes are focused, single-purpose, and respect SRP module line bounds (`<= 320` lines for `src/python/agentic_scorecard/*.py` and `src/node/core/*.mjs`, `<= 350` lines general).
- [ ] **Blind Replay Ready**: A non-author reviewer can state intent, blast radius, and rollback path from this PR and its commits alone without opening prompt history.
- [ ] **Zero Runtime Dependencies**: No third-party runtime dependencies added to `pyproject.toml` or `package.json`.
- [ ] **Secrets & Hygiene**: No `.env`, API tokens, keys, or workstation-specific local paths committed.
- [ ] **Verification Passed**:
  - [ ] `PYTHONPATH=src/python python -m agentic_scorecard --lint-structure --check`
  - [ ] `PYTHONPATH=src/python python -m agentic_scorecard --lint-rubrics --check` (required for new/expanded disciplines, stubs, and threshold changes)
  - [ ] `PYTHONPATH=src/python python -m agentic_scorecard --human-readability` (if editing Markdown rubrics)
  - [ ] `PYTHONPATH=src/python python -m unittest discover -s tests/python -v`
  - [ ] `PYTHONPATH=src/python python -m agentic_scorecard --audit-plan rubrics/evaluation-plan.lock.yaml`
  - [ ] `npm test`
  - [ ] `npm run validate:drift`

## Related Issue / Rubric Criterion

- Related Issue: #
- Rubric / Discipline Impacted:
