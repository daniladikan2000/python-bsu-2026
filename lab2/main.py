import argparse
import sys

from lab2.errors import AppError, DuplicateStudentError, InvalidGradeError, StudentNotFoundError
from lab2.io_utils import export_json, export_markdown, read_csv, write_csv
from lab2.models import Student
from lab2.processing import (
    add_student,
    filter_students,
    group_statistics,
    remove_student,
    sort_students,
    top_n_students,
    update_grades,
)


def _print_student(s: Student) -> None:
    avg = f"{s.average:.2f}" if s.grades else "нет оценок"
    grades = ", ".join(map(str, s.grades)) if s.grades else "—"
    print(f"  [{s.id}] {s.name} | оценки: {grades} | среднее: {avg}")


def _print_students(students: list[Student]) -> None:
    if not students:
        print("  (список пуст)")
        return
    for s in students:
        _print_student(s)


def _input(prompt: str) -> str:
    return input(prompt)


def _read_int(prompt: str) -> int:
    while True:
        try:
            return int(_input(prompt).strip())
        except ValueError:
            print("  ! Введите целое число.")


def _read_grades(prompt: str) -> list[int]:
    while True:
        raw = _input(prompt).strip()
        if not raw:
            return []
        try:
            return [int(x) for x in raw.replace(",", " ").split()]
        except ValueError:
            print("  ! Введите целые числа через пробел.")


def _cmd_load(students: list[Student]) -> str | None:
    path = _input("  Путь к CSV-файлу: ").strip()
    try:
        loaded = read_csv(path)
    except AppError as exc:
        print(f"  ! {exc}")
        return None
    students.clear()
    students.extend(loaded)
    print(f"  ✓ Загружено {len(students)} студент(ов) из «{path}».")
    return path


def _cmd_save(students: list[Student], current_path: str | None) -> str | None:
    default = current_path or "students.csv"
    path = _input(f"  Путь для сохранения [{default}]: ").strip() or default
    try:
        write_csv(students, path)
    except OSError as exc:
        print(f"  ! Ошибка записи: {exc}")
        return current_path
    print(f"  ✓ Сохранено {len(students)} студент(ов) в «{path}».")
    return path


def _cmd_show_all(students: list[Student]) -> None:
    print("-" * 60)
    print(f"  Всего студентов: {len(students)}")
    _print_students(students)
    print("-" * 60)


def _cmd_add(students: list[Student]) -> None:
    sid = _read_int("  ID нового студента: ")
    name = _input("  Имя: ").strip()
    if not name:
        print("  ! Имя не может быть пустым.")
        return
    grades = _read_grades("  Оценки (через пробел, Enter — пропустить): ")
    try:
        add_student(students, Student(id=sid, name=name, grades=grades))
        print(f"  ✓ Студент «{name}» (id={sid}) добавлен.")
    except (DuplicateStudentError, InvalidGradeError) as exc:
        print(f"  ! {exc}")


def _cmd_delete(students: list[Student]) -> None:
    sid = _read_int("  ID студента для удаления: ")
    try:
        removed = remove_student(students, sid)
        print(f"  ✓ Студент «{removed.name}» (id={sid}) удалён.")
    except StudentNotFoundError as exc:
        print(f"  ! {exc}")


def _cmd_update_grades(students: list[Student]) -> None:
    sid = _read_int("  ID студента: ")
    grades = _read_grades("  Новые оценки: ")
    try:
        s = update_grades(students, sid, grades)
        print(f"  ✓ Оценки студента «{s.name}» обновлены.")
    except (StudentNotFoundError, InvalidGradeError) as exc:
        print(f"  ! {exc}")


def _cmd_sort(students: list[Student]) -> None:
    print("  Ключ сортировки: [1] среднее [2] имя [3] id")
    choice = _input("  Выбор (1-3): ").strip()
    key = {"1": "avg", "2": "name", "3": "id"}.get(choice, "avg")
    reverse = _input("  По убыванию? (д/н) [н]: ").strip().lower() in ("д", "y", "yes", "да")
    _print_students(sort_students(students, key=key, reverse=reverse))


def _cmd_filter(students: list[Student]) -> None:
    min_raw = _input("  Минимальное среднее (Enter — любое): ").strip()
    max_raw = _input("  Максимальное среднее (Enter — любое): ").strip()
    name = _input("  Поиск по имени (Enter — любое): ").strip()

    try:
        min_val = float(min_raw) if min_raw else None
        max_val = float(max_raw) if max_raw else None
    except ValueError:
        print("  ! Введите корректное число.")
        return

    result = filter_students(students, min_avg=min_val, max_avg=max_val, name_contains=name or None)
    print(f"  Найдено: {len(result)}")
    _print_students(result)


def _cmd_statistics(students: list[Student]) -> None:
    s = group_statistics(students)
    print("-" * 60)
    print(f"  Студентов в группе : {int(s['count'])}")
    print(f"  Среднее по группе  : {s['avg']:.2f}")
    print(f"  Минимум            : {s['min']:.2f}")
    print(f"  Максимум           : {s['max']:.2f}")
    print(f"  Медиана            : {s['median']:.2f}")
    print(f"  Стандартное откл.  : {s['stdev']:.2f}")
    print(f"  Мода оценок        : {s['mode']:.2f}" if s.get("mode") is not None else "  Мода оценок        : —")
    dist = s.get("distribution")
    if isinstance(dist, dict) and any(dist.values()):
        print("  Распределение оценок:")
        for interval, count in dist.items():
            print(f"    [{interval:>6}]: {count} шт.")
    print("-" * 60)


def _cmd_top_n(students: list[Student]) -> None:
    n = _read_int("  Сколько лучших студентов показать? ")
    print(f"  ТОП-{n} студентов по среднему баллу:")
    _print_students(top_n_students(students, n))


def _cmd_export_json(students: list[Student]) -> None:
    path = _input("  Путь для экспорта в JSON [students.json]: ").strip() or "students.json"
    try:
        export_json(students, path)
        print(f"  ✓ Экспортировано {len(students)} студент(ов) в «{path}».")
    except OSError as exc:
        print(f"  ! Ошибка экспорта: {exc}")


def _cmd_export_markdown(students: list[Student]) -> None:
    path = _input("  Путь для экспорта в Markdown [students.md]: ").strip() or "students.md"
    try:
        export_markdown(students, path)
        print(f"  ✓ Экспортировано {len(students)} студент(ов) в «{path}».")
    except OSError as exc:
        print(f"  ! Ошибка экспорта: {exc}")


_MENU = """
========== Управление студентами ==========
  1. Загрузить из CSV
  2. Сохранить в CSV
  3. Показать всех студентов
  4. Добавить студента
  5. Удалить студента по id
  6. Обновить оценки студента
  7. Сортировка
  8. Фильтрация
  9. Статистика по группе
  10. ТОП-N студентов
  11. Экспорт в JSON
  12. Экспорт в Markdown
  0. Выход
==========================================="""


def run(initial_path: str | None = None) -> None:
    students: list[Student] = []
    current_path = initial_path

    if initial_path:
        try:
            students = read_csv(initial_path)
            print(f"Загружено {len(students)} студент(ов) из «{initial_path}».")
        except AppError as exc:
            print(f"Не удалось загрузить файл: {exc}")

    commands = {
        "1": lambda: _cmd_load(students),
        "2": lambda: _cmd_save(students, current_path),
        "3": lambda: _cmd_show_all(students),
        "4": lambda: _cmd_add(students),
        "5": lambda: _cmd_delete(students),
        "6": lambda: _cmd_update_grades(students),
        "7": lambda: _cmd_sort(students),
        "8": lambda: _cmd_filter(students),
        "9": lambda: _cmd_statistics(students),
        "10": lambda: _cmd_top_n(students),
        "11": lambda: _cmd_export_json(students),
        "12": lambda: _cmd_export_markdown(students),
    }

    while True:
        print(_MENU)
        choice = _input("Выбор: ").strip()

        if choice == "0":
            print("До свидания!")
            break
        if choice in commands:
            res = commands[choice]()
            if choice in ("1", "2") and res:
                current_path = res
        else:
            print("  ! Неизвестная команда. Введите число от 0 до 12.")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m lab2")
    parser.add_argument("file", nargs="?", default=None)
    parser.add_argument("-f", "--file", dest="csv_file", default=None)
    parser.add_argument("-i", "--interactive", action="store_true")
    parser.add_argument("--show-all", action="store_true")
    parser.add_argument("--sort", choices=["avg", "name", "id"])
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--filter-min", type=float)
    parser.add_argument("--filter-max", type=float)
    parser.add_argument("--filter-name", type=str)
    parser.add_argument("--stats", action="store_true")
    parser.add_argument("--top", type=int)
    parser.add_argument("--export-csv", type=str)
    parser.add_argument("--export-json", type=str)
    parser.add_argument("--export-md", type=str)

    args = parser.parse_args(argv)
    csv_path = args.csv_file or args.file
    students: list[Student] = []

    if csv_path:
        try:
            students = read_csv(csv_path)
        except AppError as exc:
            print(f"Ошибка загрузки «{csv_path}»: {exc}", file=sys.stderr)
            sys.exit(1)

    has_action = any([
        args.show_all, args.sort, args.filter_min is not None,
        args.filter_max is not None, args.filter_name, args.stats,
        args.top is not None, args.export_csv, args.export_json, args.export_md
    ])

    if not has_action or args.interactive:
        run(initial_path=csv_path)
        return

    processed = filter_students(
        students, min_avg=args.filter_min, max_avg=args.filter_max, name_contains=args.filter_name
    )

    if args.sort:
        processed = sort_students(processed, key=args.sort, reverse=args.reverse)

    if args.top is not None:
        processed = top_n_students(processed, args.top)

    if args.show_all or args.sort or args.top is not None or args.filter_min or args.filter_max or args.filter_name:
        _print_students(processed)

    if args.stats:
        _cmd_statistics(processed)

    if args.export_csv:
        write_csv(processed, args.export_csv)
        print(f"Сохранено в CSV: {args.export_csv}")

    if args.export_json:
        export_json(processed, args.export_json)
        print(f"Экспортировано в JSON: {args.export_json}")

    if args.export_md:
        export_markdown(processed, args.export_md)
        print(f"Экспортировано в Markdown: {args.export_md}")


if __name__ == "__main__":
    main()
