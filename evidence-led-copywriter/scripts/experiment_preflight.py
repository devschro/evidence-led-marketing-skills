#!/usr/bin/env python3
"""Validate that a copy experiment is decision-ready before launch."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from _common import EXPERIMENT_ID_RE, emit, problem, read_data

REQUIRED = {
    "experiment_id",
    "decision",
    "variant_hypothesis",
    "randomization_unit",
    "unit_of_analysis",
    "eligibility",
    "control",
    "treatment",
    "fields_changed",
    "fields_held_constant",
    "primary_oec",
    "diagnostics",
    "quality_metrics",
    "guardrails",
    "baseline",
    "commercial_mde",
    "alpha",
    "power",
    "multiplicity_plan",
    "sample_size",
    "duration_days",
    "quality_horizon_days",
    "sequential_method",
    "stop_rules",
    "scale_rule",
    "owner",
    "data_quality_checks",
}

VANITY_PRIMARY = {"ctr", "click_through_rate", "open_rate", "scroll_depth", "form_start", "impressions"}
REQUIRED_DATA_CHECKS = {"sample_ratio_mismatch", "assignment_integrity", "missing_events", "duplicates", "bots", "contamination"}


def _nested(data: dict[str, Any], *path: str) -> Any:
    value: Any = data
    for key in path:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def canonicalize_plan(plan: dict[str, Any]) -> dict[str, Any]:
    if "design" not in plan:
        return plan
    hypothesis = plan.get("hypothesis") if isinstance(plan.get("hypothesis"), dict) else {}
    expected = hypothesis.get("expected_outcome")
    mechanism = hypothesis.get("mechanism")
    hypothesis_text = None if expected is None and mechanism is None else f"{mechanism or ''} -> {expected or ''}".strip()
    return {
        "experiment_id": plan.get("experiment_id"),
        "decision": _nested(plan, "decision", "question"),
        "variant_hypothesis": hypothesis_text,
        "randomization_unit": _nested(plan, "design", "unit_of_randomization"),
        "unit_of_analysis": _nested(plan, "design", "unit_of_analysis"),
        "eligibility": _nested(plan, "design", "eligibility"),
        "control": _nested(plan, "design", "control_variant_id"),
        "treatment": _nested(plan, "design", "treatment_variant_ids"),
        "fields_changed": _nested(plan, "design", "fields_changed"),
        "fields_held_constant": _nested(plan, "design", "fields_held_constant"),
        "primary_oec": _nested(plan, "metrics", "primary", "name"),
        "diagnostics": _nested(plan, "metrics", "secondary"),
        "quality_metrics": _nested(plan, "metrics", "quality"),
        "guardrails": _nested(plan, "metrics", "guardrails"),
        "baseline": _nested(plan, "metrics", "primary", "baseline"),
        "commercial_mde": _nested(plan, "metrics", "primary", "mde_or_decision_threshold"),
        "alpha": _nested(plan, "statistics", "alpha"),
        "power": _nested(plan, "statistics", "power"),
        "multiplicity_plan": _nested(plan, "statistics", "multiplicity_plan"),
        "sample_size": _nested(plan, "statistics", "sample_size_per_variant"),
        "duration_days": _nested(plan, "timing", "minimum_duration_days"),
        "quality_horizon_days": _nested(plan, "timing", "quality_horizon_days"),
        "sequential_method": _nested(plan, "statistics", "sequential_method"),
        "stop_rules": plan.get("stop_rules"),
        "scale_rule": plan.get("scale_rule"),
        "owner": plan.get("owner"),
        "data_quality_checks": plan.get("data_quality_checks"),
        "ordinary_p_value_peeking": plan.get("ordinary_p_value_peeking", False),
        "planned_eligible_traffic": plan.get("planned_eligible_traffic"),
        "cluster_adjustment": _nested(plan, "design", "cluster_adjustment"),
    }


def validate(plan: Any) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if not isinstance(plan, dict):
        return {"ok": False, "issues": [problem("invalid_root", "experiment plan must be an object")], "warnings": []}

    plan = canonicalize_plan(plan)

    for field in sorted(REQUIRED - set(plan)):
        issues.append(problem("missing_field", f"missing required field: {field}", field=field))

    for field in (
        "decision",
        "variant_hypothesis",
        "randomization_unit",
        "unit_of_analysis",
        "eligibility",
        "control",
        "primary_oec",
        "multiplicity_plan",
        "scale_rule",
        "owner",
    ):
        value = plan.get(field)
        if not isinstance(value, str) or not value.strip():
            issues.append(problem("empty_load_bearing_field", f"{field} must be a nonempty string", field=field))

    treatment = plan.get("treatment")
    if not isinstance(treatment, (str, list)) or not treatment:
        issues.append(problem("invalid_treatment", "treatment must name at least one treatment"))

    experiment_id = plan.get("experiment_id")
    if not isinstance(experiment_id, str) or not EXPERIMENT_ID_RE.fullmatch(experiment_id):
        issues.append(problem("invalid_experiment_id", "experiment_id must be EXP-*"))

    if str(plan.get("primary_oec", "")).casefold() in VANITY_PRIMARY:
        issues.append(problem("vanity_primary", "primary_oec cannot be an attention diagnostic"))

    for field in ("diagnostics", "quality_metrics", "guardrails", "fields_changed", "fields_held_constant", "stop_rules", "data_quality_checks"):
        if not isinstance(plan.get(field), list) or not plan.get(field):
            issues.append(problem("invalid_list", f"{field} must be a nonempty list", field=field))

    checks = set(plan.get("data_quality_checks", [])) if isinstance(plan.get("data_quality_checks"), list) else set()
    for check in sorted(REQUIRED_DATA_CHECKS - checks):
        issues.append(problem("missing_data_check", f"missing required data-quality check: {check}", check=check))

    for field in ("alpha", "power"):
        value = plan.get(field)
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 < value < 1:
            issues.append(problem("invalid_probability", f"{field} must be between 0 and 1", field=field, value=value))

    for field in ("sample_size", "duration_days", "quality_horizon_days"):
        value = plan.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            issues.append(problem("invalid_positive_integer", f"{field} must be a positive integer", field=field, value=value))

    mde = plan.get("commercial_mde")
    if not isinstance(mde, (int, float)) or isinstance(mde, bool) or mde <= 0:
        issues.append(problem("invalid_mde", "commercial_mde must be a positive practical threshold", value=mde))

    sequential = plan.get("sequential_method")
    if sequential not in {"fixed_horizon", "validated_always_valid", "alpha_spending"}:
        issues.append(problem("invalid_sequential_method", "use fixed_horizon or a validated sequential method", value=sequential))
    if plan.get("ordinary_p_value_peeking") is True:
        issues.append(problem("ordinary_peeking", "ordinary p-value peeking is not allowed"))

    planned_traffic = plan.get("planned_eligible_traffic")
    if isinstance(planned_traffic, int) and isinstance(plan.get("sample_size"), int) and planned_traffic < plan["sample_size"]:
        issues.append(problem("underpowered_traffic_plan", "planned eligible traffic is below required sample size", planned=planned_traffic, required=plan["sample_size"]))

    if plan.get("randomization_unit") != plan.get("unit_of_analysis") and not plan.get("cluster_adjustment"):
        warnings.append(problem("unit_mismatch", "randomization and analysis units differ; document clustering/aggregation", randomization_unit=plan.get("randomization_unit"), unit_of_analysis=plan.get("unit_of_analysis")))

    if not plan.get("guardrails"):
        issues.append(problem("missing_guardrails", "at least one downstream guardrail is required"))

    return {"ok": not issues, "issues": issues, "warnings": warnings, "commercial_winner_not_yet_established": True}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args(argv)
    try:
        result = validate(read_data(args.plan))
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
