#!/usr/bin/env python3
"""Compare structured source and destination messaging fields."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from _common import emit, normalize, problem, read_data

FIELDS = (
    "audience",
    "trigger",
    "promised_outcome",
    "mechanism",
    "offer",
    "price_terms",
    "availability",
    "cta",
)


def compare(source: Any, destination: Any) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if not isinstance(source, dict) or not isinstance(destination, dict):
        return {"ok": False, "issues": [problem("invalid_root", "both inputs must be objects")], "warnings": []}

    for field in FIELDS:
        if field not in source or field not in destination:
            issues.append(problem("missing_field", f"{field} must exist in both assets", field=field))
            continue
        left, right = normalize(source[field]), normalize(destination[field])
        if left != right:
            severity = "issue" if field in {"audience", "offer", "price_terms", "availability", "cta"} else "warning"
            item = problem(
                "message_mismatch",
                f"structured {field} differs; review semantic continuity",
                field=field,
                source=source[field],
                destination=destination[field],
            )
            (issues if severity == "issue" else warnings).append(item)
    return {"ok": not issues, "issues": issues, "warnings": warnings, "human_semantic_review_required": True}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compare(read_data(args.source), read_data(args.destination))
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

