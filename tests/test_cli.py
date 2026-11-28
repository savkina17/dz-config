"""Тесты командной строки и полного цикла."""

import json
from pathlib import Path

from src.cli import main

"""Константы для избежания магических чисел (правило М1)"""
EXPECTED_RESULT = [2.0, 4.0]
EXIT_SUCCESS = 0
EXIT_FILE_ERROR = 1
EXIT_SYNTAX_ERROR = 2


def test_cli_success(tmp_path: Path):
    """Тестирует успешный цикл работы CLI."""
    inp = tmp_path / "in.conf"
    out = tmp_path / "out.json"
    inp.write_text(
        "a = 2.0\n[.{a}. .{a a +}.]",
        encoding="utf-8",
    )

    rc = main(["-i", str(inp), "-o", str(out)])
    assert rc == EXIT_SUCCESS
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data == EXPECTED_RESULT


def test_cli_missing_input(tmp_path: Path):
    """Тестирует ошибку, если входной файл не найден."""
    out = tmp_path / "out.json"
    rc = main(["-i", str(tmp_path / "nope.conf"), "-o", str(out)])
    assert rc == EXIT_FILE_ERROR


def test_cli_syntax_error(tmp_path: Path):
    """Тестирует ошибку синтаксиса во входном файле."""
    inp = tmp_path / "bad.conf"
    out = tmp_path / "out.json"
    inp.write_text("[1.0 2.0", encoding="utf-8")
    rc = main(["-i", str(inp), "-o", str(out)])
    assert rc == EXIT_SYNTAX_ERROR