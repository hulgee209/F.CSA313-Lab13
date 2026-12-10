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
