"""
Non-Code Component Quality Scorer & Extended Role Auto-Tagging Rules.

Evaluates zero-code subsystems (`.github/`, `assets/`, `config/`, `data/`, etc.)
by validating YAML/JSON syntax, integrity manifests, asset hygiene, matching tests,
and docs — preventing false-positive `MATURITY_MISMATCH` penalties on healthy
production non-code directories while still flagging malformed configs.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple

from .yaml_codec import lint_yaml_text

EXTENDED_TAG_RULES: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("styles", ("/css/", "/styles/", "/scss/")),
    ("ui-web", ("/css/", "/styles/")),
    ("editor-studio", ("/editor/", "/studio/")),
    ("core-engine", ("/entities/", "/ecs/")),
    ("worldbuilding-narrative", ("/stories/", "/lore/", "/narrative/")),
    ("assets", ("/assets/", "/sprites/", "/audio/", "/images/")),
)

_MANIFEST_TOKENS = ("manifest", "checksum", "sha256", "lock", "index.json")
_ASSET_EXTS = {".svg", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".woff2", ".mp3", ".wav", ".ogg"}
_STRUCT_EXTS = {".json", ".yml", ".yaml"}


def score_non_code_component(
    rel: str,
    files: List[Path],
    tags: List[str],
    matched_tests: int,
    has_docs: bool,
    root: Path,
) -> float:
    """Computes a calibrated score (3.0–8.6) for components with `codeFileCount == 0`."""
    struct_files = [f for f in files if f.suffix.lower() in _STRUCT_EXTS]
    asset_files = [f for f in files if f.suffix.lower() in _ASSET_EXTS]
    workflow_files = [
        f for f in struct_files
        if "/.github/workflows/" in f"/{str(f.relative_to(root)).replace(chr(92), '/').lower()}"
    ]
    has_manifest = any(
        any(tok in f.name.lower() for tok in _MANIFEST_TOKENS)
        for f in struct_files
    )

    syntax_errors = 0
    for f in struct_files:
        txt = f.read_text(encoding="utf-8-sig", errors="ignore")
        if f.suffix.lower() == ".json":
            try:
                json.loads(txt)
            except (json.JSONDecodeError, ValueError):
                syntax_errors += 1
        else:
            res = lint_yaml_text(txt, str(f.relative_to(root)).replace("\\", "/"))
            if res:
                syntax_errors += 1

    # Structured config/workflow dirs or asset dirs with manifests/tests/docs start at 7.2;
    # docs-only dirs match the 7.3 baseline (+0.5 has_docs = 7.8); unverified raw assets start at 6.2.
    if struct_files:
        base = 7.2
    elif asset_files and (has_manifest or matched_tests > 0 or has_docs):
        base = 7.2
    elif asset_files:
        base = 6.2
    elif has_docs:
        base = 7.3
    else:
        base = 5.8

    score = base
    if struct_files:
        if syntax_errors == 0:
            score += 0.5
        else:
            score -= syntax_errors * 1.8
    if has_docs:
        score += 0.5
    if matched_tests > 0:
        score += 0.5
    if has_manifest or workflow_files:
        score += 0.3
    return round(min(8.6, max(3.0, score)), 2)
