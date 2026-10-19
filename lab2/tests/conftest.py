from pathlib import Path
import pytest
from lab2.models import Student


@pytest.fixture()
def student_ivan() -> Student:
    return Student(id=1, name="Иванов Иван", grades=[65, 70, 80])


@pytest.fixture()
def student_anna() -> Student:
    return Student(id=2, name="Петрова Анна", grades=[92, 88, 95])


@pytest.fixture()
def student_oleg() -> Student:
    return Student(id=3, name="Сидоров Олег", grades=[])


@pytest.fixture()
def sample_students(student_ivan, student_anna, student_oleg) -> list[Student]:
    return [student_ivan, student_anna, student_oleg]


@pytest.fixture()
def csv_path(tmp_path: Path) -> Path:
    p = tmp_path / "students.csv"
    p.write_text(
        "id,name,grade0,grade1,grade2\n"
        "1,Иванов Иван,65,70,80\n"
        "2,Петрова Анна,92,88,95\n"
        "3,Сидоров Олег,,,\n",
        encoding="utf-8",
    )
    return p


@pytest.fixture()
def empty_csv_path(tmp_path: Path) -> Path:
    p = tmp_path / "empty.csv"
    p.write_text("id,name\n", encoding="utf-8")
    return p


@pytest.fixture()
def output_csv_path(tmp_path: Path) -> Path:
    return tmp_path / "output.csv"
