"""Unit tests for punctuation-safe skill extraction and normalization."""

import json
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from matcher.taxonomy.normalizer import extract_skills

TAXONOMY_PATH = PROJECT_ROOT / "data" / "taxonomy.json"


def test_taxonomy_has_at_least_60_canonical_skills_and_80_aliases():
    taxonomy = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    assert len(taxonomy) >= 60
    alias_variants = sum(
        1
        for canonical, aliases in taxonomy.items()
        for alias in aliases
        if alias.casefold() != canonical.casefold()
    )
    assert alias_variants >= 80


def test_empty_text_returns_empty_result():
    assert extract_skills("") == {"canonical_skills": [], "matched_aliases": {}}


def test_whitespace_only_text_returns_empty_result():
    assert extract_skills(" \n\t ") == {"canonical_skills": [], "matched_aliases": {}}


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError, match="text must be a string"):
        extract_skills(None)  # type: ignore[arg-type]


def test_result_has_required_keys():
    result = extract_skills("Python")
    assert set(result) == {"canonical_skills", "matched_aliases"}


def test_canonical_skills_are_unique_and_sorted():
    result = extract_skills("Vue.js, Python, NodeJS, python, vue 3")
    assert result["canonical_skills"] == ["nodejs", "python", "vue"]


def test_raw_aliases_preserve_original_spelling():
    result = extract_skills("I used NodeJS and Vue 3.")
    assert result["matched_aliases"]["nodejs"] == ["NodeJS"]
    assert result["matched_aliases"]["vue"] == ["Vue 3"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Python3 developer", "python"),
        ("Py and Java", "python"),
        ("NodeJS", "nodejs"),
        ("Node.js", "nodejs"),
        ("node js", "nodejs"),
        ("Vue 3", "vue"),
        ("Vue.js", "vue"),
        ("sklearn", "scikit-learn"),
        ("scikit learn", "scikit-learn"),
        ("Postgres", "postgresql"),
        ("K8s", "kubernetes"),
        ("Amazon Web Services", "aws"),
        ("Tensor Flow", "tensorflow"),
        ("PyTorch", "pytorch"),
        ("Fast API", "fastapi"),
        ("GitHub Actions", "github-actions"),
    ],
)
def test_aliases_map_to_canonical_skills(text, expected):
    assert expected in extract_skills(text)["canonical_skills"]


def test_punctuation_skills_match_without_word_boundary_bug():
    result = extract_skills("C++, C#, and .NET are listed in my technical skills.")
    assert result["canonical_skills"] == ["cpp", "csharp", "dotnet"]


def test_node_vue_cpp_and_sklearn_example():
    result = extract_skills("NodeJS, Vue 3, C++, sklearn")
    assert result["canonical_skills"] == ["cpp", "nodejs", "scikit-learn", "vue"]


def test_case_insensitive_matching():
    result = extract_skills("pYtHoN, DOCKER, POSTGRESQL")
    assert result["canonical_skills"] == ["docker", "postgresql", "python"]


def test_repeated_alias_does_not_duplicate_canonical_skill_or_raw_alias():
    result = extract_skills("NodeJS, NodeJS, nodejs")
    assert result["canonical_skills"] == ["nodejs"]
    assert result["matched_aliases"]["nodejs"] == ["NodeJS", "nodejs"]


def test_longest_overlapping_alias_is_reported_for_spring_boot():
    result = extract_skills("Spring Boot APIs")
    assert result["matched_aliases"]["spring"] == ["Spring Boot"]


@pytest.mark.parametrize(
    ("text", "forbidden_skill"),
    [
        ("Google Sheets and good leadership", "go"),
        ("I will go to the office after lunch", "go"),
        ("React developer with frontend experience", "r"),
        ("Google Analytics", "go"),
        ("NoSQL database experience", "sql"),
        ("JavaScript developer", "java"),
        ("Vitamin C and healthy nutrition", "c"),
        ("C++ developer", "c"),
        ("C# developer", "c"),
    ],
)
def test_false_positive_traps_are_not_matched(text, forbidden_skill):
    assert forbidden_skill not in extract_skills(text)["canonical_skills"]


def test_golang_is_recognized_without_ambiguous_context():
    assert extract_skills("Experienced Golang backend engineer")["canonical_skills"] == ["go"]


@pytest.mark.parametrize(
    "text",
    [
        "Go programming language",
        "Go developer",
        "Backend services written in Go",
        "I have experience with Go",
    ],
)
def test_go_is_recognized_with_programming_context(text):
    assert "go" in extract_skills(text)["canonical_skills"]


def test_standalone_go_is_not_assumed_to_be_programming_language():
    assert extract_skills("Go")["canonical_skills"] == []


def test_r_is_recognized_with_programming_context():
    assert "r" in extract_skills("R programming language for statistical analysis")["canonical_skills"]


def test_standalone_r_is_not_assumed_to_be_programming_language():
    assert extract_skills("R")["canonical_skills"] == []


def test_c_language_is_recognized_with_programming_context():
    assert "c" in extract_skills("C programming language")["canonical_skills"]


def test_unrecognized_text_returns_no_skills():
    result = extract_skills("Excellent communication, teamwork, and Google Sheets.")
    assert result == {"canonical_skills": [], "matched_aliases": {}}


def test_skill_inside_punctuation_is_matched():
    result = extract_skills("Experience: (C++) [Node.js], {Vue 3}; sklearn!")
    assert result["canonical_skills"] == ["cpp", "nodejs", "scikit-learn", "vue"]
