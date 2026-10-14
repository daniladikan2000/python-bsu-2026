class AppError(Exception):
    pass


class StudentNotFoundError(AppError):
    def __init__(self, student_id: int) -> None:
        super().__init__(f"Студент с id={student_id} не найден.")
        self.student_id = student_id


class DuplicateStudentError(AppError):
    def __init__(self, student_id: int) -> None:
        super().__init__(f"Студент с id={student_id} уже существует.")
        self.student_id = student_id


class InvalidGradeError(AppError):
    def __init__(self, value: object) -> None:
        super().__init__(f"Недопустимая оценка: {value!r}. Оценка должна быть целым числом от 0 до 100.")
        self.value = value


class CSVFormatError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(f"Ошибка формата CSV: {message}")


class FileNotFoundAppError(AppError):
    def __init__(self, path: str) -> None:
        super().__init__(f"Файл не найден: {path}")
        self.path = path
