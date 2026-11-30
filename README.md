# python-bsu-2026

Учебный репозиторий по дисциплине «Основы программирования на Python» (БГУ, 2026).  
**Студент:** Дикан Данила  

---

## Лабораторные работы

- **[Лабораторная работа № 2](lab2/README.md)**: Консольное приложение для управления списком студентов и их оценок (CSV).
  - Инструкция по запуску: [lab2/README.md](lab2/README.md)
  - Отчёт (PDF): [lab2/REPORT.pdf](lab2/REPORT.pdf)
  - Отчёт (Markdown): [lab2/REPORT.md](lab2/REPORT.md)
  - Автотесты: [lab2/tests/](lab2/tests/)

- **[Лабораторная работа № 3](lab3/README.md)**: Анализ набора данных German Credit Data (EDA, визуализация, SQLite).
  - Инструкция по запуску: [lab3/README.md](lab3/README.md)
  - Отчёт (PDF): [lab3/report/main.pdf](lab3/report/main.pdf)
  - Отчёт (LaTeX): [lab3/report/main.tex](lab3/report/main.tex)
  - База данных SQLite: [lab3/german_credit.db](lab3/german_credit.db)

---

## Общие инструкции

### Установка зависимостей

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Запуск всех тестов

```bash
pytest -v
```
