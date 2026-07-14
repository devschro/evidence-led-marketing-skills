#!/usr/bin/env python3
"""Validate copy fields against a dated external channel specification."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path
from typing import Any

from _common import emit, parse_date, problem, read_data


def lint(asset: Any, spec: Any, today: date | None = None) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    today = today or date.today()
    if not isinstance(asset, dict) or not isinstance(spec, dict):
        return {"ok": False, "issues": [problem("invalid_root", "asset and spec must be objects")], "warnings": []}

    verified = parse_date(spec.get("verified_at"))
    max_age = spec.get("max_age_days")
    if verified is None or not isinstance(max_age, int) or max_age < 0:
        issues.append(problem("undated_spec", "spec requires valid verified_at and nonnegative max_age_days"))
    elif (today - verified).days > max_age:
        issues.append(problem("stale_spec", "channel spec is stale; verify against an authoritative source", verified_at=str(verified), age_days=(today - verified).days))

    source_url = spec.get("source_url")
    if not isinstance(source_url, str) or not source_url.startswith("https://"):
        issues.append(problem("missing_authoritative_source", "spec requires an HTTPS source_url"))

    for field in spec.get("required_fields", []):
        if field not in asset or str(asset.get(field, "")).strip() == "":
            issues.append(problem("missing_field", f"missing required channel field: {field}", field=field))

    field_specs = spec.get("fields", {})
    if not isinstance(field_specs, dict):
        issues.append(problem("invalid_fields_spec", "fields must be an object"))
        field_specs = {}
    for name, rules in field_specs.items():
        if name not in asset or not isinstance(rules, dict):
            continue
        value = str(asset[name])
        if isinstance(rules.get("max_chars"), int) and len(value) > rules["max_chars"]:
            issues.append(problem("field_too_long", f"{name} exceeds max_chars", field=name, actual=len(value), maximum=rules["max_chars"]))
        if isinstance(rules.get("min_chars"), int) and len(value) < rules["min_chars"]:
            warnings.append(problem("field_short", f"{name} is shorter than min_chars", field=name, actual=len(value), minimum=rules["min_chars"]))

    joined = "\n".join(str(value).casefold() for value in asset.values())
    for term in spec.get("prohibited_terms", []):
        if isinstance(term, str) and term.casefold() in joined:
            issues.append(problem("prohibited_term", f"prohibited term present: {term}", term=term))

    return {"ok": not issues, "issues": issues, "warnings": warnings, "policy_review_is_provisional": True}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    parser.add_argument("spec", type=Path)
    args = parser.parse_args(argv)
    try:
        result = lint(read_data(args.asset), read_data(args.spec))
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

