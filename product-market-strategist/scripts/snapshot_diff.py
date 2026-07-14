#!/usr/bin/env python3
"""Produce a deterministic structural diff between two research snapshots."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from _common import emit, read_text, scan_ids


def flatten(value: Any, pointer: str = "") -> dict[str, Any]:
    if isinstance(value, dict):
        result: dict[str, Any] = {}
        for key in sorted(value):
            result.update(flatten(value[key], f"{pointer}/{key}"))
        return result
    if isinstance(value, list):
        result = {}
        for index, item in enumerate(value):
            result.update(flatten(item, f"{pointer}/{index}"))
        return result
    return {pointer or "/": value}


def parse_json_or_jsonl(path: Path, text: str) -> Any:
    if path.suffix.lower() == ".json":
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON in {path}: {exc.msg}") from exc
    if path.suffix.lower() == ".jsonl":
        records: dict[str, Any] = {}
        for number, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSONL in {path} line {number}: {exc.msg}") from exc
            if not isinstance(record, dict) or not isinstance(record.get("id"), str):
                raise ValueError(f"JSONL record {number} in {path} must be an object with an id")
            if record["id"] in records:
                raise ValueError(f"duplicate id in {path}: {record['id']}")
            records[record["id"]] = record
        return records
    return None


def markdown_items(text: str) -> dict[str, str]:
    items: dict[str, list[str]] = {}
    unkeyed: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        ids = sorted(scan_ids(line))
        if ids:
            for identifier in ids:
                items.setdefault(identifier, []).append(line)
        else:
            unkeyed.append(line)
    output = {key: "\n".join(values) for key, values in items.items()}
    if not output:
        output = {f"line:{index:04d}": line for index, line in enumerate(unkeyed, 1)}
    return output


def diff(old_path: Path, new_path: Path) -> dict[str, Any]:
    old_text, new_text = read_text(old_path), read_text(new_path)
    old_data = parse_json_or_jsonl(old_path, old_text)
    new_data = parse_json_or_jsonl(new_path, new_text)
    if (old_data is None) != (new_data is None):
        raise ValueError("snapshot formats must match (JSON/JSONL versus text/Markdown)")
    if old_data is not None:
        old_map, new_map = flatten(old_data), flatten(new_data)
        mode = "structural_json"
    else:
        old_map, new_map = markdown_items(old_text), markdown_items(new_text)
        mode = "id_keyed_text"
    old_keys, new_keys = set(old_map), set(new_map)
    added = [{"key": key, "value": new_map[key]} for key in sorted(new_keys - old_keys)]
    removed = [{"key": key, "value": old_map[key]} for key in sorted(old_keys - new_keys)]
    changed = [
        {"key": key, "old": old_map[key], "new": new_map[key]}
        for key in sorted(old_keys & new_keys)
        if old_map[key] != new_map[key]
    ]
    return {
        "ok": True,
        "mode": mode,
        "old": str(old_path.resolve()),
        "new": str(new_path.resolve()),
        "counts": {"added": len(added), "removed": len(removed), "changed": len(changed)},
        "added": added,
        "removed": removed,
        "changed": changed,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Diff JSON, JSONL, Markdown, or text research snapshots.")
    parser.add_argument("--old", required=True, type=Path)
    parser.add_argument("--new", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = diff(args.old, args.new)
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 1
    emit(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
