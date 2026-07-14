#!/usr/bin/env python3
"""Shared, standard-library helpers for deterministic skill tooling."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable

ID_PATTERNS = {
    "evidence": re.compile(r"\bEVD-\d{8}-[A-Za-z0-9]{4,}\b"),
    "product": re.compile(r"\bPRD-[A-Za-z0-9][A-Za-z0-9-]*\b"),
    "demand": re.compile(r"\bDMD-[A-Za-z0-9][A-Za-z0-9-]*\b"),
    "competitor": re.compile(r"\bCMP-[A-Za-z0-9][A-Za-z0-9-]*\b"),
    "decision": re.compile(r"\bDEC-[A-Za-z0-9][A-Za-z0-9-]*\b"),
    "claim": re.compile(r"\bCLM-[A-Za-z0-9][A-Za-z0-9-]*\b"),
    "experiment": re.compile(r"\bEXP-[A-Za-z0-9][A-Za-z0-9-]*\b"),
}

ALL_ID_RE = re.compile(
    r"\b(?:EVD-\d{8}-[A-Za-z0-9]{4,}|(?:PRD|DMD|CMP|DEC|CLM|EXP)-[A-Za-z0-9][A-Za-z0-9-]*)\b"
)
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def emit(payload: Any, *, pretty: bool = True) -> None:
    print(json.dumps(payload, indent=2 if pretty else None, sort_keys=True))


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path} at line {exc.lineno}, column {exc.colno}") from exc


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc


def scan_ids(text: str) -> set[str]:
    return set(ALL_ID_RE.findall(text))


def ids_of_kind(text: str, kind: str) -> set[str]:
    return set(ID_PATTERNS[kind].findall(text))


def duplicate_values(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return sorted(duplicates)


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def jsonl_records(path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    records: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return [], [{"line": None, "message": f"cannot read {path}: {exc}"}]
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append({"line": number, "message": f"invalid JSON: {exc.msg}"})
            continue
        if not isinstance(value, dict):
            errors.append({"line": number, "message": "record must be a JSON object"})
            continue
        records.append(value)
    return records, errors


def problem(code: str, message: str, **details: Any) -> dict[str, Any]:
    item = {"code": code, "message": message}
    item.update(details)
    return item
