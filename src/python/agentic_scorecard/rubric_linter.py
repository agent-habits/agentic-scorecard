"""YAML Rubric Corpus Linter, Extension Manifest Validator & Dedicated Rubric Self-Scorer."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List

from .criterion_params import validate_criterion_parameters
from .rank_guide import validate_assessment_fields, validate_rank_guide
from .rubric_md import lint_rubric_markdown, parse_rubric_markdown, validate_narrative_fields
from .yaml_codec import lint_yaml_text, loads_yaml

_REQ_CRIT_FIELDS = ("id", "title", "weight", "tiers", "evidenceSource", "slotAnchors", "improvementPlaybook", "industryStandards")
_REQ_ANCHORS = ("msp", "benchmark", "aaa", "low", "high")
_LOCAL_PATH_RE = re.compile(r"(?i)\b[a-z]:[/\\](?:dev|users)[/\\][A-Za-z0-9._-]+|/Users/[A-Za-z0-9._-]+/")
_FORBIDDEN_PRIVATE_RE = re.compile(r"(?i)\bprivate/|docs/adr/00|HUMAN_PROMPT_LEDGER|PROJECT_MANAGEMENT\.md|docs/BACKLOG\.md|docs/plans/|docs/reports/|SCORING_REGISTER\.md")
_VALID_EVIDENCE = {"internal-repo", "external-operational"}
_VALID_MATURITY = {"mature", "beta", "stub"}


def _validate_discipline_maturity(data: Dict[str, Any], rel: str, schema_issues: List[Dict[str, Any]]) -> str:
    mat = str(data.get("maturityStatus") or "mature").strip().lower()
    if mat not in _VALID_MATURITY:
        schema_issues.append({"file": rel, "rule": "discipline-invalid-maturity-status", "detail": f"Invalid maturityStatus `{mat}` (expected mature, beta, or stub)."})
        mat = "mature"
    if "curriculumSources" in data and data["curriculumSources"] is not None:
        srcs = data["curriculumSources"]
        if not isinstance(srcs, list) or not srcs or not all(bool(str(s).strip()) for s in srcs):
            schema_issues.append({"file": rel, "rule": "discipline-invalid-curriculum-sources", "detail": "curriculumSources must be a non-empty list."})
    enh_url = str(data.get("enhancementUrl") or "").strip()
    if enh_url and not enh_url.startswith("https://"):
        schema_issues.append({"file": rel, "rule": "discipline-invalid-enhancement-url", "detail": "enhancementUrl must start with https://."})
    return mat


def _grade(score: float) -> str:
    return "S" if score >= 9.0 else "A" if score >= 8.0 else "B" if score >= 7.0 else "C" if score >= 5.5 else "D"


def _load_rubric_file(fp: Path, rel: str, violations: List[Dict[str, Any]]) -> Any:
    raw = fp.read_text(encoding="utf-8", errors="ignore")
    if fp.suffix.lower() == ".md":
        errs = lint_rubric_markdown(raw, rel)
        violations.extend(errs)
        try:
            return parse_rubric_markdown(raw, source_path=rel)
        except ValueError:
            return None
    for iss in lint_yaml_text(raw, rel):
        violations.append(iss)
    try:
        return loads_yaml(raw)
    except ValueError:
        return None


def _check_clean_text(raw: str, rel: str, violations: List[Dict[str, Any]]) -> None:
    if _LOCAL_PATH_RE.search(raw):
        violations.append({"file": rel, "rule": "rubric-local-path-ref", "detail": "Local workstation path found in rubric."})
    if _FORBIDDEN_PRIVATE_RE.search(raw):
        violations.append({"file": rel, "rule": "rubric-private-process-ref", "detail": "Private process or removed internal doc reference found in rubric."})


def _validate_docs_refs(data: Dict[str, Any], root: Path, rel: str, broken: List[Dict[str, Any]]) -> None:
    for ref in (data.get("docsToFollow") or []):
        if not isinstance(ref, str) or ref.startswith(("http://", "https://")):
            continue
        if not (root / ref).exists():
            broken.append({"file": rel, "rule": "rubric-missing-doc-ref", "detail": f"Missing local docsToFollow path: {ref}"})


def validate_extension_manifest(data: Any, rel: str) -> List[Dict[str, Any]]:
    """Validates a `*.manifest.yaml` rubric extension manifest."""
    errs: List[Dict[str, Any]] = []
    if not isinstance(data, dict):
        return [{"file": rel, "rule": "manifest-not-mapping", "detail": "Extension manifest must be a YAML mapping."}]
    for req in ("manifestKind", "extensionId", "version"):
        if not data.get(req):
            errs.append({"file": rel, "rule": "manifest-missing-field", "detail": f"Missing required field `{req}`."})
    if data.get("manifestKind") != "rubric-extension":
        errs.append({"file": rel, "rule": "manifest-invalid-kind", "detail": "manifestKind must be `rubric-extension`."})
    return errs


def lint_rubric_corpus(root_dir: str | Path) -> Dict[str, Any]:
    """Lints every YAML rubric file, schema contract, local doc reference, and standalone cleanliness."""
    root = Path(root_dir).resolve()
    rub_dir = root / "rubrics"
    yaml_files: List[Path] = sorted(rub_dir.rglob("*.yaml")) + sorted(rub_dir.rglob("*.yml")) if rub_dir.is_dir() else []
    disc_dir = rub_dir / "disciplines"
    md_files: List[Path] = sorted(disc_dir.rglob("*.md")) if disc_dir.is_dir() else []
    ext_dir = root / "examples" / "custom-rubric-extension"
    if ext_dir.is_dir():
        yaml_files.extend(sorted(ext_dir.rglob("*.yaml")) + sorted(ext_dir.rglob("*.yml")))
        md_files.extend(sorted(
            p for p in ext_dir.rglob("*.md")
            if p.name.lower() != "readme.md" and (p.name in ("discipline.md", "domain.md") or "/criteria/" in str(p).replace("\\", "/") or p.read_text(encoding="utf-8", errors="ignore").lstrip().startswith("---"))
        ))
    all_files = yaml_files + md_files

    yaml_issues: List[Dict[str, Any]] = []
    schema_issues: List[Dict[str, Any]] = []
    doc_issues: List[Dict[str, Any]] = []
    clean_issues: List[Dict[str, Any]] = []
    stub_discs: set[str] = set()
    domain_records: List[tuple[str, str, int]] = []
    stats = {"yamlFiles": len(yaml_files), "markdownFiles": len(md_files), "disciplines": 0, "domains": 0, "criteria": 0, "internalCriteria": 0, "externalCriteria": 0, "singleDomainDisciplines": 0, "singleCritDomains": 0, "missingAnchors": 0, "thinPlaybooks": 0, "thinStandards": 0}

    for fp in all_files:
        rel = str(fp.relative_to(root)).replace("\\", "/")
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        _check_clean_text(raw, rel, clean_issues)
        data = _load_rubric_file(fp, rel, yaml_issues)
        if not isinstance(data, dict):
            continue
        if fp.name.endswith(("extension.manifest.yaml", "extension.manifest.md")) or data.get("manifestKind") == "rubric-extension":
            schema_issues.extend(validate_extension_manifest(data, rel))
            continue
        if fp.name in ("discipline.yaml", "discipline.md"):
            stats["disciplines"] += 1
            mat = _validate_discipline_maturity(data, rel, schema_issues)
            did = str(data.get("id") or fp.parent.name)
            if mat == "stub":
                stub_discs.add(did)
            elif len(data.get("domainIds") or []) < 2:
                stats["singleDomainDisciplines"] += 1
            schema_issues.extend(validate_narrative_fields(data, rel))
            _validate_docs_refs(data, root, rel, doc_issues)
        elif fp.name in ("domain.yaml", "domain.md"):
            stats["domains"] += 1
            crit_ids = [cid for cat in (data.get("categories") or []) for cid in (cat.get("criteriaIds") or [])]
            parts = rel.split("/")
            parent_disc = parts[parts.index("disciplines") + 1] if "disciplines" in parts and parts.index("disciplines") + 1 < len(parts) else ""
            domain_records.append((parent_disc, rel, len(crit_ids)))
            schema_issues.extend(validate_narrative_fields(data, rel))
            _validate_docs_refs(data, root, rel, doc_issues)
        elif "/criteria/" in rel:
            stats["criteria"] += 1
            for req in _REQ_CRIT_FIELDS:
                if req not in data or data[req] in (None, "", []):
                    schema_issues.append({"file": rel, "rule": "criterion-missing-field", "detail": f"Missing required criterion field `{req}`."})
            ev = str(data.get("evidenceSource") or "")
            if ev not in _VALID_EVIDENCE:
                schema_issues.append({"file": rel, "rule": "criterion-invalid-evidence-source", "detail": f"Invalid evidenceSource `{ev}`."})
            elif ev == "internal-repo":
                stats["internalCriteria"] += 1
            else:
                stats["externalCriteria"] += 1
            anchors = data.get("slotAnchors") if isinstance(data.get("slotAnchors"), dict) else {}
            if not all(str(anchors.get(k) or "").strip() for k in _REQ_ANCHORS):
                stats["missingAnchors"] += 1
                schema_issues.append({"file": rel, "rule": "criterion-incomplete-anchors", "detail": "slotAnchors must include msp, benchmark, aaa, low, and high."})
            if len(data.get("improvementPlaybook") or []) < 2:
                stats["thinPlaybooks"] += 1
            if len(data.get("industryStandards") or []) < 2:
                stats["thinStandards"] += 1
            schema_issues.extend(validate_assessment_fields(data, rel))
            schema_issues.extend(validate_narrative_fields(data, rel))
            if "parameters" in data and data["parameters"] is not None:
                schema_issues.extend(validate_criterion_parameters(data["parameters"], rel))
            if "rankGuide" in data and data["rankGuide"] is not None:
                schema_issues.extend(validate_rank_guide(data["rankGuide"], rel))
            _validate_docs_refs(data, root, rel, doc_issues)

    for parent_disc, _rel, c_count in domain_records:
        if parent_disc not in stub_discs and c_count < 2:
            stats["singleCritDomains"] += 1

    readability_score = None
    if disc_dir.is_dir() and stats["markdownFiles"] >= 200:
        from .rubric_authoring import audit_rubric_human_readability
        hr = audit_rubric_human_readability(root)
        readability_score = hr["readabilityScore"]
        if hr["readabilityScore"] < 8.5:
            schema_issues.append({"file": "rubrics/disciplines", "rule": "rubric-readability-below-floor", "detail": f"Human readability score {hr['readabilityScore']}/10 < required 8.5/10."})
        for mi in hr["missingItems"]:
            core_miss = [f for f in ("summary", "whatItMeans", "whyItMatters") if f in mi["missing"]]
            if core_miss:
                schema_issues.append({"file": mi["file"], "rule": "rubric-missing-core-narrative", "detail": f"Missing required narrative fields: {', '.join(core_miss)}"})

    total_violations = len(yaml_issues) + len(schema_issues) + len(doc_issues) + len(clean_issues)
    return {
        "auditId": "rubric-yaml-corpus-lint",
        "passed": total_violations == 0,
        "summary": {**stats, **({"readabilityScore": readability_score} if readability_score is not None else {}), "yamlIssues": len(yaml_issues), "schemaIssues": len(schema_issues), "docIssues": len(doc_issues), "cleanIssues": len(clean_issues), "totalViolations": total_violations},
        "violations": {"yaml": yaml_issues, "schema": schema_issues, "docs": doc_issues, "cleanliness": clean_issues},
    }


def score_rubric_corpus(root_dir: str | Path) -> Dict[str, Any]:
    """Dedicated self-scorer evaluating the `rubrics/` component across 6 weighted quality dimensions."""
    audit = lint_rubric_corpus(root_dir)
    s = audit["summary"]
    total_c = max(1, s["criteria"])
    total_d = max(1, s["disciplines"])
    total_dom = max(1, s["domains"])

    s_yaml = max(1.0, round(10.0 - 1.5 * (s["yamlIssues"] + s["schemaIssues"]), 2))
    depth_pen = (s["singleDomainDisciplines"] / total_d) * 5.0 + (s["singleCritDomains"] / total_dom) * 5.0
    s_depth = max(1.0, round((10.0 - depth_pen) if s["criteria"] >= 100 else (8.5 - depth_pen), 2))
    ext_ratio = s["externalCriteria"] / total_c
    s_track = 9.4 if ext_ratio >= 0.04 else (7.2 if s["externalCriteria"] >= 1 else 4.0)
    rich_pen = ((s["missingAnchors"] + s["thinPlaybooks"] + s["thinStandards"]) / total_c) * 10.0
    s_rich = max(1.0, round(10.0 - rich_pen, 2))
    s_refs = max(1.0, round(10.0 - min(9.0, s["docIssues"] * 0.5), 2))
    s_clean = max(1.0, round(10.0 - min(9.0, s["cleanIssues"] * 0.8), 2))

    dims = [
        {"id": "yamlValidityAndSchema", "weight": 2.0, "score": s_yaml, "detail": f"{s['yamlIssues']} YAML, {s['schemaIssues']} schema issues"},
        {"id": "disciplineAndDomainDepth", "weight": 2.0, "score": s_depth, "detail": f"{s['disciplines']} discs, {s['domains']} domains, {s['criteria']} crits ({s['singleDomainDisciplines']} 1-dom discs, {s['singleCritDomains']} 1-crit doms)"},
        {"id": "dualTrackBalance", "weight": 1.5, "score": round(s_track, 2), "detail": f"{s['internalCriteria']} internal-repo, {s['externalCriteria']} external-operational"},
        {"id": "anchorAndPlaybookRichness", "weight": 1.5, "score": s_rich, "detail": f"{s['missingAnchors']} missing anchors, {s['thinPlaybooks']} thin playbooks, {s['thinStandards']} thin standards"},
        {"id": "referenceIntegrity", "weight": 1.5, "score": s_refs, "detail": f"{s['docIssues']} missing local docsToFollow refs"},
        {"id": "standaloneCleanliness", "weight": 1.5, "score": s_clean, "detail": f"{s['cleanIssues']} personal-repo/private-process hits"},
    ]
    w_sum = sum(d["weight"] for d in dims)
    final_score = round(sum(d["score"] * d["weight"] for d in dims) / w_sum, 2)
    issues = [iss for bucket in audit["violations"].values() for iss in bucket[:10]]
    return {"component": "rubrics", "score": final_score, "grade": _grade(final_score), "passed": audit["passed"], "dimensions": dims, "summary": s, "issues": issues[:25]}
