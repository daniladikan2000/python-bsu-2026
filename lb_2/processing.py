import statistics
from collections.abc import Sequence

from lb_2.errors import DuplicateStudentError, StudentNotFoundError
from lb_2.models import Student


def add_student(students: list[Student], student: Student) -> None:
    if any(s.id == student.id for s in students):
        raise DuplicateStudentError(student.id)
    students.append(student)


def remove_student(students: list[Student], student_id: int) -> Student:
    for i, s in enumerate(students):
        if s.id == student_id:
            return students.pop(i)
    raise StudentNotFoundError(student_id)


def get_student(students: Sequence[Student], student_id: int) -> Student:
    for s in students:
        if s.id == student_id:
            return s
    raise StudentNotFoundError(student_id)


def update_grades(students: list[Student], student_id: int, grades: list[int]) -> Student:
    student = get_student(students, student_id)
    student.set_grades(grades)
    return student


def sort_students(students: Sequence[Student], key: str = "avg", reverse: bool = False) -> list[Student]:
    keys = {
        "avg": lambda s: s.average,
        "name": lambda s: s.name.lower(),
        "id": lambda s: s.id,
    }
    if key not in keys:
        raise ValueError(f"Недопустимый ключ сортировки: {key}")
    return sorted(students, key=keys[key], reverse=reverse)


def filter_students(
    students: Sequence[Student],
    min_avg: float | None = None,
    max_avg: float | None = None,
    name_contains: str | None = None,
) -> list[Student]:
    res = list(students)
    if min_avg is not None:
        res = [s for s in res if s.average >= min_avg]
    if max_avg is not None:
        res = [s for s in res if s.average <= max_avg]
    if name_contains:
        res = [s for s in res if name_contains.lower() in s.name.lower()]
    return res


def group_statistics(students: Sequence[Student]) -> dict[str, object]:
    averages = [s.average for s in students]
    all_grades = [g for s in students for g in s.grades]

    distribution = {
        "0-49": sum(1 for g in all_grades if 0 <= g < 50),
        "50-69": sum(1 for g in all_grades if 50 <= g < 70),
        "70-84": sum(1 for g in all_grades if 70 <= g < 85),
        "85-100": sum(1 for g in all_grades if 85 <= g <= 100),
    }

    if not averages:
        return {
            "count": 0,
            "avg": 0.0,
            "min": 0.0,
            "max": 0.0,
            "median": 0.0,
            "stdev": 0.0,
            "mode": None,
            "distribution": distribution,
        }

    modes = statistics.multimode(all_grades) if all_grades else []
    return {
        "count": float(len(averages)),
        "avg": round(sum(averages) / len(averages), 2),
        "min": round(min(averages), 2),
        "max": round(max(averages), 2),
        "median": round(statistics.median(averages), 2),
        "stdev": round(statistics.stdev(averages) if len(averages) > 1 else 0.0, 2),
        "mode": round(float(modes[0]), 2) if modes else None,
        "distribution": distribution,
    }


def top_n_students(students: Sequence[Student], n: int) -> list[Student]:
    if n <= 0:
        return []
    return sort_students(students, key="avg", reverse=True)[:n]
