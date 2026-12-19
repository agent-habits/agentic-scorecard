"""Local Rubric Extensibility, Playbook Enrichment & Declarative Hook Engine."""
from __future__ import annotations

import copy
import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .repo_config import ensure_repo_scoring_workspace
from .rubric_compiler import merge_rubric_extensions, parse_rubric_markdown

_CID_PREFIX_RE = re.compile(r"^\[([a-z0-9._-]+)\]\s*")


def _collect_pack_index(pack: Dict[str, Any]) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    crit_idx: Dict[str, Dict[str, Any]] = {}
    disc_idx: Dict[str, Dict[str, Any]] = {}
    for d in pack.get("disciplines") or []:
        disc_idx[d["id"]] = d
        for dom in d.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    crit_idx[cr["id"]] = {
                        "criterion": cr,
                        "industryStandards": list(cr.get("industryStandards") or cat.get("industryStandards") or dom.get("industryStandards") or d.get("industryStandards") or []),
                        "improvementPlaybook": list(cr.get("improvementPlaybook") or cat.get("improvementPlaybook") or dom.get("improvementPlaybook") or d.get("improvementPlaybook") or []),
                        "actionItemTemplates": list(cr.get("actionItemTemplates") or cat.get("actionItemTemplates") or dom.get("actionItemTemplates") or d.get("actionItemTemplates") or []),
                        "agentInstructions": str(cr.get("agentInstructions") or cat.get("agentInstructions") or dom.get("agentInstructions") or d.get("agentInstructions") or ""),
                    }
    return crit_idx, disc_idx


def apply_local_rubric_overrides(
    target_dir: str | Path,
    pack: Dict[str, Any],
    cfg: Dict[str, Any],
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Loads `<repo>/.repo-scoring/rubrics/*.md` + `customRubricPaths` and applies `rubricOverrides`."""
    root = Path(target_dir).resolve()
    updated = copy.deepcopy(pack)
    ext_docs: List[Dict[str, Any]] = []
    loaded_files: List[str] = []
    seen: set[Path] = set()

    cand_paths: List[Path] = []
    local_rubrics = root / ".repo-scoring" / "rubrics"
    if local_rubrics.is_dir():
        cand_paths.extend(sorted(list(local_rubrics.glob("*.md")) + list(local_rubrics.glob("*.yaml")) + list(local_rubrics.glob("*.yml"))))
    for raw_p in cfg.get("customRubricPaths") or []:
        p = Path(raw_p) if Path(raw_p).is_absolute() else (root / raw_p)
        cand_paths.extend(sorted(list(p.glob("*.md")) + list(p.glob("*.yaml")) + list(p.glob("*.yml"))) if p.is_dir() else ([p] if p.is_file() else []))

    ext_manifests: List[Path] = []
    for fp in cand_paths:
        rfp = fp.resolve()
        if rfp in seen or not rfp.is_file():
            continue
        seen.add(rfp)
        rel = str(rfp.relative_to(root)).replace("\\", "/") if str(rfp).startswith(str(root)) else str(rfp).replace("\\", "/")
        if rfp.suffix.lower() in (".yaml", ".yml"):
            ext_manifests.append(rfp)
        else:
            ext_docs.append(parse_rubric_markdown(rfp.read_text(encoding="utf-8"), rel, "user-extension"))
        loaded_files.append(rel)

    added_ids: List[str] = []
    before_ids = {d["id"] for d in updated.get("disciplines") or []}
    if ext_docs:
        merged, custom_components = merge_rubric_extensions(updated.get("disciplines") or [], ext_docs, cfg)
        updated["disciplines"] = merged
        if custom_components:
            updated["customComponents"] = custom_components
    if ext_manifests:
        from .rubric_store import apply_extension_manifests
        updated = apply_extension_manifests(updated, ext_manifests)
    added_ids = [d["id"] for d in updated.get("disciplines") or [] if d["id"] not in before_ids]

    ov = dict(cfg.get("rubricOverrides") or {})
    disabled = set(ov.get("disabledCriteria") or [])
    weights = {k: float(v) for k, v in (ov.get("weights") or {}).items()}
    mins = {k: float(v) for k, v in (ov.get("minRequiredScores") or {}).items()}
    gates = {k: bool(v) for k, v in (ov.get("gatekeepers") or {}).items()}
    applied_cnt = 0

    for d in updated.get("disciplines") or []:
        if d["id"] in weights:
            d["weight"] = weights[d["id"]]
            applied_cnt += 1
        for dom in d.get("domains") or []:
            if dom["id"] in weights:
                dom["weight"] = weights[dom["id"]]
                applied_cnt += 1
            for cat in dom.get("categories") or []:
                if cat["id"] in weights:
                    cat["weight"] = weights[cat["id"]]
                    applied_cnt += 1
                kept = []
                for cr in cat.get("criteria") or []:
                    cid = cr["id"]
                    if cid in disabled:
                        applied_cnt += 1
                        continue
                    if cid in weights:
                        cr["weight"] = weights[cid]
                        applied_cnt += 1
                    if cid in mins:
                        cr["minRequiredScore"] = mins[cid]
                        applied_cnt += 1
                    if cid in gates:
                        cr["isGatekeeper"] = gates[cid]
                        applied_cnt += 1
                    kept.append(cr)
                cat["criteria"] = kept
            dom["categories"] = [c for c in (dom.get("categories") or []) if c.get("criteria")]
        d["domains"] = [dom for dom in (d.get("domains") or []) if dom.get("categories")]
    updated["disciplines"] = [d for d in (updated.get("disciplines") or []) if d.get("domains")]

    return updated, {
        "loadedCustomFiles": loaded_files,
        "addedDisciplineIds": added_ids,
        "appliedOverridesCount": applied_cnt,
        "disabledCriteria": sorted(disabled),
        "extraDisciplines": list(ov.get("extraDisciplines") or []),
    }


def _eval_declarative_hook(root: Path, hook: Dict[str, Any]) -> Dict[str, Any]:
    htype = str(hook.get("type", "file-exists")).lower()
    pass_sc = float(hook.get("passScore", 9.0))
    fail_sc = float(hook.get("failScore", 5.0))
    matched: List[str] = []

    if htype == "file-exists":
        targets = [str(p) for p in (hook.get("paths") or ([hook["pattern"]] if hook.get("pattern") else []))]
        matched = [p for p in targets if (root / p).exists()]
        passed = len(matched) >= int(hook.get("minCount", max(1, len(targets))))
        ev = f"Hook file-exists checked {len(targets)} path(s); found {len(matched)} ({', '.join(matched[:3]) or '0 paths'})."
    elif htype == "glob-count":
        pat = str(hook.get("pattern") or "**/*")
        matched = [str(p.relative_to(root)).replace("\\", "/") for p in root.glob(pat) if p.is_file()][:200]
        passed = len(matched) >= int(hook.get("minCount", 1))
        ev = f"Hook glob-count `{pat}` matched {len(matched)} file(s) ({', '.join(matched[:3]) or '0 files'})."
    elif htype == "regex-match":
        pat = str(hook.get("pattern") or "**/*")
        rx = re.compile(str(hook.get("regex") or "."), re.MULTILINE)
        files = [p for p in root.glob(pat) if p.is_file()][:200]
        matched = [str(p.relative_to(root)).replace("\\", "/") for p in files if rx.search(p.read_text(encoding="utf-8", errors="ignore"))]
        passed = len(matched) >= int(hook.get("minCount", 1))
        ev = f"Hook regex-match searched {len(files)} file(s) for `{pat}`; {len(matched)} match(es) ({', '.join(matched[:3]) or '0 files'})."
    else:
        return {"score": fail_sc, "evidence": [f"Hook type `{htype}` scanned 0 paths; unknown declarative hook type."], "detractors": [{"severity": "minor", "issue": f"Unsupported customProbeHooks type `{htype}`.", "impactPoints": round(10.0 - fail_sc, 2)}], "nextSteps": [{"action": "Use file-exists, glob-count, or regex-match in customProbeHooks.", "expectedDelta": round(10.0 - fail_sc, 2), "targetScore": 10.0}]}

    sc = pass_sc if passed else fail_sc
    delta = round(10.0 - sc, 2)
    return {
        "score": sc,
        "evidence": [ev],
        "detractors": [] if passed else [{"severity": "major", "issue": str(hook.get("issue") or f"Custom probe hook failed: {ev}"), "impactPoints": delta}],
        "nextSteps": [] if passed else [{"action": str(hook.get("action") or "Satisfy customProbeHooks requirement in repository."), "expectedDelta": delta, "targetScore": 10.0}],
    }


def evaluate_declarative_probe_hooks(target_dir: str | Path, cfg: Dict[str, Any], run_commands: bool = False) -> Dict[str, Any]:
    """Safely executes declarative `customProbeHooks` and (opt-in only) `customTools`/`customTests`."""
    root = Path(target_dir).resolve()
    overrides: Dict[str, Dict[str, Any]] = {}
    executions: List[Dict[str, Any]] = []

    for hk in cfg.get("customProbeHooks") or []:
        cid = str(hk.get("criterionId") or "").strip()
        if not cid:
            continue
        res = _eval_declarative_hook(root, hk)
        overrides[cid] = res
        executions.append({"kind": "declarative", "criterionId": cid, "type": hk.get("type", "file-exists"), "score": res["score"], "status": "PASS" if not res["detractors"] else "FAIL"})

    cmd_exec, cmd_def = 0, 0
    for kind, items in (("customTool", cfg.get("customTools") or []), ("customTest", cfg.get("customTests") or [])):
        for entry in items:
            cid = str(entry.get("criterionId") or "").strip()
            cmd = str(entry.get("command") or "").strip()
            name = str(entry.get("name") or cid or kind)
            if not cmd:
                continue
            if not run_commands:
                cmd_def += 1
                executions.append({"kind": kind, "name": name, "criterionId": cid, "status": "DEFERRED_OPT_IN", "hint": "Run with --run-custom-hooks to execute configured shell command."})
                continue
            cmd_exec += 1
            proc = subprocess.run(cmd, shell=True, cwd=str(root), capture_output=True, text=True, timeout=int(entry.get("timeoutSec", 30)))
            ok = proc.returncode == 0
            sc = float(entry.get("passScore", 9.0) if ok else entry.get("failScore", 4.0))
            delta = round(10.0 - sc, 2)
            if cid:
                overrides[cid] = {
                    "score": sc,
                    "evidence": [f"{kind} `{name}` exited with code {proc.returncode} ({len(proc.stdout)} stdout chars, 1 execution)."],
                    "detractors": [] if ok else [{"severity": "major", "issue": f"{kind} `{name}` failed with exit code {proc.returncode}.", "impactPoints": delta}],
                    "nextSteps": [] if ok else [{"action": f"Fix failing custom command `{cmd}` in `{name}`.", "expectedDelta": delta, "targetScore": 10.0}],
                }
            executions.append({"kind": kind, "name": name, "criterionId": cid, "status": "PASS" if ok else "FAIL", "exitCode": proc.returncode, "score": sc})

    return {"probeOverrides": overrides, "hookExecutions": executions, "customHooksCount": len(cfg.get("customProbeHooks") or []), "commandsExecuted": cmd_exec, "commandsDeferred": cmd_def}


def enrich_improvement_items_with_playbooks(items: List[Dict[str, Any]], rubric_pack: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Attaches industryStandards, improvementPlaybook & agentInstructions from rubric metadata to IMP-XX items."""
    crit_idx, disc_idx = _collect_pack_index(rubric_pack)
    for it in items:
        m = _CID_PREFIX_RE.match(str(it.get("title") or ""))
        meta = crit_idx.get(m.group(1)) if m else None
        if not meta and it.get("area") in disc_idx:
            d = disc_idx[it["area"]]
            meta = {"industryStandards": list(d.get("industryStandards") or []), "improvementPlaybook": list(d.get("improvementPlaybook") or []), "actionItemTemplates": list(d.get("actionItemTemplates") or []), "agentInstructions": str(d.get("agentInstructions") or "")}
        if meta:
            it["industryStandards"] = meta["industryStandards"]
            it["improvementPlaybook"] = meta["improvementPlaybook"]
            it["actionItemTemplates"] = meta["actionItemTemplates"]
            it["agentInstructions"] = meta["agentInstructions"]
    return items


def scaffold_custom_rubric_stub(target_dir: str | Path, discipline_id: str = "custom-discipline") -> Dict[str, Any]:
    """Scaffolds `<target>/.scorecard/rubrics/<discipline_id>.manifest.yaml` & starter config from template."""
    root = Path(target_dir).resolve()
    ws = ensure_repo_scoring_workspace(root)
    slug = re.sub(r"[^a-z0-9-]+", "-", discipline_id.lower()).strip("-") or "custom-discipline"
    prefix = slug.split("-")[0][:8] or "custom"
    tpl_src = Path(__file__).resolve().parents[3] / "rubrics" / "templates" / "CUSTOM_DISCIPLINE_TEMPLATE.yaml"
    raw = tpl_src.read_text(encoding="utf-8")
    rendered = raw.replace("custom-discipline", slug).replace("custom.", f"{prefix}.").replace("probe:custom.", f"probe:{prefix}.")
    out_dir = root / ".repo-scoring" / "rubrics"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_yaml = out_dir / f"{slug}.manifest.yaml"
    out_yaml.write_text(rendered, encoding="utf-8", newline="\n")

    cfg_path = root / ".repo-scoring" / "config.json"
    cfg_created = False
    if not cfg_path.exists():
        sample_cfg = {
            "customRubricPaths": [f".repo-scoring/rubrics/{slug}.manifest.yaml"],
            "rubricOverrides": {"extraDisciplines": [slug], "weights": {}, "disabledCriteria": []},
            "customProbeHooks": [{"criterionId": f"{prefix}.core.baseline-contract", "type": "file-exists", "paths": ["README.md"], "passScore": 8.5, "failScore": 5.0}],
            "customTools": [],
            "customTests": [],
        }
        cfg_path.write_text(json.dumps(sample_cfg, indent=2) + "\n", encoding="utf-8")
        cfg_created = True

    return {
        "targetRepo": root.name,
        "disciplineId": slug,
        "rubricStubPath": str(out_yaml).replace("\\", "/"),
        "configPath": str(cfg_path).replace("\\", "/"),
        "configCreated": cfg_created,
        "workspaceDir": ws["workspaceDir"],
    }


def render_playbooks_markdown_section(items: List[Dict[str, Any]], limit: int = 8) -> str:
    """Renders industry standards & step-by-step improvement playbooks cleanly in Markdown."""
    enriched = [it for it in items if it.get("improvementPlaybook") or it.get("industryStandards")][:limit]
    if not enriched:
        return ""
    lines = ["### Actionable Playbooks & Industry Standards"]
    for it in enriched:
        stds = ", ".join(it.get("industryStandards") or [])
        lines.append(f"- **{it['itemId']} ({it['priority']}) — {it['title']}**" + (f" | Standards: `{stds}`" if stds else ""))
        for step in (it.get("improvementPlaybook") or [])[:4]:
            lines.append(f"  - {step}")
    return "\n".join(lines) + "\n"


def format_improvement_action_html(it: Dict[str, Any], esc: Any) -> str:
    """Formats recommendedAction with standards pills & collapsible How-to-Improve Playbook HTML."""
    base = esc(it.get("recommendedAction") or "")
    stds = "".join(f"<span class='pill'>{esc(s)}</span> " for s in (it.get("industryStandards") or []))
    steps = "".join(f"<li>{esc(st)}</li>" for st in (it.get("improvementPlaybook") or []))
    inst = f"<p><b>Agent guidance:</b> {esc(it['agentInstructions'])}</p>" if it.get("agentInstructions") else ""
    if not stds and not steps:
        return base
    pb = f"<details><summary>How-to-Improve Playbook</summary>{inst}<ol>{steps}</ol></details>" if steps or inst else ""
    return f"<div>{base}</div><div>{stds}</div>{pb}"
