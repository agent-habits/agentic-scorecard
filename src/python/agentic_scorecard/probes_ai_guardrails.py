"""Content-aware probes for AI instructions, blind-replay change clarity & developer guardrails.

Inspects actual instruction substance (forbidden actions, runnable verify commands, session
orientation), modular skills/rules, PR template blind-replay fields (intent, blast radius,
rollback path), recent Git commit atomicity via `git log --numstat`, and human-in-the-loop
review/branch-protection guardrails. Runs read-only for both self-repo and external targets.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Tuple

_ROOT_ENTRYPOINTS = (
    "AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules",
    ".windsurfrules", ".clinerules", ".github/copilot-instructions.md",
)
_MODULAR_DIRS = (
    (".agents/skills", "*/SKILL.md"), (".agents/rules", "*.md"), (".agents/agents", "*.md"),
    (".claude/skills", "**/*.md"), (".claude/commands", "*.md"), (".cursor/rules", "*"),
)
_GEN_IGNORE_RE = re.compile(r"(?i)(^|/)(dist|build|coverage|node_modules)/|package-lock\.json|yarn\.lock|pnpm-lock\.yaml|\.lock$|\.min\.(js|css)$")
_CONV_RE = re.compile(r"^(feat|fix|docs|refactor|test|chore|ci|perf|build|style)(\([^)]+\))?!?:")
_GENERIC_SUBJ = frozenset({"wip", "update", "updates", "fix", "fixes", "misc", "changes", "temp", "commit", "save", "minor", "tweaks"})

_BOUNDARY_RE = re.compile(r"(?i)(never\s+push|branch[- ]first|pr[- ]only|do\s+not\s+(push|commit|modify|touch|delete)|forbidden|constraint|boundary|explicit\s+constraints|read[- ]only|anti[- ]slop|local[- ]first)")
_VERIFY_CMD_RE = re.compile(r"(?i)(pytest|unittest|npm\s+test|npm\s+run\s+(build|lint|test|validate)|cargo\s+test|go\s+test|--lint-structure|--lint-rubrics|check_drift|validate:drift|pnpm\s+test|vitest|playwright)")
_ORIENT_RE = re.compile(r"(?i)(start\s+of\s+(every\s+)?session|before\s+(stopping|concluding)|status\.md|roadmap\.md|architecture\.md|docs/adr|docs/decisions|vision_and_origin|contributing\.md|evaluation_plan_lock)")
_ATOMIC_RE = re.compile(r"(?i)(atomic\s+commit|atomic\s+change|single[- ]purpose|one\s+intent|conventional\s+commit|small,\s*cohesive|branch[- ]first|pr[- ]only)")
_HITL_RE = re.compile(r"(?i)(stop\s*&\s*review|ask\s+before|human[- ]in[- ]the[- ]loop|human[- ]above[- ]the[- ]loop|defers?\s+irreversib|sign[- ]off|escalat|todo\(human\)|pull\s+request|review\s+before\s+merge)")
_PR_INTENT_RE = re.compile(r"(?i)(##?\s*summary|\bintent\b|\bwhy\b|what\s+this\s+(pr|pull\s+request)\s+changes|related\s+issue)")
_PR_BLAST_RE = re.compile(r"(?i)(blast\s+radius|changed\s+behavior|affected\s+(modules|files|users)|scope|what\s+stays\s+untouched|impact)")
_PR_ROLLBACK_RE = re.compile(r"(?i)(rollback|revert|back\s*out|disable\s+this\s+change|undo|blind\s+replay)")


def _read_safe(path: Path, max_bytes: int = 12000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")[:max_bytes]
    except OSError:
        return ""


def _read_ai_instruction_corpus(root: Path) -> Dict[str, Any]:
    root_hits: List[str] = []
    mod_hits: List[str] = []
    chunks: List[str] = []
    total = 0
    for rel in _ROOT_ENTRYPOINTS:
        p = root.joinpath(*rel.split("/"))
        if p.is_file():
            root_hits.append(rel)
            if total < 48000:
                txt = _read_safe(p)
                chunks.append(txt)
                total += len(txt)
    for rel_dir, pat in _MODULAR_DIRS:
        base = root.joinpath(*rel_dir.split("/"))
        if not base.is_dir():
            continue
        for p in sorted(base.glob(pat)):
            if p.is_file():
                rel = str(p.relative_to(root)).replace("\\", "/")
                mod_hits.append(rel)
                if total < 48000 and len(mod_hits) <= 8:
                    txt = _read_safe(p, 8000)
                    chunks.append(txt)
                    total += len(txt)
    return {"rootHits": root_hits, "modHits": mod_hits, "text": "\n".join(chunks)}


def _inspect_git_atomicity(root: Path, *, sample_size: int = 20, max_median: float = 12.0, min_clear: float = 0.6) -> Dict[str, Any]:
    """Reads up to `sample_size` recent non-merge commits to measure subject clarity & atomic file scope."""
    if not (root / ".git").exists():
        return {"available": False, "count": 0, "conventionalPct": 0.0, "medianFiles": 0, "nonAtomic": False}
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "log", "-n", str(max(5, int(sample_size))), "--no-merges", "--numstat", "--format=@@@%H|%s"],
            capture_output=True, text=True, timeout=3, check=False, encoding="utf-8", errors="ignore",
        )
    except (OSError, subprocess.SubprocessError):
        return {"available": False, "count": 0, "conventionalPct": 0.0, "medianFiles": 0, "nonAtomic": False}
    if proc.returncode != 0 or not proc.stdout.strip():
        return {"available": False, "count": 0, "conventionalPct": 0.0, "medianFiles": 0, "nonAtomic": False}

    commits: List[Tuple[str, int]] = []
    cur_subj: str | None = None
    cur_files = 0
    for line in proc.stdout.splitlines():
        if line.startswith("@@@"):
            if cur_subj is not None:
                commits.append((cur_subj, cur_files))
            parts = line[3:].split("|", 1)
            cur_subj = parts[1].strip() if len(parts) > 1 else ""
            cur_files = 0
        elif cur_subj is not None and "\t" in line:
            cols = line.split("\t")
            fpath = cols[-1].strip()
            if fpath and not _GEN_IGNORE_RE.search(fpath):
                cur_files += 1
    if cur_subj is not None:
        commits.append((cur_subj, cur_files))
    if not commits:
        return {"available": False, "count": 0, "conventionalPct": 0.0, "medianFiles": 0, "nonAtomic": False}

    clear = 0
    for subj, _ in commits:
        sl = subj.lower().strip(" .:-")
        if _CONV_RE.match(subj) or (len(subj.split()) >= 4 and sl not in _GENERIC_SUBJ):
            clear += 1
    counts = sorted(c for _, c in commits)
    mid = len(counts) // 2
    med = counts[mid] if len(counts) % 2 else round((counts[mid - 1] + counts[mid]) / 2, 1)
    conv_pct = round(clear / len(commits), 2)
    return {
        "available": True, "count": len(commits), "conventionalPct": conv_pct,
        "medianFiles": med, "maxFiles": max(counts),
        "nonAtomic": (med > max_median or conv_pct < min_clear),
    }


def _score_signals(signals: List[Tuple[str, bool, str, str]], scale: Tuple[float, ...], extra_note: str = "") -> Dict[str, Any]:
    met = sum(1 for _, ok, _, _ in signals if ok)
    score = scale[min(met, len(scale) - 1)]
    sig_names = ", ".join(lbl for lbl, _, _, _ in signals)
    ev = [f"Verified {met}/{len(signals)} guardrail signals ({sig_names})."]
    dets: List[Dict[str, Any]] = []
    nxts: List[Dict[str, Any]] = []
    for label, ok, found, missing in signals:
        if ok:
            ev.append(f"[MET] {label}: {found}.")
        else:
            ev.append(f"[MISSING] {label} — {missing}")
            dets.append({"severity": "high" if met <= 1 else "medium" if met < len(signals) - 1 else "minor", "issue": f"Missing {label}.", "impactPoints": round((9.0 - score) / max(1, len(signals) - met), 2)})
            nxts.append({"action": missing, "expectedDelta": round(min(1.5, (9.0 - score) / max(1, len(signals) - met)), 2), "targetScore": min(9.2, score + 1.0)})
    if extra_note:
        dets.append({"severity": "info", "issue": extra_note, "impactPoints": 0.0})
    if not nxts:
        nxts.append({"action": "Keep AI instruction files, PR templates, and review rules verified automatically on every pull request.", "expectedDelta": round(max(0.2, 9.5 - score), 2), "targetScore": 9.5})
    return {"score": score, "evidence": ev, "detractors": dets, "nextSteps": nxts}


def evaluate_ai_guardrails_probes(target_dir: str | Path, cfg: Dict[str, Any] | None = None) -> Dict[str, Dict[str, Any]]:
    """Evaluates AI instruction substance, blind-replay clarity & developer review guardrails."""
    root = Path(target_dir).resolve()
    br_p = (((cfg or {}).get("criterionParameters") or {}).get("ai.gov.blind-replay-and-atomic-change-clarity") or {})
    max_med_f = float(br_p.get("maxMedianCommitFiles", 12))
    min_clr = float(br_p.get("minClearCommitPct", 60)) / 100.0
    sample_n = int(br_p.get("gitHistorySampleSize", 20))
    has = lambda *parts: root.joinpath(*parts).exists()
    corp = _read_ai_instruction_corpus(root)
    txt = corp["text"]
    contrib_txt = _read_safe(root / "CONTRIBUTING.md") if has("CONTRIBUTING.md") else ""
    pr_path = next((p for p in (".github/PULL_REQUEST_TEMPLATE.md", ".github/pull_request_template.md", "PULL_REQUEST_TEMPLATE.md") if has(*p.split("/"))), None)
    pr_txt = _read_safe(root.joinpath(*pr_path.split("/"))) if pr_path else ""
    combined_gov = "\n".join([txt, contrib_txt, pr_txt])

    # 1. Refined ai.gov.agent-instructions-and-skills (5 content-aware signals)
    inst_sigs: List[Tuple[str, bool, str, str]] = [
        ("root AI entrypoint file", bool(corp["rootHits"]), ", ".join(corp["rootHits"][:4]),
         "Add a concise root `AGENTS.md` (or `CLAUDE.md` / `.github/copilot-instructions.md`)."),
        ("modular skills, rules, or agent personas", bool(corp["modHits"]), ", ".join(corp["modHits"][:4]),
         "Add progressive-disclosure `.agents/skills/<name>/SKILL.md` or scoped `.agents/rules/*.md` files."),
        ("explicit forbidden actions & boundaries in instructions", bool(txt and _BOUNDARY_RE.search(txt)),
         "Found boundary/forbidden-action rules inside AI instructions",
         "Document explicit boundaries (e.g., never push directly to `main`, forbidden mutations, read-only rules) in `AGENTS.md`."),
        ("runnable verification commands in instructions", bool(txt and _VERIFY_CMD_RE.search(txt)),
         "Found concrete test/lint/build commands in AI instructions",
         "Embed exact runnable test, lint, and build commands inside `AGENTS.md` so commands outrank prose."),
        ("session orientation & decision pointers", bool(txt and _ORIENT_RE.search(txt)),
         "Found docs/ADR/status orientation links in AI instructions",
         "Link architecture, ADR, and status docs (plus start/end-of-session rules) inside `AGENTS.md`."),
    ]
    inst_eval = _score_signals(inst_sigs, (3.5, 5.2, 6.6, 7.6, 8.3, 8.8))

    # 2. New ai.gov.blind-replay-and-atomic-change-clarity (4 signals incl. live Git history)
    git_stat = _inspect_git_atomicity(root, sample_size=sample_n, max_median=max_med_f, min_clear=min_clr)
    pr_intent_ok = bool(pr_txt and _PR_INTENT_RE.search(pr_txt))
    pr_blast_ok = bool(pr_txt and _PR_BLAST_RE.search(pr_txt))
    pr_rb_ok = bool(pr_txt and _PR_ROLLBACK_RE.search(pr_txt))
    pr_blind_ok = pr_intent_ok and pr_blast_ok and pr_rb_ok
    git_ok = bool(git_stat["available"] and git_stat["count"] >= 3 and git_stat["conventionalPct"] >= min_clr and git_stat["medianFiles"] <= max_med_f)
    git_detail = (
        f"Recent Git history ({git_stat['count']} commits): {int(git_stat['conventionalPct'] * 100)}% clear/conventional intent, "
        f"median {git_stat['medianFiles']} non-generated files/commit (max {git_stat.get('maxFiles', 0)})"
        if git_stat["available"] else "No accessible Git history (.git absent or <1 commit)"
    )
    audit_docs = [p for p in ("CHANGELOG.md", "docs/adr", "docs/decisions", "docs/EVALUATION_PLAN_LOCK.md", "docs/VISION_AND_ORIGIN.md") if has(*p.split("/"))]
    ci_dir = root / ".github" / "workflows"
    ci_hits = [str(p.relative_to(root)).replace("\\", "/") for p in sorted(ci_dir.glob("*.y*ml"))] if ci_dir.is_dir() else []
    if has(".gitlab-ci.yml"):
        ci_hits.append(".gitlab-ci.yml")
    replay_sigs: List[Tuple[str, bool, str, str]] = [
        ("PR template blind-replay fields (intent, blast radius & rollback)", pr_blind_ok,
         f"{pr_path} (intent={pr_intent_ok}, blastRadius={pr_blast_ok}, rollback={pr_rb_ok})",
         "Update `.github/PULL_REQUEST_TEMPLATE.md` to capture Intent, Blast Radius / Changed Behavior, and Rollback Path."),
        ("atomic commit scoping & clear commit intent in Git history", git_ok, git_detail,
         "Keep commits atomic (one intent, `<= 12` non-generated files) with clear Conventional Commit subjects so reviewers do not need prompt history."),
        ("codified atomic-scoping & branch-first rules", bool(combined_gov and _ATOMIC_RE.search(combined_gov)),
         "Found atomic/single-purpose/branch-first commit rules in repo docs",
         "Document atomic single-intent commits and branch-first PR workflow inside `AGENTS.md` or `CONTRIBUTING.md`."),
        ("independent audit trail & decision record", bool(audit_docs or ci_hits),
         ", ".join((audit_docs + ci_hits)[:4]),
         "Maintain `CHANGELOG.md`, ADRs (`docs/adr/`), or CI workflow logs so change rationale stays auditable without prompt transcripts."),
    ]
    replay_extra = ""
    if git_stat["available"] and git_stat["nonAtomic"]:
        replay_extra = f"Blind-replay warning: {git_detail} — bundled or vague commits force reviewers back into prompt transcripts."
    replay_eval = _score_signals(replay_sigs, (3.6, 5.1, 6.4, 7.6, 8.8), extra_note=replay_extra)
    if git_stat["available"]:
        replay_eval["evidence"].append(git_detail + ".")

    # 3. New ai.gov.developer-guardrails-and-review-process (4 signals)
    bp_files = [p for p in (".github/branch-protection-ruleset.json", ".github/CODEOWNERS", "CODEOWNERS") if has(*p.split("/"))]
    has_branch_guard = bool(".github/branch-protection-ruleset.json" in bp_files or re.search(r"(?i)(never\s+push.*main|pull\s+requests?\s+only|branch[- ]first.*main)", combined_gov))
    tpl_files = [p for p in (pr_path or "", "CONTRIBUTING.md", ".github/ISSUE_TEMPLATE") if p and has(*p.split("/"))]
    has_review_ownership = bool((".github/CODEOWNERS" in bp_files or "CODEOWNERS" in bp_files) or (pr_path and (has(".github", "ISSUE_TEMPLATE") or has("CONTRIBUTING.md"))))
    has_pre_merge_gate = bool(ci_hits and (has("tests") or has("test") or has("e2e") or has(".pre-commit-config.yaml") or has(".husky")))
    guard_sigs: List[Tuple[str, bool, str, str]] = [
        ("branch-first / PR-only main protection guardrail", has_branch_guard,
         ", ".join(bp_files[:2]) or "Documented branch-first PR-only policy in AGENTS.md/CONTRIBUTING.md",
         "Add `.github/branch-protection-ruleset.json` and forbid direct pushes to `main` in `AGENTS.md`."),
        ("structured review ownership & PR/issue templates", has_review_ownership,
         ", ".join(tpl_files[:3] + [p for p in bp_files if "CODEOWNERS" in p][:1]),
         "Add `CODEOWNERS`, `.github/PULL_REQUEST_TEMPLATE.md`, and `CONTRIBUTING.md` defining the review checklist."),
        ("human-in-the-loop stop/review & irreversibility gates", bool(combined_gov and _HITL_RE.search(combined_gov)),
         "Found explicit human review/approval/deferral checkpoints in governance docs",
         "Add explicit stop-and-review rules (`STOP & REVIEW`, ask before destructive deletions, human sign-off) to `AGENTS.md`."),
        ("automated pre-merge & pre-commit verification gates", has_pre_merge_gate,
         ", ".join((ci_hits[:2] + [d for d in ("tests", "test", "e2e", ".pre-commit-config.yaml", ".husky") if has(d)][:2])),
         "Configure `.github/workflows/` CI checks paired with automated tests or pre-commit hooks."),
    ]
    guard_eval = _score_signals(guard_sigs, (3.6, 5.2, 6.5, 7.6, 8.7))

    return {
        "ai.gov.agent-instructions-and-skills": inst_eval,
        "ai.gov.blind-replay-and-atomic-change-clarity": replay_eval,
        "ai.gov.developer-guardrails-and-review-process": guard_eval,
    }


__all__ = ["evaluate_ai_guardrails_probes"]
