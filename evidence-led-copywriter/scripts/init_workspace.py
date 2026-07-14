#!/usr/bin/env python3
"""Initialize an authorized copy workspace from bundled templates."""

from __future__ import annotations

import argparse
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
    copied: list[str] = []
    skipped: list[str] = []
    for source in sorted(template_dir.iterdir()):
        if not source.is_file():
            continue
        target = workspace / source.name
        if target.exists() and not force:
            skipped.append(source.name)
            continue
        shutil.copyfile(source, target)
        copied.append(source.name)
    return {"ok": True, "workspace": str(workspace), "copied": copied, "skipped_existing": skipped, "force": force}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    try:
        emit(initialize(args.workspace, args.force))
        return 0
    except (OSError, ValueError) as exc:
        emit({"ok": False, "error": str(exc)})
        return 3


if __name__ == "__main__":
    sys.exit(main())

