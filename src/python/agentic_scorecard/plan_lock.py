"""Auditable Evaluation Plan-Lock & Drift Verification Engine."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional


from .yaml_codec import dumps_yaml, loads_yaml


def build_evaluation_plan_lock(
    root_dir: str | Path,
    compile_fn: Any,
    fingerprint_fn: Any,
    tier: str = "comprehensive",
    disciplines: Optional[List[str]] = None,
    domains: Optional[List[str]] = None,
    evidence_track: str = "combined",
    extension_paths: Optional[List[str | Path]] = None,
    write_files: bool = False,
) -> Dict[str, Any]:
    """Builds and optionally writes `docs/reports/evaluation-plan.lock.json` and `docs/EVALUATION_PLAN_LOCK.md`."""
    root = Path(root_dir).resolve()
    compiled = compile_fn(root, extension_paths=extension_paths, write_presets=False)
    base = compiled["fullCatalogPack"] if (disciplines or tier == "full-catalog") else compiled["comprehensivePack"]
    sel_d, sel_dom = set(disciplines or []), set(domains or [])
    active_tier = "comprehensive" if tier == "full-catalog" else tier

    included, excluded, filtered_discs = [], [], []
    for disc in base["disciplines"]:
        if sel_d and disc["id"] not in sel_d:
            continue
        doms = []
        for dom in disc["domains"]:
            if sel_dom and dom["id"] not in sel_dom:
                continue
            cats = []
            for cat in dom["categories"]:
                crits = []
                for cr in cat["criteria"]:
                    src_ok = evidence_track == "combined" or (
                        cr.get("evidenceSource", "internal-repo")
                        == ("external-operational" if evidence_track == "external" else "internal-repo")
                    )
                    if active_tier in cr.get("tiers", []) and src_ok:
                        crits.append(cr)
                        included.append({
                            "id": cr["id"],
                            "disciplineId": disc["id"],
                            "domainId": dom["id"],
                            "categoryId": cat["id"],
                            "probeId": cr["probeId"],
                            "evidenceSource": cr["evidenceSource"],
                            "isGatekeeper": cr["isGatekeeper"],
                            "tiers": cr["tiers"],
                            "activeTierEvaluation": (cr.get("tierEvaluation") or {}).get(active_tier, ""),
                        })
                    else:
                        excluded.append(cr["id"])
                if crits:
                    cats.append({**cat, "criteria": crits})
            if cats:
                doms.append({**dom, "categories": cats})
        if doms:
            filtered_discs.append({**disc, "domains": doms})

    locked_pack = {**base, "disciplines": filtered_discs}
    lock = {
        "lockId": "agentic-scorecard-evaluation-plan-lock",
        "tier": tier,
        "evidenceTrack": evidence_track,
        "rubricFingerprint": fingerprint_fn(locked_pack),
        "includedCount": len(included),
        "excludedCount": len(excluded),
        "includedCriteria": included,
        "excludedByTierOrScopeIds": excluded,
        "sourceManifest": compiled["sourceManifest"],
        "customExtensionsApplied": [e["path"] for e in compiled["sourceManifest"] if e["origin"] == "user-extension"],
        "customComponents": compiled["customComponents"],
        "scopeFilter": {"disciplines": sorted(sel_d), "domains": sorted(sel_dom)},
    }
    if write_files:
        (root / "rubrics").mkdir(parents=True, exist_ok=True)
        hdr = "Auditable Evaluation Plan Lock (YAML)\nVerified via: python -m agentic_scorecard --audit-plan rubrics/evaluation-plan.lock.yaml"
        (root / "rubrics" / "evaluation-plan.lock.yaml").write_text(dumps_yaml(lock, header_comment=hdr), encoding="utf-8", newline="\n")
        lines = [
            "# Evaluation Plan Lock (`docs/EVALUATION_PLAN_LOCK.md`)",
            "",
            f"> **Tier:** `{tier}` · **Track:** `{evidence_track}` · **Fingerprint:** `{lock['rubricFingerprint']}`",
            f"> **Included Criteria:** **{len(included)}** · **Excluded by Tier/Scope:** **{len(excluded)}**",
            "",
            "## 1. Source Markdown Corpus Hashes",
            "",
            "| Source File | Origin | SHA-256 (16-char) | Bytes |",
            "|:--- |:---: |:--- |:---: |",
        ]
        for s in lock["sourceManifest"]:
            lines.append(f"| `{s['path']}` | `{s['origin']}` | `{s['sha256'][:16]}` | {s['bytes']} |")
        lines.extend([
            "",
            "## 2. Locked Criteria & Per-Tier Evaluation Directives",
            "",
            "| Criterion ID | Discipline | Gatekeeper | Active Tier Directive |",
            "|:--- |:--- |:---: |:--- |",
        ])
        for c in included:
            lines.append(f"| `{c['id']}` | `{c['disciplineId']}` | {'YES' if c['isGatekeeper'] else 'no'} | {c['activeTierEvaluation']} |")
        with (root / "docs" / "EVALUATION_PLAN_LOCK.md").open("w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    return lock


def audit_evaluation_plan_lock(root_dir: str | Path, lock_path: str | Path, compile_fn: Any, fingerprint_fn: Any) -> Dict[str, Any]:
    """Audits an existing plan lock against current single-source Markdown docs and extensions."""
    root = Path(root_dir).resolve()
    lpath = Path(lock_path) if Path(lock_path).is_absolute() else (root / lock_path)
    raw_txt = lpath.read_text(encoding="utf-8")
    existing = json.loads(raw_txt) if lpath.suffix.lower() == ".json" else loads_yaml(raw_txt)
    ext_paths = existing.get("customExtensionsApplied") or []
    sf = existing.get("scopeFilter") or {}
    rebuilt = build_evaluation_plan_lock(
        root,
        compile_fn=compile_fn,
        fingerprint_fn=fingerprint_fn,
        tier=existing.get("tier", "comprehensive"),
        disciplines=sf.get("disciplines") or None,
        domains=sf.get("domains") or None,
        evidence_track=existing.get("evidenceTrack", "combined"),
        extension_paths=ext_paths,
        write_files=False,
    )
    diffs: List[str] = []
    if existing.get("rubricFingerprint") != rebuilt["rubricFingerprint"]:
        diffs.append(f"Fingerprint mismatch: locked={existing.get('rubricFingerprint', '')[:16]} != current={rebuilt['rubricFingerprint'][:16]}")
    if existing.get("sourceManifest") != rebuilt["sourceManifest"]:
        diffs.append("Source Markdown manifest SHA-256 hashes or file list changed since lock.")
    return {
        "passed": len(diffs) == 0,
        "status": "DRIFT_FREE" if len(diffs) == 0 else "DRIFT_DETECTED",
        "diffs": diffs,
        "lockedFingerprint": existing.get("rubricFingerprint"),
        "currentFingerprint": rebuilt["rubricFingerprint"],
    }
