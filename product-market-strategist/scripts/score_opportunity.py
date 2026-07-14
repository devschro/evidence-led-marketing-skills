#!/usr/bin/env python3
"""Score demand potential and GTM feasibility separately, then compute a wedge."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from _common import ID_PATTERNS, emit, is_number, read_json

DEFAULT_WEIGHTS = {
    "demand_potential": {
        "observed_behavior": 0.20,
        "commitment": 0.25,
        "intensity": 0.20,
        "frequency": 0.10,
        "recency": 0.10,
        "independence": 0.15,
    },
    "gtm_feasibility": {
        "strategic_fit": 0.25,
        "economic_attractiveness": 0.20,
        "channel_access": 0.20,
        "proof_strength": 0.20,
        "execution_capacity": 0.15,
    },
    "wedge": {"demand_potential": 0.60, "gtm_feasibility": 0.40},
}


def validate_weight_group(value: Any, expected: set[str], name: str) -> dict[str, float]:
    if not isinstance(value, dict) or set(value) != expected:
        raise ValueError(f"{name} weights must contain exactly: {', '.join(sorted(expected))}")
    if any(not is_number(item) or float(item) < 0 for item in value.values()):
        raise ValueError(f"{name} weights must be non-negative numbers")
    if sum(float(item) for item in value.values()) <= 0:
        raise ValueError(f"{name} weight sum must be greater than zero")
    return {key: float(value[key]) for key in value}


def validate_weights(value: Any) -> dict[str, dict[str, float]]:
    if value is None:
        return {key: dict(group) for key, group in DEFAULT_WEIGHTS.items()}
    if not isinstance(value, dict) or set(value) != set(DEFAULT_WEIGHTS):
        raise ValueError("weights must contain demand_potential, gtm_feasibility, and wedge")
    return {
        key: validate_weight_group(value[key], set(DEFAULT_WEIGHTS[key]), key)
        for key in DEFAULT_WEIGHTS
    }


def weighted_score(
    scores: Any, weights: dict[str, float], opportunity_id: str, group: str
) -> tuple[float, dict[str, float]]:
    if not isinstance(scores, dict) or set(scores) != set(weights):
        raise ValueError(f"{opportunity_id}.{group} must contain exactly: {', '.join(weights)}")
    if any(not is_number(value) or not 0 <= float(value) <= 5 for value in scores.values()):
        raise ValueError(f"{opportunity_id}.{group} scores must be numbers from 0 to 5")
    contributions = {key: float(scores[key]) * weights[key] for key in weights}
    return sum(contributions.values()) / sum(weights.values()), contributions


def hard_ceilings(item: dict[str, Any], confidence: float, risk: float) -> list[dict[str, Any]]:
    demand = item["demand_potential"]
    feasibility = item["gtm_feasibility"]
    ceilings: list[dict[str, Any]] = []
    if min(float(demand["observed_behavior"]), float(demand["commitment"])) <= 1:
        ceilings.append(
            {
                "ceiling_100": 55.0,
                "reason": "observed behavior or money/commitment evidence is 1 or lower",
            }
        )
    if min(
        float(feasibility["strategic_fit"]),
        float(feasibility["channel_access"]),
        float(feasibility["execution_capacity"]),
    ) <= 1:
        ceilings.append(
            {"ceiling_100": 60.0, "reason": "a critical GTM feasibility score is 1 or lower"}
        )
    if confidence < 0.4:
        ceilings.append({"ceiling_100": 55.0, "reason": "evidence confidence is below 0.4"})
    if risk >= 4:
        ceilings.append({"ceiling_100": 50.0, "reason": "risk_penalty is 4 or higher"})
    return ceilings


def score_one(item: Any, weights: dict[str, dict[str, float]]) -> dict[str, Any]:
    if not isinstance(item, dict):
        raise ValueError("each opportunity must be an object")
    opportunity_id = item.get("id")
    if not isinstance(opportunity_id, str) or ID_PATTERNS["demand"].fullmatch(opportunity_id) is None:
        raise ValueError("opportunity id must match DMD-*")
    demand_raw, demand_contributions = weighted_score(
        item.get("demand_potential"), weights["demand_potential"], opportunity_id, "demand_potential"
    )
    feasibility_raw, feasibility_contributions = weighted_score(
        item.get("gtm_feasibility"), weights["gtm_feasibility"], opportunity_id, "gtm_feasibility"
    )
    confidence = item.get("confidence")
    risk_penalty = item.get("risk_penalty", 0)
    if not is_number(confidence) or not 0 <= float(confidence) <= 1:
        raise ValueError(f"{opportunity_id}.confidence must be a number from 0 to 1")
    if not is_number(risk_penalty) or not 0 <= float(risk_penalty) <= 5:
        raise ValueError(f"{opportunity_id}.risk_penalty must be a number from 0 to 5")
    confidence = float(confidence)
    risk_penalty = float(risk_penalty)
    confidence_multiplier = 0.5 + 0.5 * confidence
    demand_adjusted = demand_raw * confidence_multiplier
    feasibility_adjusted = feasibility_raw * confidence_multiplier
    wedge_weights = weights["wedge"]
    wedge_before_risk = (
        demand_adjusted * wedge_weights["demand_potential"]
        + feasibility_adjusted * wedge_weights["gtm_feasibility"]
    ) / sum(wedge_weights.values())
    risk_deduction = risk_penalty * 0.2
    uncapped_100 = max(0.0, wedge_before_risk - risk_deduction) / 5 * 100
    ceilings = hard_ceilings(item, confidence, risk_penalty)
    effective_ceiling = min([100.0, *[entry["ceiling_100"] for entry in ceilings]])
    final_100 = min(uncapped_100, effective_ceiling)
    return {
        "id": opportunity_id,
        "demand_potential": {
            "raw_0_to_5": round(demand_raw, 6),
            "evidence_adjusted_0_to_5": round(demand_adjusted, 6),
            "score_100": round(demand_adjusted / 5 * 100, 4),
            "contributions": {key: round(value, 6) for key, value in demand_contributions.items()},
        },
        "gtm_feasibility": {
            "raw_0_to_5": round(feasibility_raw, 6),
            "evidence_adjusted_0_to_5": round(feasibility_adjusted, 6),
            "score_100": round(feasibility_adjusted / 5 * 100, 4),
            "contributions": {key: round(value, 6) for key, value in feasibility_contributions.items()},
        },
        "confidence": confidence,
        "confidence_multiplier": round(confidence_multiplier, 6),
        "risk_penalty": risk_penalty,
        "risk_deduction_0_to_5": round(risk_deduction, 6),
        "wedge_before_risk_0_to_5": round(wedge_before_risk, 6),
        "uncapped_wedge_score_100": round(uncapped_100, 4),
        "hard_ceilings": ceilings,
        "effective_ceiling_100": effective_ceiling,
        "wedge_score_100": round(final_100, 4),
    }


def calculate(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict) or not isinstance(data.get("opportunities"), list):
        raise ValueError("input must be an object containing an opportunities array")
    weights = validate_weights(data.get("weights"))
    scored = [score_one(item, weights) for item in data["opportunities"]]
    if len({item["id"] for item in scored}) != len(scored):
        raise ValueError("opportunity IDs must be unique")
    scored.sort(key=lambda item: (-item["wedge_score_100"], item["id"]))
    for rank, item in enumerate(scored, 1):
        item["rank"] = rank
    return {
        "ok": True,
        "formula": {
            "group_score": "sum(dimension_score*dimension_weight)/sum(dimension_weights)",
            "evidence_adjustment": "group_score*(0.5+0.5*confidence)",
            "wedge": "weighted mean of adjusted demand_potential and gtm_feasibility",
            "risk": "risk_deduction=risk_penalty*0.2 on the 0-5 scale",
            "final": "min(max(0,wedge-risk_deduction)/5*100, applicable_hard_ceiling)",
        },
        "weights": weights,
        "hard_ceiling_rules": {
            "observed_behavior_or_commitment_at_or_below_1": 55,
            "critical_gtm_at_or_below_1": 60,
            "confidence_below_0.4": 55,
            "risk_penalty_at_or_above_4": 50,
        },
        "opportunities": scored,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Score demand potential and GTM feasibility separately, then rank DMD-* wedges."
    )
    parser.add_argument("--input", required=True, type=Path, help="Opportunity scoring JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = calculate(read_json(args.input))
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 1
    emit(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
