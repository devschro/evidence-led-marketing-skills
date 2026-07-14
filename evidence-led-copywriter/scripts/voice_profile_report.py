#!/usr/bin/env python3
"""Report descriptive voice features and possible drift without classifying authorship."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from statistics import mean
from typing import Any

from _common import emit, problem, read_data, read_text

WORD_RE = re.compile(r"\b[\w’'-]+\b", re.UNICODE)
SENTENCE_RE = re.compile(r"[^.!?]+[.!?]?")


def _count_terms(text: str, terms: Any) -> dict[str, int]:
    counts: dict[str, int] = {}
    if not isinstance(terms, list):
        return counts
    lower = text.casefold()
    for term in terms:
        if isinstance(term, str) and term:
            count = lower.count(term.casefold())
            if count:
                counts[term] = count
    return counts


def report(text: str, profile: Any) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if not isinstance(profile, dict):
        return {"ok": False, "issues": [problem("invalid_profile", "profile must be an object")], "warnings": []}

    words = WORD_RE.findall(text)
    sentences = [item.strip() for item in SENTENCE_RE.findall(text) if item.strip()]
    sentence_lengths = [len(WORD_RE.findall(item)) for item in sentences]
    paragraphs = [item for item in re.split(r"\n\s*\n", text) if item.strip()]
    avoided = _count_terms(text, profile.get("avoid_terms"))
    preferred = _count_terms(text, profile.get("preferred_terms"))
    generic = _count_terms(text, profile.get("generic_phrases"))

    for term, count in avoided.items():
        warnings.append(problem("avoided_term", f"brand-avoided term appears: {term}", term=term, count=count))
    for term, count in generic.items():
        warnings.append(problem("generic_phrase", f"configured generic phrase appears: {term}", term=term, count=count))

    if not profile.get("approved_example_ids"):
        warnings.append(problem("no_voice_examples", "profile has no approved example IDs; treat voice as provisional"))

    metrics = {
        "words": len(words),
        "sentences": len(sentences),
        "paragraphs": len(paragraphs),
        "average_sentence_words": round(mean(sentence_lengths), 2) if sentence_lengths else 0,
        "sentence_word_range": [min(sentence_lengths), max(sentence_lengths)] if sentence_lengths else [0, 0],
        "contractions": len(re.findall(r"\b\w+[’'](?:t|re|ve|ll|d|m|s)\b", text, re.I)),
        "questions": text.count("?"),
        "exclamations": text.count("!"),
        "em_dashes": text.count("—"),
        "parentheticals": len(re.findall(r"\([^)]{1,120}\)", text)),
        "preferred_term_hits": preferred,
        "avoided_term_hits": avoided,
        "generic_phrase_hits": generic,
    }
    return {
        "ok": not issues,
        "issues": issues,
        "warnings": warnings,
        "metrics": metrics,
        "human_review_required": ["brand fit", "naturalness", "cultural nuance", "originality", "comprehension"],
        "authorship_classification": "not_performed",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("copy", type=Path)
    parser.add_argument("profile", type=Path, help="JSON-compatible voice profile")
    args = parser.parse_args(argv)
    try:
        result = report(read_text(args.copy), read_data(args.profile))
    except ValueError as exc:
        emit({"ok": False, "error": str(exc)})
        return 3
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

