import csv
import json
from pathlib import Path
import pytest

from lab2.errors import CSVFormatError, FileNotFoundAppError, InvalidGradeError
from lab2.io_utils import export_json, export_markdown, read_csv, write_csv
from lab2.models import Student


class TestReadCsvValid:
    def test_basic_load(self, csv_path: Path):
        students = read_csv(csv_path)
        assert len(students) == 3

    def test_student_ids(self, csv_path: Path):
        students = read_csv(csv_path)
        assert [s.id for s in students] == [1, 2, 3]

    def test_student_names(self, csv_path: Path):
        students = read_csv(csv_path)
        assert students[0].name == "Иванов Иван"
        assert students[1].name == "Петрова Анна"

    def test_grades_parsed(self, csv_path: Path):
        students = read_csv(csv_path)
        assert students[0].grades == [65, 70, 80]
        assert students[1].grades == [92, 88, 95]

    def test_empty_grade_cells_skipped(self, csv_path: Path):
        students = read_csv(csv_path)
        assert students[2].grades == []

    def test_empty_csv_returns_empty_list(self, empty_csv_path: Path):
        students = read_csv(empty_csv_path)
        assert students == []

    def test_no_grade_columns(self, tmp_path: Path):
        p = tmp_path / "minimal.csv"
        p.write_text("id,name\n1,Alice\n", encoding="utf-8")
        students = read_csv(p)
        assert len(students) == 1
        assert students[0].grades == []

    def test_string_path(self, csv_path: Path):
        students = read_csv(str(csv_path))
        assert len(students) == 3


class TestReadCsvErrors:
    def test_file_not_found(self, tmp_path: Path):
        with pytest.raises(FileNotFoundAppError):
            read_csv(tmp_path / "nonexistent.csv")

    def test_missing_id_column(self, tmp_path: Path):
        p = tmp_path / "bad.csv"
        p.write_text("name,grade0\nAlice,50\n", encoding="utf-8")
        with pytest.raises(CSVFormatError, match="id"):
            read_csv(p)

    def test_missing_name_column(self, tmp_path: Path):
        p = tmp_path / "bad.csv"
        p.write_text("id,grade0\n1,50\n", encoding="utf-8")
        with pytest.raises(CSVFormatError, match="name"):
            read_csv(p)

    def test_invalid_id(self, tmp_path: Path):
        p = tmp_path / "bad.csv"
        p.write_text("id,name\nabc,Alice\n", encoding="utf-8")
        with pytest.raises(CSVFormatError, match="id"):
            read_csv(p)

    def test_invalid_grade_value(self, tmp_path: Path):
        p = tmp_path / "bad.csv"
        p.write_text("id,name,grade0\n1,Alice,abc\n", encoding="utf-8")
        with pytest.raises(InvalidGradeError):
            read_csv(p)

    def test_out_of_range_grade(self, tmp_path: Path):
        p = tmp_path / "bad.csv"
        p.write_text("id,name,grade0\n1,Alice,150\n", encoding="utf-8")
        with pytest.raises(InvalidGradeError):
            read_csv(p)

    def test_empty_name(self, tmp_path: Path):
        p = tmp_path / "bad.csv"
        p.write_text("id,name\n1,\n", encoding="utf-8")
        with pytest.raises(CSVFormatError, match="name"):
            read_csv(p)


class TestWriteCsv:
    def test_creates_file(self, output_csv_path: Path, sample_students):
        write_csv(sample_students, output_csv_path)
        assert output_csv_path.exists()

    def test_header_contains_required_columns(self, output_csv_path: Path, sample_students):
        write_csv(sample_students, output_csv_path)
        with output_csv_path.open(encoding="utf-8") as fh:
            header = next(csv.reader(fh))
        assert "id" in header
        assert "name" in header

    def test_row_count_matches(self, output_csv_path: Path, sample_students):
        write_csv(sample_students, output_csv_path)
        students_back = read_csv(output_csv_path)
        assert len(students_back) == len(sample_students)

    def test_roundtrip_ids_names(self, output_csv_path: Path, sample_students):
        write_csv(sample_students, output_csv_path)
        students_back = read_csv(output_csv_path)
        for orig, loaded in zip(sample_students, students_back):
            assert orig.id == loaded.id
            assert orig.name == loaded.name

    def test_roundtrip_grades(self, output_csv_path: Path, sample_students):
        write_csv(sample_students, output_csv_path)
        students_back = read_csv(output_csv_path)
        for orig, loaded in zip(sample_students, students_back):
            assert orig.grades == loaded.grades

    def test_empty_list(self, output_csv_path: Path):
        write_csv([], output_csv_path)
        assert read_csv(output_csv_path) == []

    def test_creates_parent_directories(self, tmp_path: Path, sample_students):
        deep_path = tmp_path / "a" / "b" / "students.csv"
        write_csv(sample_students, deep_path)
        assert deep_path.exists()

    def test_string_path(self, output_csv_path: Path, sample_students):
        write_csv(sample_students, str(output_csv_path))
        assert output_csv_path.exists()


class TestExportJson:
    def test_creates_file(self, tmp_path: Path, sample_students):
        p = tmp_path / "students.json"
        export_json(sample_students, p)
        assert p.exists()

    def test_json_structure_and_content(self, tmp_path: Path, sample_students):
        p = tmp_path / "students.json"
        export_json(sample_students, p)
        data = json.loads(p.read_text(encoding="utf-8"))
        assert len(data) == len(sample_students)
        assert data[0]["id"] == sample_students[0].id
        assert data[0]["name"] == sample_students[0].name
        assert data[0]["grades"] == sample_students[0].grades
        assert "average" in data[0]

    def test_empty_list(self, tmp_path: Path):
        p = tmp_path / "empty.json"
        export_json([], p)
        assert json.loads(p.read_text(encoding="utf-8")) == []


class TestExportMarkdown:
    def test_creates_file(self, tmp_path: Path, sample_students):
        p = tmp_path / "students.md"
        export_markdown(sample_students, p)
        assert p.exists()

    def test_markdown_content(self, tmp_path: Path, sample_students):
        p = tmp_path / "students.md"
        export_markdown(sample_students, p)
        text = p.read_text(encoding="utf-8")
        assert "# Список студентов" in text
        assert "| ID | Имя | Оценки | Средний балл |" in text
        for s in sample_students:
            assert str(s.id) in text
            assert s.name in text

    def test_empty_list(self, tmp_path: Path):
        p = tmp_path / "empty.md"
        export_markdown([], p)
        assert "# Список студентов" in p.read_text(encoding="utf-8")
