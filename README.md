# Лабораторная работа № 2 — Управление списком студентов (CSV)

Консольное приложение на Python для управления списком студентов и их оценками.
Данные хранятся в формате **CSV**. Также поддерживается экспорт в **JSON** и **Markdown**.

---

## Структура проекта

```
python-bsu-2026/
├── lb_2/
│   ├── __init__.py        # маркер пакета
│   ├── __main__.py        # точка входа: python -m lb_2
│   ├── models.py          # класс Student с валидацией оценок
│   ├── errors.py          # пользовательские исключения (AppError и др.)
│   ├── io_utils.py        # чтение/запись CSV, экспорт в JSON и Markdown
│   ├── processing.py      # CRUD, сортировка, фильтрация, статистика, ТОП-N
│   ├── main.py            # интерактивное консольное меню и CLI-флаги
│   └── data/
│       └── students.csv   # демонстрационный CSV-файл
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # фикстуры pytest
│   ├── test_models.py     # тесты Student
│   ├── test_io_utils.py   # тесты CSV, JSON, Markdown
│   ├── test_processing.py # тесты логики обработки
│   └── test_main.py       # тесты CLI
├── .github/workflows/
│   └── ci.yml             # GitHub Actions CI
├── pytest.ini             # настройки pytest
├── requirements.txt       # зависимости (pytest)
├── README.md              # инструкции по запуску
└── REPORT.md              # отчёт и ответы на вопросы к защите
```

---

## Формат CSV

Обязательные колонки: `id`, `name`. Далее следуют колонки с оценками (`grade0`, `grade1`, ...).
Оценки — целые числа от 0 до 100. Пустые ячейки пропускаются. Кодировка — UTF-8.

Пример (`lb_2/data/students.csv`):
```csv
id,name,grade0,grade1,grade2
1,Иванов Иван,65,70,80
2,Петрова Анна,92,88,95
3,Сидоров Олег,100,90,85
4,Захарова Юлия,80,75,60
5,Козлов Андрей,50,55,
```

---

## Запуск приложения

### 1. Интерактивный режим

```bash
# Запуск с предзагрузкой CSV
python3 -m lb_2 lb_2/data/students.csv

# Запуск с пустым списком
python3 -m lb_2
```

Пункты меню:
1. Загрузить из CSV
2. Сохранить в CSV
3. Показать всех студентов
4. Добавить студента
5. Удалить студента по id
6. Обновить оценки студента
7. Сортировка (по среднему, имени или id)
8. Фильтрация (по среднему баллу и имени)
9. Статистика по группе (среднее, мин, макс, медиана, стд. откл., мода, распределение)
10. ТОП-N студентов
11. Экспорт в JSON
12. Экспорт в Markdown
0. Выход

### 2. Пакетный режим (флаги командной строки)

```bash
# Статистика группы
python3 -m lb_2 -f lb_2/data/students.csv --stats

# ТОП-3 студента
python3 -m lb_2 -f lb_2/data/students.csv --top 3

# Сортировка по имени
python3 -m lb_2 -f lb_2/data/students.csv --sort name

# Фильтрация со средним >= 80
python3 -m lb_2 -f lb_2/data/students.csv --filter-min 80

# Экспорт в JSON и Markdown
python3 -m lb_2 -f lb_2/data/students.csv --export-json out.json --export-md out.md
```

---

## Запуск тестов

```bash
# Установка pytest
pip install -r requirements.txt

# Запуск тестов (113 тестов)
pytest tests/ -v
```
