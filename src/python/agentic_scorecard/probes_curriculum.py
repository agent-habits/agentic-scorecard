"""Deterministic Read-Only Probes for Curriculum, Beta & Opt-In Stub Criteria.

Inspects repository paths and bounded text samples using Python standard library only
(zero subprocesses, zero network calls, zero third-party dependencies) to produce
signal-grounded evidence for CS/ML/AI deepening, rhetoric, STEM/design/legal beta,
and opt-in humanities/medicine/law/philosophy/fine-art stub criteria.
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .repo_config import DEFAULT_IGNORE_DIRS

_TEXT_EXTS = {
    ".py", ".mjs", ".js", ".ts", ".tsx", ".md", ".yaml", ".yml", ".json",
    ".toml", ".txt", ".css", ".html", ".svg", ".sql", ".lean", ".tla", ".coq",
    ".rst", ".tex", ".bib", ".xml", ".csv",
}

_SPEC = Tuple[str, str, str, str, str]

CURRICULUM_SPECS: Dict[str, _SPEC] = {
    # CS / ML / AI Deepening (6)
    "eng.cs.parser-and-boundary-grammar-safety": (
        r"(?:parser|codec|schema|validat|yaml|json|markdown)", r"\b(?:json\.loads|yaml\.safe_load|parse|schema|validate|escape|html\.escape)\b",
        "Structured parser or schema validation markers", "No explicit structured parser or boundary schema validation signals detected.",
        "Replace ad-hoc string parsing with structured parsers and add negative malformed-input tests.",
    ),
    "eng.cs.concurrency-and-resource-safety": (
        r"(?:async|worker|queue|thread|lock|pool|concurrent|daemon)", r"\b(?:asyncio|threading|Lock|Semaphore|timeout|with\s+open|finally:|AbortController)\b",
        "Concurrency, timeout, or context-manager resource safety markers", "No explicit concurrency synchronization, timeout, or resource-cleanup signals detected.",
        "Enforce explicit timeouts, context managers, and bounded concurrency on I/O and worker paths.",
    ),
    "rel.cs.distributed-consensus-and-storage-migrations": (
        r"(?:migrat|storage|store|sqlite|schema|db|database|ledger|backup|replica)", r"\b(?:migration|schema_version|idempotent|transaction|rollback|WAL|sqlite3|backup)\b",
        "Storage versioning, migration, or transaction/rollback markers", "No explicit schema-migration versioning or rollback safety signals detected.",
        "Version storage schemas explicitly and verify idempotent migrations with rollback paths.",
    ),
    "dataml.cs.training-reproducibility-and-lineage": (
        r"(?:train|model|dataset|pipeline|experiment|mlops|seed|config|lock)", r"\b(?:random_state|manual_seed|np\.random\.seed|mlflow|dvc|dataset_version|reproduc)\b",
        "ML seed, dataset-lineage, or experiment-reproducibility markers", "No explicit training seed, dataset version, or artifact lineage markers detected.",
        "Pin random seeds, dataset hashes, and model config manifests alongside training entrypoints.",
    ),
    "dataml.cs.statistical-rigor-and-interpretability": (
        r"(?:eval|metric|bench|report|notebook|analysis|stats|ablation|interpret)", r"\b(?:confidence\s+interval|p-value|baseline|ablation|shap|calibration|f1_score|auc)\b",
        "Statistical rigor, baseline, or interpretability markers", "No explicit baseline comparison, uncertainty interval, or interpretability checks detected.",
        "Report uncertainty bounds, baseline comparisons, and error slices for model evaluations.",
    ),
    "ai.cs.alignment-and-redteam-eval-harness": (
        r"(?:eval|redteam|adversarial|safety|guardrail|prompt|harness|benchmark)", r"\b(?:adversarial|red.?team|refusal|hallucination|eval_suite|safety_check|injection)\b",
        "AI evaluation, adversarial, or safety-guardrail harness markers", "No explicit AI safety evaluation or adversarial red-team test suite detected.",
        "Add repeatable adversarial prompt/safety evaluations covering injection, refusal, and grounding.",
    ),
    # Rhetoric Deepening (2)
    "writ.rhetoric.diataxis-and-argument-structure": (
        r"(?:docs/|guides/|tutorials/|reference/|explanation/|how-to|README\.md)", r"\b(?:tutorial|how-to|reference|explanation|diataxis|quickstart|prerequisites)\b",
        "Diataxis or structured technical-writing markers", "Documentation lacks clear separation between tutorials, how-to guides, reference, and explanation.",
        "Organize docs using explicit task/reference/explanation sections and clear audience signposts.",
    ),
    "acad.rhetoric.thesis-evidence-and-counterarguments": (
        r"(?:docs/|paper|adr/|thesis|research|analysis|rfc|notes|\.bib$|\.tex$)", r"\b(?:thesis|counter.?argument|limitation|trade-off|evidence|citation|references)\b",
        "Thesis, trade-off, citation, or counterargument markers", "No explicit thesis, counterargument, or limitation/trade-off sections detected in analytical docs.",
        "Add explicit claims, primary citations, alternative viewpoints, and documented limitations.",
    ),
    # Beta: Mathematics & Formal Methods (4)
    "math.formal.invariants-and-specifications": (
        r"(?:spec|invariant|contract|schema|\.tla$|\.lean$|\.coq$|assert)", r"\b(?:invariant|precondition|postcondition|requires|ensures|assert|spec)\b",
        "Invariant, precondition, or formal specification markers", "No explicit state invariants or formal contract specifications detected.",
        "Document core state invariants and enforce them via assertions or contract schemas.",
    ),
    "math.formal.proof-and-property-verification": (
        r"(?:proof|property|fuzz|hypothesis|fast-check|\.lean$|\.tla$|\.coq$|test_)", r"\b(?:hypothesis|given\(|fast-check|fc\.assert|theorem|lemma|property.?test)\b",
        "Proof or property-based verification markers", "No property-based testing or formal proof verification artifacts detected.",
        "Add property-based tests (e.g. Hypothesis/fast-check) for critical algebraic or parser invariants.",
    ),
    "math.num.numerical-stability-and-precision": (
        r"(?:math|num|calc|score|metric|solver|matrix|linalg|float)", r"\b(?:math\.isclose|allclose|epsilon|eps|Decimal|precision|condition\s+number|nan|isfinite)\b",
        "Numerical precision, tolerance, or finiteness-check markers", "No explicit floating-point tolerance, finiteness, or conditioning checks detected.",
        "Use explicit tolerances (`isclose`), `isfinite` guards, and stable formulations for numerical code.",
    ),
    "math.prob.statistical-assumptions-and-bounds": (
        r"(?:stat|prob|sample|dist|bayes|monte|ci|confidence|analysis)", r"\b(?:variance|std\s|quantile|percentile|confidence|hypothesis|distribution|normal|bootstrap)\b",
        "Probabilistic assumption or confidence-bound markers", "No explicit distributional assumptions, sample sizing, or uncertainty bounds detected.",
        "State statistical assumptions explicitly and compute intervals/bounds rather than bare point metrics.",
    ),
    # Beta: Physics & Numerical Simulation (4)
    "phys.dim.units-and-dimensional-consistency": (
        r"(?:phys|sim|unit|coord|kinemat|energy|force|constants)", r"\b(?:pint|astropy\.units|unit|si_|kelvin|joule|meter|seconds?|radian|dimension)\b",
        "Unit annotations or dimensional-consistency markers", "No explicit physical unit conventions or dimensional-consistency checks detected.",
        "Document SI units explicitly or enforce typed unit wrappers across simulation boundaries.",
    ),
    "phys.cons.conservation-and-symmetry-invariants": (
        r"(?:phys|sim|integrat|energy|momentum|invariant|symmetr)", r"\b(?:conservation|energy|momentum|symplectic|hamiltonian|drift|invariant)\b",
        "Conservation-law or symmetry invariant markers", "No explicit energy/mass/momentum conservation checks detected.",
        "Add automated regression checks tracking conservation drift across simulation timesteps.",
    ),
    "phys.num.convergence-and-error-bounds": (
        r"(?:solver|mesh|grid|ode|pde|converg|timestep|dt|sim)", r"\b(?:convergence|tolerance|rtol|atol|residual|timestep|cfl|step_size|error_bound)\b",
        "Solver convergence, residual, or step-size error-bound markers", "No explicit numerical convergence or error-bound checks detected.",
        "Verify mesh/timestep convergence and record explicit `rtol`/`atol` residual thresholds.",
    ),
    "phys.sim.reproducible-simulation-configs": (
        r"(?:sim|scenario|config|params|experiment|sweep|seed)", r"\b(?:seed|dt\s*=|timestep|scenario|config|parameter|reproduc)\b",
        "Versioned simulation configuration or seed markers", "No versioned simulation parameter manifests or deterministic seeds detected.",
        "Store simulation scenarios, solver versions, and RNG seeds in versioned config files.",
    ),
    # Beta: Graphic Design & Typography (4)
    "gfx.layout.grid-hierarchy-and-spacing": (
        r"(?:styles?|css|layout|grid|design|tokens?|component)", r"\b(?:display:\s*grid|grid-template|gap:|space-|spacing|clamp\(|container)\b",
        "Grid layout, spacing-scale, or responsive hierarchy markers", "No explicit grid system, spacing tokens, or responsive layout scale detected.",
        "Define a consistent spacing scale and responsive grid rules in shared design tokens.",
    ),
    "gfx.type.typographic-scale-and-legibility": (
        r"(?:fonts?|\.woff2?$|typography|styles?|css|tokens?)", r"\b(?:font-family|font-size|line-height|@font-face|letter-spacing|rem|type.?scale)\b",
        "Typography scale, line-height, or self-hosted font markers", "No explicit typographic scale, line-height rhythm, or font loading tokens detected.",
        "Establish semantic type tokens, readable line-height/measure, and predictable font fallbacks.",
    ),
    "gfx.color.token-systems-and-contrast": (
        r"(?:theme|palette|color|tokens?|styles?|css|brand)", r"\b(?:--bg|--text|--accent|--surface|contrast|wcag|prefers-color-scheme|color-scheme)\b",
        "Semantic color tokens or contrast/theme-mode markers", "No semantic color tokens or documented contrast/theme verification markers detected.",
        "Replace raw hex literals with semantic tokens and verify WCAG contrast across themes.",
    ),
    "gfx.asset.vector-and-print-hygiene": (
        r"(?:\.svg$|\.pdf$|\.eps$|assets/|images/|brand/|icons?/)", r"\b(?:viewBox|aria-label|preserveAspectRatio|dpi|cmyk|svg|vector)\b",
        "Vector asset hygiene (`viewBox`, semantic SVG, or print specs) markers", "No vector/print asset hygiene conventions (e.g. SVG `viewBox`, asset specs) detected.",
        "Normalize SVG `viewBox`/metadata, strip editor bloat, and document export resolutions.",
    ),
    # Beta: Legal, Licensing & Regulatory (4)
    "legal.oss.license-compatibility-and-spdx": (
        r"(?:^LICENSE|COPYING|NOTICE|SPDX|pyproject\.toml|package\.json)", r"\b(?:SPDX-License-Identifier|MIT|Apache-2\.0|BSD-|GPL-|ISC|license)\b",
        "Root license or SPDX identifier markers", "No explicit repository license or SPDX identifier metadata detected.",
        "Add a root `LICENSE` file and declare matching SPDX identifiers in package manifests.",
    ),
    "legal.oss.third-party-notices-and-sbom": (
        r"(?:NOTICE|THIRD_PARTY|sbom|cyclonedx|spdx|CREDITS|ATTRIBUTION)", r"\b(?:third.?party|cyclonedx|spdx|sbom|attribution|notice|dependencies)\b",
        "Third-party attribution notices or SBOM markers", "No third-party notice, attribution, or SBOM artifact detected.",
        "Publish `THIRD_PARTY_NOTICES.md` or automated CycloneDX/SPDX SBOM generation for releases.",
    ),
    "legal.priv.data-minimization-and-retention": (
        r"(?:privacy|retention|gdpr|policy|compliance|data[-_]map)", r"\b(?:retention|minimization|ttl|purge|erasure|delete.?after|gdpr|anonymiz)\b",
        "Data minimization, retention, or deletion-policy markers", "No explicit data-retention or minimization policy markers detected.",
        "Document collected fields, retention TTLs, and automated deletion workflows.",
    ),
    "legal.priv.consent-and-pii-handling": (
        r"(?:privacy|consent|pii|redact|sanitize|gdpr|security\.md)", r"\b(?:consent|opt[-_]?in|opt[-_]?out|redact|mask|sanitize|pii|personal\s+data)\b",
        "Consent, opt-in, or PII redaction/sanitization markers", "No explicit consent tracking or PII redaction safeguards detected.",
        "Add explicit consent gates where personal data is collected and redact PII from logs/exports.",
    ),
    # Opt-in Stubs: Literature, Medicine, Law, Philosophy, Fine Art (10)
    "lit.text.primary-source-and-edition-provenance": (
        r"(?:texts?/|editions?/|corpus/|archive/|sources?/|\.tei$|\.xml$|\.bib$)", r"\b(?:edition|translator|isbn|publication\s+year|primary\s+source|colophon|tei)\b",
        "Primary-text edition, translation, or archival provenance markers", "No primary-source edition or textual provenance metadata detected (opt-in stub).",
        "Record edition, publisher, translator, and collation source metadata for primary texts.",
    ),
    "lit.crit.theoretical-framework-and-close-reading": (
        r"(?:essays?/|criticism/|analysis/|notes/|chapters?/|manuscript)", r"\b(?:close\s+reading|framework|bibliography|citation|chapter|footnote|criticism)\b",
        "Critical framework, close-reading, or bibliography markers", "No explicit theoretical framework or structured citation notes detected (opt-in stub).",
        "Name the critical framework, cite textual passages directly, and distinguish interpretation from text.",
    ),
    "med.phi.deidentification-and-clinical-privacy": (
        r"(?:hipaa|phi|deident|clinical|patient|privacy|anonymiz)", r"\b(?:hipaa|safe\s+harbor|de-?identif|pseudonymiz|phi|non-diagnostic|not\s+medical\s+advice)\b",
        "De-identification, PHI privacy, or non-diagnostic disclaimer markers", "No clinical privacy de-identification or non-diagnostic scope disclaimer detected (opt-in stub).",
        "Add PHI de-identification checks and a clear non-diagnostic scope disclaimer before handling clinical data.",
    ),
    "med.inter.fhir-standards-and-biostatistics": (
        r"(?:fhir|hl7|dicom|icd|snomed|loinc|clinical|biostat|study)", r"\b(?:fhir|hl7|loinc|snomed|icd-?10|odds\s+ratio|confidence\s+interval|p-value)\b",
        "Clinical interoperability (FHIR/HL7) or biostatistics markers", "No clinical data schema (FHIR/HL7) or biostatistical reporting markers detected (opt-in stub).",
        "Validate clinical payloads against FHIR/HL7 profiles and report cohort/interval statistics.",
    ),
    "law.irac.structured-legal-reasoning": (
        r"(?:legal|memo|brief|irac|opinion|statute|case|policy)", r"\b(?:issue|rule|application|conclusion|irac|not\s+legal\s+advice|disclaimer)\b",
        "Structured IRAC legal reasoning or non-legal-advice disclaimer markers", "No structured IRAC reasoning or non-legal-advice disclaimer detected (opt-in stub).",
        "Structure analytical memos by Issue/Rule/Application/Conclusion and include a non-legal-advice disclaimer.",
    ),
    "law.cite.citation-rigor-and-jurisdictional-scope": (
        r"(?:legal|statute|case|jurisdiction|citations?|bluebook|regulat)", r"\b(?:jurisdiction|effective\s+date|statute|bluebook|u\.s\.c\.|c\.f\.r\.|amended|citation)\b",
        "Jurisdictional scoping or statutory/case citation markers", "No explicit jurisdictional scope, effective date, or legal citation format detected (opt-in stub).",
        "Specify governing jurisdiction, effective/as-of date, and standardized statutory/case citations.",
    ),
    "phil.arg.validity-and-counterexample-handling": (
        r"(?:philosophy|ethics|argument|essay|proof|notes|rfc|adr)", r"\b(?:premise|conclusion|counterexample|objection|rebuttal|fallacy|assumption)\b",
        "Argument premise/conclusion or counterexample markers", "No explicit premise/conclusion structure or counterexample analysis detected (opt-in stub).",
        "List core premises, distinguish valid from sound inferences, and answer strong objections.",
    ),
    "phil.ethics.value-alignment-and-impact-framing": (
        r"(?:ethics|governance|impact|alignment|charter|principles|model.?card)", r"\b(?:stakeholder|harm|fairness|autonomy|consent|accountability|ethics|values?)\b",
        "Applied ethics, stakeholder-impact, or value-alignment markers", "No explicit ethical impact framing or stakeholder-value analysis detected (opt-in stub).",
        "Document affected stakeholders, foreseeable harms, trade-offs, and accountability paths.",
    ),
    "fineart.prov.provenance-and-curatorial-context": (
        r"(?:provenance|catalog|archive|curat|gallery|collection|exhibition|metadata)", r"\b(?:provenance|artist|medium|dimensions|date|rights|credit\s+line|curatorial|collection)\b",
        "Artwork provenance, medium, rights, or curatorial-note markers", "No provenance, credit-line, or curatorial metadata detected (opt-in stub).",
        "Record creator, date, medium, dimensions, ownership provenance, and usage rights per work.",
    ),
    "fineart.arch.archival-resolution-and-preservation": (
        r"(?:archive|masters?|\.tiff?$|\.png$|\.webp$|\.svg$|color|preservation|checksum)", r"\b(?:checksum|sha256|icc|srgb|adobe\s?rgb|lossless|archival|tiff|dpi|300)\b",
        "Archival format, color-profile, or checksum-preservation markers", "No archival preservation format, color-profile, or fixity checksum markers detected (opt-in stub).",
        "Preserve lossless masters with embedded color profiles and SHA-256 fixity manifests.",
    ),
}


def _collect_paths_and_corpus(root: Path, max_files: int = 180, max_bytes_per_file: int = 8192) -> Tuple[List[str], str]:
    rel_paths: List[str] = []
    chunks: List[str] = []
    for dirpath, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in sorted(dirs) if d not in DEFAULT_IGNORE_DIRS and not d.endswith(".egg-info")]
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            rel_paths.append(str(p.relative_to(root)).replace("\\", "/"))
            if len(chunks) < max_files and p.suffix.lower() in _TEXT_EXTS:
                try:
                    chunks.append(p.read_text(encoding="utf-8", errors="ignore")[:max_bytes_per_file])
                except OSError:
                    continue
    return rel_paths, "\n".join(chunks)


def evaluate_curriculum_probes(root: Path, cfg: Dict[str, Any] | None = None) -> Dict[str, Dict[str, Any]]:
    """Evaluates all 34 curriculum, beta, and opt-in stub criteria deterministically."""
    _ = cfg
    rel_paths, corpus = _collect_paths_and_corpus(Path(root).resolve())
    path_blob = "\n".join(rel_paths)
    results: Dict[str, Dict[str, Any]] = {}
    for cid, (path_pat, text_pat, label, missing_issue, next_action) in CURRICULUM_SPECS.items():
        path_hits = [r for r in rel_paths if re.search(path_pat, r, re.IGNORECASE)]
        text_hit = bool(re.search(text_pat, corpus, re.IGNORECASE)) if text_pat else False
        has_path = bool(path_hits)
        if has_path and text_hit:
            score = 6.8 if len(path_hits) >= 2 else 6.0
            ev = [f"Found {len(path_hits)} matching file(s) (e.g. `{path_hits[0]}`) and {label.lower()}."]
            dets = [{"severity": "minor", "issue": f"Heuristic signals found for `{cid}`; deeper artifact/domain review still recommended.", "impactPoints": round(10.0 - score, 2)}]
        elif has_path or text_hit:
            score = 4.6
            hint = f"matched path `{path_hits[0]}`" if has_path else "matched text markers"
            ev = [f"Partial signal ({hint}) for {label.lower()} ({len(rel_paths)} files scanned)."]
            dets = [{"severity": "moderate", "issue": f"Partial evidence only for `{cid}`; formalize documented artifacts.", "impactPoints": round(10.0 - score, 2)}]
        else:
            score = 2.8
            ev = [f"Scanned {len(rel_paths)} file(s); no {label.lower()} detected."]
            dets = [{"severity": "major" if not path_blob else "minor", "issue": missing_issue, "impactPoints": round(10.0 - score, 2)}]
        results[cid] = {
            "score": float(score),
            "evidence": ev,
            "detractors": dets,
            "nextSteps": [{"action": next_action, "expectedDelta": round(10.0 - score, 2), "targetScore": 10.0}],
        }
    return results
