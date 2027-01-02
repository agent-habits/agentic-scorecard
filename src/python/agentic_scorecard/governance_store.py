"""Persistent Org / Group / Repo Governance Policy Store & Runtime Overlay.

Stores organization defaults, app/site groups, per-repo runtime overrides, and
custom policies atomically in `<state_dir>/governance-policies.json` (or in-memory
when `state_path=None` for isolated tests) without mutating target repo git files.
"""

from __future__ import annotations

import copy
import json
import os
import re
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .criterion_params import merge_override_dicts
from .criterion_policy_view import merge_criterion_overrides
from .posture_reporting import DEFAULT_DECISION_POLICY, normalize_decision_policy
from .repo_config import load_repo_config

_VALID_SCOPES = ("org", "group", "repo")
_VALID_STRICTNESS = ("enterprise-strict", "balanced", "lenient")
_VALID_SEVERITIES = ("critical", "high", "medium", "low")


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _slugify(raw: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", str(raw or "").strip().lower()).strip("-") or f"grp-{uuid.uuid4().hex[:6]}"


def _dedupe(items: Any) -> List[str]:
    out: List[str] = []
    for raw in items or []:
        val = str(raw or "").strip()
        if val and val not in out:
            out.append(val)
    return out


def resolve_governance_state_path(state_path: str | Path | None = None) -> Optional[Path]:
    """Resolves `governance-policies.json` alongside `portal-state.json`, or `None` if isolated."""
    env_p = os.getenv("REPO_SCORE_GOVERNANCE_STATE_PATH", "").strip()
    if env_p: return Path(env_p).expanduser().resolve()
    if not state_path: return None
    p = Path(state_path).expanduser().resolve()
    return (p / "governance-policies.json") if p.is_dir() else (p.parent / "governance-policies.json")


def _default_state() -> Dict[str, Any]:
    return {
        "version": 2,
        "org": {"name": "Local Workspace Org", "minimumPassScore": 6.5, "strictness": "enterprise-strict", "defaultBaseBranch": "main", "decisionPolicy": dict(DEFAULT_DECISION_POLICY), "disabledDisciplines": [], "disabledCriteria": [], "criterionOverrides": {}, "customPolicies": []},
        "groups": {}, "repos": {}, "components": {},
    }


def _default_repo_entry() -> Dict[str, Any]:
    return {"disabledDisciplines": [], "enabledDisciplines": [], "disabledCriteria": [], "enabledCriteria": [], "criterionOverrides": {}, "minimumPassScore": None, "strictness": None, "defaultBaseBranch": None, "disabledCustomPolicies": [], "customPolicies": []}


class GovernancePolicyStore:
    """Thread-safe atomic JSON persistence for Org, Group, and Repo governance policies."""

    def __init__(self, state_path: str | Path | None = None) -> None:
        self._lock = threading.Lock()
        self.path: Optional[Path] = resolve_governance_state_path(state_path)
        self._state: Dict[str, Any] = _default_state()
        if self.path and self.path.is_file():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    base = _default_state()
                    base["org"].update(dict(loaded.get("org") or {}))
                    base["groups"], base["repos"], base["components"] = dict(loaded.get("groups") or {}), dict(loaded.get("repos") or {}), dict(loaded.get("components") or {})
                    self._state = base
            except (OSError, json.JSONDecodeError):
                pass

    def _flush_unlocked(self) -> None:
        if self.path is None: return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(self._state, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            snap = copy.deepcopy(self._state)
            snap["statePath"] = str(self.path).replace("\\", "/") if self.path else None
            snap["persisted"] = self.path is not None
            return snap

    def update_org(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            org = self._state["org"]
            if "name" in updates and str(updates["name"]).strip(): org["name"] = str(updates["name"]).strip()
            if "preset" in updates: org["preset"] = str(updates["preset"] or "").strip() or None
            if "defaultBaseBranch" in updates and str(updates["defaultBaseBranch"] or "").strip(): org["defaultBaseBranch"] = str(updates["defaultBaseBranch"]).strip()
            if isinstance(updates.get("decisionPolicy"), dict): org["decisionPolicy"] = normalize_decision_policy({**(org.get("decisionPolicy") or {}), **updates["decisionPolicy"]})
            if "minimumPassScore" in updates and updates["minimumPassScore"] is not None: org["minimumPassScore"] = round(max(1.0, min(10.0, float(updates["minimumPassScore"]))), 2)
            if updates.get("strictness") in _VALID_STRICTNESS: org["strictness"] = str(updates["strictness"])
            if "disabledDisciplines" in updates: org["disabledDisciplines"] = _dedupe(updates["disabledDisciplines"])
            if "disabledCriteria" in updates: org["disabledCriteria"] = _dedupe(updates["disabledCriteria"])
            if "criterionOverrides" in updates: org["criterionOverrides"] = merge_criterion_overrides(org.get("criterionOverrides"), updates["criterionOverrides"])
            self._flush_unlocked()
            return copy.deepcopy(org)

    def upsert_group(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        name = str(payload.get("name") or payload.get("id") or "").strip()
        if not name: raise ValueError("Group `name` is required.")
        gid = _slugify(str(payload.get("id") or name))
        with self._lock:
            ex = dict(self._state["groups"].get(gid) or {})
            entry = {
                "id": gid, "name": name,
                "description": str(payload.get("description") if "description" in payload else ex.get("description", "")).strip(),
                "repos": _dedupe(payload["repos"]) if "repos" in payload else list(ex.get("repos") or []),
                "disabledDisciplines": _dedupe(payload["disabledDisciplines"]) if "disabledDisciplines" in payload else list(ex.get("disabledDisciplines") or []),
                "disabledCriteria": _dedupe(payload["disabledCriteria"]) if "disabledCriteria" in payload else list(ex.get("disabledCriteria") or []),
                "criterionOverrides": merge_criterion_overrides(ex.get("criterionOverrides"), payload["criterionOverrides"]) if "criterionOverrides" in payload else dict(ex.get("criterionOverrides") or {}),
                "customPolicies": list(ex.get("customPolicies") or []),
            }
            self._state["groups"][gid] = entry
            self._flush_unlocked()
            return copy.deepcopy(entry)

    def delete_group(self, group_id: str) -> bool:
        with self._lock:
            if group_id not in self._state["groups"]: return False
            self._state["groups"].pop(group_id); self._flush_unlocked(); return True

    def update_repo_policy(self, repo_slug: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        slug = str(repo_slug or "").strip()
        if not slug: raise ValueError("Repository slug is required.")
        with self._lock:
            entry = {**_default_repo_entry(), **dict(self._state["repos"].get(slug) or {})}
            for k in ("disabledDisciplines", "enabledDisciplines", "disabledCriteria", "enabledCriteria", "disabledCustomPolicies"):
                if k in updates: entry[k] = _dedupe(updates[k])
            if "criterionOverrides" in updates: entry["criterionOverrides"] = merge_criterion_overrides(entry.get("criterionOverrides"), updates["criterionOverrides"])
            if "minimumPassScore" in updates:
                val = updates["minimumPassScore"]
                entry["minimumPassScore"] = None if val in (None, "") else round(max(1.0, min(10.0, float(val))), 2)
            if "strictness" in updates:
                val = str(updates["strictness"] or "").strip()
                entry["strictness"] = val if val in _VALID_STRICTNESS else None
            if "defaultBaseBranch" in updates: entry["defaultBaseBranch"] = str(updates["defaultBaseBranch"] or "").strip() or None
            if "preset" in updates: entry["preset"] = str(updates["preset"] or "").strip() or None
            if "groups" in updates and isinstance(updates["groups"], list):
                target_grps = set(_dedupe(updates["groups"]))
                for gid, grp in self._state["groups"].items():
                    members = list(grp.get("repos") or [])
                    if gid in target_grps and slug not in members: members.append(slug)
                    elif gid not in target_grps and slug in members: members = [m for m in members if m != slug]
                    grp["repos"] = members
            self._state["repos"][slug] = entry; self._flush_unlocked(); return copy.deepcopy(entry)

    def get_component_policy(self, repo_slug: str, component_id: str) -> Dict[str, Any]:
        with self._lock:
            return copy.deepcopy(self._state.setdefault("components", {}).get(f"{str(repo_slug).strip()}::{str(component_id).strip()}") or {})

    def update_component_policy(self, repo_slug: str, component_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        from .component_policy import normalize_component_override
        slug, cid = str(repo_slug or "").strip(), str(component_id or "").strip()
        if not slug or not cid: raise ValueError("Repository slug and component ID are required.")
        key = f"{slug}::{cid}"
        with self._lock:
            comps = self._state.setdefault("components", {})
            entry = normalize_component_override(comps.get(key) or {}, updates or {})
            if entry: comps[key] = entry
            else: comps.pop(key, None)
            self._flush_unlocked(); return copy.deepcopy(entry)

    def reset_component_policy(self, repo_slug: str, component_id: str) -> bool:
        key = f"{str(repo_slug or '').strip()}::{str(component_id or '').strip()}"
        with self._lock:
            removed = self._state.setdefault("components", {}).pop(key, None) is not None
            if removed: self._flush_unlocked()
            return removed

    def add_custom_policy(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        title = str(payload.get("title") or "").strip()
        if not title: raise ValueError("Policy `title` is required.")
        scope = str(payload.get("scope") or "org").strip().lower()
        if scope not in _VALID_SCOPES: raise ValueError(f"Invalid scope `{scope}`. Choose one of {_VALID_SCOPES}.")
        target = str(payload.get("scopeTarget") or "").strip()
        sev = str(payload.get("severity") or "medium").strip().lower()
        sev = sev if sev in _VALID_SEVERITIES else "medium"
        rec = {
            "id": f"pol-{uuid.uuid4().hex[:8]}", "title": title, "description": str(payload.get("description") or "").strip(),
            "scope": scope, "scopeTarget": target if scope != "org" else "", "disciplineId": str(payload.get("disciplineId") or "engineering-design").strip(),
            "severity": sev, "rulePattern": str(payload.get("rulePattern") or "").strip(), "enabled": bool(payload.get("enabled", True)), "createdAt": _utc_now(),
        }
        with self._lock:
            if scope == "org": self._state["org"]["customPolicies"].append(rec)
            elif scope == "group":
                if target not in self._state["groups"]: raise ValueError(f"Unknown group: {target}")
                self._state["groups"][target]["customPolicies"].append(rec)
            else:
                if not target: raise ValueError("Repository `scopeTarget` is required for repo-scoped policy.")
                repo_e = {**_default_repo_entry(), **dict(self._state["repos"].get(target) or {})}
                repo_e["customPolicies"].append(rec); self._state["repos"][target] = repo_e
            self._flush_unlocked(); return copy.deepcopy(rec)

    def _iter_policy_lists_unlocked(self) -> List[List[Dict[str, Any]]]:
        lists = [self._state["org"]["customPolicies"]]
        lists.extend(g["customPolicies"] for g in self._state["groups"].values())
        lists.extend(r["customPolicies"] for r in self._state["repos"].values())
        return lists

    def update_custom_policy(self, policy_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        with self._lock:
            for plist in self._iter_policy_lists_unlocked():
                for pol in plist:
                    if pol.get("id") == policy_id:
                        for k in ("title", "description", "disciplineId", "rulePattern"):
                            if k in updates and updates[k] is not None: pol[k] = str(updates[k]).strip()
                        if "severity" in updates and str(updates["severity"]).lower() in _VALID_SEVERITIES: pol["severity"] = str(updates["severity"]).lower()
                        if "enabled" in updates: pol["enabled"] = bool(updates["enabled"])
                        self._flush_unlocked(); return copy.deepcopy(pol)
            return None

    def delete_custom_policy(self, policy_id: str) -> bool:
        with self._lock:
            for plist in self._iter_policy_lists_unlocked():
                for i, pol in enumerate(plist):
                    if pol.get("id") == policy_id:
                        plist.pop(i); self._flush_unlocked(); return True
            return False

    def resolve_effective_policy(self, repo_slug: str, repo_root: Optional[Path] = None) -> Dict[str, Any]:
        """Merges precedence: repo local config -> org -> matching groups -> repo runtime overrides."""
        local_cfg = load_repo_config(repo_root) if repo_root else {}
        local_ov = local_cfg.get("rubricOverrides") or {}
        with self._lock:
            org = copy.deepcopy(self._state["org"])
            matched_groups = [copy.deepcopy(g) for g in self._state["groups"].values() if repo_slug in (g.get("repos") or [])]
            repo_ov = {**_default_repo_entry(), **copy.deepcopy(self._state["repos"].get(repo_slug) or {})}
        disc_src: Dict[str, str] = {}
        crit_src: Dict[str, str] = {}
        for d in _dedupe(local_ov.get("disabledDisciplines") or []): disc_src[d] = "repo-config"
        for c in _dedupe(local_ov.get("disabledCriteria") or []): crit_src[c] = "repo-config"
        for d in org.get("disabledDisciplines") or []: disc_src[d] = "org"
        for c in org.get("disabledCriteria") or []: crit_src[c] = "org"
        for grp in matched_groups:
            tag = f"group:{grp['id']}"
            for d in grp.get("disabledDisciplines") or []: disc_src[d] = tag
            for c in grp.get("disabledCriteria") or []: crit_src[c] = tag
        for d in repo_ov.get("disabledDisciplines") or []: disc_src[d] = "repo-override"
        for c in repo_ov.get("disabledCriteria") or []: crit_src[c] = "repo-override"
        for d in repo_ov.get("enabledDisciplines") or []: disc_src.pop(d, None)
        for c in repo_ov.get("enabledCriteria") or []: crit_src.pop(c, None)

        disabled_pols = set(repo_ov.get("disabledCustomPolicies") or [])
        custom_out: List[Dict[str, Any]] = []
        for src_label, plist in ([("org", org.get("customPolicies") or [])] + [(f"group:{g['id']}", g.get("customPolicies") or []) for g in matched_groups] + [("repo", repo_ov.get("customPolicies") or [])]):
            for pol in plist:
                eff_on = bool(pol.get("enabled", True)) and pol["id"] not in disabled_pols
                custom_out.append({**pol, "inheritedFrom": src_label, "effectiveEnabled": eff_on, "disabledByRepo": pol["id"] in disabled_pols})

        eff_ov: Dict[str, Dict[str, Any]] = {}
        for src_ov in ([org.get("criterionOverrides") or {}] + [g.get("criterionOverrides") or {} for g in matched_groups] + [repo_ov.get("criterionOverrides") or {}]):
            for cid, cval in src_ov.items():
                if isinstance(cval, dict) and cval: eff_ov[cid] = merge_override_dicts(eff_ov.get(cid, {}), cval)
        min_score = repo_ov["minimumPassScore"] if repo_ov.get("minimumPassScore") is not None else local_cfg.get("minimumPassScore", org.get("minimumPassScore", 6.5))
        strictness = repo_ov["strictness"] or local_cfg.get("scoringStrictness") or org.get("strictness") or "enterprise-strict"
        return {
            "repoName": repo_slug, "orgName": org.get("name", "Local Workspace Org"), "groups": [g["id"] for g in matched_groups],
            "minimumPassScore": float(min_score), "strictness": str(strictness),
            "defaultBaseBranch": str(repo_ov.get("defaultBaseBranch") or org.get("defaultBaseBranch") or "main"),
            "decisionPolicy": normalize_decision_policy(org.get("decisionPolicy")),
            "disabledDisciplines": sorted(disc_src.keys()), "disabledCriteria": sorted(crit_src.keys()),
            "disciplineSources": disc_src, "criterionSources": crit_src, "criterionOverrides": eff_ov,
            "repoEnabledDisciplines": list(repo_ov.get("enabledDisciplines") or []),
            "repoEnabledCriteria": list(repo_ov.get("enabledCriteria") or []),
            "customPolicies": custom_out, "localConfigPath": local_cfg.get("configPath"),
            "statePath": str(self.path).replace("\\", "/") if self.path else None,
        }


def apply_runtime_policy_overlay(cfg: Dict[str, Any], policy_overlay: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Merges an effective governance policy overlay into a repo config dict without writing disk files."""
    if not policy_overlay: return cfg
    merged = copy.deepcopy(cfg)
    ov = dict(merged.get("rubricOverrides") or {})
    ov["disabledDisciplines"] = _dedupe(list(ov.get("disabledDisciplines") or []) + list(policy_overlay.get("disabledDisciplines") or []))
    ov["disabledCriteria"] = _dedupe(list(ov.get("disabledCriteria") or []) + list(policy_overlay.get("disabledCriteria") or []))
    re_discs, re_crits = set(policy_overlay.get("repoEnabledDisciplines") or []), set(policy_overlay.get("repoEnabledCriteria") or [])
    if re_discs: ov["disabledDisciplines"] = [d for d in ov["disabledDisciplines"] if d not in re_discs]
    if re_crits: ov["disabledCriteria"] = [c for c in ov["disabledCriteria"] if c not in re_crits]
    for cid, cval in (policy_overlay.get("criterionOverrides") or {}).items():
        if not isinstance(cval, dict): continue
        if "weight" in cval: ov.setdefault("weights", {})[cid] = float(cval["weight"])
        if "minRequiredScore" in cval: ov.setdefault("minRequiredScores", {})[cid] = float(cval["minRequiredScore"])
        if "isGatekeeper" in cval: ov.setdefault("gatekeepers", {})[cid] = bool(cval["isGatekeeper"])
        if isinstance(cval.get("parameters"), dict) and cval["parameters"]:
            cp = merged.setdefault("criterionParameters", {}).setdefault(cid, {}); cp.update(cval["parameters"])
            if cid == "eng.solid.srp.file-cohesion":
                std = merged.setdefault("standards", {})
                if "idealFileLines" in cval["parameters"]: std["idealFileLines"] = int(cval["parameters"]["idealFileLines"])
                if "hardCeilingLines" in cval["parameters"]: std["hardCeilingLines"] = int(cval["parameters"]["hardCeilingLines"])
    merged["rubricOverrides"] = ov
    if policy_overlay.get("minimumPassScore") is not None: merged["minimumPassScore"] = float(policy_overlay["minimumPassScore"])
    if policy_overlay.get("strictness"): merged["scoringStrictness"] = str(policy_overlay["strictness"])
    merged["runtimeCustomPolicies"] = [p for p in (policy_overlay.get("customPolicies") or []) if p.get("effectiveEnabled")]
    return merged


__all__ = ["GovernancePolicyStore", "apply_runtime_policy_overlay", "resolve_governance_state_path"]
