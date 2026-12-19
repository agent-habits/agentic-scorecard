"""
Dual-Mode Hybrid Repo Mount & Content-Addressed Delta Upload API.

Supports fast zero-copy read-only mount evaluation (`ingestionMode="ro-mount"`) and
`.gitignore`-aware, SHA-256 content-addressed incremental delta sync (`"http-delta"`).
"""

from __future__ import annotations

import base64
import gzip
import hashlib
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .feedback_report import generate_target_repo_feedback_report
from .repo_config import DEFAULT_IGNORE_DIRS

_MAX_BLOB_BYTES = 512 * 1024
_FORBIDDEN_FILES = {".env", "id_rsa", "id_ed25519"}
_TEXT_EXTS = {
    ".py", ".mjs", ".js", ".ts", ".tsx", ".jsx", ".json", ".md", ".yml", ".yaml",
    ".toml", ".html", ".css", ".svg", ".sh", ".ps1", ".txt", ".ini", ".cfg",
}


def _safe_rel_path(raw: str) -> str:
    rel = str(raw or "").replace("\\", "/").strip()
    if not rel or rel.startswith("/") or ":" in rel.split("/")[0]:
        raise ValueError(f"Unsafe relative path: `{raw}`")
    parts = [p for p in rel.split("/") if p]
    if not parts or any(p in (".", "..") for p in parts):
        raise ValueError(f"Path traversal forbidden: `{raw}`")
    if parts[-1].lower() in _FORBIDDEN_FILES or (parts[0] == ".git") or (parts[0] == "private"):
        raise ValueError(f"Forbidden ingestion path: `{raw}`")
    return "/".join(parts)


def _safe_repo_name(raw: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9._-]+", "-", str(raw or "repo").strip()).strip(".-")
    if not clean or ".." in clean:
        raise ValueError(f"Invalid repository name: `{raw}`")
    return clean


def _should_include(fp: Path, rel: str) -> bool:
    parts = rel.split("/")
    if any(p in DEFAULT_IGNORE_DIRS or p in ("private", ".git", "node_modules") or p.endswith(".egg-info") for p in parts[:-1]):
        return False
    fn = parts[-1]
    if fn.lower() in _FORBIDDEN_FILES:
        return False
    if fp.suffix.lower() not in _TEXT_EXTS and fn not in ("LICENSE", "Dockerfile", ".gitignore", ".env.example"):
        return False
    return fp.is_file() and fp.stat().st_size <= _MAX_BLOB_BYTES


def build_content_addressed_manifest(target_dir: str | Path) -> Dict[str, str]:
    """Builds `{rel_posix_path: sha256_hex}` honoring `.gitignore` and excluding `.env`/`private/`."""
    root = Path(target_dir).resolve()
    if not root.is_dir():
        raise ValueError(f"Target repository directory does not exist: {target_dir}")

    rel_candidates: List[str] = []
    if (root / ".git").exists():
        proc = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=str(root), capture_output=True, text=True, check=False,
        )
        if proc.returncode == 0:
            rel_candidates = [ln.strip().replace("\\", "/") for ln in proc.stdout.splitlines() if ln.strip()]

    if not rel_candidates:
        for dirpath, dirs, filenames in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in DEFAULT_IGNORE_DIRS and d not in ("private", ".git") and not d.endswith(".egg-info"))
            dpath = Path(dirpath)
            for fn in sorted(filenames):
                rel_candidates.append(str((dpath / fn).relative_to(root)).replace("\\", "/"))

    manifest: Dict[str, str] = {}
    for rel in sorted(set(rel_candidates)):
        fp = (root / rel).resolve()
        if _should_include(fp, rel):
            manifest[rel] = hashlib.sha256(fp.read_bytes()).hexdigest()
    return manifest


def build_delta_upload_payload(target_dir: str | Path, remote_hashes: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Builds minimal gzip-ready delta payload against `remote_hashes`."""
    root = Path(target_dir).resolve()
    local_hashes = build_content_addressed_manifest(root)
    known = dict(remote_hashes or {})
    changed_files: List[Dict[str, str]] = []
    raw_bytes = 0
    for rel, sha in local_hashes.items():
        if known.get(rel) != sha:
            data = (root / rel).read_bytes()
            raw_bytes += len(data)
            changed_files.append({"path": rel, "sha256": sha, "b64": base64.b64encode(data).decode("ascii")})
    deleted_paths = sorted(set(known) - set(local_hashes))
    return {
        "repoName": _safe_repo_name(root.name),
        "ingestionMode": "http-delta",
        "manifestHashes": local_hashes,
        "changedFiles": changed_files,
        "deletedPaths": deleted_paths,
        "stats": {
            "totalFiles": len(local_hashes),
            "uploadedFiles": len(changed_files),
            "unchangedFiles": len(local_hashes) - len(changed_files),
            "deletedFiles": len(deleted_paths),
            "rawBytes": raw_bytes,
        },
    }


class ContentAddressedWorkspaceStore:
    """Stores deduplicated SHA-256 blobs and materialized repo trees for HTTP delta ingest."""

    def __init__(self, staging_root: str | Path) -> None:
        self.root = Path(staging_root).resolve()
        self.blobs_dir = self.root / "blobs"
        self.repos_dir = self.root / "repos"
        self.blobs_dir.mkdir(parents=True, exist_ok=True)
        self.repos_dir.mkdir(parents=True, exist_ok=True)

    def get_repo_hashes(self, repo_name: str) -> Dict[str, str]:
        safe = _safe_repo_name(repo_name)
        mf = self.root / f"{safe}.manifest.json"
        if not mf.is_file():
            return {}
        try:
            data = json.loads(mf.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def apply_delta_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        safe_repo = _safe_repo_name(payload.get("repoName") or "repo")
        ws = (self.repos_dir / safe_repo).resolve()
        ws.mkdir(parents=True, exist_ok=True)
        prev_hashes = self.get_repo_hashes(safe_repo)

        updated = 0
        blobs_reused = 0
        manifest_hashes = dict(payload.get("manifestHashes") or {})
        for raw_rel, sha in manifest_hashes.items():
            _safe_rel_path(raw_rel)
            if not re.fullmatch(r"[0-9a-f]{64}", str(sha or "")):
                raise ValueError(f"Invalid SHA-256 digest for `{raw_rel}`")

        for item in payload.get("changedFiles") or []:
            rel = _safe_rel_path(str(item.get("path") or ""))
            sha = str(item.get("sha256") or "")
            data = base64.b64decode(str(item.get("b64") or "").encode("ascii"))
            if hashlib.sha256(data).hexdigest() != sha:
                raise ValueError(f"SHA-256 mismatch for uploaded file `{rel}`")
            blob = self.blobs_dir / sha
            if blob.is_file():
                blobs_reused += 1
            else:
                blob.write_bytes(data)
            out_file = (ws / rel).resolve()
            if ws not in out_file.parents and out_file != ws:
                raise ValueError(f"Resolved path escaped workspace: `{rel}`")
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_bytes(data)
            updated += 1

        for rel in manifest_hashes:
            if not (ws / rel).is_file():
                blob = self.blobs_dir / manifest_hashes[rel]
                if blob.is_file():
                    blobs_reused += 1
                    dst = (ws / rel).resolve()
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(blob.read_bytes())

        deleted = 0
        to_delete = set(payload.get("deletedPaths") or []) | (set(prev_hashes) - set(manifest_hashes))
        for raw_rel in sorted(to_delete):
            rel = _safe_rel_path(raw_rel)
            stale = (ws / rel).resolve()
            if stale.is_file():
                stale.unlink()
                deleted += 1

        (self.root / f"{safe_repo}.manifest.json").write_text(json.dumps(manifest_hashes, indent=2) + "\n", encoding="utf-8")
        return {
            "repoName": safe_repo,
            "workspaceDir": str(ws).replace("\\", "/"),
            "totalFiles": len(manifest_hashes),
            "updatedFiles": updated,
            "deletedFiles": deleted,
            "blobsReused": blobs_reused,
        }


def handle_ingest_get(clean_path: str, db_path: Path) -> Optional[Tuple[int, Dict[str, Any]]]:
    """Handles `GET /v1/ingest/<repo>/manifest` queries cleanly for `service_api.py`."""
    parts = [urllib.parse.unquote(p) for p in clean_path.strip("/").split("/") if p]
    if len(parts) == 4 and parts[0] == "v1" and parts[1] == "ingest" and parts[3] == "manifest":
        store = ContentAddressedWorkspaceStore(db_path.parent / "ingest-cache")
        repo = _safe_repo_name(parts[2])
        return 200, {"repoName": repo, "manifestHashes": store.get_repo_hashes(repo)}
    return None


def handle_ingest_post(clean_path: str, body: Dict[str, Any], db_path: Path) -> Optional[Tuple[int, Dict[str, Any]]]:
    """Handles `POST /v1/ingest` supporting `ro-mount` and `http-delta` modes."""
    if clean_path.rstrip("/") != "/v1/ingest":
        return None
    mode = str(body.get("ingestionMode") or "http-delta").strip()
    profile = str(body.get("profile") or "comprehensive").strip()
    delta_stats: Optional[Dict[str, Any]] = None
    if mode == "ro-mount":
        mount_raw = str(body.get("mountPath") or "").strip()
        target_dir = Path(mount_raw).expanduser().resolve()
        if not mount_raw or not target_dir.is_dir():
            raise ValueError(f"Invalid read-only mountPath: `{mount_raw}`")
    elif mode == "http-delta":
        ws_store = ContentAddressedWorkspaceStore(db_path.parent / "ingest-cache")
        delta_stats = ws_store.apply_delta_payload(body)
        target_dir = Path(delta_stats["workspaceDir"])
    else:
        raise ValueError(f"Unsupported ingestionMode `{mode}`")

    dossier = generate_target_repo_feedback_report(
        target_dir, profile=profile, include_live_llm=False, db_path=db_path, save_to_db=True, include_ops_live=False,
    )
    cs = dossier["comprehensiveReport"]["summary"]
    return 200, {
        "ok": True,
        "ingestionMode": mode,
        "repoName": dossier["repoName"],
        "profile": profile,
        "runId": dossier.get("sqliteRunId"),
        "finalScore": cs["finalScore"],
        "tier": cs["tier"],
        "gateAction": cs["gateAction"],
        "deltaStats": delta_stats,
    }


def push_repo_delta_to_service(target_dir: str | Path, service_url: str, profile: str = "comprehensive") -> Dict[str, Any]:
    """Thin client querying remote manifest hashes and pushing only changed files via gzip HTTP."""
    root = Path(target_dir).resolve()
    safe_repo = _safe_repo_name(root.name)
    base = service_url.rstrip("/")
    with urllib.request.urlopen(f"{base}/v1/ingest/{urllib.parse.quote(safe_repo)}/manifest", timeout=10) as resp:
        remote_hashes = json.loads(resp.read().decode("utf-8")).get("manifestHashes") or {}
    payload = {**build_delta_upload_payload(root, remote_hashes), "profile": profile}
    gz_body = gzip.compress(json.dumps(payload).encode("utf-8"), compresslevel=6)
    req = urllib.request.Request(
        f"{base}/v1/ingest",
        data=gz_body,
        headers={"Content-Type": "application/json", "Content-Encoding": "gzip"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    return {**result, "clientDeltaStats": {**payload["stats"], "compressedBytes": len(gz_body)}}
