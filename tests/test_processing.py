import pytest
from lb_2.errors import DuplicateStudentError, InvalidGradeError, StudentNotFoundError
from lb_2.models import Student
from lb_2.processing import (
    add_student,
    filter_students,
    get_student,
    group_statistics,
    remove_student,
    sort_students,
    top_n_students,
    update_grades,
)


class TestAddStudent:
    def test_adds_to_list(self, sample_students):
        new_s = Student(id=10, name="Новый")
        add_student(sample_students, new_s)
        assert new_s in sample_students

    def test_duplicate_raises(self, sample_students, student_ivan):
        duplicate = Student(id=student_ivan.id, name="Дубликат")
        with pytest.raises(DuplicateStudentError):
            add_student(sample_students, duplicate)

    def test_list_length_increases(self, sample_students):
        before = len(sample_students)
        add_student(sample_students, Student(id=99, name="X"))
        assert len(sample_students) == before + 1


class TestRemoveStudent:
    def test_removes_existing(self, sample_students, student_ivan):
        removed = remove_student(sample_students, student_ivan.id)
        assert removed.id == student_ivan.id
        assert student_ivan not in sample_students

    def test_not_found_raises(self, sample_students):
        with pytest.raises(StudentNotFoundError):
            remove_student(sample_students, student_id=9999)

    def test_list_length_decreases(self, sample_students):
        before = len(sample_students)
        remove_student(sample_students, sample_students[0].id)
        assert len(sample_students) == before - 1


class TestGetStudent:
    def test_found(self, sample_students, student_anna):
        s = get_student(sample_students, student_anna.id)
        assert s is student_anna

    def test_not_found(self, sample_students):
        with pytest.raises(StudentNotFoundError):
            get_student(sample_students, 9999)


class TestUpdateGrades:
    def test_updates_grades(self, sample_students, student_ivan):
        update_grades(sample_students, student_ivan.id, [100, 90])
        assert student_ivan.grades == [100, 90]

    def test_not_found_raises(self, sample_students):
        with pytest.raises(StudentNotFoundError):
            update_grades(sample_students, 9999, [50])

    def test_invalid_grade_raises(self, sample_students, student_ivan):
        old_grades = list(student_ivan.grades)
        with pytest.raises(InvalidGradeError):
            update_grades(sample_students, student_ivan.id, [999])
        assert student_ivan.grades == old_grades


class TestSortStudents:
    def test_sort_by_avg_asc(self, sample_students):
        result = sort_students(sample_students, key="avg", reverse=False)
        averages = [s.average for s in result]
        assert averages == sorted(averages)

    def test_sort_by_avg_desc(self, sample_students):
        result = sort_students(sample_students, key="avg", reverse=True)
        averages = [s.average for s in result]
        assert averages == sorted(averages, reverse=True)

    def test_sort_by_name(self, sample_students):
        result = sort_students(sample_students, key="name")
        names = [s.name.lower() for s in result]
        assert names == sorted(names)

    def test_sort_by_id(self, sample_students):
        result = sort_students(sample_students, key="id")
        ids = [s.id for s in result]
        assert ids == sorted(ids)

    def test_original_not_mutated(self, sample_students):
        original_ids = [s.id for s in sample_students]
        sort_students(sample_students, key="avg", reverse=True)
        assert [s.id for s in sample_students] == original_ids

    def test_invalid_key_raises(self, sample_students):
        with pytest.raises(ValueError):
            sort_students(sample_students, key="unknown")

    def test_empty_list(self):
        assert sort_students([], key="avg") == []


class TestFilterStudents:
    def test_no_filters(self, sample_students):
        result = filter_students(sample_students)
        assert len(result) == len(sample_students)

    def test_min_avg(self, sample_students, student_anna):
        result = filter_students(sample_students, min_avg=90.0)
        assert student_anna in result

    def test_max_avg(self, sample_students, student_oleg):
        result = filter_students(sample_students, max_avg=0.0)
        assert student_oleg in result

    def test_name_contains_case_insensitive(self, sample_students, student_anna):
        result = filter_students(sample_students, name_contains="петров")
        assert student_anna in result
        assert len(result) == 1

    def test_combined_filters(self, sample_students):
        result = filter_students(sample_students, min_avg=50, name_contains="Иван")
        assert all("иван" in s.name.lower() for s in result)

    def test_no_match_returns_empty(self, sample_students):
        result = filter_students(sample_students, min_avg=9999)
        assert result == []


class TestGroupStatistics:
    def test_empty(self):
        stats = group_statistics([])
        assert stats["count"] == 0
        assert stats["avg"] == 0.0

    def test_count(self, sample_students):
        stats = group_statistics(sample_students)
        assert stats["count"] == len(sample_students)

    def test_avg_value(self):
        s1 = Student(id=1, name="A", grades=[60])
        s2 = Student(id=2, name="B", grades=[80])
        stats = group_statistics([s1, s2])
        assert stats["avg"] == pytest.approx(70.0, rel=1e-3)

    def test_min_max(self):
        s1 = Student(id=1, name="A", grades=[60])
        s2 = Student(id=2, name="B", grades=[80])
        stats = group_statistics([s1, s2])
        assert stats["min"] == pytest.approx(60.0)
        assert stats["max"] == pytest.approx(80.0)

    def test_single_student_stdev_zero(self):
        s = Student(id=1, name="A", grades=[70])
        stats = group_statistics([s])
        assert stats["stdev"] == 0.0

    def test_mode_and_distribution(self):
        s1 = Student(id=1, name="A", grades=[85, 90, 90])
        s2 = Student(id=2, name="B", grades=[40, 60, 75])
        stats = group_statistics([s1, s2])
        assert stats["mode"] == 90.0
        dist = stats["distribution"]
        assert isinstance(dist, dict)
        assert dist["0-49"] == 1
        assert dist["50-69"] == 1
        assert dist["70-84"] == 1
        assert dist["85-100"] == 3

    def test_empty_mode_is_none(self):
        s = Student(id=1, name="A", grades=[])
        stats = group_statistics([s])
        assert stats["mode"] is None
        assert stats["distribution"]["85-100"] == 0


class TestTopNStudents:
    def test_returns_n(self, sample_students):
        top = top_n_students(sample_students, n=2)
        assert len(top) == 2

    def test_sorted_desc(self, sample_students):
        top = top_n_students(sample_students, n=len(sample_students))
        averages = [s.average for s in top]
        assert averages == sorted(averages, reverse=True)

    def test_n_exceeds_count(self, sample_students):
        top = top_n_students(sample_students, n=9999)
        assert len(top) == len(sample_students)

    def test_n_zero(self, sample_students):
        assert top_n_students(sample_students, n=0) == []

    def test_n_negative(self, sample_students):
        assert top_n_students(sample_students, n=-1) == []

    def test_empty_list(self):
        assert top_n_students([], n=5) == []
