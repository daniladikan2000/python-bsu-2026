# Лабораторная работа № 4 — виртуальная машина Python

Основная реализация находится в `vm.py`. Тесты и вспомогательные модули — в `vm_project/`.

## Требования

- Python 3.14.7
- `pytest`
- `tectonic` для пересборки отчёта

В корне репозитория подготовлено окружение `.venv` с Python 3.14.7. Из корня репозитория запустить простой тест можно так:

```bash
PYTHONPATH=lab4 .venv/bin/python -m pytest 'lab4/vm_project/test_public.py::test_all_cases[simple]' -vvv
```

Полный публичный набор:

```bash
PYTHONPATH=lab4 .venv/bin/python -m pytest lab4/vm_project/test_public.py -q --tb=no
```

В [`vm_fix_case_demo.ipynb`](vm_fix_case_demo.ipynb) показан итерационный цикл разработки на примере кейса `test32`: запуск падающего кейса, разбор байткода, добавление обработчика `UNPACK_SEQUENCE` в `Frame` и повторный запуск с совпадением вывода с эталонным Python. Ноутбук добавляет обработчик в класс во время выполнения и не изменяет `vm.py`.

## Сборка PDF-отчёта

```bash
cd lab4
tectonic report.tex
```
