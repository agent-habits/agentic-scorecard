"""Multi-value finding filter helpers and JQL-like Findings Query Language (FQL).

Zero-dependency stdlib module providing:
  - `INACTIVE_STATUSES`: lifecycle states excluded unless requested.
  - `parse_multi_param`: parses comma-separated strings or lists into unique values.
  - `matches_filters`: multi-value predicate matching for Findings & Collectors.
  - `parse_fql` / `evaluate_fql`: recursive-descent parser & evaluator for boolean
    queries (`AND`, `OR`, `NOT`, parentheses, `=`, `!=`, `~`, `!~`, `IN`, `NOT IN`,
    numeric `>`, `>=`, `<`, `<=`).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

INACTIVE_STATUSES = frozenset({"resolved", "hidden", "dismissed", "not_applicable"})

_FIELD_ALIASES: Dict[str, str] = {
    "repo": "repo", "repository": "repo", "severity": "severity", "sev": "severity",
    "effort": "effortTier", "efforttier": "effortTier", "value": "valueBand", "valueband": "valueBand",
    "discipline": "discipline", "disc": "discipline", "domain": "domain",
    "criterion": "criterion", "rule": "criterion", "ruleid": "criterion",
    "area": "actionGroup", "fixarea": "actionGroup", "actiongroup": "actionGroup",
    "action": "actionSub", "fixaction": "actionSub", "actionsub": "actionSub",
    "label": "labels", "labels": "labels", "type": "type", "ftype": "type", "status": "status",
    "component": "component", "comp": "component", "directory": "directory", "dir": "directory",
    "file": "file", "path": "file", "title": "title", "delta": "scoreDelta", "scoredelta": "scoreDelta",
    "gain": "estimatedGain", "estimatedgain": "estimatedGain", "roi": "roiScore", "roiscore": "roiScore",
    "score": "score", "text": "text", "q": "text",
}
_NUMERIC_FIELDS = frozenset({"scoreDelta", "estimatedGain", "roiScore", "score"})
_ALLOWED_OPS = frozenset({"=", "!=", "~", "!~", ">", ">=", "<", "<="})
_TWO_CHAR_OPS = ("!=", "!~", ">=", "<=")
_SINGLE_CHAR_PUNCT = frozenset({"(", ")", ",", "=", "~", ">", "<"})
_KEYWORDS = frozenset({"AND", "OR", "NOT", "IN"})
_SUPPORTED_LABEL = "action, area, component, criterion, delta, dir, discipline, domain, effort, file, gain, label, repo, roi, score, severity, status, text, title, type, value"


def parse_multi_param(raw: Any) -> List[str]:
    """Parses comma-separated strings or sequences into a deduplicated ordered list."""
    if raw is None:
        return []
    out, seen = [], set()
    for entry in (raw if isinstance(raw, (list, tuple, set)) else [raw]):
        if entry is None:
            continue
        for part in str(entry).split(","):
            val = part.strip()
            if val and val not in seen:
                seen.add(val)
                out.append(val)
    return out


def _finding_search_blob(f: Dict[str, Any]) -> str:
    return (
        f"{f.get('id','')} {f.get('title','')} {f.get('ruleId','')} {f.get('path','')} "
        f"{f.get('component','')} {f.get('disciplineTitle','')} {f.get('domainTitle','')} "
        f"{f.get('actionGroupTitle','')} {f.get('actionSubTitle','')} {f.get('remediation','')} "
        f"{' '.join(str(x) for x in (f.get('labels') or []))}"
    ).lower()


def _comp_matches(f: Dict[str, Any], target: str, *, include_descendants: bool = False) -> bool:
    t = str(target or "").strip().replace("\\", "/").strip("/")
    prefix_mode = include_descendants or t.endswith("/*")
    if t.endswith("/*"): t = t[:-2].rstrip("/")
    cid, cp = str(f.get("componentId") or f.get("component") or ""), str(f.get("componentPath") or f.get("directory") or "").replace("\\", "/").strip("/")
    anc = [str(a) for a in (f.get("componentAncestors") or [])]
    tl = t.lower()
    if cid.lower() == tl or (cp and cp.lower() == tl): return True
    if prefix_mode and t:
        return tl in [a.lower() for a in anc] or (cp and cp.lower().startswith(f"{tl}/")) or cid.lower().startswith(f"{tl}/")
    return False


def matches_filters(
    f: Dict[str, Any], *, repos: Sequence[str] = (), components: Sequence[str] = (),
    include_descendants: bool = False,
    directories: Sequence[str] = (), files: Sequence[str] = (), disciplines: Sequence[str] = (),
    domains: Sequence[str] = (), criteria: Sequence[str] = (), severities: Sequence[str] = (),
    effort_tiers: Sequence[str] = (), efforts: Sequence[str] = (), value_bands: Sequence[str] = (),
    min_delta: Optional[float] = None, min_gain: Optional[float] = None, ftypes: Sequence[str] = (),
    statuses: Sequence[str] = (), labels: Sequence[str] = (), action_groups: Sequence[str] = (),
    action_subs: Sequence[str] = (), include_resolved: bool = False, needle: str = "",
) -> bool:
    """Checks whether a finding matches all active multi-value filters."""
    if repos and f.get("repo") not in repos: return False
    if components and not any(_comp_matches(f, c, include_descendants=include_descendants) for c in components): return False
    if directories and f.get("directory") not in directories: return False
    if files and f.get("file") not in files: return False
    if disciplines and f.get("disciplineId") not in disciplines: return False
    if domains and f.get("domainId") not in domains: return False
    if criteria and (f.get("criterionId") or f.get("ruleId")) not in criteria: return False
    if severities and f.get("severity") not in severities: return False
    if effort_tiers and f.get("effortTier") not in effort_tiers: return False
    if efforts and f.get("effort") not in efforts: return False
    if value_bands and f.get("valueBand") not in value_bands: return False
    if min_delta is not None and float(f.get("scoreDelta") or 0.0) < min_delta: return False
    if min_gain is not None and float(f.get("estimatedGain") or 0.0) < min_gain: return False
    if ftypes and f.get("type") not in ftypes: return False
    if statuses:
        if f.get("status") not in statuses: return False
    elif not include_resolved and f.get("status") in INACTIVE_STATUSES:
        return False
    if labels:
        f_labels = {str(x).lower() for x in (f.get("labels") or [])}
        if not any(lb.lower() in f_labels for lb in labels): return False
    if action_groups and f.get("actionGroupId") not in action_groups: return False
    if action_subs and f.get("actionSubId") not in action_subs: return False
    if needle and needle not in _finding_search_blob(f): return False
    return True


def _tokenize_fql(raw: str) -> Tuple[List[Tuple[str, str]], Optional[str]]:
    tokens: List[Tuple[str, str]] = []
    i, n = 0, len(raw)
    while i < n:
        ch = raw[i]
        if ch.isspace():
            i += 1
        elif i + 1 < n and raw[i:i + 2] in _TWO_CHAR_OPS:
            tokens.append(("OP", raw[i:i + 2])); i += 2
        elif ch in _SINGLE_CHAR_PUNCT:
            tokens.append(("PUNCT" if ch in "()," else "OP", ch)); i += 1
        elif ch in ('"', "'"):
            quote, i, buf, closed = ch, i + 1, [], False
            while i < n:
                c = raw[i]
                if c == "\\" and i + 1 < n:
                    buf.append(raw[i + 1]); i += 2
                elif c == quote:
                    closed = True; i += 1; break
                else:
                    buf.append(c); i += 1
            if not closed:
                return [], f"Unterminated string literal starting at position {i}."
            tokens.append(("STR", "".join(buf)))
        elif ch.isalnum() or ch in "_.:/-*":
            start = i
            while i < n and (raw[i].isalnum() or raw[i] in "_.:/-*"):
                i += 1
            word = raw[start:i]
            tokens.append(("KW", word.upper()) if word.upper() in _KEYWORDS else ("WORD", word))
        else:
            return [], f"Unexpected character '{ch}' at position {i + 1}."
    return tokens, None


class _FqlParser:
    def __init__(self, tokens: List[Tuple[str, str]]) -> None:
        self.tokens, self.pos = tokens, 0

    def _peek(self) -> Optional[Tuple[str, str]]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _next(self) -> Optional[Tuple[str, str]]:
        tok = self._peek()
        if tok is not None: self.pos += 1
        return tok

    def parse(self) -> Tuple[Any, ...]:
        if not self.tokens: raise ValueError("Empty query.")
        node = self._or_expr()
        if self._peek() is not None:
            raise ValueError(f"Unexpected token '{self._peek()[1]}'.")  # type: ignore[index]
        return node

    def _or_expr(self) -> Tuple[Any, ...]:
        nodes = [self._and_expr()]
        while self._peek() == ("KW", "OR"):
            self._next(); nodes.append(self._and_expr())
        return nodes[0] if len(nodes) == 1 else ("or", tuple(nodes))

    def _and_expr(self) -> Tuple[Any, ...]:
        nodes = [self._not_expr()]
        while self._peek() == ("KW", "AND"):
            self._next(); nodes.append(self._not_expr())
        return nodes[0] if len(nodes) == 1 else ("and", tuple(nodes))

    def _not_expr(self) -> Tuple[Any, ...]:
        if self._peek() == ("KW", "NOT"):
            self._next(); return ("not", self._not_expr())
        if self._peek() == ("PUNCT", "("):
            self._next(); node = self._or_expr()
            if self._next() != ("PUNCT", ")"): raise ValueError("Expected closing ')' in query.")
            return node
        return self._clause()

    def _read_value(self) -> str:
        tok = self._next()
        if tok is None or tok[0] not in ("WORD", "STR"):
            raise ValueError(f"Expected value, got '{tok[1] if tok else 'end of query'}'.")
        return tok[1]

    def _clause(self) -> Tuple[Any, ...]:
        ftok = self._next()
        if ftok is None or ftok[0] != "WORD":
            raise ValueError(f"Expected field name, got '{ftok[1] if ftok else 'end of query'}'.")
        canon = _FIELD_ALIASES.get(ftok[1].lower())
        if not canon:
            raise ValueError(f"Unknown field '{ftok[1]}'. Supported: {_SUPPORTED_LABEL}.")
        op_tok = self._peek()
        if op_tok is None: raise ValueError(f"Expected operator after '{ftok[1]}'.")
        if op_tok in (("KW", "NOT"), ("KW", "IN")):
            neg = op_tok == ("KW", "NOT")
            if neg: self._next()
            if self._next() != ("KW", "IN"): raise ValueError(f"Expected 'IN' after '{ftok[1]} NOT'.")
            if self._next() != ("PUNCT", "("): raise ValueError("Expected '(' after IN.")
            if self._peek() == ("PUNCT", ")"): raise ValueError("IN (...) list cannot be empty.")
            vals: List[str] = []
            while True:
                vals.append(self._read_value())
                nxt = self._next()
                if nxt == ("PUNCT", ")"): break
                if nxt != ("PUNCT", ","): raise ValueError("Expected ',' or ')' in IN (...) list.")
            return ("cmp", canon, "NOT IN" if neg else "IN", tuple(vals))
        if op_tok[0] != "OP" or op_tok[1] not in _ALLOWED_OPS:
            raise ValueError(f"Unsupported operator '{op_tok[1]}' after '{ftok[1]}'.")
        self._next()
        val = self._read_value()
        if canon in _NUMERIC_FIELDS:
            try: float(val)
            except ValueError: raise ValueError(f"Field '{ftok[1]}' expects a numeric value, got '{val}'.")
        return ("cmp", canon, op_tok[1], val)


def parse_fql(raw: Optional[str]) -> Tuple[Optional[Tuple[Any, ...]], Optional[str]]:
    """Parses an FQL query string into `(ast, error_message)` without raising."""
    text = str(raw or "").strip()
    if not text: return None, None
    tokens, err = _tokenize_fql(text)
    if err: return None, err
    try: return _FqlParser(tokens).parse(), None
    except ValueError as exc: return None, str(exc)


def _field_values(f: Dict[str, Any], field: str, *, for_search: bool = False) -> List[str]:
    if field == "labels": return [str(x) for x in (f.get("labels") or [])]
    if field == "criterion": return [str(x) for x in (f.get("criterionId"), f.get("ruleId")) if x]
    if field == "file": return [str(x) for x in (f.get("file"), f.get("path")) if x]
    if field in ("discipline", "domain", "actionGroup", "actionSub"):
        id_k = f"{field}Id"
        return [str(x) for x in ((f.get(id_k), f.get(f"{field}Title")) if for_search else (f.get(id_k),)) if x]
    if field == "text": return [_finding_search_blob(f)]
    val = f.get(field)
    return [str(val)] if val is not None else []


def _eval_cmp(f: Dict[str, Any], field: str, op: str, raw_val: Any) -> bool:
    if field in _NUMERIC_FIELDS:
        lhs_raw = f.get(field)
        if lhs_raw is None: return op in ("!=", "NOT IN")
        try: lhs = float(lhs_raw)
        except (TypeError, ValueError): return False
        if op in ("IN", "NOT IN"):
            targets = {float(v) for v in raw_val}
            return (lhs in targets) if op == "IN" else (lhs not in targets)
        rhs = float(raw_val)
        return {"=": lhs == rhs, "!=": lhs != rhs, ">": lhs > rhs, ">=": lhs >= rhs, "<": lhs < rhs, "<=": lhs <= rhs}.get(op, False)
    if field == "text" and op in ("=", "~"): return str(raw_val).lower() in _finding_search_blob(f)
    if field == "text" and op in ("!=", "!~"): return str(raw_val).lower() not in _finding_search_blob(f)
    if field == "component" and op == "=": return _comp_matches(f, str(raw_val))
    if field == "component" and op == "!=": return not _comp_matches(f, str(raw_val))
    vals = [v.lower() for v in _field_values(f, field, for_search=op in ("~", "!~"))]
    if op == "IN": return any(v in {str(x).lower() for x in raw_val} for v in vals)
    if op == "NOT IN": return all(v not in {str(x).lower() for x in raw_val} for v in vals)
    target = str(raw_val).lower()
    if op == "=": return target in vals
    if op == "!=": return target not in vals
    if op == "~": return any(target in v for v in vals)
    if op == "!~": return all(target not in v for v in vals)
    return False


def evaluate_fql(ast: Optional[Tuple[Any, ...]], finding: Dict[str, Any]) -> bool:
    """Evaluates a parsed FQL AST against a finding dict."""
    if ast is None: return True
    kind = ast[0]
    if kind == "and": return all(evaluate_fql(child, finding) for child in ast[1])
    if kind == "or": return any(evaluate_fql(child, finding) for child in ast[1])
    if kind == "not": return not evaluate_fql(ast[1], finding)
    return _eval_cmp(finding, ast[1], ast[2], ast[3])


__all__ = ["INACTIVE_STATUSES", "evaluate_fql", "matches_filters", "parse_fql", "parse_multi_param"]
