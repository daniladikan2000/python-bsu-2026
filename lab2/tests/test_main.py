import pytest
from lab2.main import main, run


class TestCLIBasicNavigation:
    def test_exit_choice(self, monkeypatch, capsys):
        monkeypatch.setattr("builtins.input", lambda _: "0")
        run()
        out = capsys.readouterr().out
        assert "До свидания" in out

    def test_unknown_command(self, monkeypatch, capsys):
        answers = iter(["99", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "Неизвестная команда" in out


class TestCLIShowAll:
    def test_empty_list(self, monkeypatch, capsys):
        answers = iter(["3", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "список пуст" in out

    def test_shows_student_count(self, monkeypatch, capsys, csv_path):
        answers = iter(["3", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "3" in out


class TestCLILoad:
    def test_load_valid_file(self, monkeypatch, capsys, csv_path):
        answers = iter(["1", str(csv_path), "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "Загружено" in out

    def test_load_nonexistent_file(self, monkeypatch, capsys):
        answers = iter(["1", "/nonexistent/path.csv", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "не найден" in out.lower() or "!" in out


class TestCLIAdd:
    def test_add_student_success(self, monkeypatch, capsys):
        answers = iter(["4", "10", "Тестовый", "50 60", "3", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "Тестовый" in out

    def test_add_duplicate_shows_error(self, monkeypatch, capsys, csv_path):
        answers = iter(["4", "1", "Дубликат", "", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "уже существует" in out

    def test_add_empty_name_shows_error(self, monkeypatch, capsys):
        answers = iter(["4", "99", "", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "не может быть пустым" in out


class TestCLIDelete:
    def test_delete_existing(self, monkeypatch, capsys, csv_path):
        answers = iter(["5", "1", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "удалён" in out

    def test_delete_not_found(self, monkeypatch, capsys):
        answers = iter(["5", "9999", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "не найден" in out


class TestCLIStatistics:
    def test_statistics_output_contains_labels(self, monkeypatch, capsys, csv_path):
        answers = iter(["9", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "Среднее" in out or "Студентов" in out

    def test_statistics_empty_list(self, monkeypatch, capsys):
        answers = iter(["9", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "0" in out


class TestCLITopN:
    def test_top2(self, monkeypatch, capsys, csv_path):
        answers = iter(["10", "2", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "ТОП" in out


class TestCLISave:
    def test_save_to_custom_path(self, monkeypatch, capsys, csv_path, tmp_path):
        out_file = tmp_path / "saved.csv"
        answers = iter(["2", str(out_file), "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "Сохранено" in out
        assert out_file.exists()


class TestCLIUpdateGrades:
    def test_update_grades_success(self, monkeypatch, capsys, csv_path):
        answers = iter(["6", "1", "100 95", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "обновлены" in out

    def test_update_grades_not_found(self, monkeypatch, capsys):
        answers = iter(["6", "999", "100", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run()
        out = capsys.readouterr().out
        assert "не найден" in out


class TestCLISortAndFilter:
    def test_sort_by_name(self, monkeypatch, capsys, csv_path):
        answers = iter(["7", "2", "н", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "Иванов" in out

    def test_filter_by_name(self, monkeypatch, capsys, csv_path):
        answers = iter(["8", "", "", "Анна", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "Петрова Анна" in out
        assert "Найдено: 1" in out


class TestCLIExport:
    def test_export_json_menu(self, monkeypatch, capsys, csv_path, tmp_path):
        out_file = tmp_path / "exported.json"
        answers = iter(["11", str(out_file), "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "Экспортировано" in out
        assert out_file.exists()

    def test_export_markdown_menu(self, monkeypatch, capsys, csv_path, tmp_path):
        out_file = tmp_path / "exported.md"
        answers = iter(["12", str(out_file), "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(answers))
        run(initial_path=str(csv_path))
        out = capsys.readouterr().out
        assert "Экспортировано" in out
        assert out_file.exists()


class TestArgparseCLI:
    def test_stats_flag(self, capsys, csv_path):
        main(["--file", str(csv_path), "--stats"])
        out = capsys.readouterr().out
        assert "Студентов в группе" in out
        assert "Среднее по группе" in out

    def test_show_all_flag(self, capsys, csv_path):
        main(["--file", str(csv_path), "--show-all"])
        out = capsys.readouterr().out
        assert "Иванов Иван" in out
        assert "Петрова Анна" in out

    def test_top_flag(self, capsys, csv_path):
        main(["--file", str(csv_path), "--top", "1"])
        out = capsys.readouterr().out
        assert "Петрова Анна" in out
        assert "Иванов Иван" not in out

    def test_sort_flag(self, capsys, csv_path):
        main(["--file", str(csv_path), "--sort", "name"])
        out = capsys.readouterr().out
        assert "Иванов Иван" in out

    def test_filter_flags(self, capsys, csv_path):
        main(["--file", str(csv_path), "--filter-min", "90"])
        out = capsys.readouterr().out
        assert "Петрова Анна" in out
        assert "Иванов Иван" not in out

    def test_export_json_flag(self, capsys, csv_path, tmp_path):
        out_file = tmp_path / "cli_out.json"
        main(["--file", str(csv_path), "--export-json", str(out_file)])
        out = capsys.readouterr().out
        assert "Экспортировано в JSON" in out
        assert out_file.exists()

    def test_export_md_flag(self, capsys, csv_path, tmp_path):
        out_file = tmp_path / "cli_out.md"
        main(["--file", str(csv_path), "--export-md", str(out_file)])
        out = capsys.readouterr().out
        assert "Экспортировано в Markdown" in out
        assert out_file.exists()
