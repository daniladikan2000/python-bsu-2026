import pytest
from lb_2.errors import InvalidGradeError
from lb_2.models import Student


class TestStudentConstruction:
    def test_defaults(self):
        s = Student(id=1, name="Alice")
        assert s.id == 1
        assert s.name == "Alice"
        assert s.grades == []

    def test_with_grades(self):
        s = Student(id=2, name="Bob", grades=[50, 75, 100])
        assert s.grades == [50, 75, 100]

    def test_grades_copy(self):
        original = [10, 20]
        s = Student(id=3, name="Carol", grades=original)
        original.append(99)
        assert s.grades == [10, 20]

    def test_invalid_grade_in_constructor(self):
        with pytest.raises(InvalidGradeError):
            Student(id=4, name="Dave", grades=[101])

    def test_invalid_negative_grade(self):
        with pytest.raises(InvalidGradeError):
            Student(id=5, name="Eve", grades=[-1])

    def test_invalid_grade_string(self):
        with pytest.raises(InvalidGradeError):
            Student(id=6, name="Frank", grades=["A"])  # type: ignore[list-item]

    def test_boundary_grades(self):
        s = Student(id=7, name="Grace", grades=[0, 100])
        assert s.grades == [0, 100]


class TestAverage:
    def test_empty(self, student_oleg):
        assert student_oleg.average == 0.0

    def test_single(self):
        s = Student(id=1, name="X", grades=[80])
        assert s.average == 80.0

    def test_multiple(self, student_ivan):
        assert student_ivan.average == pytest.approx(215 / 3)

    def test_all_zeros(self):
        s = Student(id=1, name="X", grades=[0, 0, 0])
        assert s.average == 0.0


class TestGradeMethods:
    def test_add_grade_valid(self):
        s = Student(id=1, name="X")
        s.add_grade(50)
        assert s.grades == [50]

    def test_add_grade_invalid(self):
        s = Student(id=1, name="X")
        with pytest.raises(InvalidGradeError):
            s.add_grade(-5)

    def test_set_grades_replaces(self):
        s = Student(id=1, name="X", grades=[10, 20])
        s.set_grades([30, 40, 50])
        assert s.grades == [30, 40, 50]

    def test_set_grades_empty(self):
        s = Student(id=1, name="X", grades=[10, 20])
        s.set_grades([])
        assert s.grades == []

    def test_set_grades_invalid(self):
        s = Student(id=1, name="X", grades=[10])
        with pytest.raises(InvalidGradeError):
            s.set_grades([200])
        assert s.grades == [10]


class TestEquality:
    def test_equal(self):
        s1 = Student(id=1, name="A", grades=[50])
        s2 = Student(id=1, name="A", grades=[50])
        assert s1 == s2

    def test_not_equal_grades(self):
        s1 = Student(id=1, name="A", grades=[50])
        s2 = Student(id=1, name="A", grades=[60])
        assert s1 != s2

    def test_not_equal_id(self):
        s1 = Student(id=1, name="A")
        s2 = Student(id=2, name="A")
        assert s1 != s2
