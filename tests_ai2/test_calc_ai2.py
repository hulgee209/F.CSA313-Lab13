"""Tests for calc.py, based on the specification in its module docstring."""

import pytest

import calc

# [Засвар — оюутан] calc.py-гийн нуугдсан алдааг барьсан тестүүд: устгахгүй, strict xfail.
BUG = pytest.mark.xfail(strict=True, reason="calc.py BUG: total_score accepts lab 40<lab<=50 (spec 0-40)")


# ---------- letter_grade: boundary values ----------

@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (100, "A"),
        (90, "A"),
        (89.99, "B"),
        (80, "B"),
        (79.99, "C"),
        (70, "C"),
        (69.99, "D"),
        (60, "D"),
        (59.99, "F"),
        (50, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


# ---------- letter_grade: error paths ----------

@pytest.mark.parametrize("score", [-0.01, -1, 100.01, 101])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------- gpa ----------

@pytest.mark.parametrize(
    ("scores", "expected"),
    [
        ([90], 4.0),
        ([59.99], 0.0),
        ([90, 80], 3.5),          # (4 + 3) / 2
        ([100, 0], 2.0),          # (4 + 0) / 2
        ([95, 85, 75, 65, 55], 2.0),  # (4 + 3 + 2 + 1 + 0) / 5
    ],
)
def test_gpa_average_of_points(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_empty_list_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


@pytest.mark.parametrize("scores", [[101], [-1], [90, 120]])
def test_gpa_invalid_score_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# ---------- scholarship: thresholds and boundaries ----------

@pytest.mark.parametrize(
    ("gpa_val", "credits", "expected"),
    [
        (4.0, 15, 100),   # top tier, exactly 15 credits
        (3.8, 15, 100),   # top tier gpa boundary
        (3.8, 14, 70),    # one credit short of top tier
        (3.8, 12, 70),    # second tier credit boundary
        (3.8, 11, 50),    # below 12 credits falls to the gpa>=3.0 tier
        (3.4, 12, 70),    # second tier gpa boundary
        (3.4, 11, 50),
        (3.39, 20, 50),   # just under 3.4
        (3.0, 0, 50),     # lowest tier boundary
        (2.99, 20, 0),    # just under 3.0
        (0, 0, 0),
        (4.0, 0, 50),     # high gpa but no credits
    ],
)
def test_scholarship_tiers(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [(4.0, 15), (3.8, 15), (3.4, 12), (3.0, 0)],
)
def test_scholarship_violation_always_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [(-0.01, 10), (4.01, 10), (3.5, -1)],
)
def test_scholarship_invalid_input_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


# ---------- total_score: valid boundaries ----------

@pytest.mark.parametrize(
    ("args", "expected"),
    [
        ((0, 0, 0, 0, 0), 0),
        ((10, 40, 10, 10, 30), 100),   # maximum possible total
        ((10, 0, 0, 0, 0), 10),
        ((0, 40, 0, 0, 0), 40),
        ((0, 0, 0, 0, 30), 30),
        ((0, 0, 10, 0, 0), 10),
        ((0, 0, 0, 10, 0), 10),
    ],
)
def test_total_score_valid_boundaries(args, expected):
    result = calc.total_score(*args)
    assert result == expected
    assert 0 <= result <= 100


# ---------- total_score: error paths ----------

@pytest.mark.parametrize(
    "args",
    [
        (-1, 0, 0, 0, 0),    # att below 0
        (11, 0, 0, 0, 0),    # att above 10
        (0, -1, 0, 0, 0),    # lab below 0
        pytest.param((0, 41, 0, 0, 0), marks=BUG),    # lab above 40 (spec boundary)
        pytest.param((0, 50, 0, 0, 0), marks=BUG),    # lab at 50 is still above the spec maximum of 40
        (0, 0, -1, 0, 0),    # quiz1 below 0
        (0, 0, 11, 0, 0),    # quiz1 above 10
        (0, 0, 0, -1, 0),    # quiz2 below 0
        (0, 0, 0, 11, 0),    # quiz2 above 10
        (0, 0, 0, 0, -1),    # exam below 0
        (0, 0, 0, 0, 31),    # exam above 30
    ],
)
def test_total_score_out_of_range_raises(args):
    with pytest.raises(ValueError):
        calc.total_score(*args)


def test_total_score_lab_just_above_limit_raises():
    # Kills the boundary mutant `lab > 51`: calc.py rejects lab=51 today.
    with pytest.raises(ValueError):
        calc.total_score(0, 51, 0, 0, 0)
