#!/usr/bin/env python3
"""Validate the deterministic structure of a copy brief."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from _common import CLAIM_ID_RE, emit, is_unknown, parse_date, problem, read_data

REQUIRED = {
    "decision",
    "as_of",
    "geography",
    "language",
    "evidence_mode",
    "asset",
    "channel",
    "placement",
    "audience",
    "trigger",
    "job",
    "funnel_stage",
    "awareness_hypothesis",
    "current_belief",
    "desired_belief",
    "desired_action",
    "product_mechanism",
    "offer",
    "material_terms",
    "claim_ids",
    "objections",
    "cta",
    "traffic_source",
    "destination",
    "voice_sources",
    "constraints",
    "primary_outcome",
    "quality_horizon",
    "guardrails",
}


def _nested(data: dict[str, Any], *path: str) -> Any:
    value: Any = data
    for key in path:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def canonicalize_brief(data: dict[str, Any]) -> dict[str, Any]:
    if "business_context" not in data:
        return data
    claims = data.get("claims") if isinstance(data.get("claims"), dict) else {}
    claim_ids: list[Any] = []
    for key in ("approved_claim_ids", "qualified_claim_ids", "test_only_claim_ids", "prohibited_claim_ids"):
        values = claims.get(key, [])
        if isinstance(values, list):
            claim_ids.extend(values)
    voice_sources = [
        _nested(data, "voice", "profile_path"),
        _nested(data, "voice", "approved_examples_path"),
    ]
    return {
        "decision": data.get("decision_id"),
        "as_of": data.get("as_of"),
        "geography": data.get("geography"),
        "language": data.get("language"),
        "evidence_mode": data.get("evidence_mode"),
        "asset": data.get("format"),
        "channel": data.get("channel"),
        "placement": data.get("placement"),
        "audience": _nested(data, "audience", "segment"),
        "trigger": _nested(data, "audience", "buying_or_use_occasion"),
        "job": _nested(data, "audience", "job"),
        "funnel_stage": data.get("funnel_stage"),
        "awareness_hypothesis": _nested(data, "audience", "awareness_state"),
        "current_belief": _nested(data, "audience", "current_belief"),
        "desired_belief": _nested(data, "audience", "desired_belief"),
        "desired_action": _nested(data, "journey", "desired_action"),
        "product_mechanism": _nested(data, "business_context", "product_mechanism"),
        "offer": _nested(data, "offer", "name"),
        "material_terms": [
            _nested(data, "offer", "price"),
            _nested(data, "offer", "billing_and_renewal_terms"),
            _nested(data, "offer", "eligibility"),
            _nested(data, "offer", "availability"),
            _nested(data, "offer", "cancellation_or_refund_terms"),
        ],
        "claim_ids": claim_ids,
        "objections": _nested(data, "audience", "observed_objections"),
        "cta": _nested(data, "journey", "cta"),
        "traffic_source": _nested(data, "journey", "traffic_or_entry_source"),
        "destination": _nested(data, "journey", "next_step"),
        "voice_sources": [item for item in voice_sources if item],
        "constraints": {
            "business": _nested(data, "business_context", "constraints"),
            "channel": data.get("channel_constraints"),
        },
        "primary_outcome": _nested(data, "business_context", "commercial_metric"),
        "quality_horizon": _nested(data, "business_context", "quality_horizon"),
        "guardrails": _nested(data, "business_context", "guardrails"),
    }


def validate_brief(data: Any) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if not isinstance(data, dict):
        return {"ok": False, "issues": [problem("invalid_root", "brief must be an object")], "warnings": []}

    data = canonicalize_brief(data)

    missing = sorted(REQUIRED - set(data))
    for key in missing:
        issues.append(problem("missing_field", f"missing required field: {key}", field=key))

    for key in sorted(REQUIRED & set(data)):
        if is_unknown(data[key]):
            warnings.append(problem("explicit_unknown", f"field is unknown: {key}", field=key))

    mode = data.get("evidence_mode")
    if mode not in {"verified_handoff", "current_direct", "evidence_pack", "provisional"}:
        issues.append(problem("invalid_evidence_mode", "evidence_mode must use an allowed value", value=mode))

    claim_ids = data.get("claim_ids")
    if not isinstance(claim_ids, list):
        issues.append(problem("invalid_claim_ids", "claim_ids must be a list"))
    else:
        for claim_id in claim_ids:
            if not isinstance(claim_id, str) or not CLAIM_ID_RE.fullmatch(claim_id):
                issues.append(problem("invalid_claim_id", "claim_ids entries must be CLM-*", value=claim_id))

    if not isinstance(data.get("material_terms"), list):
        issues.append(problem("invalid_material_terms", "material_terms must be a list"))
    if not isinstance(data.get("constraints"), dict):
        issues.append(problem("invalid_constraints", "constraints must be an object"))

    for field in ("objections", "voice_sources", "guardrails"):
        value = data.get(field)
        if not isinstance(value, list):
            issues.append(problem("invalid_list", f"{field} must be a list", field=field))

    if data.get("evidence_mode") != "provisional":
        load_bearing = ("decision", "as_of", "audience", "offer", "cta", "primary_outcome")
        for field in load_bearing:
            if is_unknown(data.get(field)):
                issues.append(
                    problem(
                        "unknown_publish_field",
                        f"{field} cannot remain unknown outside provisional mode",
                        field=field,
                    )
                )
        if parse_date(data.get("as_of")) is None:
            issues.append(problem("invalid_as_of", "as_of must be an ISO date outside provisional mode"))

    return {"ok": not issues, "issues": issues, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    args = parser.parse_args(argv)
    try:
        result = validate_brief(read_data(args.brief))
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
