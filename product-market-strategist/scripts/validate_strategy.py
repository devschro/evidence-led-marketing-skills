#!/usr/bin/env python3
"""Validate cross-artifact IDs, evidence traceability, and experiment contracts."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from _common import ID_PATTERNS, emit, jsonl_records, problem, read_text, scan_ids
from evidence_ledger import validate_ledger

EXPECTED = {
    "product": "product-truth.md",
    "evidence": "evidence-ledger.jsonl",
    "market": "market-snapshot.md",
    "decision": "strategy-decision.md",
    "positioning": "positioning-and-messaging.md",
    "proof": "proof-ledger.md",
    "gtm": "gtm-plan.md",
    "experiments": "experiment-backlog.jsonl",
}


def markdown_section_blocks(text: str, prefix: str) -> dict[str, str]:
    pattern = re.compile(rf"(?m)^##+\s+({prefix}-[A-Za-z0-9][A-Za-z0-9-]*)\b.*$")
    matches = list(pattern.finditer(text))
    blocks: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        blocks[match.group(1)] = text[match.start():end]
    return blocks


def validate_experiments(path: Path) -> tuple[set[str], list[dict[str, Any]]]:
    records, errors = jsonl_records(path)
    ids: set[str] = set()
    required = {
        "id",
        "hypothesis",
        "decision_id",
        "metric",
        "success_threshold",
        "stop_condition",
        "owner",
        "status",
    }
    for line, record in enumerate(records, 1):
        experiment_id = record.get("id")
        if not isinstance(experiment_id, str) or ID_PATTERNS["experiment"].fullmatch(experiment_id) is None:
            errors.append(problem("invalid_experiment_id", "experiment id must match EXP-*", line=line))
        elif experiment_id in ids:
            errors.append(problem("duplicate_experiment_id", f"duplicate experiment ID: {experiment_id}", line=line))
        else:
            ids.add(experiment_id)
        missing = sorted(required - record.keys())
        if missing:
            errors.append(problem("missing_experiment_fields", f"missing: {', '.join(missing)}", line=line))
        decision_id = record.get("decision_id")
        if not isinstance(decision_id, str) or ID_PATTERNS["decision"].fullmatch(decision_id) is None:
            errors.append(problem("invalid_decision_reference", "decision_id must match DEC-*", line=line))
    return ids, errors


def validate(workspace: Path) -> dict[str, Any]:
    workspace = workspace.expanduser().resolve()
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    paths = {key: workspace / name for key, name in EXPECTED.items()}
    missing = [name for key, name in EXPECTED.items() if not paths[key].is_file()]
    if missing:
        for name in missing:
            errors.append(problem("missing_artifact", f"missing required artifact: {name}", artifact=name))
        return {
            "ok": False,
            "workspace": str(workspace),
            "errors": errors,
            "warnings": warnings,
        }

    texts = {
        key: read_text(path)
        for key, path in paths.items()
        if path.suffix.lower() == ".md"
    }
    ledger_result = validate_ledger(paths["evidence"])
    errors.extend(
        problem("evidence_ledger", item["message"], detail=item)
        for item in ledger_result["errors"]
    )
    evidence_records, _ = jsonl_records(paths["evidence"])
    experiment_ids, experiment_errors = validate_experiments(paths["experiments"])
    errors.extend(experiment_errors)

    definitions = {
        "product": set(ID_PATTERNS["product"].findall(texts["product"])),
        "evidence": {item.get("id") for item in evidence_records if isinstance(item.get("id"), str)},
        "demand": set(ID_PATTERNS["demand"].findall(texts["market"])),
        "competitor": set(ID_PATTERNS["competitor"].findall(texts["market"])),
        "decision": set(ID_PATTERNS["decision"].findall(texts["decision"])),
        "claim": set(
            ID_PATTERNS["claim"].findall(
                texts["positioning"] + "\n" + texts["proof"] + "\n" + texts["gtm"]
            )
        ),
        "experiment": experiment_ids,
    }
    all_defined = set().union(*definitions.values())
    all_referenced = set()
    for text in texts.values():
        all_referenced.update(scan_ids(text))
    for record in evidence_records:
        all_referenced.update(scan_ids(json.dumps(record)))
    experiment_records, _ = jsonl_records(paths["experiments"])
    for record in experiment_records:
        all_referenced.update(scan_ids(json.dumps(record)))
    unresolved = sorted(all_referenced - all_defined)
    for identifier in unresolved:
        errors.append(problem("unresolved_id", f"referenced ID has no definition: {identifier}", id=identifier))

    decision_blocks = markdown_section_blocks(texts["decision"], "DEC")
    for decision_id in sorted(definitions["decision"]):
        block = decision_blocks.get(decision_id, "")
        if not ID_PATTERNS["evidence"].search(block):
            errors.append(problem("decision_without_evidence", f"{decision_id} has no EVD-* citation", id=decision_id))
        if not (ID_PATTERNS["product"].search(block) or ID_PATTERNS["demand"].search(block)):
            warnings.append(
                problem(
                    "decision_without_context",
                    f"{decision_id} cites neither a PRD-* fact nor a DMD-* demand finding",
                    id=decision_id,
                )
            )

    claim_blocks: dict[str, str] = {}
    for key in ("positioning", "proof", "gtm"):
        claim_blocks.update(markdown_section_blocks(texts[key], "CLM"))
    for claim_id in sorted(definitions["claim"]):
        if claim_id in claim_blocks and not ID_PATTERNS["evidence"].search(claim_blocks[claim_id]):
            warnings.append(problem("claim_without_evidence", f"{claim_id} has no EVD-* citation", id=claim_id))

    for record in experiment_records:
        decision_id = record.get("decision_id")
        if isinstance(decision_id, str) and decision_id not in definitions["decision"]:
            errors.append(
                problem(
                    "experiment_unresolved_decision",
                    f"{record.get('id')} references undefined {decision_id}",
                    id=record.get("id"),
                )
            )

    if not definitions["product"]:
        errors.append(problem("no_product_facts", "no PRD-* product facts defined"))
    if not definitions["evidence"]:
        warnings.append(problem("no_evidence", "evidence ledger is empty"))
    if not definitions["decision"]:
        errors.append(problem("no_decisions", "no DEC-* strategy decisions defined"))

    return {
        "ok": not errors,
        "workspace": str(workspace),
        "counts": {key: len(value) for key, value in definitions.items()},
        "unresolved_ids": unresolved,
        "errors": errors,
        "warnings": warnings,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate a complete product-market strategy workspace.")
    parser.add_argument("--workspace", required=True, type=Path, help="Workspace containing the standard artifacts.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = validate(args.workspace)
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
