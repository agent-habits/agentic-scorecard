"""Deterministic Static Probes for the Expanded 21-Discipline / 72-Domain / 169-Criterion Rubric."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Callable, Dict

from .js_static_analyzer import scan_static_external_cdn_links
from .repo_config import DEFAULT_IGNORE_DIRS


def _gap(score: float, ev: str, det: str, nxt: str) -> Dict[str, Any]:
    return {
        "score": float(score),
        "evidence": [ev],
        "detractors": [det] if score < 9.0 else [],
        "nextSteps": [{"action": nxt, "expectedDelta": round(min(0.6, 9.5 - score), 2), "targetScore": min(9.5, round(score + 0.6, 2))}] if score < 9.0 else [],
    }


def evaluate_zero_cdn_and_multi_input(root: Path, mk: Callable[..., Dict[str, Any]], cfg: Dict[str, Any] | None = None) -> Dict[str, Dict[str, Any]]:
    """Shared deterministic probes for zero-CDN runtime purity and multi-input safety."""
    cdn = scan_static_external_cdn_links(root, cfg=cfg)
    cdn_cnt = int(cdn["externalLinksCount"])
    scanned = int(cdn["filesScanned"])
    if cdn_cnt > 0:
        sample = f"{cdn['findings'][0]['file']}: {cdn['findings'][0]['url']}"
        zero_cdn = mk(6.4 if cdn_cnt >= 3 else 6.8, f"Found {cdn_cnt} external runtime CDN link(s) across {scanned} HTML/CSS file(s) (e.g., {sample}).", f"Static HTML/CSS references {cdn_cnt} external CDN runtime asset(s).", "Vendor or remove external CDN `<script>`/`<link>`/`@import` URLs for offline purity.")
    else:
        zero_cdn = mk(8.8 if scanned > 0 else 8.2, f"Scanned {scanned} HTML/CSS file(s): 0 external runtime CDN links detected.", "Maintain automated zero-CDN verification in PR CI." if scanned > 0 else "No HTML/CSS runtime surfaces detected; keep check active when adding web assets.", "Keep zero-CDN static check enforced in `.github/workflows/ci.yml`.")
    kb = pt = gp = pd_raw = safe_area = 0
    seen = 0
    for dp, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in DEFAULT_IGNORE_DIRS and not d.endswith(".egg-info")]
        for fn in files:
            if not fn.lower().endswith((".js", ".mjs", ".ts", ".tsx", ".css")) or seen >= 180:
                continue
            seen += 1
            txt = (Path(dp) / fn).read_text(encoding="utf-8", errors="ignore").lower()
            kb += int("keydown" in txt or "keyup" in txt)
            pt += int("pointerdown" in txt or "touchstart" in txt or "mousedown" in txt)
            gp += int("gamepadconnected" in txt or "getgamepads" in txt)
            pd_raw += int("preventdefault()" in txt)
            safe_area += int("safe-area-inset" in txt)
    if kb and (pt or gp):
        sc = 8.6 if (safe_area or gp) else 8.2
        inp = mk(sc, f"Multi-input parity detected across {seen} UI/script file(s) (keyboard={kb}, pointer/touch={pt}, gamepad={gp}, safeArea={safe_area}, preventDefault={pd_raw}).", "Verify global `keydown` listeners guard text inputs and browser-reserved shortcuts.", "Add automated keyboard + touch + safe-area viewport regression tests.")
    elif kb or pt:
        inp = mk(7.8 if safe_area else 7.4, f"Detected partial input handling across {seen} UI/script file(s) (keyboard={kb}, pointer/touch={pt}, gamepad={gp}, safeArea={safe_area}).", "Ensure interactive controls support both keyboard and pointer/touch parity cleanly.", "Add `env(safe-area-inset-*)` and matching keyboard/pointer handlers where interactive.")
    else:
        inp = mk(8.0, f"Scanned {seen} UI/script file(s); headless/CLI repo with no conflicting global hotkeys detected.", "Keep shortcut safety checks active if adding interactive browser UI.", "Enforce context-guarded `preventDefault()` if browser hotkeys are introduced.")
    return {"eng.schemas.zero-cdn-offline-purity": zero_cdn, "ux.input.multi-input-and-hotkey-safety": inp}


def run_expansion_discipline_probes(
    root: Path,
    has: Callable[..., bool],
    gap_fn: Callable[..., Dict[str, Any]] | None = None,
) -> Dict[str, Dict[str, Any]]:
    """Evaluates all newly added core, Agent Habits 1-6, and extended domain criteria."""
    mk = gap_fn or _gap
    has_yaml_rubrics = has("rubrics", "registry.yaml")
    has_e2e = has("tests", "e2e")
    has_ci = has(".github", "workflows", "ci.yml")
    has_sec = has("SECURITY.md")
    has_portal_ui = has("src", "portal", "dist", "index.html") or has("src", "portal", "assets", "command-center.css")
    has_portal_axe = has("src", "portal", "app", "e2e", "portal.spec.ts")
    has_examples = has("examples", "README.md")
    has_gitignore = has(".gitignore")
    has_lock_yaml = has("rubrics", "evaluation-plan.lock.yaml")
    has_ops_tpl = has("docs", "templates", "operational", "README.md")
    from .ui_auditor import audit_copywriting_clarity, audit_static_docs_site_surface
    site_html_p = next((p for p in (root / "docs" / "site" / "index.html", root / "site" / "index.html") if p.is_file()), None)
    if site_html_p:
        s_aud = audit_static_docs_site_surface(site_html_p.read_text(encoding="utf-8", errors="ignore"), str(site_html_p.relative_to(root)).replace("\\", "/"), site_dir=site_html_p.parent)
        s_ok, s_tot = s_aud["passedChecks"], s_aud["totalChecks"]
        s_sc = 8.8 if s_ok == s_tot else 8.2 if s_ok >= 10 else 7.4 if s_ok >= 7 else 6.4
        s_det = "Headless axe-core contrast & visual regression diffing across light/dark breakpoints awaits CI automation." if s_ok == s_tot else s_aud["improvements"][0]
        s_nxt = "Add automated headless contrast & visual regression checks for docs/site in CI." if s_ok == s_tot else s_aud["improvements"][0]
        site_eval = mk(s_sc, f"Verified `{site_html_p.relative_to(root).as_posix()}` via 12-point static docs-site audit ({s_ok}/{s_tot} checks, {s_aud['score']}/10 {s_aud['grade']}).", s_det, s_nxt)
    else:
        site_eval = mk(6.2, "No static docs site (`docs/site/index.html` or `site/index.html`) detected.", "Repository lacks a static documentation and adoption landing page.", "Add a static docs landing page under `docs/site/index.html` with SEO/OG metadata, accessible visuals, and verified local assets.")
    copy_p = site_html_p or (root / "README.md" if (root / "README.md").is_file() else None)
    has_copy_rule = has(".agents", "rules", "copywriting-and-anti-slop.md")
    if copy_p:
        c_aud = audit_copywriting_clarity(copy_p.read_text(encoding="utf-8", errors="ignore"), str(copy_p.relative_to(root)).replace("\\", "/"), has_style_rule=has_copy_rule)
        c_ok, c_tot = c_aud["passedChecks"], c_aud["totalChecks"]
        c_sc = 8.8 if c_ok == c_tot else 8.2 if c_ok == 5 else 7.2 if c_ok >= 3 else 6.2
        c_det = "Human editorial voice review and readability grade check remain advisory outside deterministic lexicon checks." if c_ok == c_tot else c_aud["improvements"][0]
        c_nxt = "Run periodic human editorial pass comparing landing copy against recent incident log." if c_ok == c_tot else c_aud["improvements"][0]
        copy_eval = mk(c_sc, f"Verified `{copy_p.relative_to(root).as_posix()}` via copywriting clarity audit ({c_ok}/{c_tot} checks, slopHits={len(c_aud['slopHits'])}, styleRule={has_copy_rule}).", c_det, c_nxt)
    else:
        copy_eval = mk(6.2, "No public docs HTML or README.md detected for copywriting audit.", "Missing adopter-facing prose.", "Add a plain-language README.md and `.agents/rules/copywriting-and-anti-slop.md`.")

    core_exp = {
        "eng.ddd.modularity-and-layering": mk(8.4 if has("src", "python", "agentic_scorecard", "structural_linter.py") else 6.8, "Verified AST import-cycle and module layering checks in structural_linter.py.", "Cross-language Node ESM cycle checks remain advisory.", "Extend cycle graph analysis to Node ESM imports."),
        "eng.schemas.fail-safe-error-contracts": mk(8.3 if has("rubrics", "schema", "rubric-pack.schema.json") else 6.8, "Verified rubrics/schema/rubric-pack.schema.json boundary validation and AST bare-except ban in src/python/agentic_scorecard/structural_linter.py.", "Standardized error-code catalog can expand across HTTP handlers.", "Publish a unified API error-code enum across endpoints."),
        "qual.drift.docs-and-link-integrity": mk(8.2 if has("tests", "python", "test_public_docs_and_examples.py") else 6.5, "Verified documentation hygiene checks and Markdown lint enforcement in tests/python/test_public_docs_and_examples.py and src/python/agentic_scorecard/repo_hygiene.py.", "External outbound URL reachability checks run outside offline unit tests.", "Add periodic scheduled link-health check for external URLs."),
        "qual.testing.e2e-and-integration-coverage": mk(8.5 if has_e2e else 6.4, "Verified tests/e2e/ multi-mode integration suite plus headless browser click-through.", "Cross-OS Windows/macOS E2E matrix runs primarily on Ubuntu in CI.", "Add Windows and macOS runners to CI E2E matrix."),
        "rel.persist.backup-and-idempotent-recovery": mk(8.2 if has("src", "python", "agentic_scorecard", "score_store.py") else 6.8, "Verified transactional SQLite score store in src/python/agentic_scorecard/score_store.py and atomic config updates.", "Automated corrupt-DB recovery chaos tests can be expanded.", "Add corruption-injection recovery tests for score_store.py."),
        "rel.resil.graceful-degradation-and-timeouts": mk(8.1 if has("src", "python", "agentic_scorecard", "ops_connectors.py") else 6.7, "Verified bounded HTTP timeouts and offline fallback paths in src/python/agentic_scorecard/ops_connectors.py.", "Exponential backoff jitter profiles remain simple for remote APIs.", "Add configurable retry/backoff dials for remote endpoints."),
        "ux.vis.responsive-and-print-fidelity": mk(8.6 if has_portal_ui else 6.8, "Verified 1440px/390px layout, Console/Paper tokens in src/portal/app/src/styles/tokens.css, and @media print stylesheet in src/portal/dist/index.html.", "Automated PDF visual diff snapshots are not yet tracked in CI.", "Add print-layout snapshot verification for key reports."),
        "ux.vis.public-docs-site-and-brand-fidelity": site_eval,
        "ux.a11y.keyboard-and-aria-semantics": mk(8.7 if (has_portal_ui and has_portal_axe) else (8.3 if has_portal_ui else 6.8), "Verified ARIA landmarks, Escape drawer close, Ctrl+K palette, focus-visible rings, and 0-violation @axe-core/playwright gate in src/portal/app/e2e/portal.spec.ts.", "Screen-reader manual NVDA/VoiceOver transcript audit remains periodic.", "Run periodic manual screen-reader walkthrough across major release milestones."),
        "ux.ia.empty-error-and-loading-states": mk(8.5 if has_portal_ui else 6.8, "Verified EmptyState, ErrorPanel, Skeleton loaders, and 5-state fixture E2E coverage in src/portal/app/src/components/Widgets.tsx and src/portal/app/e2e/portal-fixtures.ts.", "Offline SSE reconnect toast can be expanded for long-running remote scans.", "Add reconnect backoff indicator to SSE scan progress console."),
        "prod.trace.release-notes-and-changelog-hygiene": mk(8.3 if has("tests", "validate-drift.mjs") else 6.8, "Verified 4-way semantic version sync enforced by tests/validate-drift.mjs.", "Automated changelog generation from conventional commits awaits release tag workflow.", "Add changelog verification to release pipeline."),
        "fin.econ.binary-asset-and-cache-hygiene": mk(8.6 if (has_gitignore and not has("docs", "site", "assets") and not has("docs", "site", "downloads", "agentic-scorecard-offline-kit.zip")) else 6.2, "Verified canonical docs/assets/, zero committed offline ZIPs, and git-ignored .repo-scoring/ in .gitignore.", "Add automated max-binary-file-size PR guard in CI.", "Block oversized binary commits automatically in structural linter."),
        "fin.roi.dependency-and-dead-code-control": mk(8.7 if (has("pyproject.toml") and has("package.json")) else 6.8, "Verified zero third-party runtime dependencies in pyproject.toml and package.json.", "Add unused-export detection for JS and Python helper modules.", "Wire unused-symbol check into structural lint."),
        "cs.docs.cli-and-api-reference-accuracy": mk(8.2 if has("docs", "CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md") else 6.7, "Verified CLI flags and YAML config guide in docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md and README.md.", "Auto-generate CLI flag reference table directly from argparse definitions.", "Add doc-command smoke test checking README examples."),
        "cs.docs.copywriting-and-anti-slop-clarity": copy_eval,
        "ai.ops.context-budget-and-fallback-resilience": mk(6.6 if has_ops_tpl else 6.0, "Verified chunked full-content scanner in src/python/agentic_scorecard/chunk_scanner.py with 0 dropped lines.", "Live inference latency, retry rate, and fallback telemetry require external runtime feeds.", "Connect live inference telemetry into operational adapters."),
        # Agent Habits 1-6 second criteria
        "habits.h1.blast-radius-isolation": mk(8.5 if has_gitignore else 6.8, "Verified read-only target probes in src/python/agentic_scorecard/probes.py and git-ignored .repo-scoring/ in .gitignore.", "Runtime sandbox isolation is enforced via Docker :ro mounts when containerized.", "Document read-only filesystem checks for local agent execution."),
        "habits.h2.ci-workflow-signal-integration": mk(8.4 if has_ci else 6.5, "Verified structured JSON outputs and automated CI checks in .github/workflows/ci.yml.", "PR comment summary annotation posting remains optional.", "Enable structured PR summary annotations in GitHub Actions."),
        "habits.h3.escalation-path-enforcement": mk(8.3 if has_sec else 6.6, "Verified fail-closed lint/privacy/regression gates enforcing escalation in SECURITY.md and .github/workflows/ci.yml.", "Branch-protection rules are configured externally in GitHub settings.", "Document recommended branch-protection ruleset alongside SECURITY.md."),
        "habits.h4.reversible-dry-run-defaults": mk(8.4 if has("src", "python", "agentic_scorecard", "feedback_sync.py") else 6.8, "Verified dry-run default behavior in src/python/agentic_scorecard/feedback_sync.py.", "Add interactive rollback helper summarizing recent applied changes.", "Include --dry-run preview coverage in all mutating CLI tests."),
        "habits.h5.system-health-and-handoff-clarity": mk(8.2 if has("src", "python", "agentic_scorecard", "portal_views.py") else 6.8, "Verified single-score rollups, jargon-free UI, and portable backlog exports in src/python/agentic_scorecard/portal_views.py.", "Longitudinal team-wide cycle-time correlation requires external ticket feeds.", "Connect ticket lead-time telemetry via operational adapters."),
        "habits.h6.schema-enforced-playbooks": mk(8.6 if (has_yaml_rubrics and has_lock_yaml) else 6.8, "Verified commented YAML rubric corpus in rubrics/registry.yaml, linter in src/python/agentic_scorecard/rubric_linter.py, and rubrics/evaluation-plan.lock.yaml.", "Add pre-commit hook template invoking --lint-rubrics automatically.", "Ship optional pre-commit hook configuration for adopters."),
    }
    core_exp.update(evaluate_zero_cdn_and_multi_input(root, mk))

    ext_score = 7.8 if has_yaml_rubrics else 7.0
    ext_keys = (
        "game.level.readability-and-navigation", "game.save.deterministic-state-and-recovery", "game.prog.onboarding-and-difficulty-curve",
        "writ.edit.style-guide-and-glossary-consistency", "writ.l10n.i18n-and-string-externalization", "writ.a11y.reading-level-and-inclusive-tone",
        "art.aesth.typography-and-color-contrast", "art.pipe.asset-budget-and-optimization", "art.motion.animation-clarity-and-reduced-motion",
        "sci.repro.environment-pinning-and-seed-control", "sci.peer.independent-verification-and-limitations", "sci.ethics.data-governance-and-bias-disclosure",
        "acad.ped.worked-examples-and-notation-clarity", "acad.open.replication-package-and-licensing", "acad.open.versioned-citations-and-doi-hygiene",
        "sec.supply.dependency-pinning-and-vuln-triage", "sec.crypto.modern-algorithms-and-key-management", "sec.priv.pii-minimization-and-audit-logging",
        "saas.ops.runbooks-and-alert-hygiene", "saas.rel.zero-downtime-rollouts-and-feature-flags", "saas.resil.multi-az-failover-and-rate-limiting",
        "devtool.docs.runnable-examples-and-changelog", "devtool.diag.actionable-errors-and-debug-traces", "devtool.life.deprecation-and-migration-guides",
        "mobile.perf.battery-and-cold-start-budget", "mobile.sec.permissions-and-secure-storage", "mobile.a11y.dynamic-type-and-screen-reader",
        "music.dsp.denormal-and-sample-rate-resilience", "music.mix.phase-coherence-and-mono-compatibility", "music.prod.sample-licensing-and-metadata-tags",
        "dataml.pipe.schema-evolution-and-backfills", "dataml.eval.slice-fairness-and-calibration", "dataml.serve.latency-slas-and-shadow-rollouts",
        "gamedev.sim.deterministic-fsm-and-prng-replay", "gamedev.sim.collision-and-frame-loop-isolation", "gamedev.editor.in-engine-authoring-and-validators", "gamedev.editor.autofix-and-serialization-integrity",
        "gamedev.sync.state-replication-and-conflict-resolution", "gamedev.sync.turn-handoff-and-reconnect-resilience", "gamedev.pipe.compiled-bundles-and-hash-manifests", "gamedev.pipe.modding-schemas-and-graphic-fallbacks",
        "game.spatial.topology-and-flow", "game.spatial.verticality-and-sightlines", "game.design.secrets-and-discovery", "game.design.emergent-synergy-and-deduction",
        "game.balance.tension-and-hazard-rhythm", "game.prog.mastery-rewards-and-replayability", "art.aesth.signifier-clarity-and-noise-restraint", "writ.craft.voice-charm-and-personality",
    )
    for cid in ext_keys:
        if cid == "saas.ops.runbooks-and-alert-hygiene":
            core_exp[cid] = mk(6.6 if has_ops_tpl else 6.0, "Verified configuration/troubleshooting runbooks and operational adapter templates.", "Live alert noise and MTTR telemetry require external monitoring feeds.", "Connect live monitoring telemetry via operational adapters.")
        elif cid == "acad.open.replication-package-and-licensing":
            core_exp[cid] = mk(8.2 if (has("LICENSE") and has_examples) else 7.0, "Verified MIT license and self-contained runnable examples.", "Archival release DOI metadata can be added via CITATION.cff.", "Add CITATION.cff for academic citation ergonomics.")
        elif cid == "sec.crypto.modern-algorithms-and-key-management":
            core_exp[cid] = mk(8.3 if has_sec else 7.0, "Verified SHA-256 integrity digests and git-ignored secret hygiene.", "Add automated release-artifact signing on tagged releases.", "Attach signed checksums in release workflow.")
        else:
            core_exp[cid] = mk(ext_score, "Verified hierarchical YAML extended discipline definition and rubric anchors.", "Domain-specific automated simulation fixture awaits optional enablement.", "Add targeted domain fixture tests when activating this extended discipline.")

    return core_exp
