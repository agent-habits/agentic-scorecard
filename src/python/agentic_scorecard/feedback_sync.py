"""
Human-Approved Cross-Repo Config & Improvement Issue/PR Sync Planner.

Generates an offline, strictly non-destructive dry-run sync bundle inside
`<target_repo>/.repo-scoring/sync-plan/` containing:
  - `suggested-repo-score.config.json`
  - `github-issues-draft.json` (structured `IMP-XX` backlog payloads with playbook steps)
  - `SYNC_PLAN.md` (human-approval checklist + copy-paste `gh` CLI commands)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from .feedback_report import generate_target_repo_feedback_report


def _issue_body(item: Dict[str, Any], repo_name: str) -> str:
    pb = item.get("playbook") or {}
    steps = pb.get("steps") or []
    lines = [
        f"## Summary ({item.get('itemId')} · `{item.get('priority', 'P2')}`)",
        f"- **Repository:** `{repo_name}`",
        f"- **Area:** `{item.get('area', 'general')}`",
        f"- **Rationale:** {item.get('rationale', '')}",
        "",
        "## Recommended Action",
        str(item.get("recommendedAction") or ""),
    ]
    if steps:
        lines.extend(["", "## Implementation Checklist", *[f"- [ ] {s}" for s in steps]])
    return "\n".join(lines) + "\n"


def build_feedback_sync_plan(
    target_dir: str | Path = ".",
    *,
    dossier: Dict[str, Any] | None = None,
    max_issues: int = 8,
    write_plan: bool = True,
) -> Dict[str, Any]:
    """Builds a human-approved dry-run sync plan (config PR + draft GitHub Issues) inside `.repo-scoring/sync-plan/`."""
    root = Path(target_dir).resolve()
    active = dossier
    if active is None:
        cached_json = root / ".repo-scoring" / "reports" / f"{root.name}-feedback-report.json"
        if cached_json.is_file():
            try:
                active = json.loads(cached_json.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                active = None
    if active is None:
        active = generate_target_repo_feedback_report(root, save_to_db=False, include_ops_live=False)

    repo_name = str(active.get("repoName") or root.name)
    sug_cfg = (active.get("configAndIntegrationSuggestions") or {}).get("suggestedConfig") or {}
    items = list(active.get("improvementItems") or [])[: max(1, int(max_issues))]

    issues_draft: List[Dict[str, Any]] = []
    for it in items:
        prio = str(it.get("priority") or "P2")
        area = str(it.get("area") or "governance")
        issues_draft.append({
            "itemId": it.get("itemId"),
            "priority": prio,
            "area": area,
            "title": f"[{prio}] {it.get('title')}",
            "labels": ["repo-scoring", prio.lower(), area.replace("_", "-")],
            "bodyMarkdown": _issue_body(it, repo_name),
        })

    sync_dir = (root / ".repo-scoring" / "sync-plan").resolve()
    files_written: Dict[str, str] = {}
    if write_plan:
        sync_dir.mkdir(parents=True, exist_ok=True)
        cfg_file = sync_dir / "suggested-repo-score.config.json"
        iss_file = sync_dir / "github-issues-draft.json"
        md_file = sync_dir / "SYNC_PLAN.md"

        cfg_file.write_text(json.dumps(sug_cfg, indent=2) + "\n", encoding="utf-8")
        iss_file.write_text(json.dumps(issues_draft, indent=2) + "\n", encoding="utf-8")

        md_lines = [
            f"# Cross-Repo Config & Improvement Sync Plan — `{repo_name}`",
            "",
            "> **Status:** `DRY_RUN_HUMAN_APPROVAL_REQUIRED` — review before opening issues or copying `suggested-repo-score.config.json` to repo root.",
            "",
            "## 1. Config Adoption",
            f"- Copy `{cfg_file.name}` -> `repo-score.config.json` in `{repo_name}` (or open a config PR).",
            "",
            f"## 2. Draft Issues ({len(issues_draft)})",
        ]
        for idx, dr in enumerate(issues_draft, start=1):
            md_lines.append(f"{idx}. **{dr['itemId']}** (`{dr['priority']}` · `{dr['area']}`): {dr['title']}")
        md_lines.extend([
            "",
            "## 3. Manual Approval Commands (`gh` CLI)",
            "```bash",
            "# Review and apply config manually:",
            "cp .repo-scoring/sync-plan/suggested-repo-score.config.json repo-score.config.json",
            "# Optionally create a GitHub issue after approval:",
            "gh issue create --title \"[repo-scoring] Governance Improvements\" --body-file .repo-scoring/sync-plan/SYNC_PLAN.md",
            "```",
        ])
        md_file.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
        files_written = {
            "suggestedConfig": str(cfg_file).replace("\\", "/"),
            "issuesDraftJson": str(iss_file).replace("\\", "/"),
            "syncPlanMarkdown": str(md_file).replace("\\", "/"),
        }

    return {
        "syncPlanId": "repo-scoring-feedback-sync-plan",
        "mode": "DRY_RUN_HUMAN_APPROVAL_REQUIRED",
        "repoName": repo_name,
        "targetRepo": str(root).replace("\\", "/"),
        "syncDir": str(sync_dir).replace("\\", "/"),
        "issuesCount": len(issues_draft),
        "filesWritten": files_written,
        "issuesDraft": issues_draft,
    }
