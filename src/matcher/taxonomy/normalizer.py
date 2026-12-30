"""Skill extraction and normalization using a versioned JSON alias taxonomy.

The matcher uses punctuation-aware lookarounds instead of ``\b`` so aliases
such as C++, C#, .NET, and Node.js are matched as complete skills.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

# Keep punctuation that can be part of a technical skill inside the token.
# A dot is treated as part of a token when followed by an alphanumeric (so
# "Node" cannot match the prefix of "Node.js"), but a final sentence period
# remains a valid delimiter (so "Vue 3." is still recognized).
_LEFT_BOUNDARY = r"(?<![A-Za-z0-9_+#.])"
_RIGHT_BOUNDARY = r"(?![A-Za-z0-9_+#]|\.(?=[A-Za-z0-9_+#]))"
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_TAXONOMY_PATH = _PROJECT_ROOT / "data" / "taxonomy.json"

# These aliases are ordinary words or single letters in general prose. They
# are accepted only when nearby text indicates a programming-language skill.
_AMBIGUOUS_CONTEXT_PATTERNS = {
    "go": re.compile(
        r"(?:\bgolang\b"
        r"|\bgo\s+(?:programming|language|developer|developers|engineer|engineering|backend|service|services)\b"
        r"|\b(?:programming|language|code|coding|developed|written|write|experience|proficient|using|with|in)\s+(?:the\s+)?go\b"
        r"|\bgo\s+(?:build|test|mod|fmt|vet)\b"
        r"|\bgoroutines?\b)",
        re.IGNORECASE,
    ),
    "r": re.compile(
        r"(?:\br\s+(?:programming|language|developer|studio)\b"
        r"|\b(?:programming|language|statistics|statistical|analysis|experience|proficient|using|with|in)\s+(?:the\s+)?r\b"
        r"|\b(?:rstudio|tidyverse|ggplot2|dplyr|shiny)\b)",
        re.IGNORECASE,
    ),
    "c": re.compile(
        r"(?:\bc\s+(?:programming|language|developer|development)\b"
        r"|\b(?:programming|experience|proficient|using|with|in)\s+(?:the\s+)?c\b)",
        re.IGNORECASE,
    ),
}


@lru_cache(maxsize=1)
def _load_taxonomy() -> dict[str, tuple[tuple[str, re.Pattern[str]], ...]]:
    """Load and compile the taxonomy once per process."""
    if not _TAXONOMY_PATH.is_file():
        raise FileNotFoundError(
            f"Skill taxonomy not found at {_TAXONOMY_PATH}. "
            "Run the application from a repository containing data/taxonomy.json."
        )

    with _TAXONOMY_PATH.open("r", encoding="utf-8") as taxonomy_file:
        raw_taxonomy: Any = json.load(taxonomy_file)

    if not isinstance(raw_taxonomy, dict) or not raw_taxonomy:
        raise ValueError("data/taxonomy.json must contain a non-empty JSON object.")

    compiled: dict[str, tuple[tuple[str, re.Pattern[str]], ...]] = {}
    seen_aliases: dict[str, str] = {}

    for canonical, aliases in raw_taxonomy.items():
        if not isinstance(canonical, str) or not canonical.strip():
            raise ValueError("Every canonical skill name must be a non-empty string.")
        if not isinstance(aliases, list) or not aliases:
            raise ValueError(f"Aliases for {canonical!r} must be a non-empty list.")

        skill_patterns: list[tuple[str, re.Pattern[str]]] = []
        for alias in aliases:
            if not isinstance(alias, str) or not alias.strip():
                raise ValueError(f"Every alias for {canonical!r} must be a non-empty string.")

            alias_key = alias.casefold().strip()
            previous_owner = seen_aliases.get(alias_key)
            if previous_owner is not None and previous_owner != canonical:
                raise ValueError(
                    f"Alias {alias!r} is assigned to both {previous_owner!r} and {canonical!r}."
                )
            seen_aliases[alias_key] = canonical

            # Treat one or more spaces in an alias as flexible whitespace.
            alias_pattern = r"\s+".join(re.escape(part) for part in alias.strip().split())
            pattern = re.compile(
                rf"{_LEFT_BOUNDARY}(?:{alias_pattern}){_RIGHT_BOUNDARY}",
                re.IGNORECASE,
            )
            skill_patterns.append((alias, pattern))

        # Prefer longer aliases first (for example, "spring boot" over "spring").
        compiled[canonical] = tuple(
            sorted(skill_patterns, key=lambda item: len(item[0]), reverse=True)
        )

    return compiled


def _has_context_for_ambiguous_skill(
    text: str, start: int, end: int, canonical: str
) -> bool:
    """Avoid interpreting ordinary prose such as 'go to work' as a skill."""
    context_start = max(0, start - 55)
    context_end = min(len(text), end + 55)
    context = text[context_start:context_end]
    context_pattern = _AMBIGUOUS_CONTEXT_PATTERNS.get(canonical)
    return context_pattern is None or context_pattern.search(context) is not None


def extract_skills(text: str) -> dict[str, Any]:
    """Extract unique canonical skills and the raw spellings found in text.

    Returns a dictionary with:
      - ``canonical_skills``: alphabetically sorted unique canonical names.
      - ``matched_aliases``: canonical name -> sorted unique original spellings.

    Matching is case-insensitive and punctuation-aware. Ambiguous single-word
    skills (Go, R, and C) require nearby programming-related context.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not text.strip():
        return {"canonical_skills": [], "matched_aliases": {}}

    taxonomy = _load_taxonomy()
    matched_aliases: dict[str, set[str]] = {}

    for canonical, alias_patterns in taxonomy.items():
        # Store spans to avoid returning a short alias when a longer alias for
        # the same canonical skill matched the same region (e.g. Spring Boot).
        candidate_matches: list[tuple[int, int, str]] = []

        for _alias, pattern in alias_patterns:
            for match in pattern.finditer(text):
                if canonical in _AMBIGUOUS_CONTEXT_PATTERNS and not _has_context_for_ambiguous_skill(
                    text, match.start(), match.end(), canonical
                ):
                    continue
                candidate_matches.append((match.start(), match.end(), match.group(0)))

        # Keep longer matches when aliases for this canonical skill overlap.
        candidate_matches.sort(key=lambda item: (item[0], -(item[1] - item[0])))
        accepted: list[tuple[int, int, str]] = []
        for candidate in candidate_matches:
            start, end, _raw = candidate
            if any(start < kept_end and end > kept_start for kept_start, kept_end, _ in accepted):
                continue
            accepted.append(candidate)

        if accepted:
            raw_values = matched_aliases.setdefault(canonical, set())
            raw_values.update(raw for _start, _end, raw in accepted)

    canonical_skills = sorted(matched_aliases)
    raw_result = {
        canonical: sorted(values, key=lambda value: (value.casefold(), value))
        for canonical, values in sorted(matched_aliases.items())
    }
    return {
        "canonical_skills": canonical_skills,
        "matched_aliases": raw_result,
    }
