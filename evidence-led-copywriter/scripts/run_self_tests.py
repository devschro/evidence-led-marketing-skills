#!/usr/bin/env python3
"""Run deterministic package and validator self-tests."""

from __future__ import annotations

import json
import sys
import tempfile
from datetime import date
from pathlib import Path

from channel_spec_linter import lint as lint_channel
from claim_linter import lint as lint_claims
from copy_inventory import inventory
from copy_brief_validator import REQUIRED as BRIEF_REQUIRED
from copy_brief_validator import validate_brief
from experiment_preflight import REQUIRED as EXPERIMENT_REQUIRED
from experiment_preflight import validate as validate_experiment
from grader_calibration import calibrate
from init_workspace import initialize
from message_match_check import FIELDS as MESSAGE_FIELDS
from message_match_check import compare
from variant_manifest import validate as validate_variants
from voice_profile_report import report as voice_report
from _common import read_data

ROOT = Path(__file__).resolve().parents[1]


def _complete_brief() -> dict:
    data = {field: "known" for field in BRIEF_REQUIRED}
    data.update(
        evidence_mode="verified_handoff",
        claim_ids=["CLM-benefit"],
        objections=["switching risk"],
        voice_sources=["VOICE-1"],
        guardrails=["refund_rate"],
        as_of="2026-07-12",
        material_terms=["monthly billing"],
        constraints={"format": ["plain text"]},
    )
    return data


def _complete_experiment() -> dict:
    data = {field: "known" for field in EXPERIMENT_REQUIRED}
    data.update(
        experiment_id="EXP-copy-1",
        fields_changed=["promise"],
        fields_held_constant=["offer", "price", "cta"],
        diagnostics=["ctr"],
        quality_metrics=["activation"],
        guardrails=["refund_rate"],
        alpha=0.05,
        power=0.9,
        commercial_mde=1000,
        sample_size=1000,
        duration_days=21,
        quality_horizon_days=30,
        sequential_method="fixed_horizon",
        stop_rules=["safety guardrail"],
        data_quality_checks=[
            "sample_ratio_mismatch",
            "assignment_integrity",
            "missing_events",
            "duplicates",
            "bots",
            "contamination",
        ],
    )
    return data


def run() -> dict:
    checks: list[dict] = []

    required_files = [
        "SKILL.md",
        "agents/openai.yaml",
        "references/copy-operating-system.md",
        "references/voice-authenticity-and-naturalness.md",
        "references/experimentation-and-measurement.md",
        "assets/templates/copy-brief.yaml",
        "assets/templates/grader-gold-set.jsonl",
        "evals/assertions.md",
        "evals/trigger-cases.json",
    ]
    missing = [item for item in required_files if not (ROOT / item).exists()]
    checks.append({"name": "required_files", "ok": not missing, "details": missing})

    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    checks.append({"name": "no_todos", "ok": "TODO" not in skill_text and "[TODO" not in skill_text})
    checks.append({"name": "frontmatter", "ok": skill_text.startswith("---\nname: evidence-led-copywriter\n") and skill_text.count("\n---\n") >= 1})

    good_brief = validate_brief(_complete_brief())
    bad_brief = validate_brief({"evidence_mode": "verified_handoff"})
    checks.append({"name": "brief_positive", "ok": good_brief["ok"]})
    checks.append({"name": "brief_negative", "ok": not bad_brief["ok"]})

    template_brief = read_data(ROOT / "assets" / "templates" / "copy-brief.yaml")
    template_experiment = read_data(ROOT / "assets" / "templates" / "experiment-plan.yaml")
    template_variants = read_data(ROOT / "assets" / "templates" / "variant-manifest.json")
    checks.append({"name": "brief_template_parse", "ok": isinstance(template_brief, dict) and validate_brief(template_brief)["ok"]})
    checks.append({"name": "experiment_template_parse", "ok": isinstance(template_experiment, dict)})
    checks.append({"name": "variant_template_parse", "ok": isinstance(template_variants, dict)})

    base_message = {field: field for field in MESSAGE_FIELDS}
    match = compare(base_message, dict(base_message))
    mismatch_data = dict(base_message)
    mismatch_data["offer"] = "different"
    mismatch = compare(base_message, mismatch_data)
    checks.append({"name": "message_match_positive", "ok": match["ok"]})
    checks.append({"name": "message_match_negative", "ok": not mismatch["ok"]})

    manifest = {
        "experiment_id": "EXP-copy-1",
        "variants": [
            {"variant_id": "VAR-control", "role": "control", "hypothesis": "status quo", "primary_dimension": "control", "changed_fields": [], "held_constant": ["offer"]},
            {"variant_id": "VAR-proof", "role": "treatment", "hypothesis": "proof beside the claim increases qualified action", "primary_dimension": "proof", "changed_fields": ["proof_placement"], "held_constant": ["offer", "price", "cta"]},
        ],
    }
    checks.append({"name": "variant_positive", "ok": validate_variants(manifest)["ok"]})
    manifest["variants"][1]["hypothesis"] = ""
    checks.append({"name": "variant_negative", "ok": not validate_variants(manifest)["ok"]})

    good_experiment = validate_experiment(_complete_experiment())
    bad_experiment_data = _complete_experiment()
    bad_experiment_data["primary_oec"] = "ctr"
    bad_experiment_data["ordinary_p_value_peeking"] = True
    bad_experiment = validate_experiment(bad_experiment_data)
    checks.append({"name": "experiment_positive", "ok": good_experiment["ok"]})
    checks.append({"name": "experiment_negative", "ok": not bad_experiment["ok"]})

    voice = voice_report("Concrete copy for a real customer.", {"approved_example_ids": ["VOICE-1"], "avoid_terms": ["revolutionary"], "generic_phrases": ["in today's world"]})
    checks.append({"name": "voice_report_no_classifier", "ok": voice.get("authorship_classification") == "not_performed"})

    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "copy.md"
        claim_map = Path(directory) / "claims.jsonl"
        claim_map.write_text(
            json.dumps({"claim_id": "CLM-saving", "status": "approved", "evidence_ids": ["EVD-20260712-TEST"]}) + "\n"
            + json.dumps({"claim_id": "CLM-prohibited", "status": "prohibited", "evidence_ids": []}) + "\n",
            encoding="utf-8",
        )
        path.write_text("Fastest results in 3 days.", encoding="utf-8")
        bad_claim = lint_claims([path])
        path.write_text("Save 20%. <!-- CLM-saving -->", encoding="utf-8")
        approved_claim = lint_claims([path], claim_map)
        path.write_text("Guaranteed results. <!-- CLM-prohibited -->", encoding="utf-8")
        prohibited_claim = lint_claims([path], claim_map)
        path.write_text("A scoped product explanation.", encoding="utf-8")
        neutral_claim = lint_claims([path])
    checks.append({"name": "claim_negative", "ok": not bad_claim["ok"]})
    checks.append({"name": "claim_approved", "ok": approved_claim["ok"]})
    checks.append({"name": "claim_prohibited", "ok": not prohibited_claim["ok"]})
    checks.append({"name": "claim_neutral", "ok": neutral_claim["ok"]})

    channel_asset = {"headline": "A concrete offer"}
    channel_spec = {
        "verified_at": "2026-07-01",
        "max_age_days": 30,
        "source_url": "https://example.com/official-policy",
        "required_fields": ["headline"],
        "fields": {"headline": {"max_chars": 30}},
        "prohibited_terms": [],
    }
    current_channel = lint_channel(channel_asset, channel_spec, date(2026, 7, 12))
    stale_channel = lint_channel(channel_asset, channel_spec, date(2026, 9, 1))
    checks.append({"name": "channel_spec_positive", "ok": current_channel["ok"]})
    checks.append({"name": "channel_spec_stale", "ok": not stale_channel["ok"]})

    with tempfile.TemporaryDirectory() as directory:
        workspace = Path(directory) / "copy"
        first_init = initialize(workspace)
        second_init = initialize(workspace)
        sample = Path(directory) / "asset.md"
        sample.write_text("# Offer\n\nSave 20%. <!-- CLM-saving EVD-20260712-TEST -->\n\n[Start now](https://example.com)", encoding="utf-8")
        asset_inventory = inventory(sample)
    checks.append({"name": "workspace_init", "ok": first_init["ok"] and len(first_init["copied"]) >= 14})
    checks.append({"name": "workspace_preserves_existing", "ok": bool(second_init["skipped_existing"])})
    checks.append({"name": "copy_inventory", "ok": asset_inventory["subjective_quality_score"] == "not_performed" and asset_inventory["claim_ids"] == ["CLM-saving"]})

    gold = [
        {
            "human_label": "fail" if index % 2 else "pass",
            "judge_label": "fail" if index % 2 else "pass",
            "critical_failure": index % 2 == 1,
            "position_swap_consistent": True,
            "generator_family": "family-a",
            "judge_family": "family-a" if index < 50 else "family-b",
        }
        for index in range(100)
    ]
    calibrated = calibrate(gold)
    checks.append({"name": "grader_calibration", "ok": calibrated["blocking_grader_eligible"]})

    for json_path in list((ROOT / "evals" / "fixtures").glob("*.json")) + [ROOT / "evals" / "trigger-cases.json"]:
        try:
            json.loads(json_path.read_text(encoding="utf-8"))
            ok = True
        except Exception:
            ok = False
        checks.append({"name": f"json:{json_path.name}", "ok": ok})

    return {"ok": all(item["ok"] for item in checks), "checks": checks}


def main() -> int:
    result = run()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
