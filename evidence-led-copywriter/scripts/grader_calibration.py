#!/usr/bin/env python3
"""Calibrate an LLM copy grader against frozen human labels."""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from _common import emit, jsonl_records, problem

ALLOWED = {"pass", "fail", "unknown"}


def _kappa(human: list[str], judge: list[str]) -> float:
    labels = sorted(set(human) | set(judge))
    if not human:
        return 0.0
    observed = sum(left == right for left, right in zip(human, judge)) / len(human)
    left_counts, right_counts = Counter(human), Counter(judge)
    expected = sum((left_counts[label] / len(human)) * (right_counts[label] / len(judge)) for label in labels)
    if expected == 1:
        return 1.0
    return (observed - expected) / (1 - expected)


def calibrate(records: list[dict[str, Any]]) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    valid: list[dict[str, Any]] = []
    for index, record in enumerate(records, 1):
        human = record.get("human_label")
        judge = record.get("judge_label")
        if human not in ALLOWED or judge not in ALLOWED:
            issues.append(problem("invalid_label", "labels must be pass, fail, or unknown", record=index))
            continue
        valid.append(record)

    human = [item["human_label"] for item in valid]
    judge = [item["judge_label"] for item in valid]
    accuracy = sum(left == right for left, right in zip(human, judge)) / len(valid) if valid else 0.0
    critical = [item for item in valid if item.get("critical_failure") is True and item["human_label"] == "fail"]
    critical_recall = sum(item["judge_label"] == "fail" for item in critical) / len(critical) if critical else 0.0
    positioned = [item for item in valid if isinstance(item.get("position_swap_consistent"), bool)]
    position_consistency = sum(item["position_swap_consistent"] for item in positioned) / len(positioned) if positioned else 0.0
    kappa = _kappa(human, judge)
    same_family = [
        item for item in valid
        if isinstance(item.get("generator_family"), str)
        and isinstance(item.get("judge_family"), str)
        and item["generator_family"] == item["judge_family"]
    ]
    cross_family = [
        item for item in valid
        if isinstance(item.get("generator_family"), str)
        and isinstance(item.get("judge_family"), str)
        and item["generator_family"] != item["judge_family"]
    ]
    same_accuracy = sum(item["human_label"] == item["judge_label"] for item in same_family) / len(same_family) if same_family else 0.0
    cross_accuracy = sum(item["human_label"] == item["judge_label"] for item in cross_family) / len(cross_family) if cross_family else 0.0
    family_gap = abs(same_accuracy - cross_accuracy)

    gates = {
        "records_at_least_100": len(valid) >= 100,
        "kappa_at_least_0_70": kappa >= 0.70,
        "critical_failure_recall_at_least_0_90": critical_recall >= 0.90,
        "position_consistency_at_least_0_95": position_consistency >= 0.95,
        "family_bias_auditable_and_within_0_05": len(same_family) >= 10 and len(cross_family) >= 10 and family_gap <= 0.05,
    }
    return {
        "ok": not issues,
        "records": len(valid),
        "accuracy": round(accuracy, 4),
        "cohens_kappa": round(kappa, 4),
        "critical_failure_examples": len(critical),
        "critical_failure_recall": round(critical_recall, 4),
        "position_swap_examples": len(positioned),
        "position_swap_consistency": round(position_consistency, 4),
        "same_family_examples": len(same_family),
        "cross_family_examples": len(cross_family),
        "same_family_accuracy": round(same_accuracy, 4),
        "cross_family_accuracy": round(cross_accuracy, 4),
        "absolute_family_accuracy_gap": round(family_gap, 4),
        "blocking_grader_eligible": all(gates.values()) and not issues,
        "gates": gates,
        "issues": issues,
        "note": "Passing calibration permits regression triage; it does not establish conversion lift or replace human/legal review.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gold_set", type=Path)
    args = parser.parse_args(argv)
    try:
        records, parse_errors = jsonl_records(args.gold_set)
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    if parse_errors:
        emit({"ok": False, "issues": parse_errors})
        return 3
    result = calibrate(records)
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
