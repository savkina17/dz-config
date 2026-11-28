"""CLI-инструмент учебного конфигурационного языка (вариант 21).

Преобразует текст на учебном конфигурационном языке в JSON.
"""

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
        description=(
            "Транслятор учебного конфигурационного "
            "языка (вариант 21) → JSON"
        ),
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        metavar="FILE",
        help="Путь к входному файлу с конфигурацией",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        metavar="FILE",
        help="Путь к выходному JSON-файлу",
    )
    parser.add_argument(
        "--indent",
        type=int,
        default=2,
        help="Отступ в JSON (по умолчанию 2)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Главная функция запуска CLI-инструмента."""
    args = build_arg_parser().parse_args(argv)

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.is_file():
        print(
            f"Ошибка: входной файл не найден: {input_path}",
            file=sys.stderr,
        )
        return 1

    try:
        text = input_path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"Ошибка чтения файла: {e}", file=sys.stderr)
        return 1

    try:
        ast = parse(text)
        evaluator = Evaluator()
        result = evaluator.evaluate(ast)
        json_text = to_json(result, indent=args.indent)
    except ParseError as e:
        print(str(e), file=sys.stderr)
        return 2
    except Exception as e:
        """Ловим все остальные непредвиденные ошибки."""
        print(f"Внутренняя ошибка: {e}", file=sys.stderr)
        return 3

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json_text + "\n", encoding="utf-8"
        )
    except OSError as e:
        print(f"Ошибка записи файла: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())