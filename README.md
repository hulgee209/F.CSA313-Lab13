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
