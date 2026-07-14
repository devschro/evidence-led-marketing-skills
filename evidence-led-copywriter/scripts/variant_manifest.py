#!/usr/bin/env python3
"""Validate hypothesis-led copy variant manifests."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from _common import EXPERIMENT_ID_RE, VARIANT_ID_RE, emit, problem, read_data


def validate(data: Any) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if not isinstance(data, dict):
        return {"ok": False, "issues": [problem("invalid_root", "manifest must be an object")], "warnings": []}
    experiment_id = data.get("experiment_id")
    if not isinstance(experiment_id, str) or not EXPERIMENT_ID_RE.fullmatch(experiment_id):
        issues.append(problem("invalid_experiment_id", "experiment_id must be EXP-*"))

    variants = data.get("variants")
    if not isinstance(variants, list) or len(variants) < 2:
        issues.append(problem("insufficient_variants", "manifest requires a control and at least one treatment"))
        variants = []

    seen_ids: set[str] = set()
    signatures: set[str] = set()
    controls = 0
    for index, variant in enumerate(variants):
        if not isinstance(variant, dict):
            issues.append(problem("invalid_variant", "variant must be an object", index=index))
            continue
        variant_id = variant.get("variant_id")
        if not isinstance(variant_id, str) or not VARIANT_ID_RE.fullmatch(variant_id):
            issues.append(problem("invalid_variant_id", "variant_id must be VAR-*", index=index))
        elif variant_id in seen_ids:
            issues.append(problem("duplicate_variant_id", f"duplicate variant ID: {variant_id}"))
        else:
            seen_ids.add(variant_id)
        role = variant.get("role")
        if role == "control":
            controls += 1
        if role not in {"control", "treatment"}:
            issues.append(problem("invalid_role", "role must be control or treatment", variant_id=variant_id))
        if not isinstance(variant.get("hypothesis"), str) or not variant["hypothesis"].strip():
            issues.append(problem("missing_hypothesis", "variant requires a falsifiable hypothesis", variant_id=variant_id))
        if not isinstance(variant.get("primary_dimension"), str) or not variant["primary_dimension"].strip():
            issues.append(problem("missing_primary_dimension", "variant requires one primary_dimension", variant_id=variant_id))
        changes = variant.get("changed_fields")
        held = variant.get("held_constant")
        if role == "treatment" and (not isinstance(changes, list) or not changes):
            issues.append(problem("missing_changes", "treatment requires changed_fields", variant_id=variant_id))
        if not isinstance(held, list) or not held:
            issues.append(problem("missing_constants", "variant requires held_constant fields", variant_id=variant_id))
        signature = json.dumps({"primary_dimension": variant.get("primary_dimension"), "changed_fields": changes}, sort_keys=True)
        if role == "treatment" and signature in signatures:
            warnings.append(problem("duplicate_treatment_logic", "two treatments declare the same change signature", variant_id=variant_id))
        signatures.add(signature)

    if controls != 1:
        issues.append(problem("control_count", "manifest requires exactly one control", actual=controls))
    return {"ok": not issues, "issues": issues, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args(argv)
    try:
        result = validate(read_data(args.manifest))
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

