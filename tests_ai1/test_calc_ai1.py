"""pytest tests for calc.py, based on the specification in the module docstring.

Expected values come from the SPEC, not the current implementation.
"""
import itertools

import pytest

import calc

# [Засвар — оюутан] calc.py-гийн нуугдсан алдааг барьсан тестүүд: устгахгүй, strict xfail.
BUG = pytest.mark.xfail(strict=True, reason="calc.py BUG: total_score accepts lab 40<lab<=50 (spec 0-40)")


# ---------------------------------------------------------------------------
# letter_grade
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"),
        (99.99, "A"),
        (95, "A"),
        (90, "A"),
        (89.99, "B"),
        (85, "B"),
        (80, "B"),
        (79.99, "C"),
        (75, "C"),
        (70, "C"),
        (69.99, "D"),
        (65, "D"),
        (60, "D"),
        (59.99, "F"),
        (30, "F"),
        (0.01, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, -100, 100.01, 101, 1000])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------------------------------------------------------------------------
# gpa
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "scores, expected",
    [
        ([100], 4.0),
        ([90], 4.0),
        ([89.99], 3.0),
        ([80], 3.0),
        ([70], 2.0),
        ([60], 1.0),
        ([59.99], 0.0),
        ([0], 0.0),
        ([95, 85], 3.5),
        ([95, 85, 75, 65, 55], 2.0),
        ([90, 90, 90, 80], 3.75),
        ([0, 100], 2.0),
        ([59.99, 60], 0.5),
    ],
)
def test_gpa_values(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_empty_list_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


@pytest.mark.parametrize("scores", [[-1], [101], [90, 100.01], [50, -0.01, 80]])
def test_gpa_invalid_score_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


def test_gpa_result_within_0_and_4():
    for scores in ([0, 0, 0], [100] * 10, [55, 65, 75, 85, 95]):
        assert 0 <= calc.gpa(scores) <= 4


# ---------------------------------------------------------------------------
# scholarship
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "gpa_val, credits, has_violation, expected",
    [
        # 100% tier: gpa >= 3.8 and credits >= 15
        (4.0, 30, False, 100),
        (3.8, 15, False, 100),
        (4.0, 15, False, 100),
        # just below 100% tier -> 70%
        (3.79, 15, False, 70),
        (3.8, 14, False, 70),
        # 70% tier: gpa >= 3.4 and credits >= 12
        (3.4, 12, False, 70),
        (3.6, 20, False, 70),
        # just below 70% tier -> 50%
        (3.39, 12, False, 50),
        (3.4, 11, False, 50),
        (3.9, 11, False, 50),
        # 50% tier: gpa >= 3.0 (credits irrelevant)
        (3.0, 0, False, 50),
        (3.0, 100, False, 50),
        (3.2, 5, False, 50),
        # below 3.0 -> 0
        (2.99, 30, False, 0),
        (2.0, 15, False, 0),
        (0, 0, False, 0),
    ],
)
def test_scholarship_tiers(gpa_val, credits, has_violation, expected):
    assert calc.scholarship(gpa_val, credits, has_violation) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0, 30), (3.8, 15), (3.4, 12), (3.0, 0), (2.0, 10), (0, 0)],
)
def test_scholarship_violation_always_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits",
    [
        (-0.01, 15),
        (-1, 15),
        (4.01, 15),
        (5, 15),
        (3.5, -1),
        (3.5, -0.5),
        (-1, -1),
    ],
)
@pytest.mark.parametrize("has_violation", [False, True])
def test_scholarship_invalid_input_raises(gpa_val, credits, has_violation):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, has_violation)


@pytest.mark.parametrize("gpa_val, credits", [(0, 0), (4, 0), (0, 1000), (4, 1000)])
def test_scholarship_valid_domain_edges_do_not_raise(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, False) in (0, 50, 70, 100)


# ---------------------------------------------------------------------------
# total_score
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam, expected",
    [
        (0, 0, 0, 0, 0, 0),
        (10, 40, 10, 10, 30, 100),
        (5, 20, 5, 5, 15, 50),
        (10, 0, 0, 0, 0, 10),
        (0, 40, 0, 0, 0, 40),
        (0, 0, 10, 0, 0, 10),
        (0, 0, 0, 10, 0, 10),
        (0, 0, 0, 0, 30, 30),
        (9, 39, 9, 9, 29, 95),
        (7.5, 32.5, 8, 6.5, 21.5, 76),
    ],
)
def test_total_score_values(att, lab, quiz1, quiz2, exam, expected):
    assert calc.total_score(att, lab, quiz1, quiz2, exam) == pytest.approx(expected)


VALID = {"att": 5, "lab": 20, "quiz1": 5, "quiz2": 5, "exam": 15}


@pytest.mark.parametrize(
    "field, value",
    [
        ("att", -0.01),
        ("att", -1),
        ("att", 10.01),
        ("att", 11),
        ("lab", -0.01),
        ("lab", -1),
        pytest.param("lab", 40.01, marks=BUG),
        pytest.param("lab", 41, marks=BUG),
        pytest.param("lab", 45, marks=BUG),
        pytest.param("lab", 50, marks=BUG),
        ("lab", 51),
        ("quiz1", -1),
        ("quiz1", 10.01),
        ("quiz1", 11),
        ("quiz2", -1),
        ("quiz2", 10.01),
        ("quiz2", 11),
        ("exam", -0.01),
        ("exam", -1),
        ("exam", 30.01),
        ("exam", 31),
    ],
)
def test_total_score_out_of_range_raises(field, value):
    args = dict(VALID, **{field: value})
    with pytest.raises(ValueError):
        calc.total_score(**args)


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    list(
        itertools.product(
            [0, 10], [0, 40], [0, 10], [0, 10], [0, 30]
        )
    ),
)
def test_total_score_always_between_0_and_100(att, lab, quiz1, quiz2, exam):
    result = calc.total_score(att, lab, quiz1, quiz2, exam)
    assert 0 <= result <= 100


@BUG
def test_total_score_any_accepted_input_stays_within_100():
    """Spec: return value is ALWAYS 0-100. Probe values just above each max;
    each must either be rejected or yield a result <= 100."""
    probes = [
        (10, 40, 10, 10, 30),
        (10, 40.5, 10, 10, 30),
        (10, 45, 10, 10, 30),
        (10, 50, 10, 10, 30),
    ]
    for args in probes:
        try:
            result = calc.total_score(*args)
        except ValueError:
            continue
        assert 0 <= result <= 100, f"total_score{args} = {result} > 100"
