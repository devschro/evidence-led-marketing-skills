#!/usr/bin/env python3
"""Flag quantitative or absolute marketing claims lacking evidence citations."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

from _common import ID_PATTERNS, emit, jsonl_records, problem, read_text

QUANTITATIVE = re.compile(
    r"(?:[$€£]\s?\d[\d,.]*|\b\d+(?:\.\d+)?\s*%|\b\d+(?:\.\d+)?\s*[xX]\b)"
)
ABSOLUTE = re.compile(
    r"\b(?:best|leading|only|fastest|cheapest|guarantee(?:d|s)?|always|never|unmatched|unrivaled)\b",
    re.IGNORECASE,
)
MALFORMED_EVIDENCE = re.compile(r"\bEVD-[^\s\],;)}]+")


def lint(paths: list[Path], ledger: Path | None = None) -> dict[str, Any]:
    known_ids: set[str] | None = None
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if ledger is not None:
        records, parse_errors = jsonl_records(ledger)
        if parse_errors:
            issues.extend(problem("ledger_parse_error", item["message"], line=item.get("line")) for item in parse_errors)
        known_ids = {item.get("id") for item in records if isinstance(item.get("id"), str)}
    checked_lines = 0
    for path in paths:
        text = read_text(path)
        for number, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "<!--", "|---")):
                continue
            checked_lines += 1
            citations = set(ID_PATTERNS["evidence"].findall(line))
            suspicious = bool(QUANTITATIVE.search(line) or ABSOLUTE.search(line))
            if suspicious and not citations:
                issues.append(
                    problem(
                        "uncited_claim",
                        "quantitative or absolute claim has no EVD-* citation",
                        path=str(path.resolve()),
                        line=number,
                        excerpt=stripped[:240],
                    )
                )
            for token in MALFORMED_EVIDENCE.findall(line):
                if ID_PATTERNS["evidence"].fullmatch(token.rstrip(".")) is None:
                    issues.append(
                        problem(
                            "malformed_evidence_id",
                            f"malformed evidence ID: {token}",
                            path=str(path.resolve()),
                            line=number,
                        )
                    )
            if known_ids is not None:
                for citation in sorted(citations - known_ids):
                    issues.append(
                        problem(
                            "unknown_evidence_id",
                            f"citation is absent from ledger: {citation}",
                            path=str(path.resolve()),
                            line=number,
                            id=citation,
                        )
                    )
            if suspicious and re.search(r"\b(?:hypothesis|estimate|inference)\b", line, re.IGNORECASE):
                warnings.append(
                    problem(
                        "labeled_nonfact_claim",
                        "claim is labeled non-factual; retain explicit uncertainty",
                        path=str(path.resolve()),
                        line=number,
                    )
                )
    return {
        "ok": not issues,
        "files": [str(path.resolve()) for path in paths],
        "checked_lines": checked_lines,
        "issues": issues,
        "warnings": warnings,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Lint marketing claims for EVD-* traceability.")
    parser.add_argument("paths", nargs="+", type=Path, help="Markdown or text files to lint.")
    parser.add_argument("--ledger", type=Path, help="Optional evidence ledger used to resolve citations.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = lint(args.paths, args.ledger)
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
