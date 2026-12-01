"""Tests du générateur d'instances (solvables par construction)."""

from __future__ import annotations

import pytest

from generation import SIZES, VARIANTS, generate_instance
from parsers import instance_from_dict
from validation import official_validate, official_validate_instance

CASES = [(size, variant) for size in ("demo", "small", "medium") for variant in VARIANTS]


@pytest.mark.parametrize("size, variant", CASES)
def test_generated_instance_is_valid_and_solvable(size: str, variant: str) -> None:
    generated = generate_instance(size, variant, seed=11)
    assert official_validate_instance(generated.instance) == []
    instance_from_dict(generated.instance)  # accepté par le parser du projet
    verdict = official_validate(generated.instance, generated.witness)
    assert verdict["valid"], verdict["errors"][:3]


def test_generation_is_reproducible() -> None:
    a = generate_instance("small", "balanced", seed=3)
    b = generate_instance("small", "balanced", seed=3)
    c = generate_instance("small", "balanced", seed=4)
    assert a.instance == b.instance and a.witness == b.witness
    assert a.instance != c.instance


def test_student_counts_follow_size_profiles() -> None:
    for size, profile in SIZES.items():
        if size in ("large", "stress"):
            continue  # couverts par le script de génération (plus lents)
        n = len(generate_instance(size, "balanced", seed=5).instance["students"])
        assert profile.min_students <= n <= profile.max_students


def test_instance_content_covers_required_situations() -> None:
    instance = generate_instance("medium", "balanced", seed=21).instance
    eligible = {s["eligible_final"] for s in instance["students"]}
    assert eligible == {True, False}
    for domain in instance["domains"]:
        assert any(
            domain in t["domains"] and "examiner" in t["eligible_roles"]
            for t in instance["teachers"]
        )
    domains_per_teacher = {len(t["domains"]) for t in instance["teachers"]}
    assert 1 in domains_per_teacher and max(domains_per_teacher) > 1  # spécialisés et polyvalents
    first, last = instance["rooms"][0], instance["rooms"][-1]
    count = lambda room: sum(len(a["slots"]) for a in room["availability"])  # noqa: E731
    assert count(first) > count(last)  # salle très disponible et salle contrainte


def test_stress_size_is_declared_large_in_the_contract() -> None:
    assert SIZES["stress"].schema_size == "large"
    assert SIZES["stress"].min_students > 300


def test_difficulty_statistics_are_reported() -> None:
    stats = generate_instance("small", "tight", seed=8).stats
    for key in (
        "students",
        "teachers",
        "rooms",
        "days",
        "slots_per_day",
        "teacher_availability_density",
        "estimated_difficulty",
        "difficulty_score",
    ):
        assert key in stats
    easy = generate_instance("small", "easy", seed=8).stats
    assert stats["difficulty_score"] > easy["difficulty_score"]
