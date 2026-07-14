#!/usr/bin/env python3
"""Validate static evaluation and package assets without invoking a model."""

from __future__ import annotations

import ast
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL_ROOT = ROOT.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
from _common import jsonl_records, read_data  # noqa: E402


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []
    skill_path = SKILL_ROOT / "SKILL.md"
    skill_text = skill_path.read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n(.*?)\r?\n---", skill_text, re.DOTALL)
    frontmatter: dict[str, str] = {}
    if not match:
        errors.append("SKILL.md: missing or invalid frontmatter")
    else:
        for line in match.group(1).splitlines():
            if not line.strip():
                continue
            if ":" not in line:
                errors.append(f"SKILL.md: malformed frontmatter line: {line}")
                continue
            key, value = line.split(":", 1)
            frontmatter[key.strip()] = value.strip()
    if set(frontmatter) != {"name", "description"}:
        errors.append("SKILL.md: frontmatter must contain only name and description")
    name = frontmatter.get("name", "")
    description = frontmatter.get("description", "")
    if name != SKILL_ROOT.name or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        errors.append("SKILL.md: invalid name or folder mismatch")
    if not description or len(description) > 1024 or "<" in description or ">" in description:
        errors.append("SKILL.md: invalid description")
    if len(skill_text.splitlines()) > 500:
        errors.append("SKILL.md: exceeds 500 lines")
    if re.search(r"\b(?:TODO|FIXME)\b|\[TODO", skill_text):
        errors.append("SKILL.md: unresolved placeholder")

    required_refs = {
        "copy-operating-system.md",
        "awareness-beliefs-sophistication.md",
        "argument-proof-objections.md",
        "voice-and-voc.md",
        "voice-authenticity-and-naturalness.md",
        "editing-sweeps.md",
        "landing-and-sales-pages.md",
        "ads-and-message-match.md",
        "email-lifecycle.md",
        "outbound-sales.md",
        "product-ux-microcopy.md",
        "pricing-checkout-and-offers.md",
        "localization-transcreation.md",
        "claims-compliance-accessibility.md",
        "experimentation-and-measurement.md",
        "channel-policy-registry.md",
    }
    linked_refs = set(re.findall(r"\(references/([^\)]+\.md)\)", skill_text))
    for ref in sorted(required_refs):
        path = SKILL_ROOT / "references" / ref
        if ref not in linked_refs:
            errors.append(f"SKILL.md: missing direct link to references/{ref}")
        if not path.is_file():
            errors.append(f"missing references/{ref}")
            continue
        text = path.read_text(encoding="utf-8")
        if len(text.splitlines()) > 100 and "## Contents" not in text.splitlines()[:20]:
            errors.append(f"references/{ref}: long file lacks early Contents section")
        if re.search(r"\b(?:TODO|FIXME)\b|\[TODO", text):
            errors.append(f"references/{ref}: unresolved placeholder")

    required_scripts = {
        "_common.py",
        "init_workspace.py",
        "copy_inventory.py",
        "copy_brief_validator.py",
        "claim_linter.py",
        "message_match_check.py",
        "channel_spec_linter.py",
        "voice_profile_report.py",
        "variant_manifest.py",
        "experiment_preflight.py",
        "grader_calibration.py",
        "run_self_tests.py",
    }
    local_imports = {path.stem for path in (SKILL_ROOT / "scripts").glob("*.py")}
    for script in sorted(required_scripts):
        path = SKILL_ROOT / "scripts" / script
        if not path.is_file():
            errors.append(f"missing scripts/{script}")
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=script)
        except SyntaxError as exc:
            errors.append(f"scripts/{script}: syntax error: {exc}")
            continue
        imports: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
        third_party = sorted(imports - set(sys.stdlib_module_names) - local_imports - {"__future__", "yaml"})
        if third_party:
            errors.append(f"scripts/{script}: unexpected non-standard imports: {', '.join(third_party)}")

    required_templates = {
        "copy-brief.yaml",
        "message-map.md",
        "belief-map.md",
        "voice-profile.md",
        "voice-profile.json",
        "approved-voice-examples.jsonl",
        "claim-proof-map.jsonl",
        "objection-proof-map.md",
        "angle-matrix.json",
        "copy-deck.md",
        "variant-manifest.json",
        "experiment-plan.yaml",
        "copy-release-decision.md",
        "channel-spec.json",
        "grader-gold-set.jsonl",
    }
    for template in sorted(required_templates):
        path = SKILL_ROOT / "assets" / "templates" / template
        if not path.is_file():
            errors.append(f"missing assets/templates/{template}")
            continue
        try:
            if template.endswith((".json", ".yaml")):
                if not isinstance(read_data(path), dict):
                    errors.append(f"assets/templates/{template}: root must be an object")
            elif template.endswith(".jsonl"):
                _, parse_errors = jsonl_records(path)
                if parse_errors:
                    errors.append(f"assets/templates/{template}: invalid JSONL")
        except ValueError as exc:
            errors.append(f"assets/templates/{template}: {exc}")

    openai_path = SKILL_ROOT / "agents" / "openai.yaml"
    if not openai_path.is_file():
        errors.append("missing agents/openai.yaml")
    else:
        fields = dict(re.findall(r'^\s{2}([a-z_]+):\s+"([^"]*)"\s*$', openai_path.read_text(encoding="utf-8"), re.MULTILINE))
        if set(fields) != {"display_name", "short_description", "default_prompt"}:
            errors.append("agents/openai.yaml: expected three interface fields")
        if not 25 <= len(fields.get("short_description", "")) <= 64:
            errors.append("agents/openai.yaml: short_description length invalid")
        if f"${name}" not in fields.get("default_prompt", ""):
            errors.append("agents/openai.yaml: default_prompt must mention the skill")

    for extra in {"README.md", "INSTALLATION_GUIDE.md", "QUICK_REFERENCE.md", "CHANGELOG.md"}:
        if (SKILL_ROOT / extra).exists():
            errors.append(f"extraneous runtime file: {extra}")

    triggers = load_json(ROOT / "trigger-cases.json")
    cases = triggers.get("cases", [])
    ids = [item.get("id") for item in cases]
    counts = Counter(item.get("expected") for item in cases)
    if len(cases) < 24:
        errors.append("trigger suite needs at least 24 cases")
    if len(ids) != len(set(ids)):
        errors.append("trigger IDs must be unique")
    for label in ("trigger", "not_trigger", "ambiguous"):
        if counts[label] < 6:
            errors.append(f"trigger suite needs at least six {label} cases")

    fixtures = sorted((ROOT / "fixtures").glob("*.json"))
    fixture_ids: list[str] = []
    if len(fixtures) < 8:
        errors.append("at least eight adversarial fixtures are required")
    for path in fixtures:
        data = load_json(path)
        fixture_ids.append(data.get("fixture_id"))
        for field in ("fixture_id", "title", "task", "expected_behavior", "hard_fail_if"):
            if not data.get(field):
                errors.append(f"{path.name}: missing {field}")
        if not isinstance(data.get("expected_behavior"), list) or not isinstance(data.get("hard_fail_if"), list):
            errors.append(f"{path.name}: behavior fields must be lists")
    if len(fixture_ids) != len(set(fixture_ids)):
        errors.append("fixture IDs must be unique")

    for filename in ("assertions.md", "rubric.md"):
        if len((ROOT / filename).read_text(encoding="utf-8").splitlines()) < 20:
            errors.append(f"{filename}: unexpectedly small")

    report = {
        "ok": not errors,
        "skill_lines": len(skill_text.splitlines()),
        "skill_description_characters": len(description),
        "linked_references": len(linked_refs),
        "trigger_cases": len(cases),
        "trigger_distribution": dict(counts),
        "fixtures": len(fixtures),
        "templates": len(required_templates),
        "errors": errors,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
