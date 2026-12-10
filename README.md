# Лаб 13 — Автомат тест үүсгэлт: Pynguin, Hypothesis, LLM

F.CSA313 — Программ хангамжийн чанарын баталгаа ба тест (2026)

- **Нэр:** Э.Батхүлэг
- **Оюутны код:** B232270040

## Орчин

Windows 11 + Git Bash, Python venv (`venv/` нь `.gitignore`-д).

```bash
python -m venv venv && source venv/Scripts/activate      # Linux: source venv/bin/activate
pip install -r requirements.txt
python -c "import calc; print(calc.letter_grade(95))"    # -> A
```

```
Python 3.13.7
pip 26.3
coverage          7.18.0
hypothesis        6.170.36
mutmut            3.10.0
pynguin           0.48.0
pytest            8.4.2
pytest-cov        7.1.0
```

Бай модуль: `calc.py` — толгойн docstring нь СПЕЦИФИКАЦИ (oracle): `letter_grade`, `gpa`, `scholarship`, `total_score`.

---

## Хэсэг A — Pynguin (хайлтад суурилсан үүсгэлт)

```bash
export PYNGUIN_DANGER_AWARE=1
export PYTHONUTF8=1     # Windows: Pynguin тестийн файлыг cp1252-ээр бичих гэж UnicodeEncodeError өгч байсан
pynguin --project-path . --module-name calc --output-path tests_pynguin --maximum-search-time 120
pytest tests_pynguin -q
pytest tests_pynguin --cov=calc --cov-report=term-missing --cov-branch
```

`pytest.ini`-д `pythonpath = .` нэмсэн — үгүй бол `tests_pynguin/test_calc.py` нь `import calc` дээр `ModuleNotFoundError` өгч байсан.

Үр дүн: Pynguin 120 секундэд **26 тест** үүсгэсэн ([tests_pynguin/test_calc.py](tests_pynguin/test_calc.py));
Pynguin-ий өөрийн хэмжсэн хамралт 0.982 ([results/pynguin-statistics.csv](results/pynguin-statistics.csv); эхний мөр 0.927 нь
UnicodeEncodeError-оор файл бичиж чадаагүй анхны ажиллуулалтынх).

[results/pytest-pynguin.txt](results/pytest-pynguin.txt), [results/cov-pynguin.txt](results/cov-pynguin.txt):

```
26 passed
Name      Stmts   Miss Branch BrPart  Cover   Missing
calc.py      39      1     30      1    97%   51
```

**Line 38/39 = 97.4%, Branch 29/30 = 96.7%.** Дутуу ганц мөр 51 нь `scholarship`-ийн `return 100` —
Pynguin зөрчилгүй, `gpa >= 3.8` ба `credits >= 15` хоёуланг нь зэрэг хангах оролт олж чадаагүй.

### Үүссэн тестийн ажиглалт

```python
def test_6():
    var_1 = True
    var_34 = calc_.total_score(att=var_1, lab=var_1, quiz1=var_1, quiz2=var_1, exam=var_1)
    assert var_34 == 5

def test_3():
    var_1 = calc_.gpa(scores=[True, True])
    assert var_1 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_10 = calc_.scholarship(gpa_val=var_1, credits=var_1, has_violation=complex)
    assert var_10 == 0

def test_7():
    with pytest.raises(ValueError):
        calc_.total_score(att=4130.97, lab=list, quiz1=False, quiz2=-3046, exam=calc_.scholarship)
```

- **Regression маягийн assertion:** `assert var_34 == 5`, `assert var_10 == 0` гэх мэт нь спецификациас гарсан
  утга биш — Pynguin кодыг ажиллуулаад ОДООГИЙН гаралтыг "зөв" гэж бичсэн. `test_3` нь `True`-г оноо гэж өгөөд
  `letter_grade(True)` = `letter_grade(1)` = "F" болж голч 0 гарсныг л тэмдэглэж байна.
- **Хүний тестээс ялгаа:** хувьсагчийн нэр утгагүй (`var_34`), оролтууд санамсаргүй бөгөөд утгагүй төрлүүд
  (`bool`, `complex` класс, `list` класс, `bytes`, lambda, функц өөрөө) — ихэнх нь төрлийн шалгалтгүй кодыг
  `TypeError`/`ValueError` руу түлхэх гэсэн хайлт. Зааг утга (90/89.99, 3.8/15) зориуд сонгогдоогүй, тестийн
  зорилго нэрнээс нь харагдахгүй; харин алдааны замуудыг (`pytest.raises(ValueError)`) хүнээс илүү олон янзаар хамардаг.

**Pynguin нуугдсан алдааг олсон уу? — ҮГҮЙ.** 26 тест бүгд ногоон: Pynguin-д спецификаци (oracle) байхгүй тул
assertion нь зөвхөн одоогийн зан төлөвийг тэмдэглэдэг — `total_score(10, 45, 10, 10, 30)` гэж дуудсан бол
`assert var == 105` гэж бичээд (спецификацид 100-аас их байж болохгүй) "зөв" гэж үзэх байсан, "буруу" гэж хэлж чадахгүй. Тиймээс Pynguin-ий тестүүд ирээдүйн өөрчлөлтийг барих
regression хамгаалалт өгдөг ч одоо байгаа алдааг илрүүлэх чадваргүй.

---

## Хэсэг B — Hypothesis (шинж чанарт суурилсан тест)

Файл: [tests_hypothesis/test_properties.py](tests_hypothesis/test_properties.py) — **14 шинж чанар, 6 төрөл**.
`tests_hypothesis/conftest.py`-д `derandomize=True` профайл — тогтмол seed тул дахин ажиллуулахад ижил үр дүн гарна.

| # | Тест | Функц | Төрөл |
|---|---|---|---|
| 1 | `test_letter_grade_in_valid_set` | letter_grade | Гаралтын олонлог |
| 2 | `test_letter_grade_error_contract` | letter_grade | Алдааны гэрээ (-1000..1000) |
| 3 | `test_letter_grade_monotone` | letter_grade | Монотон |
| 4 | `test_gpa_range_and_oracle` | gpa | Муж/инвариант + oracle |
| 5 | `test_gpa_metamorphic_permutation_and_duplication` | gpa | Метаморф (холих, давхарлах) |
| 6 | `test_gpa_empty_raises` | gpa | Алдааны гэрээ |
| 7 | `test_scholarship_output_set_and_violation` | scholarship | Гаралтын олонлог |
| 8 | `test_scholarship_monotone` | scholarship | Монотон |
| 9 | `test_scholarship_error_contract` | scholarship | Алдааны гэрээ |
| 10 | `test_total_score_error_contract` (v1) | total_score | Алдааны гэрээ, 5 параметр бүгд -5..60 |
| 11 | `test_total_score_always_0_to_100` (v1) | total_score | Муж/инвариант, 5 параметр бүгд -5..60 |
| 12 | `test_total_score_metamorphic_plus_one` | total_score | Метаморф (exam+1 → нийт+1) |
| 13 | `test_total_score_error_contract_one_field` (v2) | total_score | Алдааны гэрээ, нэг параметр -5..60 |
| 14 | `test_total_score_always_0_to_100_one_field` (v2) | total_score | Муж/инвариант + `target()` |

### Анхны оролдлого (v1) — өргөн муж ч алдаа ОЛДООГҮЙ

Эхлээд `total_score`-ийн 5 параметрийг бүгдийг нь `st.integers(-5, 60)`-аас зэрэг үүсгэсэн (тест 10, 11):
[results/pytest-hypothesis-v1-all-wide.txt](results/pytest-hypothesis-v1-all-wide.txt) → `12 passed`. Шалтгаан: алдааг
илрүүлэхэд "бусад 4 параметр хүчинтэй + `lab` нь 41..50" байх ёстой; 66 утгаас санамсаргүй сонгоход магадлал нь
ойролцоогоор (10/66)·(11/66)³·(31/66) ≈ 0.03% тул 500 жишээнд нэг ч удаа таараагүй — бусад параметрүүдийн аль нэг нь
хүчингүй болж `ValueError` "зөв" шидэгдсээр байсан.

### v2 — нэг удаад нэг параметр өргөн мужаас

`one_field_out_of_spec()` стратеги: 4 параметрийг спецификацийн хүчинтэй мужаас, НЭГИЙГ нь `-5..60`-аас авна.
Мөн 0..100 инвариантын тестэд `target(total)` нэмж, Hypothesis-ийг нийт оноог ихэсгэх тийш чиглүүлсэн.

```bash
pytest tests_hypothesis -q
pytest tests_hypothesis --cov=calc --cov-report=term-missing --cov-branch
```

[results/pytest-hypothesis.txt](results/pytest-hypothesis.txt) — **2 failed, 12 passed**. Hypothesis-ийн shrink хийсэн
ХАМГИЙН ЖИЖИГ сөрөг жишээнүүд:

```
FAILED test_total_score_error_contract_one_field
E           Failed: DID NOT RAISE <class 'ValueError'>
E               vals={'att': 0, 'lab': 41, 'quiz1': 0, 'quiz2': 0, 'exam': 0},

FAILED test_total_score_always_0_to_100_one_field
E       assert 101 <= 100
E           vals={'att': 1, 'lab': 50, 'quiz1': 10, 'quiz2': 10, 'exam': 30},
```

**Алдааны тайлбар.** Спецификаци: лаб 0–40. Харин `calc.py`:

```python
    if lab < 0 or lab > 50:
        raise ValueError("Лаб 0-40 хооронд")
```

Шалгалт `> 40`-ийн оронд `> 50` гэж бичигдсэн (алдааны мессеж нь хүртэл "0-40" гэсээр). Тиймээс:
1. `lab=41` (хамгийн бага хүчингүй утга) `ValueError` өгөх ёстой байтал 41 гэж нийлбэр буцаана — алдааны гэрээ зөрчигдөнө.
2. `lab` 41..50 бусад параметр дээд хязгаартаа байвал нийлбэр 100-аас давна: `1 + 50 + 10 + 10 + 30 = 101` —
   "буцаах утга ҮРГЭЛЖ 0–100" гэсэн баталгаа зөрчигдөнө (хамгийн их нь 10+50+10+10+30 = 110).

`calc.py`-г лабын даалгаврын дагуу засаагүй тул эдгээр 2 тест зориуд УЛААН хэвээр — алдааны нотолгоо.

[results/cov-hypothesis.txt](results/cov-hypothesis.txt):

```
Name      Stmts   Miss Branch BrPart  Cover   Missing
calc.py      39      0     30      0   100%
```

**Line 39/39 = 100%, Branch 30/30 = 100%.**
