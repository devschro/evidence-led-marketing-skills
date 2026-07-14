#!/usr/bin/env python3
"""Shared standard-library helpers for evidence-led copy tooling."""

from __future__ import annotations

import json
import re
import ast
from datetime import date
from pathlib import Path
from typing import Any

ID_RE = re.compile(
    r"\b(?:EVD-\d{8}-[A-Za-z0-9]{4,}|(?:PRD|DEC|CLM|EXP|CPY|VAR)-[A-Za-z0-9][A-Za-z0-9-]*)\b"
)
CLAIM_ID_RE = re.compile(r"\bCLM-[A-Za-z0-9][A-Za-z0-9-]*\b")
EVIDENCE_ID_RE = re.compile(r"\bEVD-\d{8}-[A-Za-z0-9]{4,}\b")
EXPERIMENT_ID_RE = re.compile(r"\bEXP-[A-Za-z0-9][A-Za-z0-9-]*\b")
VARIANT_ID_RE = re.compile(r"\bVAR-[A-Za-z0-9][A-Za-z0-9-]*\b")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def emit(payload: Any) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False))


def problem(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc


def read_json(path: Path) -> Any:
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"invalid JSON in {path} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc


def _yaml_scalar(value: str) -> Any:
    value = value.strip()
    if value in {"", "null", "Null", "NULL", "~"}:
        return None
    if value.casefold() in {"true", "false"}:
        return value.casefold() == "true"
    if value in {"[]", "{}"}:
        return [] if value == "[]" else {}
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        try:
            return ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return value[1:-1]
    if re.fullmatch(r"[-+]?\d+", value):
        return int(value)
    if re.fullmatch(r"[-+]?(?:\d+\.\d*|\d*\.\d+)", value):
        return float(value)
    return value


def parse_simple_yaml(text: str) -> Any:
    """Parse the safe mappings/lists/scalars used by bundled templates.

    Reject advanced YAML features rather than attempting to emulate a full parser.
    """

    lines: list[tuple[int, str, int]] = []
    for number, raw in enumerate(text.splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if "\t" in raw[: len(raw) - len(raw.lstrip())]:
            raise ValueError(f"tabs are not allowed in simple YAML at line {number}")
        indent = len(raw) - len(raw.lstrip(" "))
        lines.append((indent, raw.strip(), number))
    if not lines:
        return None

    root: Any = [] if lines[0][1].startswith("- ") else {}
    stack: list[tuple[int, Any]] = [(-1, root)]
    for index, (indent, content, number) in enumerate(lines):
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if content.startswith("- "):
            if not isinstance(parent, list):
                raise ValueError(f"list item has no list parent at line {number}")
            item_text = content[2:].strip()
            if not item_text:
                item: Any = {}
                parent.append(item)
                stack.append((indent, item))
            elif ":" in item_text and not item_text.startswith(("'", '"')):
                key, raw_value = item_text.split(":", 1)
                item = {key.strip(): _yaml_scalar(raw_value)}
                parent.append(item)
                stack.append((indent, item))
            else:
                parent.append(_yaml_scalar(item_text))
            continue

        if not isinstance(parent, dict) or ":" not in content:
            raise ValueError(f"expected key: value mapping at line {number}")
        key, raw_value = content.split(":", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"empty mapping key at line {number}")
        raw_value = raw_value.strip()
        if raw_value:
            parent[key] = _yaml_scalar(raw_value)
            continue
        next_is_list = index + 1 < len(lines) and lines[index + 1][0] > indent and lines[index + 1][1].startswith("- ")
        child: Any = [] if next_is_list else {}
        parent[key] = child
        stack.append((indent, child))
    return root


def read_data(path: Path) -> Any:
    """Read JSON or the safe YAML subset used by bundled templates."""

    text = read_text(path)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        try:
            return parse_simple_yaml(text)
        except ValueError as simple_error:
            try:
                import yaml  # type: ignore
            except ImportError as exc:
                raise ValueError(f"invalid simple YAML in {path}: {simple_error}") from exc
            try:
                return yaml.safe_load(text)
            except Exception as exc:  # PyYAML exposes several parser exception types.
                raise ValueError(f"invalid YAML in {path}: {exc}") from exc


def jsonl_records(path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    records: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for number, line in enumerate(read_text(path).splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(problem("invalid_jsonl", exc.msg, line=number))
            continue
        if not isinstance(value, dict):
            errors.append(problem("invalid_record", "record must be an object", line=number))
            continue
        records.append(value)
    return records, errors


def normalize(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return " | ".join(sorted(normalize(item) for item in value))
    if isinstance(value, dict):
        return json.dumps(value, sort_keys=True, ensure_ascii=False)
    return re.sub(r"\s+", " ", str(value).strip().casefold())


def parse_date(value: Any) -> date | None:
    if not isinstance(value, str) or not ISO_DATE_RE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def is_unknown(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip().casefold() in {"", "unknown", "tbd"})
