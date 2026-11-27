"""Тесты командной строки и полного цикла."""

import json
from pathlib import Path

from src.cli import main


def test_cli_success(tmp_path: Path):
    inp = tmp_path / "in.conf"
    out = tmp_path / "out.json"
    inp.write_text(
        "a = 2.0\n[.{a}. .{a a +}.]",
        encoding="utf-8",
    )

    rc = main(["-i", str(inp), "-o", str(out)])
    assert rc == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data == [2.0, 4.0]


def test_cli_missing_input(tmp_path: Path):
    out = tmp_path / "out.json"
    rc = main(["-i", str(tmp_path / "nope.conf"), "-o", str(out)])
    assert rc == 1


def test_cli_syntax_error(tmp_path: Path):
    inp = tmp_path / "bad.conf"
    out = tmp_path / "out.json"
    inp.write_text("[1.0 2.0", encoding="utf-8")
    rc = main(["-i", str(inp), "-o", str(out)])
    assert rc == 2