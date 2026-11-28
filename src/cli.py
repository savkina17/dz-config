"""CLI-инструмент учебного конфигурационного языка (вариант 21)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .parser import parse, ParseError
from .evaluator import Evaluator
from .converter import to_json


def build_arg_parser() -> argparse.ArgumentParser:
    """Создаёт и настраивает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="config-lang",
        description="Транслятор учебного конфигурационного языка в JSON",
    )
    parser.add_argument(
        "-i", "--input", required=True, metavar="FILE",
        help="Путь к входному файлу с конфигурацией",
    )
    parser.add_argument(
        "-o", "--output", required=True, metavar="FILE",
        help="Путь к выходному JSON-файлу",
    )
    parser.add_argument(
        "--indent", type=int, default=2,
        help="Отступ в JSON (по умолчанию 2)",
    )
    return parser


def read_input(path: Path) -> str:
    """Читает текст из файла."""
    if not path.is_file():
        raise FileNotFoundError(f"Файл не найден: {path}")
    return path.read_text(encoding="utf-8")


def write_output(path: Path, text: str) -> None:
    """Записывает текст в файл, создавая директории при необходимости."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """Главная функция запуска CLI."""
    args = build_arg_parser().parse_args(argv)
    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        text = read_input(input_path)
    except (FileNotFoundError, OSError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1

    try:
        ast = parse(text)
        result = Evaluator().evaluate(ast)
        json_text = to_json(result, indent=args.indent)
    except ParseError as e:
        print(str(e), file=sys.stderr)
        return 2
    except Exception as e:
        print(f"Внутренняя ошибка: {e}", file=sys.stderr)
        return 3

    try:
        write_output(output_path, json_text)
    except OSError as e:
        print(f"Ошибка записи: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())