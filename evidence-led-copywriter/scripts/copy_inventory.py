#!/usr/bin/env python3
"""Inventory structural copy elements without assigning a subjective quality score."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from _common import CLAIM_ID_RE, EVIDENCE_ID_RE, emit, read_text

URL_RE = re.compile(r"https?://[^\s\]\)>\"']+")
MARKDOWN_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^\)]+)\)")
HTML_HEADING_RE = re.compile(r"<h([1-6])[^>]*>(.*?)</h\1>", re.I | re.S)
HTML_TAG_RE = re.compile(r"<[^>]+>")
CTA_RE = re.compile(r"\b(?:start|buy|book|schedule|try|learn|see|compare|subscribe|join|download|contact|request|get|connect|resume|cancel|renew)\b", re.I)
NUMBER_RE = re.compile(r"(?:[$€£]\s?\d[\d,.]*|\b\d+(?:\.\d+)?\s*(?:%|x|times|days?|hours?|minutes?)\b)", re.I)


def inventory(path: Path) -> dict:
    text = read_text(path)
    lines = text.splitlines()
    markdown_headings = [
        {"level": len(match.group(1)), "text": match.group(2).strip(), "line": number}
        for number, line in enumerate(lines, 1)
        if (match := re.match(r"^(#{1,6})\s+(.+?)\s*$", line))
    ]
    html_headings = [
        {"level": int(match.group(1)), "text": HTML_TAG_RE.sub("", match.group(2)).strip()}
        for match in HTML_HEADING_RE.finditer(text)
    ]
    links = [{"label": label, "target": target} for label, target in MARKDOWN_LINK_RE.findall(text)]
    for url in URL_RE.findall(text):
        if all(item["target"] != url for item in links):
            links.append({"label": "", "target": url})
    paragraphs = [item.strip() for item in re.split(r"\n\s*\n", text) if item.strip()]
    cta_candidates = []
    numeric_claim_candidates = []
    for number, line in enumerate(lines, 1):
        if CTA_RE.search(line) and len(line.strip()) <= 160:
            cta_candidates.append({"line": number, "text": line.strip()})
        if NUMBER_RE.search(line):
            numeric_claim_candidates.append({"line": number, "text": line.strip()})
    words = re.findall(r"\b[\w’'-]+\b", HTML_TAG_RE.sub(" ", text), re.UNICODE)
    return {
        "path": str(path.resolve()),
        "lines": len(lines),
        "words": len(words),
        "paragraphs": len(paragraphs),
        "markdown_headings": markdown_headings,
        "html_headings": html_headings,
        "links": links,
        "cta_candidates": cta_candidates,
        "numeric_claim_candidates": numeric_claim_candidates,
        "claim_ids": sorted(set(CLAIM_ID_RE.findall(text))),
        "evidence_ids": sorted(set(EVIDENCE_ID_RE.findall(text))),
        "subjective_quality_score": "not_performed",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args(argv)
    try:
        emit({"ok": True, "assets": [inventory(path) for path in args.paths]})
        return 0
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3


if __name__ == "__main__":
    sys.exit(main())

