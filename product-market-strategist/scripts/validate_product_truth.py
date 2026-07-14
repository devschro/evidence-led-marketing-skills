#!/usr/bin/env python3
"""Validate the structure and identifier hygiene of product-truth.md."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from _common import ID_PATTERNS, duplicate_values, emit, problem, read_text

REQUIRED_HEADINGS = (
    "verified product facts",
    "assumptions and hypotheses",
    "constraints",
    "unknowns",
)
ROW_ID_RE = re.compile(r"(?m)^\s*\|\s*(PRD-[A-Za-z0-9][A-Za-z0-9-]*)\s*\|")
PLACEHOLDER_RE = re.compile(r"<[^>\n]+>|\b(?:TBD|TODO|UNKNOWN)\b", re.IGNORECASE)


def validate(path: Path) -> dict:
    text = read_text(path)
    errors, warnings = [], []
    lower = text.lower()
    for heading in REQUIRED_HEADINGS:
        if not re.search(rf"(?m)^##+\s+{re.escape(heading)}\s*$", lower):
            errors.append(problem("missing_heading", f"missing required heading: {heading}"))
    row_ids = ROW_ID_RE.findall(text)
    if not row_ids:
        errors.append(problem("missing_product_facts", "no PRD-* fact rows found"))
    for duplicate in duplicate_values(row_ids):
        errors.append(problem("duplicate_id", f"duplicate product fact ID: {duplicate}", id=duplicate))
    all_product_ids = ID_PATTERNS["product"].findall(text)
    malformed = sorted(set(re.findall(r"\bPRD-[^\s|,;.)]+", text)) - set(all_product_ids))
    for item in malformed:
        errors.append(problem("malformed_id", f"malformed product fact ID: {item}", id=item))
    placeholder_count = len(PLACEHOLDER_RE.findall(text))
    if placeholder_count:
        warnings.append(
            problem("unresolved_placeholders", f"{placeholder_count} unresolved placeholder(s) remain")
        )
    result = {
        "ok": not errors,
        "path": str(path.resolve()),
        "counts": {"product_fact_rows": len(row_ids), "placeholders": placeholder_count},
        "errors": errors,
        "warnings": warnings,
    }
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate a product-truth Markdown artifact.")
    parser.add_argument("path", type=Path, help="Path to product-truth.md.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = validate(args.path)
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
