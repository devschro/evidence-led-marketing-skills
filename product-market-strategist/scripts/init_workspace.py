#!/usr/bin/env python3
"""Initialize a product-market workspace from bundled templates."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from _common import emit


def initialize(workspace: Path, force: bool = False) -> dict:
    template_dir = Path(__file__).resolve().parent.parent / "assets" / "templates"
    if not template_dir.is_dir():
        raise ValueError(f"template directory not found: {template_dir}")
    workspace = workspace.expanduser().resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    copied, skipped = [], []
    for source in sorted(template_dir.iterdir()):
        if not source.is_file():
            continue
        target = workspace / source.name
        if target.exists() and not force:
            skipped.append(source.name)
            continue
        shutil.copyfile(source, target)
        copied.append(source.name)
    manifest = {
        "workspace": str(workspace),
        "copied": copied,
        "skipped_existing": skipped,
        "force": force,
    }
    return manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Copy bundled product-market templates into an explicitly supplied workspace."
    )
    parser.add_argument("--workspace", required=True, type=Path, help="Destination directory.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing template files.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        emit(initialize(args.workspace, args.force))
        return 0
    except (OSError, ValueError) as exc:
        emit({"ok": False, "error": str(exc)})
        return 3


if __name__ == "__main__":
    sys.exit(main())
