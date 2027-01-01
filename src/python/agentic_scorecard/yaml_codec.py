"""Zero-Dependency Pure-Python YAML 1.2 Subset Codec & Linter for Commented Rubric Files."""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional, Tuple

_BOOL_TRUE = {"true", "True", "TRUE"}
_BOOL_FALSE = {"false", "False", "FALSE"}
_NULL_WORDS = {"null", "Null", "NULL", "~"}
_INT_RE = re.compile(r"^-?(?:0|[1-9][0-9]*)$")
_FLOAT_RE = re.compile(r"^-?(?:0|[1-9][0-9]*)\.[0-9]+(?:[eE][+-]?[0-9]+)?$|^-?(?:0|[1-9][0-9]*)[eE][+-]?[0-9]+$")
_SAFE_KEY_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
_NEED_QUOTE_RE = re.compile(r"[:#\[\]{}&*!|>'\"%@`]|^\s|\s$|^[-?]\s|^$")


def _strip_comment(line: str) -> str:
    in_sq = in_dq = False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == "'" and not in_dq:
            if in_sq and i + 1 < len(line) and line[i + 1] == "'":
                i += 2; continue
            in_sq = not in_sq
        elif ch == '"' and not in_sq and (i == 0 or line[i - 1] != "\\"):
            in_dq = not in_dq
        elif ch == "#" and not in_sq and not in_dq and (i == 0 or line[i - 1].isspace()):
            return line[:i].rstrip()
        i += 1
    return line.rstrip()


def _parse_flow_list(inner: str) -> List[Any]:
    items: List[str] = []
    cur: List[str] = []
    in_sq = in_dq = False
    for i, ch in enumerate(inner):
        if ch == "'" and not in_dq:
            in_sq = not in_sq
        elif ch == '"' and not in_sq and (i == 0 or inner[i - 1] != "\\"):
            in_dq = not in_dq
        elif ch == "," and not in_sq and not in_dq:
            items.append("".join(cur)); cur = []; continue
        cur.append(ch)
    if "".join(cur).strip():
        items.append("".join(cur))
    return [_parse_scalar(it) for it in items]


def _parse_scalar(raw: str) -> Any:
    s = raw.strip()
    if s == "" or s in _NULL_WORDS:
        return None
    if s in _BOOL_TRUE:
        return True
    if s in _BOOL_FALSE:
        return False
    if s == "[]":
        return []
    if s == "{}":
        return {}
    if s.startswith('"') and s.endswith('"') and len(s) >= 2:
        return json.loads(s)
    if s.startswith("'") and s.endswith("'") and len(s) >= 2:
        return s[1:-1].replace("''", "'")
    if s.startswith("[") and s.endswith("]"):
        return _parse_flow_list(s[1:-1])
    if s.startswith("{") and s.endswith("}"):
        return json.loads(s)
    if _INT_RE.match(s):
        return int(s)
    return float(s) if _FLOAT_RE.match(s) else s


def _split_mapping_kv(text: str) -> Optional[Tuple[str, str]]:
    in_sq = in_dq = False
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "'" and not in_dq:
            if in_sq and i + 1 < len(text) and text[i + 1] == "'":
                i += 2; continue
            in_sq = not in_sq
        elif ch == '"' and not in_sq and (i == 0 or text[i - 1] != "\\"):
            in_dq = not in_dq
        elif ch == ":" and not in_sq and not in_dq and (i + 1 == len(text) or text[i + 1].isspace()):
            kr, vr = text[:i].strip(), text[i + 1:].strip()
            return (str(_parse_scalar(kr)) if kr.startswith(('"', "'")) else kr), vr
        i += 1
    return None


def _parse_block_scalar(lines: List[Tuple[int, str]], idx: int, parent_ind: int, style: str) -> Tuple[str, int]:
    collected: List[str] = []
    block_ind: Optional[int] = None
    j = idx
    while j < len(lines):
        raw = lines[j][1]
        if raw.strip() == "":
            collected.append(""); j += 1; continue
        ind = len(raw) - len(raw.lstrip(" "))
        if ind <= parent_ind:
            break
        block_ind = ind if block_ind is None else block_ind
        collected.append(raw[block_ind:] if len(raw) >= block_ind else "")
        j += 1
    while collected and collected[-1] == "" and style.endswith("-"):
        collected.pop()
    if style.startswith(">"):
        paras: List[str] = []
        buf: List[str] = []
        for ln in collected:
            if ln == "":
                if buf:
                    paras.append(" ".join(buf)); buf = []
                paras.append("")
            else:
                buf.append(ln.strip())
        if buf:
            paras.append(" ".join(buf))
        res = "\n".join(paras)
    else:
        res = "\n".join(collected)
    return (res + "\n" if (not style.endswith("-") and collected) else res), j


def _parse_node(lines: List[Tuple[int, str]], idx: int, indent: int) -> Tuple[Any, int]:
    while idx < len(lines) and _strip_comment(lines[idx][1]).strip() == "":
        idx += 1
    if idx >= len(lines):
        return None, idx
    s = _strip_comment(lines[idx][1]).lstrip(" ")
    return _parse_seq(lines, idx, indent) if (s == "-" or s.startswith("- ")) else _parse_map(lines, idx, indent)


def _skip_blank(lines: List[Tuple[int, str]], idx: int) -> int:
    while idx < len(lines) and _strip_comment(lines[idx][1]).strip() == "":
        idx += 1
    return idx


def _parse_seq(lines: List[Tuple[int, str]], idx: int, indent: int) -> Tuple[List[Any], int]:
    out: List[Any] = []
    n = len(lines)
    while idx < n:
        clean = _strip_comment(lines[idx][1])
        if clean.strip() == "":
            idx += 1; continue
        cur_ind = len(clean) - len(clean.lstrip(" "))
        if cur_ind < indent:
            break
        if cur_ind != indent:
            raise ValueError(f"Line {lines[idx][0]}: invalid sequence indentation ({cur_ind} != {indent})")
        text = clean.lstrip(" ")
        if not (text == "-" or text.startswith("- ")):
            break
        after = text[1:].lstrip(" ") if len(text) > 1 else ""
        if after in ("|", "|-", ">", ">-"):
            val, idx = _parse_block_scalar(lines, idx + 1, cur_ind, after); out.append(val)
        elif after == "":
            nxt = _skip_blank(lines, idx + 1)
            nxt_ind = (len(lines[nxt][1]) - len(lines[nxt][1].lstrip(" "))) if nxt < n else -1
            if nxt < n and nxt_ind > cur_ind:
                val, idx = _parse_node(lines, nxt, nxt_ind); out.append(val)
            else:
                out.append(None); idx = nxt
        else:
            if _split_mapping_kv(after) is not None and not after.startswith(("{", "[", '"', "'")):
                item_ind = cur_ind + 2
                val, rel = _parse_map([(lines[idx][0], (" " * item_ind) + after)] + lines[idx + 1:], 0, item_ind)
                out.append(val); idx += rel
            else:
                out.append(_parse_scalar(after)); idx += 1
    return out, idx


def _parse_map(lines: List[Tuple[int, str]], idx: int, indent: int) -> Tuple[Dict[str, Any], int]:
    out: Dict[str, Any] = {}
    n = len(lines)
    while idx < n:
        ln_no, raw = lines[idx]
        clean = _strip_comment(raw)
        if clean.strip() == "":
            idx += 1; continue
        cur_ind = len(clean) - len(clean.lstrip(" "))
        if cur_ind < indent:
            break
        if cur_ind != indent:
            raise ValueError(f"Line {ln_no}: invalid mapping indentation ({cur_ind} != {indent})")
        kv = _split_mapping_kv(clean.lstrip(" "))
        if kv is None:
            raise ValueError(f"Line {ln_no}: expected `key: value` mapping entry")
        key, val_raw = kv
        if key in out:
            raise ValueError(f"Line {ln_no}: duplicate mapping key `{key}`")
        if val_raw in ("|", "|-", ">", ">-"):
            out[key], idx = _parse_block_scalar(lines, idx + 1, cur_ind, val_raw)
        elif val_raw == "":
            nxt = _skip_blank(lines, idx + 1)
            if nxt < n:
                nc = _strip_comment(lines[nxt][1])
                ni = len(nc) - len(nc.lstrip(" "))
                is_seq = nc.lstrip(" ") == "-" or nc.lstrip(" ").startswith("- ")
                if ni > cur_ind or (ni == cur_ind and is_seq):
                    out[key], idx = _parse_node(lines, nxt, ni)
                else:
                    out[key], idx = None, nxt
            else:
                out[key], idx = None, nxt
        else:
            out[key] = _parse_scalar(val_raw); idx += 1
    return out, idx


def loads_yaml(text: str) -> Any:
    """Parses a pure YAML 1.2 subset document (comments, mappings, sequences, scalars, block strings)."""
    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    lines = [(i + 1, ln) for i, ln in enumerate(raw_lines) if ln.strip() != "---"]
    val, _ = _parse_node(lines, 0, 0)
    return {} if val is None else val


def _fmt_scalar(val: Any) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, list) and not val:
        return "[]"
    if isinstance(val, dict) and not val:
        return "{}"
    s = str(val)
    needs_q = s in _BOOL_TRUE or s in _BOOL_FALSE or s in _NULL_WORDS or _INT_RE.match(s) or _FLOAT_RE.match(s) or _NEED_QUOTE_RE.search(s) or "\n" in s or "\r" in s or "\t" in s
    return json.dumps(s, ensure_ascii=False) if needs_q else s


def _fmt_key(key: str) -> str:
    return key if (_SAFE_KEY_RE.match(key) and key not in _BOOL_TRUE and key not in _BOOL_FALSE and key not in _NULL_WORDS) else json.dumps(key, ensure_ascii=False)


def _dump_node(data: Any, indent: int) -> List[str]:
    pad = " " * indent
    if isinstance(data, dict) and data:
        out: List[str] = []
        for k, v in data.items():
            fk = _fmt_key(str(k))
            if (isinstance(v, (dict, list)) and v):
                out.append(f"{pad}{fk}:"); out.extend(_dump_node(v, indent + 2))
            else:
                out.append(f"{pad}{fk}: {_fmt_scalar(v)}")
        return out
    if isinstance(data, list) and data:
        out = []
        for item in data:
            if isinstance(item, dict) and item:
                for i, (k, v) in enumerate(item.items()):
                    fk, pfx = _fmt_key(str(k)), (f"{pad}- " if i == 0 else f"{pad}  ")
                    if isinstance(v, (dict, list)) and v:
                        out.append(f"{pfx}{fk}:"); out.extend(_dump_node(v, indent + 4))
                    else:
                        out.append(f"{pfx}{fk}: {_fmt_scalar(v)}")
            elif isinstance(item, list) and item:
                out.append(f"{pad}-"); out.extend(_dump_node(item, indent + 2))
            else:
                out.append(f"{pad}- {_fmt_scalar(item)}")
        return out
    return [f"{pad}{_fmt_scalar(data)}"]


def dumps_yaml(data: Any, header_comment: Optional[str] = None) -> str:
    """Serializes Python structures into clean, commented 2-space LF YAML."""
    lines = [f"# {ln}" if ln else "#" for ln in (header_comment.strip("\n").splitlines() if header_comment else [])]
    if lines:
        lines.append("")
    lines.extend(_dump_node(data, 0))
    return "\n".join(lines) + "\n"


def lint_yaml_text(text: str, rel_path: str = "") -> List[Dict[str, Any]]:
    """Checks YAML formatting invariants: LF endings, no tabs, no trailing spaces, valid parse & unique keys."""
    issues: List[Dict[str, Any]] = []
    if "\r" in text:
        issues.append({"file": rel_path, "line": 1, "rule": "yaml-crlf", "detail": "YAML files must use LF line endings."})
    for ln_no, ln in enumerate(text.replace("\r\n", "\n").split("\n"), start=1):
        if "\t" in ln:
            issues.append({"file": rel_path, "line": ln_no, "rule": "yaml-hard-tab", "detail": "Use spaces, not tabs."})
        if ln.endswith((" ", "\t")):
            issues.append({"file": rel_path, "line": ln_no, "rule": "yaml-trailing-whitespace", "detail": "Remove trailing whitespace."})
    try:
        loads_yaml(text)
    except ValueError as exc:
        issues.append({"file": rel_path, "line": 1, "rule": "yaml-parse-error", "detail": str(exc)})
    return issues
