#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_5 = calc_.gpa(scores=[3.0])
    assert var_5 == pytest.approx(0.0, abs=0.01, rel=0.01)


def test_1():
    with pytest.raises(ValueError):
        calc_.gpa(scores=())


def test_2():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"&]\xf4|\xcd\xdfKa^\xbcI~h\xdfQ\xaf\xd0^")


def test_3():
    var_1 = calc_.gpa(scores=[True, True])
    assert var_1 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_10 = calc_.scholarship(gpa_val=var_1, credits=var_1, has_violation=complex)
    assert var_10 == 0


def test_4():
    with pytest.raises(ValueError):
        calc_.gpa(scores={-4041.38, True})


def test_5():
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=-2909, credits=655, has_violation=())


def test_6():
    var_1 = True
    var_34 = calc_.total_score(
        att=var_1, lab=var_1, quiz1=var_1, quiz2=var_1, exam=var_1
    )
    assert var_34 == 5


def test_7():
    with pytest.raises(ValueError):
        calc_.total_score(
            att=4130.97, lab=list, quiz1=False, quiz2=-3046, exam=calc_.scholarship
        )


def test_8():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"\x1e4G\xb7\xcc\xdeV\xec\x8f\xe2s\x01\nKpb")


def test_9():
    var_1 = calc_.gpa(scores=[True, True])
    assert var_1 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_10 = calc_.scholarship(gpa_val=var_1, credits=var_1, has_violation=var_1)
    assert var_10 == 0


def test_10():
    var_1 = False
    var_37 = calc_.scholarship(gpa_val=3.4, credits=var_1, has_violation=set())
    assert var_37 == 50
    var_42 = calc_.total_score(
        att=var_1, lab=var_1, quiz1=var_1, quiz2=var_1, exam=var_1
    )
    assert var_42 == 0
    var_43 = lambda *args, **kwargs: ["^7^,/mn\rPS@Zm", "AFCFF"]
    with pytest.raises(ValueError):
        calc_.total_score(
            att=-1060.67, lab=var_37, quiz1=var_43, quiz2=True, exam=var_37
        )


def test_11():
    var_1 = calc_.gpa(scores=[True, True])
    assert var_1 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=3303, credits=var_1, has_violation=None)


def test_12():
    with pytest.raises(ValueError):
        calc_.gpa(scores=[66, -1024])


def test_13():
    var_1 = calc_.gpa(scores=[True, True])
    assert var_1 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(att=var_1, lab=-513.8, quiz1=-1, quiz2=var_1, exam=-1684.92)


def test_14():
    var_1 = calc_.gpa(scores=[True, True])
    assert var_1 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_1,
            lab=1720,
            quiz1=var_1,
            quiz2=lambda *args, **kwargs: "Сорил 0-10 хоорондDДүнгүй голч бодох боломжгүйDADОноо 0-100 хооронд байх ёстой: ",
            exam=b"V3\x1a\x8a",
        )


def test_15():
    var_1 = calc_.gpa(scores=[80, False])
    assert var_1 == pytest.approx(1.5, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.gpa(scores=None)


def test_16():
    var_1 = calc_.gpa(scores=[True, True])
    assert var_1 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_10 = calc_.scholarship(gpa_val=var_1, credits=var_1, has_violation=var_1)
    assert var_10 == 0
    with pytest.raises(ValueError):
        calc_.scholarship(
            gpa_val=var_10,
            credits=-2548.27,
            has_violation=complex(-1288.694, 1247.3721129),
        )


def test_17():
    var_1 = calc_.gpa(scores=[True, True])
    assert var_1 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_10 = calc_.scholarship(
        gpa_val=False,
        credits=var_1,
        has_violation=lambda *args, **kwargs: [False, -184],
    )
    assert var_10 == 0
    var_22 = lambda *args, **kwargs: 30
    with pytest.raises(ValueError):
        calc_.total_score(att=var_1, lab=var_10, quiz1=-664, quiz2=var_10, exam=var_22)


def test_18():
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=False, quiz1=1378, quiz2=None, exam=-1178.33)


def test_19():
    var_1 = False
    var_35 = calc_.total_score(
        att=var_1, lab=var_1, quiz1=var_1, quiz2=var_1, exam=var_1
    )
    assert var_35 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_1, lab=var_35, quiz1=var_1, quiz2=1457, exam=var_35)


def test_20():
    var_1 = 8
    with pytest.raises(ValueError):
        calc_.total_score(att=var_1, lab=var_1, quiz1=var_1, quiz2=var_1, exam=58)


def test_21():
    var_1 = False
    var_37 = calc_.scholarship(gpa_val=3.4, credits=var_1, has_violation=set())
    assert var_37 == 50


def test_22():
    var_1 = False
    var_35 = calc_.total_score(
        att=var_1, lab=var_1, quiz1=var_1, quiz2=var_1, exam=var_1
    )
    assert var_35 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_1, lab=var_1, quiz1=var_1, quiz2=-813.79, exam=var_35)


def test_23():
    var_1 = 111.42
    var_37 = calc_.scholarship(gpa_val=3.4, credits=var_1, has_violation=set())
    assert var_37 == 70
    with pytest.raises(ValueError):
        calc_.total_score(att=var_1, lab=var_1, quiz1=var_1, quiz2=var_1, exam=var_1)


def test_24():
    var_1 = False
    var_53 = calc_.scholarship(gpa_val=3.8, credits=var_1, has_violation=var_1)
    assert var_53 == 50


def test_25():
    var_1 = False
    with pytest.raises(ValueError):
        calc_.total_score(att=var_1, lab=var_1, quiz1=var_1, quiz2=var_1, exam=-3768)
