import csv
import json
from pathlib import Path
from collections.abc import Sequence

from lab2.errors import CSVFormatError, FileNotFoundAppError, InvalidGradeError
from lab2.models import Student, MIN_GRADE, MAX_GRADE


def _parse_grade(raw: str) -> int | None:
    raw = raw.strip()
    if not raw:
        return None
    try:
        val = int(raw)
    except ValueError:
        raise InvalidGradeError(raw)
    if not (MIN_GRADE <= val <= MAX_GRADE):
        raise InvalidGradeError(val)
    return val


def read_csv(path: str | Path) -> list[Student]:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundAppError(str(file_path))

    with file_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise CSVFormatError("Файл пуст или не содержит заголовков.")

        headers = [h.strip() for h in reader.fieldnames]
        missing = {"id", "name"} - set(headers)
        if missing:
            raise CSVFormatError(f"Отсутствуют обязательные колонки: {', '.join(sorted(missing))}.")

        grade_cols = [h for h in headers if h not in ("id", "name")]
        students = []

        for lineno, row in enumerate(reader, start=2):
            row = {k.strip(): v for k, v in row.items()}
            try:
                sid = int(row["id"])
            except (ValueError, KeyError):
                raise CSVFormatError(f"Строка {lineno}: некорректный id={row.get('id')!r}.")

            name = row.get("name", "").strip()
            if not name:
                raise CSVFormatError(f"Строка {lineno}: пустое поле 'name'.")

            grades = []
            for col in grade_cols:
                g = _parse_grade(row.get(col, ""))
                if g is not None:
                    grades.append(g)

            students.append(Student(id=sid, name=name, grades=grades))

    return students


def write_csv(students: Sequence[Student], path: str | Path) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    max_grades = max((len(s.grades) for s in students), default=0)
    fieldnames = ["id", "name"] + [f"grade{i}" for i in range(max_grades)]

    with file_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for s in students:
            row: dict[str, object] = {"id": s.id, "name": s.name}
            for i, g in enumerate(s.grades):
                row[f"grade{i}"] = g
            writer.writerow(row)


def export_json(students: Sequence[Student], path: str | Path) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    data = [
        {
            "id": s.id,
            "name": s.name,
            "grades": list(s.grades),
            "average": round(s.average, 2),
        }
        for s in students
    ]
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def export_markdown(students: Sequence[Student], path: str | Path) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Список студентов",
        "",
        "| ID | Имя | Оценки | Средний балл |",
        "|:---:|:---|:---|:---:|",
    ]
    for s in students:
        grades_str = ", ".join(map(str, s.grades)) if s.grades else "—"
        avg_str = f"{s.average:.2f}" if s.grades else "0.00"
        lines.append(f"| {s.id} | {s.name} | {grades_str} | {avg_str} |")
    lines.append("")

    with file_path.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))
