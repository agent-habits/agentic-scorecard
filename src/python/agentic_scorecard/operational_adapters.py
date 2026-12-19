"""Working local JSON operational-feed ingestion & schema validation adapters.

Supports air-gapped and local-first telemetry reinforcement for:
  - issue-ticket-telemetry (.scorecard/operational/ticket-telemetry.json)
  - slo-observability-telemetry (.scorecard/operational/observability-telemetry.json)
  - ci-provenance-telemetry (.scorecard/operational/ci-telemetry.json)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

OPERATIONAL_DIR = Path(".scorecard") / "operational"

FEED_SPECS: Tuple[Dict[str, Any], ...] = (
    {
        "id": "issue-ticket-telemetry",
        "name": "Issue & Ticket Velocity Feed Adapter",
        "category": "Operational",
        "feedFile": "ticket-telemetry.json",
        "template": "docs/templates/operational/ticket-system-api.template.json",
        "detail": "Validates and ingests local JSON ticket velocity, PR-linkage, and deferral counts into operational criteria.",
        "requiredFields": {
            "provider": str,
            "totalCount": (int, float),
            "closedCount": (int, float),
            "closedWithLinkedPrRatio": (int, float),
            "unapprovedIrreversibleActions": (int, float),
        },
        "samplePayload": {
            "schemaVersion": "1.2.0",
            "provider": "github-issues",
            "lookbackDays": 30,
            "totalCount": 20,
            "closedCount": 19,
            "closedWithLinkedPrRatio": 0.95,
            "deferredCount": 3,
            "unapprovedIrreversibleActions": 0,
        },
    },
    {
        "id": "slo-observability-telemetry",
        "name": "SLO, Error Budget & FinOps Feed Adapter",
        "category": "Operational",
        "feedFile": "observability-telemetry.json",
        "template": "docs/templates/operational/observability-and-finops-api.template.json",
        "detail": "Validates and ingests uptime SLO, MTTR, and monthly agent token spend JSON snapshots into rel.ops/fin.ops criteria.",
        "requiredFields": {
            "provider": str,
            "uptimePercent": (int, float),
            "mttrMinutes": (int, float),
            "monthlyCostUsd": (int, float),
        },
        "samplePayload": {
            "schemaVersion": "1.2.0",
            "provider": "prometheus-or-sentry",
            "uptimePercent": 99.96,
            "mttrMinutes": 12,
            "monthlyCostUsd": 18.5,
        },
    },
    {
        "id": "ci-provenance-telemetry",
        "name": "CI Reliability & Provenance Feed Adapter",
        "category": "Security",
        "feedFile": "ci-telemetry.json",
        "template": "docs/templates/operational/ci-test-telemetry-api.template.json",
        "detail": "Validates and ingests CI pass rate, flake rate, and release provenance digest JSON snapshots into rel.ops/habits criteria.",
        "requiredFields": {
            "provider": str,
            "runsAnalyzed": (int, float),
            "passRatePercent": (int, float),
            "flakeRatePercent": (int, float),
        },
        "samplePayload": {
            "schemaVersion": "1.2.0",
            "provider": "github-actions",
            "runsAnalyzed": 50,
            "passRatePercent": 98.5,
            "flakeRatePercent": 0.2,
            "provenanceSigned": True,
        },
    },
)


def _spec_by_id(feed_id: str) -> Dict[str, Any]:
    for spec in FEED_SPECS:
        if spec["id"] == feed_id:
            return spec
    valid = ", ".join(s["id"] for s in FEED_SPECS)
    raise ValueError(f"Unknown operational feed '{feed_id}'. Expected one of: {valid}")


def _validate_feed_payload(spec: Dict[str, Any], payload: Any) -> Tuple[bool, List[str]]:
    if not isinstance(payload, dict):
        return False, ["Feed payload root must be a JSON object."]
    errors: List[str] = []
    for key, expected in spec["requiredFields"].items():
        if key not in payload:
            errors.append(f"Missing required field '{key}'.")
        elif isinstance(payload[key], bool) or not isinstance(payload[key], expected):
            errors.append(f"Field '{key}' has invalid type ({type(payload[key]).__name__}).")
    return len(errors) == 0, errors


def _normalize_metrics(spec_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    if spec_id == "issue-ticket-telemetry":
        ratio = float(payload["closedWithLinkedPrRatio"])
        unapproved = int(payload["unapprovedIrreversibleActions"])
        score = 10.0 if (ratio >= 0.95 and unapproved == 0) else (8.0 if (ratio >= 0.80 and unapproved == 0) else 5.0)
        return {
            "provider": payload["provider"],
            "closedCount": int(payload["closedCount"]),
            "totalCount": int(payload["totalCount"]),
            "closedWithLinkedPrRatio": round(ratio, 4),
            "deferredCount": int(payload.get("deferredCount", 0)),
            "unapprovedIrreversibleActions": unapproved,
            "suggestedScore": score,
        }
    if spec_id == "slo-observability-telemetry":
        uptime = float(payload["uptimePercent"])
        mttr = float(payload["mttrMinutes"])
        cost = float(payload["monthlyCostUsd"])
        score = 10.0 if (uptime >= 99.95 and cost <= 50.0 and mttr <= 15.0) else 7.0
        return {
            "provider": payload["provider"],
            "uptimePercent": round(uptime, 3),
            "mttrMinutes": round(mttr, 2),
            "monthlyCostUsd": round(cost, 2),
            "suggestedScore": score,
        }
    pass_rate = float(payload["passRatePercent"])
    flake_rate = float(payload["flakeRatePercent"])
    score = 10.0 if (pass_rate >= 98.0 and flake_rate <= 0.5) else 7.0
    return {
        "provider": payload["provider"],
        "runsAnalyzed": int(payload["runsAnalyzed"]),
        "passRatePercent": round(pass_rate, 2),
        "flakeRatePercent": round(flake_rate, 2),
        "provenanceSigned": bool(payload.get("provenanceSigned", False)),
        "suggestedScore": score,
    }


def write_operational_feed_template(target_dir: str | Path, feed_id: str, overwrite: bool = False) -> Dict[str, Any]:
    """Materializes a starter local operational JSON feed under `.scorecard/operational/`."""
    spec = _spec_by_id(feed_id)
    root = Path(target_dir).resolve()
    dest = root / OPERATIONAL_DIR / spec["feedFile"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not overwrite:
        return {"ok": True, "created": False, "feedId": feed_id, "path": str(dest.relative_to(root)).replace("\\", "/")}
    with dest.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(spec["samplePayload"], indent=2) + "\n")
    return {"ok": True, "created": True, "feedId": feed_id, "path": str(dest.relative_to(root)).replace("\\", "/")}


def ingest_local_operational_feeds(target_dir: str | Path) -> Dict[str, Any]:
    """Validates and ingests all local JSON operational feeds under `.scorecard/operational/`."""
    root = Path(target_dir).resolve()
    feeds: List[Dict[str, Any]] = []
    for spec in FEED_SPECS:
        rel_path = (OPERATIONAL_DIR / spec["feedFile"]).as_posix()
        fpath = root / OPERATIONAL_DIR / spec["feedFile"]
        entry: Dict[str, Any] = {
            "id": spec["id"],
            "name": spec["name"],
            "category": spec["category"],
            "feedPath": rel_path,
            "template": spec["template"],
            "detail": spec["detail"],
            "status": "CONFIGURABLE",
            "errors": [],
            "metrics": None,
        }
        if fpath.is_file():
            try:
                raw = json.loads(fpath.read_text(encoding="utf-8-sig"))
                valid, errs = _validate_feed_payload(spec, raw)
                if valid:
                    entry["status"] = "ACTIVE"
                    entry["metrics"] = _normalize_metrics(spec["id"], raw)
                else:
                    entry["status"] = "INVALID"
                    entry["errors"] = errs
            except json.JSONDecodeError as exc:
                entry["status"] = "INVALID"
                entry["errors"] = [f"Malformed JSON: {exc.msg} (line {exc.lineno})."]
        feeds.append(entry)
    return {
        "repoName": root.name,
        "operationalDir": OPERATIONAL_DIR.as_posix(),
        "activeCount": sum(1 for f in feeds if f["status"] == "ACTIVE"),
        "configurableCount": sum(1 for f in feeds if f["status"] == "CONFIGURABLE"),
        "invalidCount": sum(1 for f in feeds if f["status"] == "INVALID"),
        "feeds": feeds,
    }
