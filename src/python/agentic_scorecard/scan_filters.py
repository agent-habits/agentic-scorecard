"""Shared file classification and selective scan scope helpers (leaf module)."""

from __future__ import annotations

from typing import List, Tuple

SCANNABLE_TEXT_EXTS: Tuple[str, ...] = (
    ".py", ".mjs", ".js", ".jsx", ".ts", ".tsx", ".astro", ".svelte", ".vue",
    ".html", ".css", ".scss", ".less", ".json", ".webmanifest", ".md", ".mdx",
    ".rst", ".yml", ".yaml", ".toml", ".xml", ".svg", ".ini", ".cfg", ".conf",
    ".sh", ".bash", ".zsh", ".ps1", ".bat", ".sql", ".rego", ".graphql", ".gql",
    ".prisma", ".proto", ".tf", ".hcl", ".rs", ".go", ".java", ".kt", ".rb", ".php",
    ".c", ".h", ".cpp", ".hpp", ".cs", ".swift", ".dart", ".lua", ".gd", ".tscn",
    ".tres", ".r", ".jl", ".txt", ".csv", ".tsv", ".env.example", ".env.sample",
    ".editorconfig", ".npmrc", ".nvmrc",
)

SCANNABLE_EXACT_NAMES: Tuple[str, ...] = (
    ".gitignore", ".env.example", ".aignore", ".dockerignore", "Dockerfile",
    "LICENSE", "Makefile", "Justfile", "Procfile", "CNAME", "CODEOWNERS",
    "MAINTAINERS", ".prettierrc", ".eslintrc", ".markdownlint.json",
)

BINARY_ASSET_EXTS: Tuple[str, ...] = (
    ".png", ".jpg", ".jpeg", ".webp", ".ico", ".gif", ".bmp", ".avif", ".tiff",
    ".woff", ".woff2", ".ttf", ".otf", ".eot", ".pdf", ".zip", ".tar", ".gz", ".7z",
    ".mp3", ".mp4", ".wav", ".ogg", ".webm", ".mov", ".wasm", ".exe", ".dll", ".so",
    ".dylib", ".pyc", ".db", ".sqlite", ".sqlite3", ".bin", ".dat", ".psd", ".ai",
    ".sketch", ".fig", ".glb", ".gltf",
)


def classify_repo_file(fname: str) -> str:
    """Classifies a file as `text`, `binary`, or `other`."""
    low = fname.lower()
    if fname in SCANNABLE_EXACT_NAMES or low.endswith(SCANNABLE_TEXT_EXTS):
        return "text"
    if low.endswith(BINARY_ASSET_EXTS):
        return "binary"
    return "other"


def path_matches_scope(rel: str, include_paths: List[str]) -> bool:
    """Returns True if repo-relative path matches any selected directory/component/file."""
    norm_rel = rel.replace("\\", "/").strip("/")
    for raw in include_paths:
        p = str(raw or "").replace("\\", "/").strip("/")
        if not p:
            continue
        if p == "(root)":
            if "/" not in norm_rel:
                return True
        elif norm_rel == p or norm_rel.startswith(p + "/"):
            return True
    return False


__all__ = [
    "BINARY_ASSET_EXTS",
    "SCANNABLE_EXACT_NAMES",
    "SCANNABLE_TEXT_EXTS",
    "classify_repo_file",
    "path_matches_scope",
]
