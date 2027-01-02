"""Memory-Managed Lazy YAML Rubric Orchestrator, Extension Manifest Merger & Disk Cache."""
from __future__ import annotations

import copy
import hashlib
import json
from collections import OrderedDict
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

from .criterion_params import explain_scoring_defaults, infer_criterion_parameters
from .rank_guide import build_enablement_slots, infer_assessment_profile
from .rubric_md import parse_rubric_markdown
from .yaml_codec import dumps_yaml, loads_yaml

_ALL_TIERS = ("lite", "standard", "comprehensive")

CALIBRATION_ANCHORS = {
    "1": "Broken / Hostile: Crashes, corrupts state, violates security boundaries, or completely absent.",
    "2": "Barebones Concept: Rudimentary stub or placeholder; frequent failures; zero validation.",
    "3": "Early Rough Draft: Works on a single happy path via monolithic hacks; high technical debt; zero tests.",
    "4": "Serviceable Prototype: Functional mechanics operate, but flat, fragile, or inconsistent.",
    "5": "Minimum Shippable Product (MSP): Clean functional baseline, zero known bugs, basic test coverage.",
    "6": "Competent Commercial Standard: Deliberate structure, consistent patterns, good error handling, solid docs.",
    "7": "High-Quality Benchmark: Exemplary modularity, edge-case resilience, automated drift checks.",
    "8": "Polished Standout: Deep systemic synergy, self-validating pipelines, rich observability, zero friction.",
    "9": "Masterwork: Industry-leading craftsmanship; architectural elegance where every constraint is enforced by design.",
    "10": "AAA / Reference Standard: Canonical reference implementation; mathematically/empirically verified, zero debt.",
}

TIER_THRESHOLDS = [
    {"tier": "S", "label": "S-Tier (Exemplar)", "minScore": 9.0, "maxScore": 10.0, "gateAction": "PASS (Auto-Merge Eligible)"},
    {"tier": "A", "label": "A-Tier (Production Grade)", "minScore": 8.0, "maxScore": 8.99, "gateAction": "PASS (Auto-Merge Eligible)"},
    {"tier": "B", "label": "B-Tier (Release Candidate)", "minScore": 7.0, "maxScore": 7.99, "gateAction": "PASS WITH ADVISORY"},
    {"tier": "C", "label": "C-Tier (MSP / Technical Debt)", "minScore": 5.5, "maxScore": 6.99, "gateAction": "HOLD (Requires Remediation Plan)"},
    {"tier": "D", "label": "D-Tier (Deficient / Broken)", "minScore": 1.0, "maxScore": 5.49, "gateAction": "BLOCKED (Escalated to Human)"},
]


def _read_data(path: Path, source_path: Optional[str] = None) -> Any:
    raw = path.read_text(encoding="utf-8")
    suf = path.suffix.lower()
    if suf == ".md":
        return parse_rubric_markdown(raw, source_path=source_path)
    return json.loads(raw) if suf == ".json" else loads_yaml(raw)


def _resolve_shard(base_no_ext: Path) -> Path:
    for ext in (".md", ".yaml", ".json"):
        cand = Path(f"{base_no_ext}{ext}")
        if cand.is_file():
            return cand
    return Path(f"{base_no_ext}.yaml")


def build_slots(topic: str, msp: str, bench: str, aaa: str, low: str, high: str) -> List[Dict[str, Any]]:
    t = topic.lower()
    return [
        {"score": 1, "label": "Broken / Hostile", "expectation": f"{topic} is completely missing, broken, or actively hostile to system integrity.", "examples": [f"Missing or broken {t} causing immediate failure.", low]},
        {"score": 2, "label": "Barebones Concept", "expectation": f"Only a minimal placeholder exists for {t}; unverified and prone to failure.", "examples": [f"Untested stub file or empty configuration for {t}."]},
        {"score": 3, "label": "Early Rough Draft", "expectation": f"Ad-hoc implementation of {t} with monolithic or copy-pasted patterns and zero automated verification.", "examples": [low, "Ad-hoc implementation with no structure or tests."]},
        {"score": 4, "label": "Serviceable Prototype", "expectation": f"{topic} functions on the primary happy path, but contains rough edges, partial coverage, or manual steps.", "examples": [f"Partial {t} covering < 50% of modules without CI enforcement."]},
        {"score": 5, "label": "Minimum Shippable Product (MSP)", "expectation": msp, "examples": [f"Functional baseline {t} meeting core specification with zero critical bugs."]},
        {"score": 6, "label": "Competent Commercial Standard", "expectation": f"Deliberate, well-structured {t} applied consistently across core modules with documented conventions.", "examples": [f"Consistent {t} documented in docs/ and followed by primary modules."]},
        {"score": 7, "label": "High-Quality Benchmark", "expectation": bench, "examples": [f"Automated verification of {t} integrated into local test runner."]},
        {"score": 8, "label": "Polished Standout", "expectation": f"Comprehensive {t} with proactive edge-case handling, clear telemetry, and zero architectural friction.", "examples": [high, f"Proactive drift and boundary checks enforcing {t}."]},
        {"score": 9, "label": "Masterwork", "expectation": f"Exquisite execution of {t} where constraints are enforced by architecture and self-validating tests.", "examples": [f"Self-enforcing {t} with 100% module compliance and rich diagnostics."]},
        {"score": 10, "label": "AAA / Reference Standard", "expectation": aaa, "examples": [high, f"Canonical reference implementation of {t} verified by CI gates."]},
    ]


def _hydrate_criterion_slots(cr: Dict[str, Any], build_slots_fn: Any) -> Dict[str, Any]:
    out = dict(cr)
    if not out.get("assessmentProfile"):
        out["assessmentProfile"] = infer_assessment_profile(out)
    if not out.get("parameters"):
        out["parameters"] = infer_criterion_parameters(out)
    if not out.get("scoringRationale"):
        out["scoringRationale"] = explain_scoring_defaults(out)
    if not out.get("rubricSlots"):
        out["rubricSlots"] = build_enablement_slots(out)
    return out


def apply_extension_manifests(pack: Dict[str, Any], manifest_paths: List[str | Path]) -> Dict[str, Any]:
    """Applies one or more YAML/JSON `rubric-extension` manifests to a compiled rubric pack."""
    out = copy.deepcopy(pack)
    discs: List[Dict[str, Any]] = out.setdefault("disciplines", [])
    for mp in manifest_paths:
        mpath = Path(mp)
        if not mpath.is_file():
            continue
        mdata = _read_data(mpath)
        if not isinstance(mdata, dict):
            continue
        for nd in mdata.get("addDisciplines") or []:
            hydrated = copy.deepcopy(nd)
            for dom in hydrated.get("domains") or []:
                for cat in dom.get("categories") or []:
                    cat["criteria"] = [_hydrate_criterion_slots(cr, build_slots) for cr in (cat.get("criteria") or [])]
            discs.append(hydrated)
        for item in mdata.get("addCriteria") or []:
            td, tdom, tcat = item.get("targetDisciplineId"), item.get("targetDomainId"), item.get("targetCategoryId")
            cr = _hydrate_criterion_slots(copy.deepcopy(item["criterion"]), build_slots)
            disc_obj = next((d for d in discs if d["id"] == td), None)
            dom_obj = next((dm for dm in (disc_obj or {}).get("domains", []) if dm["id"] == tdom), None) if disc_obj else None
            cat_obj = next((c for c in (dom_obj or {}).get("categories", []) if c["id"] == tcat), None) if dom_obj else None
            if cat_obj is not None:
                cat_obj.setdefault("criteria", []).append(cr)
        overrides = mdata.get("overrideWeights") or {}
        disabled = set(mdata.get("disableCriteria") or [])
        for d in discs:
            if d["id"] in overrides:
                d["weight"] = float(overrides[d["id"]])
            for dm in d.get("domains") or []:
                for c in dm.get("categories") or []:
                    c["criteria"] = [cr for cr in (c.get("criteria") or []) if cr["id"] not in disabled]
                    for cr in c["criteria"]:
                        if cr["id"] in overrides:
                            cr["weight"] = float(overrides[cr["id"]])
    return out


class RubricStore:
    """Lazy LRU-bounded YAML rubric loader with `.repo-scoring/cache/` pass-scoped disk caching."""

    def __init__(self, root_dir: str | Path, max_cached_disciplines: int = 4, cache_dir: Optional[str | Path] = None) -> None:
        self.root = Path(root_dir).resolve()
        self.max_cached = max(1, int(max_cached_disciplines))
        self.cache_dir = Path(cache_dir).resolve() if cache_dir else (self.root / ".repo-scoring" / "cache")
        self._lru: OrderedDict[tuple[str, str], Dict[str, Any]] = OrderedDict()
        self._registry: Optional[Dict[str, Any]] = None
        self._calibration: Optional[Dict[str, Any]] = None
        self.stats: Dict[str, int] = {"cacheHits": 0, "cacheMisses": 0, "evictions": 0, "diskCacheHits": 0}

    def _reg_path(self) -> Path:
        return _resolve_shard(self.root / "rubrics" / "registry")

    @property
    def is_hierarchical(self) -> bool:
        return self._reg_path().is_file()

    def registry(self) -> Dict[str, Any]:
        if self._registry is None:
            self._registry = _read_data(self._reg_path())
        return self._registry

    def calibration(self) -> Dict[str, Any]:
        if self._calibration is None:
            cal_rel = self.registry().get("calibrationPath") or "rubrics/calibration.yaml"
            cal_path = self.root / cal_rel
            if not cal_path.is_file():
                cal_path = _resolve_shard(self.root / "rubrics" / "calibration")
            self._calibration = _read_data(cal_path) if cal_path.is_file() else {"calibrationAnchors": CALIBRATION_ANCHORS, "tierThresholds": TIER_THRESHOLDS}
        return self._calibration

    def tier_manifest(self, tier: str) -> Dict[str, Any]:
        tpath = _resolve_shard(self.root / "rubrics" / "tiers" / f"{tier}.manifest")
        if not tpath.is_file():
            raise FileNotFoundError(f"Missing tier manifest: {tpath}")
        return _read_data(tpath)

    def load_discipline(self, disc_id: str, tier: str = "comprehensive", hydrate_slots: bool = True) -> Dict[str, Any]:
        key = (disc_id, tier)
        if key in self._lru:
            self._lru.move_to_end(key); self.stats["cacheHits"] += 1
            return copy.deepcopy(self._lru[key])
        self.stats["cacheMisses"] += 1
        ddir = self.root / "rubrics" / "disciplines" / disc_id
        d_fp = _resolve_shard(ddir / "discipline")
        disc_meta = _read_data(d_fp, source_path=str(d_fp.relative_to(self.root)).replace("\\", "/") if d_fp.is_file() else None)
        active_tier = "comprehensive" if tier == "full-catalog" else tier
        domains: List[Dict[str, Any]] = []
        for dom_id in disc_meta.get("domainIds") or []:
            dom_dir = ddir / "domains" / dom_id
            dm_fp = _resolve_shard(dom_dir / "domain")
            dom_raw = _read_data(dm_fp, source_path=str(dm_fp.relative_to(self.root)).replace("\\", "/") if dm_fp.is_file() else None)
            if active_tier in _ALL_TIERS and active_tier not in (dom_raw.get("tiers") or _ALL_TIERS):
                continue
            cats: List[Dict[str, Any]] = []
            for cat_raw in dom_raw.get("categories") or []:
                if active_tier in _ALL_TIERS and active_tier not in (cat_raw.get("tiers") or _ALL_TIERS):
                    continue
                crits: List[Dict[str, Any]] = []
                for cid in cat_raw.get("criteriaIds") or []:
                    cr_fp = _resolve_shard(dom_dir / "criteria" / cid)
                    cr_raw = _read_data(cr_fp, source_path=str(cr_fp.relative_to(self.root)).replace("\\", "/") if cr_fp.is_file() else None)
                    if active_tier in _ALL_TIERS and active_tier not in (cr_raw.get("tiers") or _ALL_TIERS):
                        continue
                    crits.append(_hydrate_criterion_slots(cr_raw, build_slots) if hydrate_slots else cr_raw)
                if crits:
                    cats.append({**{k: v for k, v in cat_raw.items() if k != "criteriaIds"}, "criteria": crits})
            if cats:
                domains.append({**{k: v for k, v in dom_raw.items() if k != "categories"}, "categories": cats})
        disc_obj = {**{k: v for k, v in disc_meta.items() if k != "domainIds"}, "domains": domains}
        if len(self._lru) >= self.max_cached:
            self._lru.popitem(last=False); self.stats["evictions"] += 1
        self._lru[key] = disc_obj
        return copy.deepcopy(disc_obj)

    def unload_discipline(self, disc_id: Optional[str] = None) -> int:
        if disc_id is None:
            n = len(self._lru); self._lru.clear(); return n
        keys = [k for k in self._lru if k[0] == disc_id]
        for k in keys:
            del self._lru[k]
        return len(keys)

    def cached_discipline_ids(self) -> List[str]:
        return [k[0] for k in self._lru]

    @contextmanager
    def discipline_scope(self, disc_id: str, tier: str = "comprehensive") -> Iterator[Dict[str, Any]]:
        try:
            yield self.load_discipline(disc_id, tier=tier)
        finally:
            self.unload_discipline(disc_id)

    def _cache_key(self, tier: str) -> str:
        reg_bytes = self._reg_path().read_bytes()
        tier_bytes = _resolve_shard(self.root / "rubrics" / "tiers" / f"{tier}.manifest").read_bytes()
        return hashlib.sha256(reg_bytes + b"\n" + tier_bytes).hexdigest()[:12]

    def load_tier_pack(self, tier: str = "comprehensive", use_disk_cache: bool = True) -> Dict[str, Any]:
        tmanifest = self.tier_manifest(tier)
        cache_file = self.cache_dir / f"rubric-{tier}-{self._cache_key(tier)}.json"
        if use_disk_cache and cache_file.is_file():
            self.stats["diskCacheHits"] += 1
            return json.loads(cache_file.read_text(encoding="utf-8"))
        cal = self.calibration()
        discs = []
        for did in tmanifest.get("disciplineIds") or []:
            with self.discipline_scope(did, tier=tier) as loaded:
                if loaded.get("domains"):
                    discs.append(loaded)
        pack = {
            "id": tmanifest["id"], "name": tmanifest["name"], "schemaVersion": tmanifest.get("schemaVersion", "1.2.0"),
            "version": tmanifest.get("version", "1.0.0"), "profile": tier,
            "description": f"Loaded on demand via RubricStore for tier `{tier}` ({len(discs)} disciplines).",
            "calibrationAnchors": cal["calibrationAnchors"], "tierThresholds": cal["tierThresholds"],
            "disciplines": discs, "sourceManifest": self.build_source_manifest(limit_tier=tier),
        }
        if use_disk_cache:
            try:
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(json.dumps(pack, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
            except OSError:
                pass
        return pack

    def build_source_manifest(self, limit_tier: Optional[str] = None) -> List[Dict[str, Any]]:
        reg = self.registry()
        cal_rel = reg.get("calibrationPath") or "rubrics/calibration.yaml"
        reg_rel = str(self._reg_path().relative_to(self.root)).replace("\\", "/")
        paths = [reg_rel, cal_rel]
        if limit_tier:
            tp = _resolve_shard(self.root / "rubrics" / "tiers" / f"{limit_tier}.manifest")
            paths.append(str(tp.relative_to(self.root)).replace("\\", "/"))
            paths.extend(self.tier_manifest(limit_tier).get("criteriaPaths") or [])
        else:
            paths.extend(e["path"] for e in (reg.get("disciplines") or []))
        entries: List[Dict[str, Any]] = []
        for rel in paths:
            fp = self.root / rel
            if fp.is_file():
                raw = fp.read_bytes().replace(b"\r\n", b"\n")
                entries.append({"path": rel, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "origin": "core"})
        return entries

    def rebuild_tier_manifests(self, fingerprint_fn: Any) -> Dict[str, Any]:
        reg = self.registry()
        tiers_dir = self.root / "rubrics" / "tiers"
        tiers_dir.mkdir(parents=True, exist_ok=True)
        out: Dict[str, Any] = {}
        for tier in ("lite", "standard", "comprehensive", "full-catalog"):
            target_discs = [e["id"] for e in reg.get("disciplines") or [] if tier == "full-catalog" or (e.get("origin") != "extended" and tier in (e.get("tiers") or []))]
            pack_discs: List[Dict[str, Any]] = []
            cpaths: List[str] = []
            for did in target_discs:
                with self.discipline_scope(did, tier=tier) as loaded:
                    if loaded.get("domains"):
                        pack_discs.append(loaded)
                        for dom in loaded["domains"]:
                            for cat in dom["categories"]:
                                for cr in cat["criteria"]:
                                    cfp = _resolve_shard(self.root / "rubrics" / "disciplines" / did / "domains" / dom["id"] / "criteria" / cr["id"])
                                    cpaths.append(str(cfp.relative_to(self.root)).replace("\\", "/"))
            tman = {
                "id": f"agent-habits-{tier}", "name": f"Agent Habits {tier.title()} Governance Rubric", "profile": tier,
                "schemaVersion": "1.2.0", "version": "1.0.0", "rubricFingerprint": fingerprint_fn({"disciplines": pack_discs}),
                "disciplineIds": [d["id"] for d in pack_discs], "disciplineCount": len(pack_discs), "criteriaCount": len(cpaths), "criteriaPaths": cpaths,
            }
            hdr = f"Tier Manifest: {tier}\nAuto-generated from rubrics/disciplines/**/*.md — run --compile-rubrics to refresh."
            (tiers_dir / f"{tier}.manifest.yaml").write_text(dumps_yaml(tman, header_comment=hdr), encoding="utf-8", newline="\n")
            out[tier] = tman
        return out
