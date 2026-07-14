#!/usr/bin/env python3
"""Validate static evaluation assets without invoking a model."""

from __future__ import annotations

import json
import re
import sys
import ast
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SKILL_ROOT = ROOT.parent


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main() -> int:
    errors: list[str] = []

    skill_path = SKILL_ROOT / "SKILL.md"
    skill_text = skill_path.read_text(encoding="utf-8")
    frontmatter_match = re.match(r"^---\r?\n(.*?)\r?\n---", skill_text, re.DOTALL)
    if not frontmatter_match:
        errors.append("SKILL.md: invalid or missing YAML frontmatter")
        frontmatter: dict[str, str] = {}
    else:
        frontmatter = {}
        for line in frontmatter_match.group(1).splitlines():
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
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        errors.append("SKILL.md: name must be valid hyphen-case")
    if name != SKILL_ROOT.name:
        errors.append("SKILL.md: name must match the skill folder")
    if not description or len(description) > 1024 or "<" in description or ">" in description:
        errors.append("SKILL.md: description is missing or violates length/character rules")
    if len(skill_text.splitlines()) > 500:
        errors.append("SKILL.md: exceeds the 500-line progressive-disclosure target")
    if re.search(r"\b(?:TODO|FIXME)\b|\[TODO", skill_text):
        errors.append("SKILL.md: contains an unresolved placeholder")

    linked_refs = set(re.findall(r"\(references/([^\)]+\.md)\)", skill_text))
    required_refs = {
        "research-evidence-protocol.md",
        "product-forensics.md",
        "demand-signal-research.md",
        "customer-jtbd-segmentation.md",
        "market-sizing.md",
        "competitor-category-research.md",
        "strategy-doctrine.md",
        "positioning-brand.md",
        "messaging-offer-pricing-claims.md",
        "channel-gtm.md",
        "measurement-experimentation.md",
        "business-model-routes.md",
        "output-contracts.md",
        "source-registry.md",
        "copy-handoff.md",
    }
    for ref in sorted(required_refs):
        if ref not in linked_refs:
            errors.append(f"SKILL.md: does not directly link references/{ref}")
        if not (SKILL_ROOT / "references" / ref).is_file():
            errors.append(f"missing references/{ref}")
        else:
            ref_text = (SKILL_ROOT / "references" / ref).read_text(encoding="utf-8")
            if len(ref_text.splitlines()) > 100 and "## Contents" not in ref_text.splitlines()[:20]:
                errors.append(f"references/{ref}: files over 100 lines need an early Contents section")
            if re.search(r"\b(?:TODO|FIXME)\b|\[TODO", ref_text):
                errors.append(f"references/{ref}: contains an unresolved placeholder")

    required_scripts = {
        "init_workspace.py",
        "validate_product_truth.py",
        "evidence_ledger.py",
        "size_market.py",
        "score_opportunity.py",
        "validate_strategy.py",
        "claim_linter.py",
        "snapshot_diff.py",
        "run_self_tests.py",
    }
    for script in sorted(required_scripts):
        script_path = SKILL_ROOT / "scripts" / script
        if not script_path.is_file():
            errors.append(f"missing scripts/{script}")
        else:
            try:
                tree = ast.parse(script_path.read_text(encoding="utf-8"), filename=script)
            except SyntaxError as exc:
                errors.append(f"scripts/{script}: syntax error: {exc}")
                continue
            imports: set[str] = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imports.add(node.module.split(".")[0])
            local_imports = {"_common", "evidence_ledger"}
            third_party = sorted(imports - set(sys.stdlib_module_names) - local_imports - {"__future__"})
            if third_party:
                errors.append(f"scripts/{script}: non-standard-library imports: {', '.join(third_party)}")

    template_names = {
        "product-truth.md",
        "evidence-ledger.jsonl",
        "market-snapshot.md",
        "strategy-decision.md",
        "positioning-and-messaging.md",
        "proof-ledger.md",
        "gtm-plan.md",
        "experiment-backlog.jsonl",
        "source-registry.json",
        "copy-brief.yaml",
        "message-map.md",
        "angle-matrix.json",
    }
    for template in sorted(template_names):
        if not (SKILL_ROOT / "assets" / "templates" / template).is_file():
            errors.append(f"missing assets/templates/{template}")

    for json_template in ("source-registry.json", "angle-matrix.json"):
        path = SKILL_ROOT / "assets" / "templates" / json_template
        if path.is_file():
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"assets/templates/{json_template}: invalid JSON: {exc}")

    openai_path = SKILL_ROOT / "agents" / "openai.yaml"
    if not openai_path.is_file():
        errors.append("missing agents/openai.yaml")
    else:
        openai_text = openai_path.read_text(encoding="utf-8")
        fields = dict(re.findall(r'^\s{2}([a-z_]+):\s+"([^"]*)"\s*$', openai_text, re.MULTILINE))
        if set(fields) != {"display_name", "short_description", "default_prompt"}:
            errors.append("agents/openai.yaml: expected the three generated interface fields")
        if not 25 <= len(fields.get("short_description", "")) <= 64:
            errors.append("agents/openai.yaml: short_description must be 25–64 characters")
        if f"${name}" not in fields.get("default_prompt", ""):
            errors.append("agents/openai.yaml: default_prompt must mention the skill explicitly")

    forbidden_extras = {"README.md", "INSTALLATION_GUIDE.md", "QUICK_REFERENCE.md", "CHANGELOG.md"}
    for extra in forbidden_extras:
        if (SKILL_ROOT / extra).exists():
            errors.append(f"extraneous runtime file: {extra}")

    triggers = load_json(ROOT / "trigger-cases.json")
    cases = triggers.get("cases", [])
    ids = [case.get("id") for case in cases]
    counts = Counter(case.get("expected") for case in cases)
    if len(cases) < 24:
        errors.append("trigger suite must contain at least 24 cases")
    if len(ids) != len(set(ids)):
        errors.append("trigger case IDs must be unique")
    for label in ("trigger", "not_trigger", "ambiguous"):
        if counts[label] < 6:
            errors.append(f"trigger suite needs at least 6 {label} cases")
    for case in cases:
        if not case.get("prompt", "").strip():
            errors.append(f"{case.get('id')}: missing prompt")

    fixture_paths = sorted((ROOT / "fixtures").glob("*.json"))
    if len(fixture_paths) < 4:
        errors.append("at least four end-to-end fixtures are required")
    fixture_ids: list[str] = []
    for path in fixture_paths:
        fixture = load_json(path)
        fixture_ids.append(fixture.get("id"))
        for field in ("id", "title", "request", "mode", "as_of", "required_behaviors"):
            if not fixture.get(field):
                errors.append(f"{path.name}: missing {field}")
        if not isinstance(fixture.get("required_behaviors"), list):
            errors.append(f"{path.name}: required_behaviors must be a list")
    if len(fixture_ids) != len(set(fixture_ids)):
        errors.append("fixture IDs must be unique")

    for name in ("assertions.md", "rubric.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        if len(text.splitlines()) < 20:
            errors.append(f"{name}: unexpectedly small")

    report = {
        "ok": not errors,
        "skill_lines": len(skill_text.splitlines()),
        "skill_description_characters": len(description),
        "linked_references": len(linked_refs),
        "trigger_cases": len(cases),
        "trigger_distribution": dict(counts),
        "fixtures": len(fixture_paths),
        "errors": errors,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
