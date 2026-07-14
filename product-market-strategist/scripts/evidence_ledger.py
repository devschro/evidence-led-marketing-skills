#!/usr/bin/env python3
"""Append, validate, and summarize an evidence ledger stored as JSON Lines."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

from _common import ID_PATTERNS, duplicate_values, emit, is_number, jsonl_records, problem

CLAIM_TYPES = {"fact", "estimate", "inference", "hypothesis"}
DIRECTIONS = {"supports", "challenges", "mixed", "context"}
SIGNAL_FAMILIES = {
    "first_party_behavior",
    "active_intent",
    "market_outcome",
    "stated_preference",
    "official_primary",
    "secondary_research",
}
SOURCE_TIERS = {"primary_first_party", "primary_external", "secondary", "tertiary"}
REQUIRED_FIELDS = {
    "id",
    "claim",
    "claim_type",
    "direction",
    "source",
    "accessed_at",
    "source_tier",
    "signal_family",
    "independence_group",
    "confidence",
    "limitations",
}


def valid_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        dt.date.fromisoformat(value)
        return True
    except ValueError:
        return False


def validate_record(record: dict[str, Any], line: int | None = None) -> list[dict[str, Any]]:
    errors: list[dict[str, Any]] = []
    missing = sorted(REQUIRED_FIELDS - record.keys())
    if missing:
        errors.append(problem("missing_fields", f"missing required fields: {', '.join(missing)}", line=line))
    evidence_id = record.get("id")
    if not isinstance(evidence_id, str) or ID_PATTERNS["evidence"].fullmatch(evidence_id) is None:
        errors.append(
            problem(
                "invalid_id",
                "id must match EVD-YYYYMMDD-NNNN with a unique 4+ alphanumeric suffix",
                line=line,
                id=evidence_id,
            )
        )
    if not isinstance(record.get("claim"), str) or not record.get("claim", "").strip():
        errors.append(problem("invalid_claim", "claim must be a non-empty string", line=line))
    if record.get("claim_type") not in CLAIM_TYPES:
        errors.append(problem("invalid_claim_type", f"claim_type must be one of {sorted(CLAIM_TYPES)}", line=line))
    if record.get("direction") not in DIRECTIONS:
        errors.append(problem("invalid_direction", f"direction must be one of {sorted(DIRECTIONS)}", line=line))
    if record.get("source_tier") not in SOURCE_TIERS:
        errors.append(problem("invalid_source_tier", f"source_tier must be one of {sorted(SOURCE_TIERS)}", line=line))
    if record.get("signal_family") not in SIGNAL_FAMILIES:
        errors.append(problem("invalid_signal_family", f"signal_family must be one of {sorted(SIGNAL_FAMILIES)}", line=line))
    source = record.get("source")
    if not isinstance(source, dict):
        errors.append(problem("invalid_source", "source must be an object", line=line))
    else:
        for field in ("title", "locator", "publisher"):
            if not isinstance(source.get(field), str) or not source.get(field, "").strip():
                errors.append(problem("invalid_source", f"source.{field} must be a non-empty string", line=line))
    for field in ("published_at", "event_at", "accessed_at"):
        value = record.get(field)
        if field == "accessed_at" or value is not None:
            if not valid_date(value):
                errors.append(problem("invalid_date", f"{field} must be an ISO date YYYY-MM-DD", line=line))
    confidence = record.get("confidence")
    if not is_number(confidence) or not 0 <= float(confidence) <= 1:
        errors.append(problem("invalid_confidence", "confidence must be a number from 0 to 1", line=line))
    for field in ("independence_group", "limitations"):
        if not isinstance(record.get(field), str):
            errors.append(problem("invalid_field", f"{field} must be a string", line=line))
    for field in ("segment", "geography", "quote_or_extract"):
        if field in record and record[field] is not None and not isinstance(record[field], str):
            errors.append(problem("invalid_field", f"{field} must be a string or null", line=line))
    related = record.get("related_ids", [])
    if not isinstance(related, list) or any(not isinstance(item, str) for item in related):
        errors.append(problem("invalid_related_ids", "related_ids must be an array of ID strings", line=line))
    return errors


def validate_ledger(path: Path) -> dict[str, Any]:
    records, parse_errors = jsonl_records(path)
    errors = list(parse_errors)
    warnings: list[dict[str, Any]] = []
    for index, record in enumerate(records, 1):
        errors.extend(validate_record(record, index))
    ids = [record.get("id") for record in records if isinstance(record.get("id"), str)]
    for duplicate in duplicate_values(ids):
        errors.append(problem("duplicate_id", f"duplicate evidence ID: {duplicate}", id=duplicate))
    source_counts = Counter(record.get("source_tier") for record in records)
    family_counts = Counter(record.get("signal_family") for record in records)
    if records and len(family_counts) == 1:
        warnings.append(problem("single_signal_family", "all evidence comes from one signal family"))
    return {
        "ok": not errors,
        "ledger": str(path.resolve()),
        "record_count": len(records),
        "source_tiers": dict(sorted(source_counts.items(), key=lambda item: str(item[0]))),
        "signal_families": dict(sorted(family_counts.items(), key=lambda item: str(item[0]))),
        "errors": errors,
        "warnings": warnings,
    }


def append_record(path: Path, record: dict[str, Any]) -> dict[str, Any]:
    errors = validate_record(record)
    if errors:
        return {"ok": False, "errors": errors}
    existing, parse_errors = jsonl_records(path) if path.exists() else ([], [])
    if parse_errors:
        return {"ok": False, "errors": parse_errors}
    if record["id"] in {item.get("id") for item in existing}:
        return {"ok": False, "errors": [problem("duplicate_id", f"evidence ID already exists: {record['id']}")]}
    path = path.expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(item, sort_keys=True, separators=(",", ":")) for item in existing + [record]]
    handle = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False, newline="\n"
    )
    try:
        with handle:
            handle.write("\n".join(lines) + "\n")
        os.replace(handle.name, path)
    except Exception:
        try:
            os.unlink(handle.name)
        except OSError:
            pass
        raise
    return {"ok": True, "ledger": str(path), "appended": record["id"], "record_count": len(lines)}


def load_record_argument(value: str) -> dict[str, Any]:
    candidate = Path(value)
    try:
        if candidate.is_file():
            parsed = json.loads(candidate.read_text(encoding="utf-8"))
        else:
            parsed = json.loads(value)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"record must be valid JSON or a path to a JSON file: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("record must be a JSON object")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Maintain a JSONL evidence ledger.")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="Validate all ledger records.")
    validate.add_argument("--ledger", required=True, type=Path)
    append = sub.add_parser("append", help="Append one validated JSON record atomically.")
    append.add_argument("--ledger", required=True, type=Path)
    append.add_argument("--record", required=True, help="JSON object or path to a JSON file.")
    summarize = sub.add_parser("summarize", help="Return deterministic ledger counts.")
    summarize.add_argument("--ledger", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "validate":
            result = validate_ledger(args.ledger)
        elif args.command == "append":
            result = append_record(args.ledger, load_record_argument(args.record))
        else:
            result = validate_ledger(args.ledger)
            result = {
                "ok": result["ok"],
                "ledger": result["ledger"],
                "record_count": result["record_count"],
                "source_tiers": result["source_tiers"],
                "signal_families": result["signal_families"],
                "errors": result["errors"],
            }
    except (OSError, ValueError) as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
