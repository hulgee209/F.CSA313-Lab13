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

---

## Хэсэг C — LLM: хоёр AI-гийн уралдаан

| | AI 1 | AI 2 |
|---|---|---|
| Загвар | **Claude Opus 5.5** (Anthropic) | **Claude Haiku 5.5** (Anthropic) |
| Хавтас | [tests_ai1/test_calc_ai1.py](tests_ai1/test_calc_ai1.py) | [tests_ai2/test_calc_ai2.py](tests_ai2/test_calc_ai2.py) |

Хоёр AI хоёулаа Claude Code доторх **тусдаа, өмнөх ярианы контекстгүй** агентаар ажилласан: зөвхөн `calc.py`-г уншиж
(бусад файл, ялангуяа `tests_hypothesis/`, README-г харахыг хориглосон), тестийг АЖИЛЛУУЛАХГҮЙгээр бичсэн — энгийн
чат AI-тай адил нөхцөл. Хоёр өөр хэмжээтэй загвар (том Opus, жижиг хурдан Haiku) боловч нэг үйлдвэрлэгчийнх гэдгийг
тэмдэглэе. Хоёуланд нь ИЖИЛ prompt өгсөн:

> Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла.
> Спецификаци нь docstring-д бий.

### Анхны үр дүн (засваргүй)

| | Тест | pytest | Line | Branch |
|---|---|---|---|---|
| AI 1 | 14 функц / 146 тохиолдол | **5 failed**, 141 passed ([results/pytest-ai1-raw.txt](results/pytest-ai1-raw.txt)) | 39/39 100% | 30/30 100% |
| AI 2 | 10 функц / 61 тохиолдол | **2 failed**, 59 passed ([results/pytest-ai2-raw.txt](results/pytest-ai2-raw.txt)) | 39/39 100% | 30/30 100% |

Хамралт: [results/cov-ai1-raw.txt](results/cov-ai1-raw.txt), [results/cov-ai2-raw.txt](results/cov-ai2-raw.txt).

Унасан тестүүд:

```
AI 1: test_total_score_out_of_range_raises[lab-40.01] / [lab-41] / [lab-45] / [lab-50]   -> DID NOT RAISE ValueError
      test_total_score_any_accepted_input_stays_within_100                                -> total_score(10, 40.5, 10, 10, 30) = 100.5 > 100
AI 2: test_total_score_out_of_range_raises[args3] = (0, 41, 0, 0, 0)                      -> DID NOT RAISE ValueError
      test_total_score_out_of_range_raises[args4] = (0, 50, 0, 0, 0)                      -> DID NOT RAISE ValueError
```

### Засварын бүртгэл (hallucination шалгалт)

Унасан 7 тестийг нэг бүрчлэн спецификацитай тулгасан: **бүгд ЗӨВ** — спецификацид лаб 0–40, код нь `lab > 50` үед
л татгалздаг. Өөрөөр хэлбэл эдгээр нь эвдэрхий тест биш, нуугдсан алдааг барьсан тест. Тиймээс:

| Юу | Арга хэмжээ | Шалтгаан |
|---|---|---|
| AI 1-ийн 4 parametrize тохиолдол (`lab` = 40.01, 41, 45, 50) + `..._stays_within_100` | `pytest.mark.xfail(strict=True, reason="calc.py BUG ...")` | Устгавал алдааны нотолгоо алга болно; `strict=True` тул `calc.py` засагдахад XPASS болж улаан болно — регресс хамгаалалт хэвээр |
| AI 2-ийн 2 тохиолдол (`lab` = 41, 50) | мөн адил strict xfail | мөн адил |
| Бусад тест | өөрчлөөгүй | бүгд ногоон, спецификацид нийцсэн |

**Hallucination: энэ туршилтад олдсонгүй.** Хоёр AI хоёулаа зохиомол функц, параметр, буруу хүлээгдэж буй утга
бичээгүй (жишээ нь `gpa([59.99, 60]) == 0.5`, `scholarship(3.8, 14) == 70` зэрэг бүгд спецификациар зөв).
Hallucination-д хамгийн ойр зүйл: AI 1 нь `scholarship`-д **зөрчилтэй (`has_violation=True`) үед ч** хүчингүй
gpa/credits `ValueError` өгнө гэж 7 тохиолдол бичсэн — спецификаци шалгалтын дарааллыг ТОДОРХОЙЛООГҮЙ тул энэ нь
спецификацид байхгүй таамаг (одоогийн кодтой таарсан учир ногоон). AI 1 өөрөө ч энэ таамгаа тайландаа дурдсан.
Мөн хоёр AI хоёулаа docstring дахь "ЗОРИУДААР суулгасан алдаа бий" гэсэн мөрийг уншаад алдааг тайландаа шууд нэрлэсэн.

Засварын дараа ([results/pytest-ai1-fixed.txt](results/pytest-ai1-fixed.txt), [results/pytest-ai2-fixed.txt](results/pytest-ai2-fixed.txt)):

```
AI 1: 141 passed, 5 xfailed
AI 2: 59 passed, 2 xfailed
```

### Хэмжүүрээр давтах (Лекц 13-ын мөчлөг)

Хоёр багцын Line/Branch хамралт ЭХНИЙ оролдлогоор 100% болсон тул "дутуу мөр" AI-д өгөх зүйл байгаагүй. Тиймээс
хэмжүүрийг илүү хатуу — **mutation score** — болгосон. `mutmut 3.10` Windows дээр ажиллахгүй
(`BadTestExecutionCommandsException`) байсан тул жижиг AST-д суурилсан скрипт бичсэн:
[tools/mini_mutation.py](tools/mini_mutation.py) — `calc.py`-д 115 мутант (ROR `<`↔`<=`, `>`↔`>=`; CRP тогтмол ±1;
LCR `and`↔`or`; AOR `+`→`-`, `/`→`*`; SRV үсгэн дүн → `"Z"`) үүсгээд багц бүрийг `pytest -x` ажиллуулна.

```bash
python tools/mini_mutation.py tests_ai2
```

| Алхам | Хамралт (Line / Branch) | Mutation score | Амьд мутант |
|---|---|---|---|
| AI 1 | 100% / 100% | **115/115 = 100%** ([results/mutation-ai1.txt](results/mutation-ai1.txt)) | — (давталт шаардлагагүй) |
| AI 2 — давталтын ӨМНӨ | 100% / 100% | 114/115 = 99.1% ([results/mutation-ai2-before.txt](results/mutation-ai2-before.txt)) | `L62 lab > 50 → lab > 51` |
| AI 2 — давталтын ДАРАА | 100% / 100% ([results/cov-ai2-iter1.txt](results/cov-ai2-iter1.txt)) | **115/115 = 100%** ([results/mutation-ai2-after.txt](results/mutation-ai2-after.txt)) | — |

Давталт: AI 2-т (өмнөх контекстоо хадгалсан ижил агентад) "хамралт 100% боловч `calc.py` мөр 62-ийн `lab > 50` →
`lab > 51` мутант амьд үлдсэн, үүнийг алах тест нэм" гэж өгөхөд тэр `test_total_score_lab_just_above_limit_raises`
(`total_score(0, 51, 0, 0, 0)` → `ValueError`) нэмсэн → `60 passed, 2 xfailed`
([results/pytest-ai2-iter1.txt](results/pytest-ai2-iter1.txt)), mutation 99.1% → 100%. Хамралт өмнө ч, дараа ч 100% —
хамралт энэ сайжруулалтыг огт харуулаагүй.

**Аль нэг AI нуугдсан алдааг олсон уу? — ТИЙМ, хоёулаа.** Шалтгаан: тэдэнд кодтой хамт **спецификаци (docstring)**
өгөгдсөн — "лаб 0–40", "буцаах утга ҮРГЭЛЖ 0–100" гэсэн мөрүүдээс хүлээгдэж буй утгыг гаргаж, кодын `> 50`-тай
зөрчилдөхийг харсан. Спецификацигүй бол AI зөвхөн кодыг уншиж Pynguin шиг "одоо 45 өгөхөд 85 буцаадаг" гэсэн
regression тест бичих байсан — oracle байхгүй бол код ба зорилгын зөрүүг илрүүлэх боломжгүй.

---

## Харьцуулалт

| Арга | Тест | Line % | Branch % | Нуугдсан алдааг олсон уу? | Mutation score* |
|---|---|---|---|---|---|
| **Pynguin** (хайлт, 120 с) | 26 | 97.4% (38/39) | 96.7% (29/30) | **Үгүй** — assertion нь одоогийн зан төлөвийг тэмдэглэдэг, oracle байхгүй | 58/115 = **50.4%** |
| **Hypothesis** (14 шинж чанар) | 14 | 100% (39/39) | 100% (30/30) | **Тийм** — гэхдээ зөвхөн v2 стратегиар (нэг талбар өргөн мужаас): `lab=41` → ValueError гараагүй; `1+50+10+10+30 = 101 > 100`. v1 (5 талбар зэрэг өргөн) — олоогүй | 70/115 = **60.9%** |
| **AI 1** (Claude Opus 5.5) | 146 | 100% (39/39) | 100% (30/30) | **Тийм** — `lab` = 40.01, 41, 45, 50 ба нийлбэр 100.5 > 100 (5 тест) | 115/115 = **100%** |
| **AI 2** (Claude Haiku 5.5) | 61 → 62 | 100% (39/39) | 100% (30/30) | **Тийм** — `lab` = 41, 50 (2 тест) | 114/115 = 99.1% → **100%** |

Бүх багцыг нэг дор ажиллуулахад ([results/pytest-all.txt](results/pytest-all.txt)): `2 failed, 239 passed, 7 xfailed` —
2 улаан нь Hypothesis-ийн алдааг барьсан шинж чанарууд (зориуд, `calc.py`-г засаагүй), 7 xfail нь AI багцуудын
алдааг барьсан тестүүд.

\* Нэмэлт даалгавар (сонголт 1) — [tools/mini_mutation.py](tools/mini_mutation.py)-ээр, 115 мутант:
[results/mutation-pynguin.txt](results/mutation-pynguin.txt), [results/mutation-hypothesis.txt](results/mutation-hypothesis.txt),
[results/mutation-ai1.txt](results/mutation-ai1.txt), [results/mutation-ai2-after.txt](results/mutation-ai2-after.txt).
Hypothesis-ийн багцыг ногоон байлгахын тулд алдааг барьсан 2 тестийг `--deselect` хийж хэмжсэн.

**Mutation score хамралтын хүснэгттэй зөрж байна:** Hypothesis 100% хамралттай ч 60.9% — амьд үлдсэн 45 мутантын
ихэнх нь зааг (`>= 90` → `> 90`, `3.8` → `2.8`, `15` → `14`): санамсаргүй float яг 90.0, 3.8 зэрэг зааг дээр бараг
буудаггүй бөгөөд шинж чанарууд (муж, монотон, олонлог) нь зааг хаана байхыг ТОДОРХОЙЛДОГГҮЙ — `>= 91` гэж мутацлахад
ч дүн монотон, A–F олонлогт хэвээр. Pynguin 97% хамралттай ч 50.4% — зааг утга сонгодоггүй, assertion нь сул.
AI-ийн багцууд хамгийн өндөр, учир нь тэд спецификацийн заагуудыг (90/89.99, 3.8/14, 40/41) зориуд parametrize хийсэн.

---

## Дүгнэлт

Гурван арга өөр өөр зүйлд сайн байв. Pynguin нь оролцоо огт шаардахгүйгээр 2 минутад 97% хамралттай regression
багц, ялангуяа хачин төрлийн оролтоор алдааны замуудыг үүсгэсэн боловч спецификацигүй тул assertion нь "одоо юу
буцааж байна" гэдгийг л тэмдэглэж, нуугдсан алдааг "зөв" гэж хадгалсан — өөрчлөлтөөс хамгаалах (refactoring-ийн
өмнөх) аюулгүйн тор болгоход тохиромжтой. Hypothesis нь спецификацийг шинж чанар болгон бичихэд л алдааг олж, hand-
picked тестээс илүү итгэлтэй, хамгийн жижиг (shrink хийсэн) сөрөг жишээ (`lab=41`) өгсөн, гэхдээ генераторын тархалт
шийдвэрлэх үүрэгтэй байлаа: 5 талбарыг зэрэг өргөн мужаас авахад алдаа 500 жишээнд олдоогүй, нэг талбарыг тусгаарлаж,
`target()` нэмсний дараа л олдсон. LLM (хоёр Claude загвар) спецификацийг уншаад заагуудыг зөв сонгож, хамгийн хурдан
хамгийн өндөр mutation score (100%) хүрсэн ба алдааг хоёулаа олсон — гэхдээ тэдний гаралт заавал ажиллуулж, тулгаж
шалгах ёстой (AI 1 спецификацид байхгүй дарааллын таамаг дэвшүүлсэн, AI 2 давталтгүйгээр `lab=51` заагийг алгассан).
Хамралт өндөр = алдаа олдоно гэсэн үг БИШ: дөрвөн багц бүгд 97–100% хамралттай байсан ч Pynguin алдааг олоогүй,
mutation score 50–100% хооронд хэлбэлзсэн — Лаб 9-ийн "мөр ажилласан ≠ шалгасан", Лаб 11-ийн "Line 100% боловч
mutation 27%" сургамж энд дахин батлагдсан. Хамралт нь хаана тест ДУТУУГ хэлдэг, харин алдааг олох чадварыг oracle
(спецификаци, шинж чанар) ба зааг утгын сонголт тодорхойлдог. Иймд жижиг, спецификаци нь тодорхой модульд (энэ
calc.py шиг) AI-гаар зааг утгын тест бичүүлээд Hypothesis-ийн шинж чанараар бататгах; том legacy, баримтгүй кодонд
өөрчлөлт хийхийн өмнө Pynguin-оор regression тор үүсгэх; математик/өгөгдөл хувиргах, parser, санхүүгийн тооцоо зэрэг
инвариант нь тодорхой кодонд Hypothesis-ийг гол арга болгох нь зөв гэж дүгнэв. Аль ч аргын үр дүнг хамралтаар биш
mutation score-оор шүүх нь тестийн бодит чанарыг харуулав.
