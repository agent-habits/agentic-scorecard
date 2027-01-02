"""Human-First Rubric Markdown Serializer, .yaml->.md Migrator, Readability Auditor & Scaffolder."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .rubric_md import lint_rubric_markdown, parse_rubric_markdown
from .yaml_codec import dumps_yaml, loads_yaml

_FM_ORDER = (
    "id", "weight", "scope", "origin", "tiers", "isGatekeeper", "minRequiredScore",
    "evidenceSource", "assessmentMode", "requiresLlm", "verificationTracks",
    "probeId", "component", "externalConnector", "tierEvaluation", "persona",
    "docsToFollow", "parameters", "domainIds", "categories",
)
_NARRATIVE_PROSE = (("summary", "Summary"), ("whatItMeans", "What It Means"), ("whyItMatters", "Why It Matters"), ("justification", "Justification"))
_LIST_SECTIONS = (("bestPractices", "Best Practices"), ("considerations", "Considerations"), ("evaluationMethods", "Evaluation Methods"), ("improvementPlaybook", "Improvement Playbook"), ("actionItemTemplates", "Action Item Templates"))
_SKIP_FM = {"title", "sourceDoc", "perspectives", "references", "rankGuide", "agentInstructions", "industryStandards", "slotAnchors", *(k for k, _ in _NARRATIVE_PROSE), *(k for k, _ in _LIST_SECTIONS)}
_READABILITY_FIELDS = ("summary", "whatItMeans", "whyItMatters", "justification", "perspectives", "references")


def _can_derive_anchors(rg: Any) -> bool:
    if not isinstance(rg, dict):
        return False
    groups = (("1", "2", "3"), ("5", "4", "6"), ("7", "6", "8"), ("8", "9", "7"), ("10", "9", "8"))
    return all(any(isinstance(rg.get(k), dict) and str(rg[k].get("summary") or "").strip() for k in keys) for keys in groups)


def _format_reference(ref: Dict[str, Any]) -> List[str]:
    title, url = str(ref.get("title") or "").strip(), str(ref.get("url") or "").strip()
    author, kind, section = str(ref.get("author") or "").strip(), str(ref.get("kind") or "").strip().lower(), str(ref.get("section") or "").strip()
    head = f"- **[{title}]({url})**" if url else f"- **{title}**"
    meta = f"`{kind}`, {section}" if (kind and section) else (f"`{kind}`" if kind else section)
    if author and meta:
        head = f"{head} — {author} ({meta})"
    elif author or meta:
        head = f"{head} — {author or f'({meta})'}"
    out = [head]
    if str(ref.get("whyRead") or "").strip():
        out.append(f"  - *Why read:* {str(ref['whyRead']).strip()}")
    if str(ref.get("agentResearchHint") or "").strip():
        out.append(f"  - *Agent research hint:* {str(ref['agentResearchHint']).strip()}")
    return out


def _format_rank_guide(rg: Dict[str, Any]) -> List[str]:
    lines: List[str] = []
    for i in range(1, 11):
        k = str(i)
        if k not in rg:
            continue
        val = rg[k]
        if val in ("", None):
            lines.append(f"- **{k}**: *(intentionally blank)*")
        elif isinstance(val, str):
            s = val.strip()
            lines.append(f"- **{k}**: {s}" if s else f"- **{k}**: *(intentionally blank)*")
        elif isinstance(val, dict):
            parts = [str(val.get("summary") or "").strip()]
            if str(val.get("evidence") or "").strip():
                parts.append(f"*Evidence:* {str(val['evidence']).strip()}")
            if str(val.get("howTo") or "").strip():
                parts.append(f"*How-to:* {str(val['howTo']).strip()}")
            lines.append(f"- **{k}**: {' | '.join(parts)}")
    return lines


def dump_rubric_markdown(data: Dict[str, Any], kind: Optional[str] = None, *, prune_derived: bool = False) -> str:
    """Deterministically serializes a rubric dict into LF-clean Markdown + YAML frontmatter."""
    _ = kind
    fm: Dict[str, Any] = {k: data[k] for k in _FM_ORDER if k in data and data[k] is not None}
    if "industryStandards" in data and data["industryStandards"] is not None and (not prune_derived or not data.get("references")):
        fm["industryStandards"] = data["industryStandards"]
    if "slotAnchors" in data and data["slotAnchors"] is not None and (not prune_derived or not _can_derive_anchors(data.get("rankGuide"))):
        fm["slotAnchors"] = data["slotAnchors"]
    for k, v in data.items():
        if k not in _SKIP_FM and k not in fm and v is not None:
            fm[k] = v

    title = str(data.get("title") or data.get("id") or "Rubric Entry").strip()
    parts: List[str] = ["---", dumps_yaml(fm).rstrip("\n"), "---", "", f"# {title}"]
    for key, heading in _NARRATIVE_PROSE:
        val = str(data.get(key) or "").strip()
        if val:
            parts.extend(["", f"## {heading}", "", val])
    persp = data.get("perspectives")
    if isinstance(persp, list) and persp:
        plines = [f"- **{str(p.get('lens') or '').strip()}**: {str(p.get('summary') or '').strip()}" for p in persp if isinstance(p, dict) and str(p.get("lens") or "").strip()]
        if plines:
            parts.extend(["", "## Perspectives & Trade-offs", "", *plines])
    refs = data.get("references")
    if isinstance(refs, list) and refs:
        rlines = [ln for r in refs if isinstance(r, dict) and str(r.get("title") or "").strip() for ln in _format_reference(r)]
        if rlines:
            parts.extend(["", "## References & Further Reading", "", *rlines])
    for key, heading in _LIST_SECTIONS:
        items = data.get(key)
        if isinstance(items, list) and items:
            blines = [f"- {str(it).strip()}" for it in items if str(it).strip()]
            if blines:
                parts.extend(["", f"## {heading}", "", *blines])
    agent_inst = str(data.get("agentInstructions") or "").strip()
    if agent_inst:
        parts.extend(["", "## Agent Instructions", "", agent_inst])
    rg = data.get("rankGuide")
    if isinstance(rg, dict) and rg:
        rglines = _format_rank_guide(rg)
        if rglines:
            parts.extend(["", "## 1–10 Enablement Guide", "", *rglines])
    return "\n".join(ln.rstrip() for ln in parts) + "\n"


def _normalize_rank_guide(rg: Any) -> Any:
    if not isinstance(rg, dict):
        return rg
    out: Dict[str, Any] = {}
    for k, v in rg.items():
        if v in ("", None):
            out[str(k)] = ""
        elif isinstance(v, dict):
            out[str(k)] = {"summary": str(v.get("summary") or "").strip(), "evidence": str(v.get("evidence") or "").strip(), "howTo": str(v.get("howTo") or "").strip()}
        else:
            out[str(k)] = {"summary": str(v).strip(), "evidence": "", "howTo": ""}
    return out


def _compare_round_trip(orig: Dict[str, Any], parsed: Dict[str, Any], *, prune_derived: bool) -> List[str]:
    skip = {"sourceDoc"}
    if prune_derived and orig.get("references"):
        skip.add("industryStandards")
    if prune_derived and _can_derive_anchors(orig.get("rankGuide")):
        skip.add("slotAnchors")
    prose_keys = {k for k, _ in _NARRATIVE_PROSE} | {"agentInstructions"}
    mismatches: List[str] = []
    for k, v in orig.items():
        if k in skip or v is None:
            continue
        pv = parsed.get(k)
        if k == "rankGuide":
            if _normalize_rank_guide(v) != _normalize_rank_guide(pv):
                mismatches.append(k)
        elif k in prose_keys:
            if str(v).strip() != str(pv or "").strip():
                mismatches.append(k)
        elif v != pv:
            mismatches.append(k)
    return mismatches


def _resolve_yaml_targets(root: Path, target: str) -> List[Path]:
    is_shard = lambda p: p.name in ("discipline.yaml", "domain.yaml") or "/criteria/" in str(p).replace("\\", "/")
    if target == "--all":
        disc_dir = root / "rubrics" / "disciplines"
        return sorted(p for p in disc_dir.rglob("*.yaml") if is_shard(p)) if disc_dir.is_dir() else []
    p = Path(target)
    cand = p if p.is_absolute() else (root / p)
    if cand.is_file():
        return [cand]
    if cand.is_dir():
        return sorted(x for x in cand.rglob("*.yaml") if is_shard(x))
    raise FileNotFoundError(f"Migration target not found: {target}")


def migrate_yaml_to_markdown(root_dir: str | Path, target: str = "--all", *, apply: bool = False, remove_yaml: bool = False, prune_derived: bool = False) -> Dict[str, Any]:
    """Deterministically converts rubric `.yaml` shards to `.md` with zero-loss verification."""
    root = Path(root_dir).resolve()
    files_in = _resolve_yaml_targets(root, target)
    results: List[Dict[str, Any]] = []
    verified = failed = removed = 0
    for fp in files_in:
        rel_src = str(fp.relative_to(root)).replace("\\", "/") if fp.is_relative_to(root) else str(fp).replace("\\", "/")
        md_path = fp.with_suffix(".md")
        rel_dst = str(md_path.relative_to(root)).replace("\\", "/") if md_path.is_relative_to(root) else str(md_path).replace("\\", "/")
        orig = loads_yaml(fp.read_text(encoding="utf-8"))
        if not isinstance(orig, dict):
            results.append({"source": rel_src, "target": rel_dst, "verified": False, "mismatches": ["not-a-mapping"], "written": False, "removedYaml": False})
            failed += 1
            continue
        md_text = dump_rubric_markdown(orig, prune_derived=prune_derived)
        lint_errs = lint_rubric_markdown(md_text, rel_dst)
        mismatches = [e["rule"] for e in lint_errs]
        if not lint_errs:
            mismatches.extend(_compare_round_trip(orig, parse_rubric_markdown(md_text, source_path=rel_dst), prune_derived=prune_derived))
        ok = not mismatches
        written = removed_flag = False
        if ok:
            verified += 1
            if apply:
                md_path.write_text(md_text, encoding="utf-8", newline="\n")
                written = True
                if remove_yaml:
                    fp.unlink()
                    removed_flag = True
                    removed += 1
        else:
            failed += 1
        results.append({"source": rel_src, "target": rel_dst, "verified": ok, "mismatches": mismatches, "written": written, "removedYaml": removed_flag})
    return {
        "mode": "apply" if apply else "dry-run", "totalFiles": len(files_in),
        "migratedCount": sum(1 for r in results if r["written"]), "verifiedCount": verified,
        "failedCount": failed, "removedYamlCount": removed, "passed": failed == 0, "files": results,
    }


def _check_narrative(data: Dict[str, Any]) -> Tuple[Dict[str, bool], List[str]]:
    checks = {
        "summary": bool(str(data.get("summary") or "").strip()),
        "whatItMeans": bool(str(data.get("whatItMeans") or "").strip()),
        "whyItMatters": bool(str(data.get("whyItMatters") or "").strip()),
        "justification": bool(str(data.get("justification") or "").strip()),
        "perspectives": sum(1 for p in (data.get("perspectives") or []) if isinstance(p, dict) and str(p.get("lens") or "").strip() and str(p.get("summary") or "").strip()) >= 2,
        "references": sum(1 for r in (data.get("references") or []) if isinstance(r, dict) and str(r.get("title") or "").strip() and str(r.get("whyRead") or "").strip() and str(r.get("agentResearchHint") or "").strip()) >= 2,
    }
    return checks, [k for k, ok in checks.items() if not ok]


def _collect_corpus_entries(disc_dir: Path) -> List[Tuple[str, Path]]:
    seen: Dict[Tuple[str, str], Path] = {}
    for ext in (".yaml", ".md"):
        for fp in sorted(disc_dir.rglob(f"*{ext}")):
            rel = str(fp.relative_to(disc_dir)).replace("\\", "/")
            lvl = "disciplines" if fp.name == f"discipline{ext}" else ("domains" if fp.name == f"domain{ext}" else ("criteria" if "/criteria/" in rel else ""))
            if lvl:
                seen[(lvl, rel[:-len(ext)])] = fp
    return [(lvl, fp) for (lvl, _), fp in sorted(seen.items())]


def audit_rubric_human_readability(root_dir: str | Path) -> Dict[str, Any]:
    """Computes L1/L2/L4 narrative completeness and overall 0-10 human readability score."""
    root = Path(root_dir).resolve()
    disc_dir = root / "rubrics" / "disciplines"
    buckets: Dict[str, Dict[str, Any]] = {lvl: {"total": 0, "markdownCount": 0, "completeCount": 0, "hits": {f: 0 for f in _READABILITY_FIELDS}} for lvl in ("disciplines", "domains", "criteria")}
    missing_items: List[Dict[str, Any]] = []
    if disc_dir.is_dir():
        for lvl, fp in _collect_corpus_entries(disc_dir):
            rel = str(fp.relative_to(root)).replace("\\", "/")
            raw = fp.read_text(encoding="utf-8", errors="ignore")
            try:
                data = parse_rubric_markdown(raw, source_path=rel) if fp.suffix.lower() == ".md" else loads_yaml(raw)
            except ValueError:
                data = {}
            data = data if isinstance(data, dict) else {}
            b = buckets[lvl]
            b["total"] += 1
            b["markdownCount"] += int(fp.suffix.lower() == ".md")
            checks, missing = _check_narrative(data)
            for f, ok in checks.items():
                b["hits"][f] += int(ok)
            if not missing:
                b["completeCount"] += 1
            else:
                lbl = {"disciplines": "discipline", "domains": "domain", "criteria": "criterion"}.get(lvl, lvl)
                missing_items.append({"level": lbl, "id": str(data.get("id") or fp.stem), "file": rel, "missing": missing})
    levels: Dict[str, Any] = {}
    total_checks = passed_checks = total_items = md_items = 0
    for lvl, b in buckets.items():
        t = b["total"]
        total_items, md_items = total_items + t, md_items + b["markdownCount"]
        cov = {f: round((b["hits"][f] / t) * 100.0, 1) if t else 0.0 for f in _READABILITY_FIELDS}
        total_checks, passed_checks = total_checks + t * len(_READABILITY_FIELDS), passed_checks + sum(b["hits"].values())
        levels[lvl] = {"total": t, "markdownCount": b["markdownCount"], "completeCount": b["completeCount"], "completenessPct": round((b["completeCount"] / t) * 100.0, 1) if t else 0.0, "fieldCoverage": cov}
    return {"readabilityScore": round((passed_checks / total_checks) * 10.0, 2) if total_checks else 0.0, "totalItems": total_items, "markdownItems": md_items, "levels": levels, "missingItems": missing_items}


def scaffold_criterion_markdown(root_dir: str | Path, spec: str, *, title: Optional[str] = None, apply: bool = True, overwrite: bool = False) -> Dict[str, Any]:
    """Generates a lint-clean, human-first `.md` criterion template under `rubrics/disciplines/`."""
    parts = [p.strip() for p in str(spec or "").split("/") if p.strip()]
    if len(parts) != 3:
        raise ValueError("Criterion spec must be `<discipline_id>/<domain_id>/<criterion_id>`.")
    disc_id, dom_id, crit_id = parts
    human_title = (title or crit_id.split(".")[-1].replace("-", " ").title()).strip()
    data: Dict[str, Any] = {
        "id": crit_id, "title": human_title, "weight": 1.0, "tiers": ["standard", "comprehensive"],
        "isGatekeeper": False, "minRequiredScore": 5.0, "evidenceSource": "internal-repo",
        "assessmentMode": "hybrid", "requiresLlm": False, "verificationTracks": ["static"],
        "probeId": f"probe:{crit_id}", "origin": "core", "docsToFollow": ["AGENTS.md"], "parameters": [],
        "persona": {"role": f"{human_title} Reviewer", "personality": "Evidence-driven, pragmatic, and constructive.", "expertise": [human_title, "Repository Governance"]},
        "summary": f"Plain-English 1-2 sentence summary of {human_title}.",
        "whatItMeans": "Explain the mental model with one concrete good example and one common anti-pattern.",
        "whyItMatters": "Describe the tangible impact on delivery speed, reliability, cost, or risk.",
        "justification": "Explain why this belongs in the governance rubric and what fails silently without it.",
        "perspectives": [
            {"lens": "Canonical origin", "summary": "Cite the foundational book, paper, or standard behind this practice."},
            {"lens": "Pragmatic delivery", "summary": "How high-performing teams apply the 80/20 version without red tape."},
            {"lens": "When to relax", "summary": "Situations where enforcing this strictly adds friction with low value."},
        ],
        "references": [
            {"title": "Primary Reference Title", "author": "Author Name", "kind": "book", "section": "Chapter 1", "url": "https://example.org/primary-reference", "whyRead": "Why a human reviewer should read this first.", "agentResearchHint": "Search key terms when performing comprehensive analysis."},
            {"title": "Secondary Standard or Guide", "author": "Organization", "kind": "guide", "section": "Section 1", "url": "https://example.org/secondary-guide", "whyRead": "Practical implementation checklist and trade-offs.", "agentResearchHint": "Cross-check repo practices against these criteria."},
        ],
        "bestPractices": ["Replace with concrete, verifiable engineering practices."],
        "considerations": ["Note repository archetypes or constraints where nuance is required."],
        "evaluationMethods": ["Deterministic probe or structured manual/LLM evidence check."],
        "improvementPlaybook": ["Step 1: Establish baseline visibility", "Step 2: Apply targeted fix"],
        "rankGuide": {
            "1": {"summary": "Absent or ad-hoc practice with recurring failures.", "evidence": "No repo signals found.", "howTo": "Document minimal baseline expectation."},
            "5": {"summary": "Minimum sustainable baseline met consistently.", "evidence": "Baseline config or check present.", "howTo": "Automate verification in local workflow."},
            "8": {"summary": "Well-integrated, repeatable practice across core modules.", "evidence": "Clean automated evidence across releases.", "howTo": "Track trend regressions over time."},
            "10": {"summary": "Reference-grade maturity with continuous self-improvement.", "evidence": "Auditable longitudinal telemetry.", "howTo": "Share reusable templates with sibling repos."},
        },
    }
    md_text = dump_rubric_markdown(data, "criterion", prune_derived=True)
    root = Path(root_dir).resolve()
    target_path = root / "rubrics" / "disciplines" / disc_id / "domains" / dom_id / "criteria" / f"{crit_id}.md"
    rel = str(target_path.relative_to(root)).replace("\\", "/")
    if apply:
        if target_path.exists() and not overwrite:
            raise FileExistsError(f"Criterion file already exists: {rel} (pass overwrite=True to replace)")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(md_text, encoding="utf-8", newline="\n")
    lint_errs = lint_rubric_markdown(md_text, rel)
    return {"id": crit_id, "path": rel, "written": apply, "lintPassed": not lint_errs, "lintErrors": lint_errs}


__all__ = ["dump_rubric_markdown", "migrate_yaml_to_markdown", "audit_rubric_human_readability", "scaffold_criterion_markdown"]
