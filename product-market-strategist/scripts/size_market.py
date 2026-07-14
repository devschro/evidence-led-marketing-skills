#!/usr/bin/env python3
"""Calculate TAM/SAM and capacity-capped SOM with transparent scenarios."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from _common import emit, is_number, read_json

SCENARIOS = ("low", "base", "high")


def expand(value: Any, name: str, *, share: bool = False) -> dict[str, float]:
    if is_number(value):
        values = {scenario: float(value) for scenario in SCENARIOS}
    elif isinstance(value, dict) and set(value) == set(SCENARIOS):
        if any(not is_number(value[key]) for key in SCENARIOS):
            raise ValueError(f"{name} scenario values must be numbers")
        values = {key: float(value[key]) for key in SCENARIOS}
    else:
        raise ValueError(f"{name} must be a number or an object with low/base/high")
    if any(number < 0 for number in values.values()):
        raise ValueError(f"{name} values cannot be negative")
    if share and any(number > 1 for number in values.values()):
        raise ValueError(f"{name} shares must be between 0 and 1")
    if not values["low"] <= values["base"] <= values["high"]:
        raise ValueError(f"{name} must satisfy low <= base <= high")
    return values


def capacity_values(capacity: Any) -> tuple[dict[str, float], dict[str, Any]]:
    if not isinstance(capacity, dict):
        raise ValueError("obtainable_capacity must be an object")
    for field in ("route_to_market", "capacity_basis"):
        if not isinstance(capacity.get(field), str) or not capacity[field].strip():
            raise ValueError(f"obtainable_capacity.{field} must be a non-empty string")
    customers = "annual_customers" in capacity
    units = "annual_units" in capacity
    if customers == units:
        raise ValueError("obtainable_capacity requires exactly one of annual_customers or annual_units")
    volume_field = "annual_customers" if customers else "annual_units"
    value_field = "annual_value_per_customer" if customers else "annual_value_per_unit"
    volume = expand(capacity.get(volume_field), f"obtainable_capacity.{volume_field}")
    value = expand(capacity.get(value_field), f"obtainable_capacity.{value_field}")
    result = {scenario: volume[scenario] * value[scenario] for scenario in SCENARIOS}
    basis = {
        "volume_field": volume_field,
        "value_field": value_field,
        "volume": volume,
        "annual_value": value,
        "route_to_market": capacity["route_to_market"],
        "capacity_basis": capacity["capacity_basis"],
        "formula": f"capacity_value={volume_field}*{value_field}",
    }
    return result, basis


def calculate_method(
    method: dict[str, Any], kind: str, capacity: dict[str, float]
) -> dict[str, dict[str, float]]:
    output: dict[str, dict[str, float]] = {}
    if kind == "top_down":
        total = expand(method.get("total_market"), "top_down.total_market")
        serviceable = expand(method.get("serviceable_share"), "top_down.serviceable_share", share=True)
        for scenario in SCENARIOS:
            tam = total[scenario]
            sam = tam * serviceable[scenario]
            output[scenario] = {"tam": tam, "sam": sam, "som": min(sam, capacity[scenario])}
    else:
        buyers = expand(method.get("potential_buyers"), "bottom_up.potential_buyers")
        annual_value = expand(method.get("annual_value_per_buyer"), "bottom_up.annual_value_per_buyer")
        addressable = expand(method.get("addressable_share"), "bottom_up.addressable_share", share=True)
        for scenario in SCENARIOS:
            tam = buyers[scenario] * annual_value[scenario]
            sam = tam * addressable[scenario]
            output[scenario] = {"tam": tam, "sam": sam, "som": min(sam, capacity[scenario])}
    return output


def calculate(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    if "top_down" not in data and "bottom_up" not in data:
        raise ValueError("input must contain top_down, bottom_up, or both")
    capacity, capacity_basis = capacity_values(data.get("obtainable_capacity"))
    result: dict[str, Any] = {
        "ok": True,
        "currency": data.get("currency"),
        "formulas": {
            "top_down": "TAM=total_market; SAM=TAM*serviceable_share",
            "bottom_up": "TAM=potential_buyers*annual_value_per_buyer; SAM=TAM*addressable_share",
            "som": "SOM=min(method_SAM, capacity_value); market share alone never creates SOM",
            "divergence_pct": "abs(top_down-bottom_up)/max(abs(top_down),abs(bottom_up))*100",
        },
        "obtainable_capacity": {
            "values": capacity,
            "basis": capacity_basis,
        },
        "methods": {},
    }
    for method in ("top_down", "bottom_up"):
        if method in data:
            if not isinstance(data[method], dict):
                raise ValueError(f"{method} must be an object")
            result["methods"][method] = calculate_method(data[method], method, capacity)
    if len(result["methods"]) == 2:
        divergence: dict[str, dict[str, float]] = {}
        for scenario in SCENARIOS:
            divergence[scenario] = {}
            for metric in ("tam", "sam", "som"):
                left = result["methods"]["top_down"][scenario][metric]
                right = result["methods"]["bottom_up"][scenario][metric]
                denominator = max(abs(left), abs(right))
                divergence[scenario][metric] = 0.0 if denominator == 0 else abs(left - right) / denominator * 100
        result["divergence_pct"] = divergence
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calculate market-size scenarios with a required capacity-based SOM ceiling."
    )
    parser.add_argument("--input", required=True, type=Path, help="Sizing assumptions JSON.")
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
