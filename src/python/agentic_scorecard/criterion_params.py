"""Explainable & Configurable Criterion Parameters ("Magic Numbers" Catalog & Resolver).

Gives every numeric threshold across all 179 criteria:
  - A clear human label, default value, unit, and safe `[min, max, step]` bounds.
  - A plain-English `rationale` explaining WHY that default number was chosen and
    when an org or repo should raise or lower it.
  - Safe deep-merge override resolution across: default -> org -> group -> repo.
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional, Tuple

_ParamSpec = Dict[str, Any]

PARAM_CATALOG: Dict[str, List[_ParamSpec]] = {
    "eng.solid.srp.file-cohesion": [
        {
            "key": "idealFileLines", "label": "Ideal max lines per file", "default": 500, "unit": "lines",
            "min": 100, "max": 2500, "step": 50,
            "rationale": "Files around 300–500 lines fit comfortably in one human code review and focused AI context window without diluting attention. Ultra-strict zero-bloat core engines (like this framework's own engine) often choose 320–350; UI or schema-heavy repos often raise this to 600–800.",
        },
        {
            "key": "hardCeilingLines", "label": "Hard file line ceiling", "default": 1000, "unit": "lines",
            "min": 300, "max": 5000, "step": 100,
            "rationale": "Beyond ~1,000 lines, files typically blend unrelated concerns, trigger more merge conflicts, and raise edit error rates for both humans and coding agents. Tune higher for generated/monorepo files or lower (e.g. 600) for strict microservices.",
        },
        {
            "key": "maxCyclomaticComplexity", "label": "Max function cyclomatic complexity", "default": 20, "unit": "branches",
            "min": 5, "max": 60, "step": 1,
            "rationale": "Based on McCabe/NIST complexity guidance: above ~15–20 independent branch paths, a single function becomes hard to reason about and test thoroughly. Raise slightly for parser/state-machine modules or tighten to 10–12 for critical business logic.",
        },
    ],
    "eng.solid.minimal-footprint-and-parsimony": [
        {
            "key": "targetMedianFileLines", "label": "Target median file length", "default": 180, "unit": "lines",
            "min": 60, "max": 600, "step": 10,
            "rationale": "A median under ~180 lines indicates most modules are concise, single-purpose helpers rather than sprawling god-files. Adjust upward for typed data/API definitions.",
        },
        {
            "key": "maxRuntimeDependencies", "label": "Preferred max runtime dependencies", "default": 8, "unit": "pkgs",
            "min": 0, "max": 100, "step": 1,
            "rationale": "Every runtime dependency adds supply-chain, upgrade, and bundle-size cost. Set to 0 for zero-dependency libraries/CLIs or higher (e.g. 20–40) for full-stack web apps.",
        },
        {
            "key": "maxMedianCommitFiles", "label": "Target median files per commit", "default": 8, "unit": "files",
            "min": 2, "max": 50, "step": 1,
            "rationale": "Google Small-CL research shows reviews stay accurate when typical changes touch under ~8–10 files. Raise for monorepos with frequent cross-package codemods.",
        },
        {
            "key": "maxMedianCommitLoc", "label": "Target median changed lines per commit", "default": 450, "unit": "lines",
            "min": 50, "max": 2500, "step": 50,
            "rationale": "Reviewer defect detection drops sharply past ~400–500 changed lines per commit/PR. Adjust upward when generated lockfiles or snapshots are routinely bundled.",
        },
    ],
    "ai.gov.blind-replay-and-atomic-change-clarity": [
        {
            "key": "maxMedianCommitFiles", "label": "Atomic commit max median files", "default": 12, "unit": "files",
            "min": 3, "max": 50, "step": 1,
            "rationale": "Commits touching more than ~12 non-generated files usually bundle multiple intents, forcing reviewers back into chat/prompt history to reconstruct why changes were made.",
        },
        {
            "key": "minClearCommitPct", "label": "Min clear/conventional commit ratio", "default": 60, "unit": "%",
            "min": 20, "max": 100, "step": 5,
            "rationale": "60% is a pragmatic baseline tolerating occasional quick fixes while ensuring most recent commits carry descriptive intent readable without prompt transcripts.",
        },
        {
            "key": "gitHistorySampleSize", "label": "Recent commits sampled", "default": 20, "unit": "commits",
            "min": 5, "max": 100, "step": 5,
            "rationale": "Sampling 20 non-merge commits captures current team habits without dragging in years-old migration history or slowing down scans.",
        },
    ],
    "qual.testing.behavioral-vs-ephemeral-tests": [
        {
            "key": "minBehavioralRatioPct", "label": "Target behavioral/E2E test share", "default": 25, "unit": "%",
            "min": 5, "max": 90, "step": 5,
            "rationale": "Having at least ~25% durable integration/API/E2E behavioral tests ensures refactors stay anchored to real user outcomes instead of fragile internal unit scaffolding.",
        },
        {
            "key": "maxMockDensityPerFile", "label": "Max average mocks per test file", "default": 4.0, "unit": "mocks/file",
            "min": 0.5, "max": 20.0, "step": 0.5,
            "rationale": "Above ~4 mocks per file, tests often assert private call wiring instead of behavior and break unnecessarily during safe refactors.",
        },
    ],
    "qual.testing.suite-completeness": [
        {
            "key": "minTestFiles", "label": "Min automated test files", "default": 5, "unit": "files",
            "min": 1, "max": 100, "step": 1,
            "rationale": "Baseline smoke threshold ensuring a non-trivial project covers more than a single placeholder test file.",
        },
        {
            "key": "minCoveragePct", "label": "Target test coverage", "default": 70, "unit": "%",
            "min": 20, "max": 100, "step": 5,
            "rationale": "70–80% coverage protects core paths while avoiding diminishing returns from chasing trivial boilerplate getters.",
        },
    ],
}

_PREFIX_PARAM_DEFAULTS: Tuple[Tuple[Tuple[str, ...], List[_ParamSpec]], ...] = (
    (
        ("eng.perf.", "fin.bundle.", "fin.cost."),
        [
            {"key": "maxJsBundleGzipKb", "label": "Max JS bundle (gzip)", "default": 120, "unit": "KB", "min": 20, "max": 1000, "step": 10,
             "rationale": "120 KB gzipped keeps initial interactive load snappy even on slower laptops or mobile networks."},
            {"key": "maxCssBundleGzipKb", "label": "Max CSS bundle (gzip)", "default": 30, "unit": "KB", "min": 5, "max": 200, "step": 5,
             "rationale": "30 KB gzipped encourages lean design tokens over bloated unused CSS frameworks."},
            {"key": "maxSourceFileKb", "label": "Max single source file size", "default": 256, "unit": "KB", "min": 32, "max": 2048, "step": 32,
             "rationale": "Caps binary/bundled blobs masquerading as source files so scans and diffs stay fast."},
        ],
    ),
    (
        ("qual.static.",),
        [
            {"key": "maxCyclomaticComplexity", "label": "Max function cyclomatic complexity", "default": 20, "unit": "branches", "min": 5, "max": 60, "step": 1,
             "rationale": "Standard McCabe/NIST complexity guide separating readable functions from hard-to-test branching tangles."},
            {"key": "maxAllowedCycles", "label": "Max import cycles allowed", "default": 0, "unit": "cycles", "min": 0, "max": 20, "step": 1,
             "rationale": "Zero circular imports preserves clean layering and predictable startup order."},
        ],
    ),
    (
        ("rel.persist.",),
        [
            {"key": "defaultRequestTimeoutSec", "label": "Default I/O request timeout", "default": 30, "unit": "sec", "min": 5, "max": 300, "step": 5,
             "rationale": "Explicit timeouts prevent hung workers and cascading queue stalls when external dependencies degrade."},
            {"key": "maxPageSize", "label": "Max query/API page size", "default": 100, "unit": "items", "min": 10, "max": 1000, "step": 10,
             "rationale": "Bounded pagination protects memory and latency as repositories and findings grow."},
        ],
    ),
    (
        ("rel.obs.", "habits.ops."),
        [
            {"key": "maxTelemetryAgeDays", "label": "Max telemetry freshness age", "default": 14, "unit": "days", "min": 1, "max": 90, "step": 1,
             "rationale": "Operational signals older than 2 weeks no longer reliably reflect current production behavior."},
            {"key": "minAuditCoveragePct", "label": "Min audited mutation coverage", "default": 90, "unit": "%", "min": 30, "max": 100, "step": 5,
             "rationale": "High audit coverage ensures sensitive actions stay traceable during incident reviews and SIEM queries."},
        ],
    ),
)

_REQUIRED_PARAM_KEYS = ("key", "label", "default", "rationale")


def infer_criterion_parameters(criterion: Dict[str, Any]) -> List[_ParamSpec]:
    """Returns structured parameter specs for a criterion (YAML overrides merged over catalog)."""
    cid = str(criterion.get("id") or "").strip().lower()
    base: List[_ParamSpec] = []
    if cid in PARAM_CATALOG:
        base = copy.deepcopy(PARAM_CATALOG[cid])
    else:
        for prefixes, specs in _PREFIX_PARAM_DEFAULTS:
            if any(cid.startswith(p) for p in prefixes):
                base = copy.deepcopy(specs)
                break
    by_key = {str(p["key"]): p for p in base}
    raw_yaml = criterion.get("parameters")
    if isinstance(raw_yaml, list):
        for item in raw_yaml:
            if isinstance(item, dict) and item.get("key"):
                k = str(item["key"]).strip()
                by_key[k] = {**by_key.get(k, {}), **copy.deepcopy(item), "key": k}
    return list(by_key.values())


def explain_scoring_defaults(criterion: Dict[str, Any]) -> Dict[str, str]:
    """Plain-English rationale explaining why a criterion's default minRequiredScore & weight were set."""
    min_sc = float(criterion.get("minRequiredScore") or 6.5)
    weight = float(criterion.get("weight") or 1.0)
    is_gk = bool(criterion.get("isGatekeeper", False))
    if is_gk or min_sc >= 8.0:
        min_why = f"Default {min_sc:.1f}/10 reflects a production-critical baseline where lower scores indicate elevated reliability, security, or drift risk. Lower it for prototypes or legacy repos."
    elif min_sc >= 6.5:
        min_why = f"Default {min_sc:.1f}/10 targets a solid release-candidate standard (above rough MVP) while staying achievable without perfection. Adjust per org/repo stage."
    else:
        min_why = f"Default {min_sc:.1f}/10 sets an approachable MSP baseline so early teams can build momentum before tightening expectations."
    w_why = f"Default weight {weight:.2f} balances this criterion inside its category rollup ({'elevated priority' if weight >= 1.2 else ('light advisory weight' if weight < 0.9 else 'standard equal weight')})."
    return {"minRequiredScore": min_why, "weight": w_why}


def validate_criterion_parameters(params: Any, rel_path: str = "") -> List[Dict[str, Any]]:
    """Validates optional YAML `parameters:` list entries."""
    if not isinstance(params, list):
        return [{"file": rel_path, "rule": "parameters-not-list", "detail": "`parameters` must be a list of parameter mappings."}]
    issues: List[Dict[str, Any]] = []
    for idx, item in enumerate(params):
        if not isinstance(item, dict):
            issues.append({"file": rel_path, "rule": "parameter-not-mapping", "detail": f"parameters[{idx}] must be a mapping."})
            continue
        for req in _REQUIRED_PARAM_KEYS:
            if req not in item or item[req] in (None, ""):
                issues.append({"file": rel_path, "rule": "parameter-missing-field", "detail": f"parameters[{idx}] missing `{req}`."})
    return issues


def normalize_param_overrides(raw_params: Any, criterion_id: str = "") -> Dict[str, Any]:
    """Normalizes numeric parameter overrides and clamps against known `[min, max]` bounds."""
    if not isinstance(raw_params, dict):
        return {}
    specs = {p["key"]: p for p in infer_criterion_parameters({"id": criterion_id})} if criterion_id else {}
    out: Dict[str, Any] = {}
    for k, v in raw_params.items():
        key = str(k or "").strip()
        if not key or v in (None, ""):
            continue
        try:
            num = float(v)
        except (TypeError, ValueError):
            continue
        sp = specs.get(key)
        if sp:
            if sp.get("min") is not None:
                num = max(float(sp["min"]), num)
            if sp.get("max") is not None:
                num = min(float(sp["max"]), num)
        out[key] = int(round(num)) if (sp and float(sp.get("step", 1)).is_integer() and num.is_integer()) else round(num, 2)
    return out


def merge_override_dicts(base_ov: Dict[str, Any], incoming_ov: Dict[str, Any]) -> Dict[str, Any]:
    """Deep-merges criterion override dicts so nested `parameters` compose cleanly across scopes."""
    merged = copy.deepcopy(base_ov or {})
    for k, v in (incoming_ov or {}).items():
        if k == "parameters" and isinstance(v, dict):
            merged["parameters"] = {**dict(merged.get("parameters") or {}), **v}
        else:
            merged[k] = copy.deepcopy(v)
    return merged


def resolve_effective_parameters(
    criterion_def: Dict[str, Any],
    org_ov: Dict[str, Any],
    group_ovs: List[Tuple[str, Dict[str, Any]]],
    repo_ov: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Returns every parameter enriched with `effectiveValue` and `source`."""
    specs = criterion_def.get("parameters") or infer_criterion_parameters(criterion_def)
    out: List[Dict[str, Any]] = []
    for sp in specs:
        key = sp["key"]
        val, src = sp["default"], "default"
        org_p = org_ov.get("parameters") or {}
        if key in org_p:
            val, src = org_p[key], "org"
        for gid, gov in group_ovs:
            gp = gov.get("parameters") or {}
            if key in gp:
                val, src = gp[key], f"group:{gid}"
        rep_p = repo_ov.get("parameters") or {}
        if key in rep_p:
            val, src = rep_p[key], "repo"
        out.append({**sp, "effectiveValue": val, "source": src})
    return out


__all__ = [
    "PARAM_CATALOG", "explain_scoring_defaults", "infer_criterion_parameters",
    "merge_override_dicts", "normalize_param_overrides", "resolve_effective_parameters",
    "validate_criterion_parameters",
]
