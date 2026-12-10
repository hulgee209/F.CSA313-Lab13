"""Хэсэг B — Hypothesis: calc.py-гийн шинж чанарт суурилсан тестүүд.

Төрлүүд (Лекц 13-ын каталог):
  [МУЖ/ИНВАРИАНТ]   гаралт үргэлж зөвшөөрөгдсөн мужид байх
  [ГАРАЛТЫН ОЛОНЛОГ] гаралт зөвхөн тодорхой утгуудын нэг байх
  [АЛДААНЫ ГЭРЭЭ]   хүчингүй оролт ValueError өгөх, хүчинтэй нь өгөхгүй байх
  [МЕТАМОРФ]        оролтыг хувиргахад гаралт урьдчилан мэдэгдэх байдлаар өөрчлөгдөх
  [МОНОТОН]         оролт өсөхөд гаралт буурахгүй байх
  [ORACLE]          спецификацийн энгийн томьёотой тэнцүү байх
"""
import math

import pytest
from hypothesis import given, settings, strategies as st, target

import calc

GRADES = ["F", "D", "C", "B", "A"]          # бага -> их
RANK = {g: i for i, g in enumerate(GRADES)}
POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}

valid_score = st.floats(min_value=0, max_value=100, allow_nan=False)
any_score = st.floats(min_value=-1000, max_value=1000, allow_nan=False)
valid_gpa = st.floats(min_value=0, max_value=4, allow_nan=False)


# ---------------------------------------------------------------- letter_grade

@given(score=valid_score)
def test_letter_grade_in_valid_set(score):
    """[ГАРАЛТЫН ОЛОНЛОГ] 0..100 оноо бүр A–F-ийн аль нэг үсэг өгнө."""
    assert calc.letter_grade(score) in {"A", "B", "C", "D", "F"}


@given(score=any_score)
def test_letter_grade_error_contract(score):
    """[АЛДААНЫ ГЭРЭЭ] 0..100-аас гадуур бол ЗААВАЛ ValueError, дотор бол хэзээ ч үгүй."""
    if 0 <= score <= 100:
        calc.letter_grade(score)                       # exception гарах ёсгүй
    else:
        with pytest.raises(ValueError):
            calc.letter_grade(score)


@given(a=valid_score, b=valid_score)
def test_letter_grade_monotone(a, b):
    """[МОНОТОН] Оноо өсөхөд үсэгн дүн хэзээ ч буурахгүй."""
    lo, hi = min(a, b), max(a, b)
    assert RANK[calc.letter_grade(lo)] <= RANK[calc.letter_grade(hi)]


# ------------------------------------------------------------------------- gpa

@given(scores=st.lists(valid_score, min_size=1, max_size=20))
def test_gpa_range_and_oracle(scores):
    """[МУЖ/ИНВАРИАНТ + ORACLE] Голч 0..4 мужид, оноонуудын дунджтай тэнцүү."""
    g = calc.gpa(scores)
    assert 0 <= g <= 4
    expected = sum(POINTS[calc.letter_grade(s)] for s in scores) / len(scores)
    assert math.isclose(g, expected)


@given(scores=st.lists(valid_score, min_size=1, max_size=20), data=st.data())
def test_gpa_metamorphic_permutation_and_duplication(scores, data):
    """[МЕТАМОРФ] Жагсаалтыг холих, эсвэл бүхэлд нь давхарлахад голч өөрчлөгдөхгүй."""
    g = calc.gpa(scores)
    shuffled = data.draw(st.permutations(scores))
    assert math.isclose(calc.gpa(shuffled), g)
    assert math.isclose(calc.gpa(scores + scores), g)


def test_gpa_empty_raises():
    """[АЛДААНЫ ГЭРЭЭ] Хоосон жагсаалт ValueError."""
    with pytest.raises(ValueError):
        calc.gpa([])


# ----------------------------------------------------------------- scholarship

@given(g=valid_gpa, credits=st.integers(min_value=0, max_value=40), violation=st.booleans())
def test_scholarship_output_set_and_violation(g, credits, violation):
    """[ГАРАЛТЫН ОЛОНЛОГ] Үр дүн {0, 50, 70, 100}; зөрчилтэй бол ҮРГЭЛЖ 0."""
    r = calc.scholarship(g, credits, violation)
    assert r in {0, 50, 70, 100}
    if violation:
        assert r == 0


@given(g1=valid_gpa, g2=valid_gpa,
       c1=st.integers(min_value=0, max_value=40), c2=st.integers(min_value=0, max_value=40))
def test_scholarship_monotone(g1, g2, c1, c2):
    """[МОНОТОН] Голч ба кредит хоёулаа өсөхөд тэтгэлэг буурахгүй."""
    lo = calc.scholarship(min(g1, g2), min(c1, c2), False)
    hi = calc.scholarship(max(g1, g2), max(c1, c2), False)
    assert lo <= hi


@given(g=st.floats(min_value=-10, max_value=10, allow_nan=False),
       credits=st.integers(min_value=-20, max_value=40), violation=st.booleans())
def test_scholarship_error_contract(g, credits, violation):
    """[АЛДААНЫ ГЭРЭЭ] gpa 0..4, credits >= 0-оос гадуур бол ValueError (зөрчилтэй ч)."""
    if 0 <= g <= 4 and credits >= 0:
        calc.scholarship(g, credits, violation)
    else:
        with pytest.raises(ValueError):
            calc.scholarship(g, credits, violation)


# ----------------------------------------------------------------- total_score
# ЧУХАЛ: оролтын мужийг спецификациас ӨРГӨН (-5..60) авна — заагийн гаднах
# хүчингүй утгууд ValueError өгч байгаа эсэхийг бас шалгана.

wide = st.integers(min_value=-5, max_value=60)
LIMITS = {"att": 10, "lab": 40, "quiz1": 10, "quiz2": 10, "exam": 30}   # спецификаци


def _spec_valid(att, lab, quiz1, quiz2, exam):
    vals = {"att": att, "lab": lab, "quiz1": quiz1, "quiz2": quiz2, "exam": exam}
    return all(0 <= vals[k] <= LIMITS[k] for k in LIMITS)


@settings(max_examples=500)
@given(att=wide, lab=wide, quiz1=wide, quiz2=wide, exam=wide)
def test_total_score_error_contract(att, lab, quiz1, quiz2, exam):
    """[АЛДААНЫ ГЭРЭЭ] Спецификацийн мужаас гадуур аль нэг бүрэлдэхүүн байвал ValueError."""
    if _spec_valid(att, lab, quiz1, quiz2, exam):
        assert calc.total_score(att, lab, quiz1, quiz2, exam) == att + lab + quiz1 + quiz2 + exam
    else:
        with pytest.raises(ValueError):
            calc.total_score(att, lab, quiz1, quiz2, exam)


@settings(max_examples=500)
@given(att=wide, lab=wide, quiz1=wide, quiz2=wide, exam=wide)
def test_total_score_always_0_to_100(att, lab, quiz1, quiz2, exam):
    """[МУЖ/ИНВАРИАНТ] Функц утга буцаасан бол тэр нь ҮРГЭЛЖ 0..100 (спецификацийн баталгаа)."""
    try:
        total = calc.total_score(att, lab, quiz1, quiz2, exam)
    except ValueError:
        return                                          # хүчингүй оролт — зөв татгалзсан
    assert 0 <= total <= 100


@given(att=st.integers(0, 10), lab=st.integers(0, 40), quiz1=st.integers(0, 10),
       quiz2=st.integers(0, 10), exam=st.integers(0, 29))
def test_total_score_metamorphic_plus_one(att, lab, quiz1, quiz2, exam):
    """[МЕТАМОРФ] Шалгалтын оноог 1-ээр нэмэхэд нийт оноо яг 1-ээр нэмэгдэнэ."""
    base = calc.total_score(att, lab, quiz1, quiz2, exam)
    assert calc.total_score(att, lab, quiz1, quiz2, exam + 1) == base + 1


# v2: нэг удаад НЭГ бүрэлдэхүүнийг өргөн мужаас (-5..60), бусдыг нь спецификацийн
# хүчинтэй мужаас авна. v1-д (5-уулаа өргөн) "бусад 4 нь хүчинтэй + нэг нь заагийн
# гадна" байх магадлал маш бага (~0.03%) тул 500 жишээнд алдаа огт олдоогүй.

@st.composite
def one_field_out_of_spec(draw):
    vals = {k: draw(st.integers(0, LIMITS[k])) for k in LIMITS}
    field = draw(st.sampled_from(sorted(LIMITS)))
    vals[field] = draw(wide)
    return vals


@settings(max_examples=500, derandomize=True)
@given(vals=one_field_out_of_spec())
def test_total_score_error_contract_one_field(vals):
    """[АЛДААНЫ ГЭРЭЭ] Нэг бүрэлдэхүүн спецификацийн мужаас гарвал ValueError заавал."""
    if _spec_valid(**vals):
        assert calc.total_score(**vals) == sum(vals.values())
    else:
        with pytest.raises(ValueError):
            calc.total_score(**vals)


@settings(max_examples=2000, derandomize=True)   # тогтмол seed — багш дахин ажиллуулахад ижил үр дүн
@given(vals=one_field_out_of_spec())
def test_total_score_always_0_to_100_one_field(vals):
    """[МУЖ/ИНВАРИАНТ] Утга буцаасан бол ҮРГЭЛЖ 0..100.
    target(): Hypothesis-ийг нийт оноог ИХЭСГЭХ чиглэлд хайлгана (targeted PBT)."""
    try:
        total = calc.total_score(**vals)
    except ValueError:
        return
    target(float(total), label="total")
    assert 0 <= total <= 100
