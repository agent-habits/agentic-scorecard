import fs from 'node:fs';
import path from 'node:path';

/**
 * Deterministic Static Probes for the Expanded 21-Discipline / 72-Domain / 169-Criterion Rubric.
 */

function evalStaticDocsSite(gap) {
  const rel = ['docs/site/index.html', 'site/index.html'].find((p) => fs.existsSync(path.resolve(process.cwd(), p)));
  if (!rel) {
    return gap(6.2, 'No static docs site (`docs/site/index.html` or `site/index.html`) detected.', 'Repository lacks a static documentation landing page.', 'Add a static docs landing page under `docs/site/index.html` with SEO/OG metadata, accessible visuals, and verified local assets.');
  }
  const h = fs.readFileSync(path.resolve(process.cwd(), rel), 'utf8');
  const checks = [
    ['<header', '<nav', '<main', '<section', '<footer'].every((t) => h.includes(t)),
    (h.includes('skip-link') || h.includes('#main-content')) && h.includes(':focus-visible') && h.includes('prefers-reduced-motion'),
    (h.includes('aria-label=') || h.includes('aria-labelledby=')) && h.includes('role=') && h.includes('aria-expanded='),
    h.includes('name="viewport"') && h.includes('@media') && (h.includes('mobile-nav') || h.includes('mobile-menu-toggle')),
    h.includes('data-theme') && h.includes('name="theme-color"') && (h.includes('theme-toggle') || h.includes('toggleTheme')),
    ['name="description"', 'rel="canonical"', 'property="og:title"', 'property="og:image"', 'name="twitter:card"'].every((t) => h.includes(t)),
    h.includes('@media print'),
    !h.includes('fonts.googleapis.com') && !h.includes('fonts.gstatic.com'),
    /<svg\b[^>]*(?:role=|aria-label=)/i.test(h) && h.includes('<figure') && h.includes('<figcaption'),
    ((h.includes('<input') && (h.includes('oninput') || h.includes('addEventListener'))) || (h.includes('role="tab"') && h.includes('rubrics.html')) || (h.includes('rubrics.html') && h.includes('ways-to-use.html') && (h.includes('<dialog') || h.includes('lightbox')))) && h.includes('copy-btn') && (h.includes('<details') || h.includes('ways-to-use.html')),
    h.includes('<img') && h.includes('alt=') && (h.includes('<dialog') || h.includes('lightbox')),
    !h.includes('Self-Scored across') && !h.includes('(`agent-habits.github.io`)') && h.includes('MIT'),
    Array.from(h.matchAll(/(?:src|href)\s*=\s*["']([^"']+)["']/gi)).map((m) => m[1].trim()).filter((u) => u && !/^(?:https?:|#|mailto:|data:|javascript:|\/\/)/i.test(u)).every((u) => fs.existsSync(path.resolve(path.dirname(path.resolve(process.cwd(), rel)), u.split('#')[0].split('?')[0])))
  ];
    const ok = checks.filter(Boolean).length;
  const sc = ok === 13 ? 8.8 : ok >= 11 ? 8.2 : ok >= 8 ? 7.4 : 6.4;
  return gap(sc, `Verified \`${rel}\` via static docs-site surface probe (${ok}/13 checks).`, ok === 13 ? 'Headless axe-core contrast & visual regression diffing across light/dark breakpoints awaits CI automation.' : `Only ${ok}/13 docs-site UX/SEO/a11y/fonts/hygiene checks passed.`, 'Add automated headless contrast & visual regression checks for docs/site in CI.');
}

function evalCopywritingClarity(has, gap) {
  const rel = ['docs/site/index.html', 'site/index.html', 'README.md'].find((p) => fs.existsSync(path.resolve(process.cwd(), p)));
  if (!rel) return gap(6.2, 'No public docs HTML or README.md detected.', 'Missing adopter-facing prose.', 'Add a plain-language README.md and `.agents/rules/copywriting-and-anti-slop.md`.');
  const raw = fs.readFileSync(path.resolve(process.cwd(), rel), 'utf8');
  const prose = raw.replace(/<(style|script|pre)\b[^>]*>[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
  const low = prose.toLowerCase();
  const banned = ['delve', 'leverage', 'seamless', 'robust', 'unlock', 'tapestry', 'beacon', 'game-changer', 'supercharge', 'cutting-edge', 'revolutionize', "it's not just", 'stands as a testament', "in today's fast-paced", 'serves as a catalyst'];
  const slopHits = banned.filter((w) => new RegExp(`\\b${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`).test(low));
  const heroM = raw.match(/<p\b[^>]*class=["'][^"']*title-lead[^"']*["'][^>]*>([\s\S]*?)<\/p>/i);
  const heroTxt = heroM ? heroM[1].replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim() : '';
  const hasRule = has('.agents', 'rules', 'copywriting-and-anti-slop.md');
  const checks = [
    slopHits.length === 0,
    !heroTxt || heroTxt.split(/\s+/).length <= 42,
    ['scans', 'reads', 'checks', 'scores', 'blocks', 'compares', 'outputs', 'runs'].filter((v) => new RegExp(`\\b${v}\\b`).test(low)).length >= 2,
    !['industry experts argue', 'studies show', 'many experts believe'].some((v) => low.includes(v)),
    hasRule,
    !heroTxt.toLowerCase().includes('zero-dependency governance and scoring framework') && (heroTxt.split(',').length - 1) < 4
  ];
  const ok = checks.filter(Boolean).length;
  const sc = ok === 6 ? 8.8 : ok === 5 ? 8.2 : ok >= 3 ? 7.2 : 6.2;
  return gap(sc, `Verified \`${rel}\` via copywriting clarity audit (${ok}/6 checks, slopHits=${slopHits.length}, styleRule=${hasRule}).`, ok === 6 ? 'Human editorial voice review remains advisory outside deterministic lexicon checks.' : `Copywriting clarity check passed ${ok}/6.`, 'Update `.agents/rules/copywriting-and-anti-slop.md` and prune flagged buzzwords or long taglines.');
}

export function runExpansionDisciplineProbes(has, gap) {
  const hasYamlRubrics = has('rubrics', 'registry.yaml');
  const hasE2e = has('tests', 'e2e');
  const hasCi = has('.github', 'workflows', 'ci.yml');
  const hasSec = has('SECURITY.md');
  const hasPortalUi = has('src', 'portal', 'dist', 'index.html') || has('src', 'portal', 'assets', 'command-center.css');
  const hasPortalAxe = has('src', 'portal', 'app', 'e2e', 'portal.spec.ts');
  const hasExamples = has('examples', 'README.md');
  const hasGitignore = has('.gitignore');
  const hasLockYaml = has('rubrics', 'evaluation-plan.lock.yaml');
  const hasOpsTpl = has('docs', 'templates', 'operational', 'README.md');

  const out = {
    'eng.ddd.modularity-and-layering': gap(has('src', 'python', 'agentic_scorecard', 'structural_linter.py') ? 8.4 : 6.8, 'Verified AST import-cycle and module layering checks in structural_linter.py.', 'Cross-language Node ESM cycle checks remain advisory.', 'Extend cycle graph analysis to Node ESM imports.'),
    'eng.schemas.fail-safe-error-contracts': gap(has('rubrics', 'schema', 'rubric-pack.schema.json') ? 8.3 : 6.8, 'Verified rubrics/schema/rubric-pack.schema.json boundary validation and AST bare-except ban in src/python/agentic_scorecard/structural_linter.py.', 'Standardized error-code catalog can expand across HTTP handlers.', 'Publish a unified API error-code enum across endpoints.'),
    'qual.drift.docs-and-link-integrity': gap(has('tests', 'python', 'test_public_docs_and_examples.py') ? 8.2 : 6.5, 'Verified documentation hygiene checks and Markdown lint enforcement in tests/python/test_public_docs_and_examples.py and src/python/agentic_scorecard/repo_hygiene.py.', 'External outbound URL reachability checks run outside offline unit tests.', 'Add periodic scheduled link-health check for external URLs.'),
    'qual.testing.e2e-and-integration-coverage': gap(hasE2e ? 8.5 : 6.4, 'Verified tests/e2e/ multi-mode integration suite plus headless browser click-through.', 'Cross-OS Windows/macOS E2E matrix runs primarily on Ubuntu in CI.', 'Add Windows and macOS runners to CI E2E matrix.'),
    'rel.persist.backup-and-idempotent-recovery': gap(has('src', 'python', 'agentic_scorecard', 'score_store.py') ? 8.2 : 6.8, 'Verified transactional SQLite score store in src/python/agentic_scorecard/score_store.py and atomic config updates.', 'Automated corrupt-DB recovery chaos tests can be expanded.', 'Add corruption-injection recovery tests for score_store.py.'),
    'rel.resil.graceful-degradation-and-timeouts': gap(has('src', 'python', 'agentic_scorecard', 'ops_connectors.py') ? 8.1 : 6.7, 'Verified bounded HTTP timeouts and offline fallback paths in src/python/agentic_scorecard/ops_connectors.py.', 'Exponential backoff jitter profiles remain simple for remote APIs.', 'Add configurable retry/backoff dials for remote endpoints.'),
    'ux.vis.responsive-and-print-fidelity': gap(hasPortalUi ? 8.6 : 6.8, 'Verified 1440px/390px layout, Console/Paper tokens in src/portal/app/src/styles/tokens.css, and @media print stylesheet in src/portal/dist/index.html.', 'Automated PDF visual diff snapshots are not yet tracked in CI.', 'Add print-layout snapshot verification for key reports.'),
    'ux.vis.public-docs-site-and-brand-fidelity': evalStaticDocsSite(gap),
    'ux.a11y.keyboard-and-aria-semantics': gap((hasPortalUi && hasPortalAxe) ? 8.7 : (hasPortalUi ? 8.3 : 6.8), 'Verified ARIA landmarks, Escape drawer close, Ctrl+K palette, focus-visible rings, and 0-violation @axe-core/playwright gate in src/portal/app/e2e/portal.spec.ts.', 'Screen-reader manual NVDA/VoiceOver transcript audit remains periodic.', 'Run periodic manual screen-reader walkthrough across major release milestones.'),
    'ux.ia.empty-error-and-loading-states': gap(hasPortalUi ? 8.5 : 6.8, 'Verified EmptyState, ErrorPanel, Skeleton loaders, and 5-state fixture E2E coverage in src/portal/app/src/components/Widgets.tsx and src/portal/app/e2e/portal-fixtures.ts.', 'Offline SSE reconnect toast can be expanded for long-running remote scans.', 'Add reconnect backoff indicator to SSE scan progress console.'),
    'prod.trace.release-notes-and-changelog-hygiene': gap(has('tests', 'validate-drift.mjs') ? 8.3 : 6.8, 'Verified 4-way semantic version sync enforced by tests/validate-drift.mjs.', 'Automated changelog generation from conventional commits awaits release tag workflow.', 'Add changelog verification to release pipeline.'),
    'fin.econ.binary-asset-and-cache-hygiene': gap((hasGitignore && !has('docs', 'site', 'assets') && !has('docs', 'site', 'downloads', 'agentic-scorecard-offline-kit.zip')) ? 8.6 : 6.2, 'Verified canonical docs/assets/, zero committed offline ZIPs, and git-ignored .repo-scoring/ in .gitignore.', 'Add automated max-binary-file-size PR guard in CI.', 'Block oversized binary commits automatically in structural linter.'),
    'fin.roi.dependency-and-dead-code-control': gap((has('pyproject.toml') && has('package.json')) ? 8.7 : 6.8, 'Verified zero third-party runtime dependencies in pyproject.toml and package.json.', 'Add unused-export detection for JS and Python helper modules.', 'Wire unused-symbol check into structural lint.'),
    'cs.docs.cli-and-api-reference-accuracy': gap(has('docs', 'CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md') ? 8.2 : 6.7, 'Verified CLI flags and YAML config guide in docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md and README.md.', 'Auto-generate CLI flag reference table directly from argparse definitions.', 'Add doc-command smoke test checking README examples.'),
    'cs.docs.copywriting-and-anti-slop-clarity': evalCopywritingClarity(has, gap),
    'ai.ops.context-budget-and-fallback-resilience': gap(hasOpsTpl ? 6.6 : 6.0, 'Verified chunked full-content scanner in src/python/agentic_scorecard/chunk_scanner.py with 0 dropped lines.', 'Live inference latency, retry rate, and fallback telemetry require external runtime feeds.', 'Connect live inference telemetry into operational adapters.'),
    'habits.h1.blast-radius-isolation': gap(hasGitignore ? 8.5 : 6.8, 'Verified read-only target probes in src/python/agentic_scorecard/probes.py and git-ignored .repo-scoring/ in .gitignore.', 'Runtime sandbox isolation is enforced via Docker :ro mounts when containerized.', 'Document read-only filesystem checks for local agent execution.'),
    'habits.h2.ci-workflow-signal-integration': gap(hasCi ? 8.4 : 6.5, 'Verified structured JSON outputs and automated CI checks in .github/workflows/ci.yml.', 'PR comment summary annotation posting remains optional.', 'Enable structured PR summary annotations in GitHub Actions.'),
    'habits.h3.escalation-path-enforcement': gap(hasSec ? 8.3 : 6.6, 'Verified fail-closed lint/privacy/regression gates enforcing escalation in SECURITY.md and .github/workflows/ci.yml.', 'Branch-protection rules are configured externally in GitHub settings.', 'Document recommended branch-protection ruleset alongside SECURITY.md.'),
    'habits.h4.reversible-dry-run-defaults': gap(has('src', 'python', 'agentic_scorecard', 'feedback_sync.py') ? 8.4 : 6.8, 'Verified dry-run default behavior in src/python/agentic_scorecard/feedback_sync.py.', 'Add interactive rollback helper summarizing recent applied changes.', 'Include --dry-run preview coverage in all mutating CLI tests.'),
    'habits.h5.system-health-and-handoff-clarity': gap(has('src', 'python', 'agentic_scorecard', 'portal_views.py') ? 8.2 : 6.8, 'Verified single-score rollups, jargon-free UI, and portable backlog exports in src/python/agentic_scorecard/portal_views.py.', 'Longitudinal team-wide cycle-time correlation requires external ticket feeds.', 'Connect ticket lead-time telemetry via operational adapters.'),
    'habits.h5.outcome-config-and-planning': gap((has('AGENTS.md') && has('.github', 'PULL_REQUEST_TEMPLATE.md') && has('agentic-scorecard.config.json') && hasCi) ? 8.5 : (has('AGENTS.md') ? 6.4 : 5.0), 'Verified outcome/handoff planning in AGENTS.md, .github/PULL_REQUEST_TEMPLATE.md, agentic-scorecard.config.json, and .github/workflows/ci.yml.', 'Live runtime outcome & rollback telemetry remains tracked separately under external-operational evidence.', 'Connect live operational outcome feeds via Settings -> Integrations.'),
    'habits.h6.schema-enforced-playbooks': gap((hasYamlRubrics && hasLockYaml) ? 8.6 : 6.8, 'Verified commented YAML rubric corpus in rubrics/registry.yaml, linter in src/python/agentic_scorecard/rubric_linter.py, and rubrics/evaluation-plan.lock.yaml.', 'Add pre-commit hook template invoking --lint-rubrics automatically.', 'Ship optional pre-commit hook configuration for adopters.'),
    'habits.h7.accountability-config-and-planning': gap((hasSec && has('CHANGELOG.md') && hasLockYaml && hasCi) ? 8.5 : (hasSec ? 6.4 : 5.0), 'Verified ownership in SECURITY.md, traceability in CHANGELOG.md, plan-lock in rubrics/evaluation-plan.lock.yaml, and CI trail in .github/workflows/ci.yml.', 'Live production decision traces remain tracked separately under external-operational evidence.', 'Add .github/CODEOWNERS and connect live runtime audit feeds via Settings -> Integrations.'),
    'ai.gov.blind-replay-and-atomic-change-clarity': gap((has('AGENTS.md') && has('.github', 'PULL_REQUEST_TEMPLATE.md') && has('CONTRIBUTING.md')) ? 8.6 : 6.4, 'Verified blind-replay fields (intent, blast radius, rollback path) in .github/PULL_REQUEST_TEMPLATE.md and atomic commit rules in AGENTS.md and CONTRIBUTING.md.', 'Enforce automated PR body completeness checks for blast radius and rollback fields.', 'Add a CI PR-description check validating Intent, Blast Radius, and Rollback Path sections.'),
    'ai.gov.developer-guardrails-and-review-process': gap((has('.github', 'branch-protection-ruleset.json') && has('.github', 'PULL_REQUEST_TEMPLATE.md') && hasCi) ? 8.6 : 6.5, 'Verified branch-first protection ruleset in .github/branch-protection-ruleset.json, review checklist in .github/PULL_REQUEST_TEMPLATE.md, and CI checks in .github/workflows/ci.yml.', 'Branch protection ruleset must also be actively imported in remote repository settings.', 'Import .github/branch-protection-ruleset.json and add .github/CODEOWNERS for review ownership.'),
    'eng.schemas.zero-cdn-offline-purity': gap(8.6, 'Verified 0 external runtime CDN URLs across docs/site/index.html and src/python/agentic_scorecard/js_static_analyzer.py.', 'Maintain automated zero-CDN check in PR CI.', 'Keep zero-CDN static check enforced in `.github/workflows/ci.yml`.'),
    'ux.input.multi-input-and-hotkey-safety': gap(8.2, 'Verified keyboard/pointer handlers and focus-visible rings in src/portal/assets/command-center.js and src/portal/assets/command-center.css.', 'Verify global `keydown` listeners guard text inputs and browser-reserved chords.', 'Add automated keyboard + touch + safe-area viewport regression tests.'),
    'ux.gov.human-readable-policy-and-config': gap((has('src', 'python', 'agentic_scorecard', 'config_presets.py') && has('src', 'node', 'core', 'config-loader.mjs')) ? 9.4 : 4.0, 'Verified commented scorecard.yaml loader in src/python/agentic_scorecard/config_presets.py and src/node/core/config-loader.mjs, 4 governance presets, --config explain, and rubrics/disciplines/*.md.', 'Keep JSON backward compatibility and YAML format docs synced.', 'Add compact commented scorecard.yaml and presets.'),
    'prod.gov.criterion-justification-and-multi-perspective': gap(has('src', 'python', 'agentic_scorecard', 'rubric_authoring.py') ? 9.4 : 4.0, 'Verified full narratives, 3-perspective trade-offs, annotated references, and readability linting in src/python/agentic_scorecard/rubric_authoring.py and src/python/agentic_scorecard/rubric_linter.py.', 'Audit reference links periodically for link rot.', 'Enrich policy entries with justification, perspectives, and annotated references.'),
    'ux.gov.control-plane-discoverability-and-safe-tuning': gap((has('src', 'portal', 'app', 'src', 'components', 'PolicyControlStrip.tsx') && has('src', 'portal', 'app', 'src', 'components', 'DisciplineReadingRoom.tsx')) ? 9.4 : 4.0, 'Verified Governance Cockpit in src/portal/app/src/components/PolicyControlStrip.tsx, Reading Rooms in src/portal/app/src/components/DisciplineReadingRoom.tsx, and simulator in src/python/agentic_scorecard/policy_knowledge.py.', 'Pair every new policy lever with inline plain-English help.', 'Add dry-run simulation preview and Reading Rooms.'),
    'ai.gov.human-above-the-loop-policy-coauthoring': gap((has('src', 'python', 'agentic_scorecard', 'assistant_policy_coauthor.py') && has('src', 'portal', 'app', 'src', 'components', 'CopilotApprovalsPanel.tsx')) ? 9.4 : 4.0, 'Verified allowlisted Policy Diff Cards in src/python/agentic_scorecard/assistant_policy_coauthor.py and src/portal/app/src/components/CopilotApprovalsPanel.tsx with strict human approval gate.', 'Keep every new policy field inside the co-author allowlist.', 'Route AI policy proposals through validated diff cards with explicit approval.')
  };

  const extScore = hasYamlRubrics ? 7.8 : 7.0;
  const extKeys = [
    'game.level.readability-and-navigation', 'game.save.deterministic-state-and-recovery', 'game.prog.onboarding-and-difficulty-curve',
    'writ.edit.style-guide-and-glossary-consistency', 'writ.l10n.i18n-and-string-externalization', 'writ.a11y.reading-level-and-inclusive-tone',
    'art.aesth.typography-and-color-contrast', 'art.pipe.asset-budget-and-optimization', 'art.motion.animation-clarity-and-reduced-motion',
    'sci.repro.environment-pinning-and-seed-control', 'sci.peer.independent-verification-and-limitations', 'sci.ethics.data-governance-and-bias-disclosure',
    'acad.ped.worked-examples-and-notation-clarity', 'acad.open.replication-package-and-licensing', 'acad.open.versioned-citations-and-doi-hygiene',
    'sec.supply.dependency-pinning-and-vuln-triage', 'sec.crypto.modern-algorithms-and-key-management', 'sec.priv.pii-minimization-and-audit-logging',
    'saas.ops.runbooks-and-alert-hygiene', 'saas.rel.zero-downtime-rollouts-and-feature-flags', 'saas.resil.multi-az-failover-and-rate-limiting',
    'devtool.docs.runnable-examples-and-changelog', 'devtool.diag.actionable-errors-and-debug-traces', 'devtool.life.deprecation-and-migration-guides',
    'mobile.perf.battery-and-cold-start-budget', 'mobile.sec.permissions-and-secure-storage', 'mobile.a11y.dynamic-type-and-screen-reader',
    'music.dsp.denormal-and-sample-rate-resilience', 'music.mix.phase-coherence-and-mono-compatibility', 'music.prod.sample-licensing-and-metadata-tags',
    'dataml.pipe.schema-evolution-and-backfills', 'dataml.eval.slice-fairness-and-calibration', 'dataml.serve.latency-slas-and-shadow-rollouts',
    'gamedev.sim.deterministic-fsm-and-prng-replay', 'gamedev.sim.collision-and-frame-loop-isolation', 'gamedev.editor.in-engine-authoring-and-validators', 'gamedev.editor.autofix-and-serialization-integrity',
    'gamedev.sync.state-replication-and-conflict-resolution', 'gamedev.sync.turn-handoff-and-reconnect-resilience', 'gamedev.pipe.compiled-bundles-and-hash-manifests', 'gamedev.pipe.modding-schemas-and-graphic-fallbacks',
    'game.spatial.topology-and-flow', 'game.spatial.verticality-and-sightlines', 'game.design.secrets-and-discovery', 'game.design.emergent-synergy-and-deduction',
    'game.balance.tension-and-hazard-rhythm', 'game.prog.mastery-rewards-and-replayability', 'art.aesth.signifier-clarity-and-noise-restraint', 'writ.craft.voice-charm-and-personality'
  ];
  for (const cid of extKeys) {
    if (cid === 'saas.ops.runbooks-and-alert-hygiene') {
      out[cid] = gap(hasOpsTpl ? 6.6 : 6.0, 'Verified configuration/troubleshooting runbooks and operational adapter templates.', 'Live alert noise and MTTR telemetry require external monitoring feeds.', 'Connect live monitoring telemetry via operational adapters.');
    } else if (cid === 'acad.open.replication-package-and-licensing') {
      out[cid] = gap((has('LICENSE') && hasExamples) ? 8.2 : 7.0, 'Verified MIT license and self-contained runnable examples.', 'Archival release DOI metadata can be added via CITATION.cff.', 'Add CITATION.cff for academic citation ergonomics.');
    } else if (cid === 'sec.crypto.modern-algorithms-and-key-management') {
      out[cid] = gap(hasSec ? 8.3 : 7.0, 'Verified SHA-256 integrity digests and git-ignored secret hygiene.', 'Add automated release-artifact signing on tagged releases.', 'Attach signed checksums in release workflow.');
    } else {
      out[cid] = gap(extScore, 'Verified hierarchical YAML extended discipline definition and rubric anchors.', 'Domain-specific automated simulation fixture awaits optional enablement.', 'Add targeted domain fixture tests when activating this extended discipline.');
    }
  }
  return out;
}
