from lb_2.errors import InvalidGradeError

MIN_GRADE = 0
MAX_GRADE = 100


class Student:
    def __init__(self, id: int, name: str, grades: list[int] | None = None) -> None:
        self.id = id
        self.name = name
        self.grades: list[int] = []
        if grades:
            self.set_grades(grades)

    @staticmethod
    def _validate_grade(value: object) -> None:
        if not isinstance(value, int) or isinstance(value, bool):
            raise InvalidGradeError(value)
        if not (MIN_GRADE <= value <= MAX_GRADE):
            raise InvalidGradeError(value)

    @property
    def average(self) -> float:
        if not self.grades:
            return 0.0
        return sum(self.grades) / len(self.grades)

    def add_grade(self, grade: int) -> None:
        self._validate_grade(grade)
        self.grades.append(grade)

    def set_grades(self, grades: list[int]) -> None:
        for g in grades:
            self._validate_grade(g)
        self.grades = list(grades)

    def __repr__(self) -> str:
        return f"Student(id={self.id}, name={self.name!r}, grades={self.grades})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Student):
            return False
        return (self.id, self.name, self.grades) == (other.id, other.name, other.grades)