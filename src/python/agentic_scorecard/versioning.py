"""
Built-In Schema, Rubric & Discipline Versioning and Cross-Version Score Migration.

Designed as a quiet trend-supporting backbone:
  - Point-in-time evaluations and PR checks remain standalone with zero history required.
  - Cross-version comparisons classify changes as `DIRECT`, `OVERLAP_NORMALIZED` (rescaled over
    shared criteria while cleanly dropping removed/unneeded ones), or
    `NON_COMPARABLE_ACCEPTABLE_LOSS` (when taxonomy overlap drops below threshold).
  - Intentional dips from newly introduced/experimental features are surfaced cleanly rather
    than falsely blocking PRs as regressions.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Optional

FRAMEWORK_SCHEMA_VERSION = "1.3.0"
RUBRIC_TAXONOMY_VERSION = "2.0.0"
SQLITE_SCHEMA_VERSION = 2
MIN_COMPARABLE_OVERLAP_RATIO = 0.5


def _short_sha256(payload: Any, length: int = 16) -> str:
    raw = payload if isinstance(payload, str) else json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:length]


def build_version_envelope(rubric_pack: Dict[str, Any], cfg: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """Builds a canonical deterministic version envelope for a rubric pack and active config."""
    disciplines_sorted = sorted(rubric_pack.get("disciplines") or [], key=lambda d: str(d.get("id", "")))
    disc_versions: Dict[str, str] = {}
    criteria_ids: List[str] = []
    canonical_tree: List[Dict[str, Any]] = []
    for d in disciplines_sorted:
        did = str(d.get("id") or "")
        crit_items: List[Dict[str, Any]] = []
        for dom in sorted(d.get("domains") or [], key=lambda x: str(x.get("id", ""))):
            for cat in sorted(dom.get("categories") or [], key=lambda x: str(x.get("id", ""))):
                for cr in sorted(cat.get("criteria") or [], key=lambda x: str(x.get("id", ""))):
                    cid = str(cr.get("id") or "")
                    criteria_ids.append(cid)
                    crit_items.append({
                        "id": cid,
                        "w": float(cr.get("weight", 1.0)),
                        "gk": bool(cr.get("isGatekeeper")),
                        "min": float(cr.get("minRequiredScore", 5.0)),
                    })
        disc_payload = {"id": did, "w": float(d.get("weight", 1.0)), "criteria": crit_items}
        disc_versions[did] = _short_sha256(disc_payload, length=12)
        canonical_tree.append(disc_payload)

    rubric_fp = _short_sha256(canonical_tree, length=16)
    normalized_cfg = migrate_config_dict(cfg or {})
    return {
        "schemaVersion": FRAMEWORK_SCHEMA_VERSION,
        "rubricVersion": str(rubric_pack.get("version") or RUBRIC_TAXONOMY_VERSION),
        "rubricFingerprint": rubric_fp,
        "disciplineVersions": disc_versions,
        "disciplineIds": [d["id"] for d in canonical_tree],
        "criteriaIds": sorted(set(criteria_ids)),
        "criteriaCount": len(set(criteria_ids)),
        "configSchemaVersion": str(normalized_cfg.get("schemaVersion") or FRAMEWORK_SCHEMA_VERSION),
        "configFingerprint": _short_sha256({
            "standards": normalized_cfg.get("standards") or {},
            "components": normalized_cfg.get("components") or [],
            "rubricOverrides": normalized_cfg.get("rubricOverrides") or {},
        }, length=12),
    }


def migrate_config_dict(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Idempotently upgrades config schema dicts (1.0.0/1.1.0/1.2.0 -> 1.3.0) without clobbering settings."""
    out = dict(cfg or {})
    if str(out.get("schemaVersion") or "") in ("", "1.0.0", "1.1.0", "1.2.0"):
        out["schemaVersion"] = FRAMEWORK_SCHEMA_VERSION
    if not isinstance(out.get("components"), list):
        out["components"] = list(out.get("moduleScopes") or []) if isinstance(out.get("moduleScopes"), list) else []
    if not isinstance(out.get("architectureFiles"), list):
        out["architectureFiles"] = ["ARCHITECTURE.md", "docs/ARCHITECTURE.md", "docs/FRAMEWORK_ARCHITECTURE.md", ".repo-scoring/architecture.json"]
    vm = out.get("versionMigrations") if isinstance(out.get("versionMigrations"), dict) else {}
    out["versionMigrations"] = {
        "renamedCriteria": dict(vm.get("renamedCriteria") or {}),
        "renamedDisciplines": dict(vm.get("renamedDisciplines") or {}),
        "deprecatedCriteria": list(vm.get("deprecatedCriteria") or []),
    }
    return out


def migrate_score_snapshot(
    prev_scores: Dict[str, float],
    target_ids: List[str],
    rename_map: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Maps historical criterion or discipline scores onto a target taxonomy:
      - Renamed IDs carry continuity into their new ID.
      - Removed/unneeded old IDs are dropped cleanly (`droppedIds`).
      - Newly added target IDs without prior values stay unmeasured (`addedIds`).
    """
    renames = rename_map or {}
    target_set = set(str(x) for x in target_ids if x)
    migrated: Dict[str, float] = {}
    dropped: List[str] = []
    renamed_applied: Dict[str, str] = {}

    for old_id, val in sorted((prev_scores or {}).items()):
        mapped = renames.get(old_id, old_id)
        if mapped != old_id and mapped in target_set:
            renamed_applied[old_id] = mapped
        if mapped in target_set:
            migrated[mapped] = round(float(val), 2)
        else:
            dropped.append(old_id)

    shared = sorted(set(migrated.keys()) & target_set)
    added = sorted(target_set - set(migrated.keys()))
    union_count = len(target_set | set(migrated.keys()) | set(dropped))
    overlap_ratio = round(len(shared) / max(union_count, 1), 3)
    return {
        "migratedScores": migrated,
        "sharedIds": shared,
        "droppedIds": sorted(set(dropped)),
        "addedIds": added,
        "renamedApplied": renamed_applied,
        "overlapRatio": overlap_ratio,
    }


def _avg(values: List[float]) -> float:
    return round(sum(values) / len(values), 2) if values else 0.0


def compare_versioned_runs(
    prev_run: Optional[Dict[str, Any]],
    curr_run: Dict[str, Any],
    rename_map: Optional[Dict[str, str]] = None,
    min_overlap_ratio: float = MIN_COMPARABLE_OVERLAP_RATIO,
    intentional_dip_components: Optional[List[Dict[str, Any]]] = None,
    tolerance: float = 0.05,
) -> Dict[str, Any]:
    """Compares a current evaluation against an optional prior run with cross-version awareness."""
    curr_score = float(curr_run.get("currentScore") or curr_run.get("hybridScore") or curr_run.get("staticScore") or 0.0)
    if not prev_run:
        return {
            "baselineFound": False,
            "comparability": "STANDALONE",
            "currentScore": round(curr_score, 2),
            "delta": 0.0,
            "regressionDetected": False,
            "status": "NO_PRIOR_BASELINE",
            "basisChangeReasons": [],
        }

    prev_score = float(prev_run.get("hybridScore") if prev_run.get("hybridScore") is not None else prev_run.get("staticScore") or 0.0)
    raw_delta = round(curr_score - prev_score, 2)
    prev_ver = prev_run.get("versionMetadata") or {}
    curr_ver = curr_run.get("versionMetadata") or {}
    reasons: List[str] = []
    for key, label in (("schemaVersion", "Schema"), ("rubricVersion", "Rubric"), ("rubricFingerprint", "Rubric structure")):
        pv, cv = prev_ver.get(key) or prev_run.get(key), curr_ver.get(key) or curr_run.get(key)
        if pv and cv and pv != cv:
            reasons.append(f"{label} changed ({pv} -> {cv})")

    curr_crit = curr_run.get("criterionScores") or {}
    prev_crit = prev_run.get("criterionScores") or {}
    curr_disc = curr_run.get("disciplines") or {}
    prev_disc = prev_run.get("disciplines") or {}
    use_crit = bool(curr_crit and prev_crit)
    curr_map = curr_crit if use_crit else curr_disc
    prev_map = prev_crit if use_crit else prev_disc

    mig = migrate_score_snapshot(prev_map, list(curr_map.keys()), rename_map=rename_map) if (curr_map and prev_map) else {
        "migratedScores": {}, "sharedIds": [], "droppedIds": [], "addedIds": [], "renamedApplied": {}, "overlapRatio": 1.0 if not reasons else 0.0,
    }
    if not reasons and not mig["droppedIds"] and not mig["addedIds"]:
        comparability = "DIRECT"
        eff_delta = raw_delta
        overlap_prev, overlap_curr = prev_score, curr_score
    elif mig["sharedIds"] and mig["overlapRatio"] >= float(min_overlap_ratio):
        comparability = "OVERLAP_NORMALIZED"
        overlap_prev = _avg([float(mig["migratedScores"][k]) for k in mig["sharedIds"]])
        overlap_curr = _avg([float(curr_map[k]) for k in mig["sharedIds"]])
        eff_delta = round(overlap_curr - overlap_prev, 2)
    else:
        comparability = "NON_COMPARABLE_ACCEPTABLE_LOSS"
        return {
            "baselineFound": True,
            "baselineRunId": prev_run.get("runId"),
            "baselineBranch": prev_run.get("branch"),
            "baselineCommitSha": prev_run.get("commitSha"),
            "baselineScore": round(prev_score, 2),
            "currentScore": round(curr_score, 2),
            "delta": raw_delta,
            "comparability": comparability,
            "overlapRatio": mig["overlapRatio"],
            "droppedIds": mig["droppedIds"],
            "addedIds": mig["addedIds"],
            "basisChangeReasons": reasons or [f"Criterion/discipline overlap {mig['overlapRatio']:.2f} < {min_overlap_ratio:.2f}"],
            "intentionalFeatureDip": False,
            "regressionDetected": False,
            "status": "VERSION_BREAK_ACCEPTABLE_LOSS",
        }

    dip_list = [c for c in (intentional_dip_components or []) if c.get("allowScoreDip") or c.get("maturity") in ("experimental", "beta")]
    if eff_delta < -tolerance and dip_list:
        return {
            "baselineFound": True,
            "baselineRunId": prev_run.get("runId"),
            "baselineBranch": prev_run.get("branch"),
            "baselineCommitSha": prev_run.get("commitSha"),
            "baselineScore": round(prev_score, 2),
            "currentScore": round(curr_score, 2),
            "delta": eff_delta,
            "comparability": comparability,
            "overlapPrevScore": overlap_prev,
            "overlapCurrScore": overlap_curr,
            "overlapRatio": mig["overlapRatio"],
            "droppedIds": mig["droppedIds"],
            "addedIds": mig["addedIds"],
            "basisChangeReasons": reasons,
            "intentionalFeatureDip": True,
            "dipComponents": [c.get("id") for c in dip_list],
            "regressionDetected": False,
            "status": "INTENTIONAL_NEW_FEATURE_DIP",
        }

    reg = eff_delta < -tolerance
    return {
        "baselineFound": True,
        "baselineRunId": prev_run.get("runId"),
        "baselineBranch": prev_run.get("branch"),
        "baselineCommitSha": prev_run.get("commitSha"),
        "baselineScore": round(prev_score, 2),
        "currentScore": round(curr_score, 2),
        "delta": eff_delta,
        "comparability": comparability,
        "overlapPrevScore": overlap_prev,
        "overlapCurrScore": overlap_curr,
        "overlapRatio": mig["overlapRatio"],
        "droppedIds": mig["droppedIds"],
        "addedIds": mig["addedIds"],
        "basisChangeReasons": reasons,
        "intentionalFeatureDip": False,
        "regressionDetected": reg,
        "status": "REGRESSION_BLOCKED" if reg else "IMPROVED" if eff_delta > tolerance else "STABLE",
    }


def format_subtle_trend_note(comparison: Dict[str, Any]) -> str:
    """Returns a concise optional footnote when trend comparability changed; silent otherwise."""
    comp = str(comparison.get("comparability") or "STANDALONE")
    status = str(comparison.get("status") or "")
    if comp == "OVERLAP_NORMALIZED":
        dropped = len(comparison.get("droppedIds") or [])
        added = len(comparison.get("addedIds") or [])
        return f"Trend note: rubric updated since prior run (normalized across overlapping criteria; +{added} added, -{dropped} retired)."
    if comp == "NON_COMPARABLE_ACCEPTABLE_LOSS":
        return "Trend note: baseline uses an incompatible rubric version (treated as a clean baseline reset with acceptable historical loss)."
    if status == "INTENTIONAL_NEW_FEATURE_DIP":
        comps = ", ".join(str(x) for x in (comparison.get("dipComponents") or [])[:4])
        return f"Trend note: score dip tolerated due to early-stage / experimental components ({comps})."
    return ""
