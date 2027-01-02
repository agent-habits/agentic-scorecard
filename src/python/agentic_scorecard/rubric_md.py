"""Zero-Dependency Markdown + YAML Frontmatter Rubric Parser & Narrative Validator."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from .yaml_codec import lint_yaml_text, loads_yaml

VALID_REFERENCE_KINDS = {
    "book", "paper", "rfc", "standard", "article", "talk", "course", "guide", "documentation",
}
_H1_RE = re.compile(r"^#\s+(.+?)\s*$")
_H2_RE = re.compile(r"^##\s+(.+?)\s*$")
_BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.+?)\s*$")
_PERSP_RE = re.compile(r"^\*\*([^*]+)\*\*\s*(?::|—|--|-)\s*(.+?)\s*$")
_REF_LINK_RE = re.compile(r"^\*\*\[([^\]]+)\]\(([^)]+)\)\*\*(?:\s*(?:—|--|-)\s*(.+))?$")
_REF_PLAIN_RE = re.compile(r"^\*\*([^*]+)\*\*(?:\s*(?:—|--|-)\s*(.+))?$")
_REF_META_RE = re.compile(r"^(.*?)\s*\(`?([A-Za-z-]+)`?(?:,\s*(.+?))?\)\s*$")
_SUB_WHY_RE = re.compile(r"^\*Why read:\*\s*(.+?)\s*$", re.I)
_SUB_HINT_RE = re.compile(r"^\*Agent research hint:\*\s*(.+?)\s*$", re.I)
_RANK_RE = re.compile(r"^\*\*([1-9]|10)\*\*\s*(?::|—|-)\s*(.+?)\s*$")
_RANK_BLANK_RE = re.compile(r'^(?:\*\(intentionally blank\)\*|\(intentionally blank\)|""|\'\')$', re.I)
_SECTION_PROSE = {
    "summary": "summary",
    "what it means": "whatItMeans",
    "why it matters": "whyItMatters",
    "justification": "justification",
    "agent instructions": "agentInstructions",
}
_SECTION_LIST = {
    "best practices": "bestPractices",
    "considerations": "considerations",
    "evaluation methods": "evaluationMethods",
    "improvement playbook": "improvementPlaybook",
    "action item templates": "actionItemTemplates",
}


def split_frontmatter(text: str) -> Tuple[Dict[str, Any], str, int]:
    """Splits leading YAML frontmatter (`---` ... `---`) from Markdown body."""
    norm = (text or "").replace("\r\n", "\n")
    lines = norm.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError("Rubric Markdown file must begin with `---` YAML frontmatter.")
    end_idx = -1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx == -1:
        raise ValueError("Unclosed YAML frontmatter delimiter `---`.")
    fm_text = "\n".join(lines[1:end_idx])
    data = loads_yaml(fm_text) if fm_text.strip() else {}
    if not isinstance(data, dict):
        raise ValueError("YAML frontmatter must be a key/value mapping.")
    body = "\n".join(lines[end_idx + 1:])
    return data, body, end_idx + 2


def _split_sections(body: str) -> Tuple[Optional[str], List[Tuple[str, List[str]]]]:
    title_h1: Optional[str] = None
    sections: List[Tuple[str, List[str]]] = []
    cur_name: Optional[str] = None
    cur_lines: List[str] = []
    in_fence = False
    for line in body.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if not in_fence:
            if title_h1 is None and cur_name is None:
                hm = _H1_RE.match(line)
                if hm:
                    title_h1 = hm.group(1).strip()
                    continue
            h2 = _H2_RE.match(line)
            if h2:
                if cur_name is not None:
                    sections.append((cur_name, cur_lines))
                cur_name = h2.group(1).strip()
                cur_lines = []
                continue
        if cur_name is not None:
            cur_lines.append(line)
    if cur_name is not None:
        sections.append((cur_name, cur_lines))
    return title_h1, sections


def _clean_prose(lines: List[str]) -> str:
    return "\n".join(ln.rstrip() for ln in lines).strip()


def _parse_list_items(lines: List[str]) -> List[str]:
    out: List[str] = []
    for ln in lines:
        m = _BULLET_RE.match(ln)
        if m:
            out.append(m.group(1).strip())
    return out


def _parse_perspectives(lines: List[str]) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    for ln in lines:
        bm = _BULLET_RE.match(ln)
        if not bm:
            continue
        pm = _PERSP_RE.match(bm.group(1).strip())
        if pm:
            out.append({"lens": pm.group(1).strip(), "summary": pm.group(2).strip()})
    return out


def _parse_references(lines: List[str]) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    cur: Optional[Dict[str, str]] = None
    for ln in lines:
        if not ln.strip():
            continue
        indent = len(ln) - len(ln.lstrip(" "))
        bm = _BULLET_RE.match(ln)
        if not bm:
            continue
        content = bm.group(1).strip()
        if indent >= 2 and cur is not None:
            wm = _SUB_WHY_RE.match(content)
            hm = _SUB_HINT_RE.match(content)
            if wm:
                cur["whyRead"] = wm.group(1).strip()
            elif hm:
                cur["agentResearchHint"] = hm.group(1).strip()
            continue
        url, title, tail = "", "", ""
        lm = _REF_LINK_RE.match(content)
        if lm:
            title, url, tail = lm.group(1).strip(), lm.group(2).strip(), (lm.group(3) or "").strip()
        else:
            pm = _REF_PLAIN_RE.match(content)
            if not pm:
                continue
            title, tail = pm.group(1).strip(), (pm.group(2) or "").strip()
        author, kind, section = "", "", ""
        if tail:
            mm = _REF_META_RE.match(tail)
            if mm:
                author = mm.group(1).strip()
                kind = mm.group(2).strip().lower()
                section = (mm.group(3) or "").strip()
            else:
                author = tail
        cur = {"title": title, "author": author, "kind": kind, "section": section, "url": url, "whyRead": "", "agentResearchHint": ""}
        out.append(cur)
    return out


def _parse_rank_guide(lines: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for ln in lines:
        bm = _BULLET_RE.match(ln)
        if not bm:
            continue
        rm = _RANK_RE.match(bm.group(1).strip())
        if not rm:
            continue
        rank, body = rm.group(1), rm.group(2).strip()
        if _RANK_BLANK_RE.match(body):
            out[rank] = ""
            continue
        parts = [p.strip() for p in body.split("|")]
        entry: Dict[str, str] = {"summary": parts[0], "evidence": "", "howTo": ""}
        for extra in parts[1:]:
            if extra.lower().startswith("*evidence:*"):
                entry["evidence"] = extra[11:].strip()
            elif extra.lower().startswith("*how-to:*"):
                entry["howTo"] = extra[9:].strip()
        out[rank] = entry
    return out


def _derive_slot_anchors(rg: Dict[str, Any]) -> Dict[str, str]:
    def _txt(keys: Tuple[str, ...]) -> str:
        for k in keys:
            v = rg.get(k)
            if isinstance(v, dict) and str(v.get("summary") or "").strip():
                return str(v["summary"]).strip()
        return ""
    return {
        "low": _txt(("1", "2", "3")),
        "msp": _txt(("5", "4", "6")),
        "benchmark": _txt(("7", "6", "8")),
        "high": _txt(("8", "9", "7")),
        "aaa": _txt(("10", "9", "8")),
    }


def parse_rubric_markdown(text: str, source_path: Optional[str] = None) -> Dict[str, Any]:
    """Parses a Markdown + YAML frontmatter rubric shard into the canonical rubric dict."""
    fm, body, _ = split_frontmatter(text)
    out: Dict[str, Any] = dict(fm)
    title_h1, sections = _split_sections(body)
    if not out.get("title") and title_h1:
        out["title"] = title_h1
    for heading, lines in sections:
        key = heading.lower().replace("–", "-").strip()
        if key in _SECTION_PROSE:
            val = _clean_prose(lines)
            if val:
                out[_SECTION_PROSE[key]] = val
        elif key in _SECTION_LIST:
            items = _parse_list_items(lines)
            if items:
                out[_SECTION_LIST[key]] = items
        elif key in ("perspectives & trade-offs", "perspectives"):
            persp = _parse_perspectives(lines)
            if persp:
                out["perspectives"] = persp
        elif key in ("references & further reading", "references"):
            refs = _parse_references(lines)
            if refs:
                out["references"] = refs
        elif key in ("1-10 enablement guide", "rank guide"):
            rg = _parse_rank_guide(lines)
            if rg:
                out["rankGuide"] = rg
    if source_path and not out.get("sourceDoc"):
        out["sourceDoc"] = source_path.replace("\\", "/")
    if not out.get("industryStandards") and isinstance(out.get("references"), list):
        out["industryStandards"] = [f"{r['title']} ({r['author']})" if r.get("author") else r["title"] for r in out["references"]]
    if not out.get("slotAnchors") and isinstance(out.get("rankGuide"), dict):
        out["slotAnchors"] = _derive_slot_anchors(out["rankGuide"])
    return out


def validate_narrative_fields(data: Dict[str, Any], rel: str) -> List[Dict[str, Any]]:
    """Validates optional `perspectives` and `references` narrative metadata."""
    errs: List[Dict[str, Any]] = []
    if "perspectives" in data and data["perspectives"] is not None:
        ps = data["perspectives"]
        if not isinstance(ps, list):
            errs.append({"file": rel, "rule": "narrative-invalid-perspectives", "detail": "`perspectives` must be a list of {lens, summary} items."})
        else:
            for idx, item in enumerate(ps):
                if not isinstance(item, dict) or not str(item.get("lens") or "").strip() or not str(item.get("summary") or "").strip():
                    errs.append({"file": rel, "rule": "narrative-invalid-perspective-item", "detail": f"Perspective #{idx + 1} requires non-empty `lens` and `summary`."})
    if "references" in data and data["references"] is not None:
        refs = data["references"]
        if not isinstance(refs, list):
            errs.append({"file": rel, "rule": "narrative-invalid-references", "detail": "`references` must be a list of reference objects."})
        else:
            for idx, item in enumerate(refs):
                if not isinstance(item, dict) or not str(item.get("title") or "").strip():
                    errs.append({"file": rel, "rule": "narrative-invalid-reference-item", "detail": f"Reference #{idx + 1} requires a non-empty `title`."})
                    continue
                url = str(item.get("url") or "").strip()
                if url and not url.startswith(("http://", "https://")):
                    errs.append({"file": rel, "rule": "narrative-invalid-reference-url", "detail": f"Reference #{idx + 1} URL must start with http:// or https://."})
                kind = str(item.get("kind") or "").strip().lower()
                if kind and kind not in VALID_REFERENCE_KINDS:
                    errs.append({"file": rel, "rule": "narrative-invalid-reference-kind", "detail": f"Reference #{idx + 1} kind `{kind}` is not supported."})
    return errs


def lint_rubric_markdown(text: str, rel: str) -> List[Dict[str, Any]]:
    """Checks LF endings, frontmatter YAML validity, and Markdown rubric parsing."""
    errs: List[Dict[str, Any]] = []
    if "\r\n" in (text or ""):
        errs.append({"file": rel, "rule": "rubric-md-crlf", "detail": "Rubric Markdown must use LF line endings."})
    lines = (text or "").replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        errs.append({"file": rel, "rule": "rubric-md-missing-frontmatter", "detail": "Must begin with `---` YAML frontmatter."})
        return errs
    end_idx = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), -1)
    if end_idx == -1:
        errs.append({"file": rel, "rule": "rubric-md-unclosed-frontmatter", "detail": "Missing closing `---` frontmatter delimiter."})
        return errs
    fm_text = "\n".join(lines[1:end_idx])
    errs.extend(lint_yaml_text(fm_text, rel))
    try:
        parse_rubric_markdown(text, source_path=rel)
    except ValueError as exc:
        errs.append({"file": rel, "rule": "rubric-md-parse-error", "detail": str(exc)})
    return errs
