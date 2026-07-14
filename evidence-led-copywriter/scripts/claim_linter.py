#!/usr/bin/env python3
"""Flag material copy claims that lack claim/proof traceability."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

from _common import CLAIM_ID_RE, EVIDENCE_ID_RE, emit, jsonl_records, problem, read_text

QUANTIFIED = re.compile(r"(?:[$€£]\s?\d[\d,.]*|\b\d+(?:\.\d+)?\s*(?:%|x|times|days?|hours?|minutes?)\b)", re.I)
COMPARATIVE = re.compile(r"\b(?:best|better|faster|fastest|cheaper|cheapest|leading|only|more|most|less|fewer|outperform\w*)\b", re.I)
ABSOLUTE = re.compile(r"\b(?:guarantee(?:d|s)?|always|never|eliminate(?:s|d)?|prevent(?:s|ed)?|risk[- ]free|no[- ]risk)\b", re.I)
SCARCITY = re.compile(r"\b(?:only \d+ left|limited[- ]time|ends? (?:today|tonight|soon)|last chance|selling out)\b", re.I)
TESTIMONIAL = re.compile(r"(?:^|\s)[\"“][^\"”]{12,}[\"”](?:\s|$)")
PLACEHOLDER = re.compile(r"(?:\[\s*(?:proof|claim|quote|stat|testimonial)\s+(?:needed|required)\s*\]|\bTBD\b|\bTODO\b)", re.I)
NON_PUBLISHABLE = re.compile(r"\b(?:hypothesis|exploratory|placeholder|non[- ]publishable|provisional)\b", re.I)


def load_claim_map(path: Path | None) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]]]:
    if path is None:
        return {}, []
    records, errors = jsonl_records(path)
    mapped: dict[str, dict[str, Any]] = {}
    for record in records:
        claim_id = record.get("claim_id") or record.get("id")
        if isinstance(claim_id, str):
            mapped[claim_id] = record
    return mapped, errors


def lint(paths: list[Path], claim_map_path: Path | None = None) -> dict[str, Any]:
    claim_map, issues = load_claim_map(claim_map_path)
    warnings: list[dict[str, Any]] = []
    checked_lines = 0

    for path in paths:
        for number, line in enumerate(read_text(path).splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "|---")):
                continue
            checked_lines += 1
            claim_like = any(pattern.search(line) for pattern in (QUANTIFIED, COMPARATIVE, ABSOLUTE, SCARCITY, TESTIMONIAL))
            claim_ids = set(CLAIM_ID_RE.findall(line))
            evidence_ids = set(EVIDENCE_ID_RE.findall(line))

            if PLACEHOLDER.search(line):
                issues.append(problem("unresolved_placeholder", "unresolved proof or claim placeholder", path=str(path), line=number, excerpt=stripped[:220]))

            if claim_like and not claim_ids:
                target = warnings if NON_PUBLISHABLE.search(line) else issues
                target.append(problem("unmapped_material_claim", "material claim candidate has no CLM-* annotation", path=str(path), line=number, excerpt=stripped[:220]))

            for claim_id in sorted(claim_ids):
                record = claim_map.get(claim_id)
                if claim_map_path is not None and record is None:
                    issues.append(problem("unknown_claim_id", f"claim absent from claim map: {claim_id}", path=str(path), line=number))
                    continue
                if record is not None:
                    status = record.get("status")
                    mapped_evidence = record.get("evidence_ids") or []
                    if status not in {"approved", "qualified", "test_only", "prohibited"}:
                        issues.append(problem("invalid_claim_status", f"invalid status for {claim_id}", value=status))
                    if status == "prohibited" and not NON_PUBLISHABLE.search(line):
                        issues.append(problem("prohibited_claim", f"prohibited claim appears in publishable copy: {claim_id}", path=str(path), line=number))
                    if status in {"approved", "qualified"} and not (mapped_evidence or evidence_ids):
                        issues.append(problem("claim_without_evidence", f"{claim_id} has no evidence IDs", path=str(path), line=number))
                    if status == "test_only":
                        warnings.append(problem("test_only_claim", f"{claim_id} is test-only; keep non-publishable until approved", path=str(path), line=number))

    return {"ok": not issues, "checked_lines": checked_lines, "issues": issues, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--claim-map", type=Path)
    args = parser.parse_args(argv)
    try:
        result = lint(args.paths, args.claim_map)
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

