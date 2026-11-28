"""Парсер учебного конфигурационного языка (вариант 21).

Использует Lark — специализированный инструмент
синтаксического разбора.
"""

from __future__ import annotations

from typing import Any

from lark import Lark, Transformer, Token
from lark.exceptions import LarkError, UnexpectedInput


# Грамматика (оставляем как есть, там нужны заглавные буквы)
GRAMMAR = r"""
start: (const_decl | value)*

?value: number
      | array
      | eval_expr

const_decl: NAME "=" value

array: "[" value* "]"

eval_expr: ".{" postfix_item+ "}."

?postfix_item: number
             | NAME
             | OP_PLUS
             | OP_SQRT

number: SIGNED_FLOAT

OP_PLUS: "+"
OP_SQRT: "sqrt"
NAME: /[a-zA-Z][a-zA-Z0-9]*/
SIGNED_FLOAT: /[+-]?\d+\.\d+/

COMMENT_SINGLE: /\\[^\n]*/
COMMENT_MULTI: /\(comment[\s\S]*?\)/

%import common.WS
%ignore WS
%ignore COMMENT_SINGLE
%ignore COMMENT_MULTI
"""


class ConfigTransformer(Transformer):
    """Преобразует дерево разбора в промежуточное представление."""

    def number(self, items: list) -> float:
        """Преобразует токен числа в float."""
        return float(items[0])

    def name(self, token: Token) -> str:
        """Преобразует токен имени в строку."""
        return str(token)

    def op_plus(self, _token: Token) -> str:
        """Возвращает строковое представление плюса."""
        return "+"

    def op_sqrt(self, _token: Token) -> str:
        """Возвращает строковое представление sqrt."""
        return "sqrt"

    def array(self, items: list) -> list:
        """Преобразует массив в список."""
        return list(items)

    def eval_expr(self, items: list) -> dict:
        """Преобразует выражение в словарь."""
        return {"__postfix__": list(items)}

    def const_decl(self, items: list) -> dict:
        """Преобразует объявление константы в словарь."""
        name, value = items
        return {"__const__": name, "value": value}

    def start(self, items: list) -> dict:
        """Собирает итоговый AST из всех элементов."""
        consts: list[dict] = []
        root: Any = None
        for item in items:
            if isinstance(item, dict) and "__const__" in item:
                consts.append(item)
            else:
                root = item
        return {"consts": consts, "root": root}


class ParseError(Exception):
    """Синтаксическая или семантическая ошибка конфигурации."""

    def __init__(
        self,
        message: str,
        line: int | None = None,
        column: int | None = None,
    ) -> None:
        """Инициализирует ошибку с координатами (если есть)."""
        self.line = line
        self.column = column
        if line is not None and column is not None:
            super().__init__(
                f"Ошибка (строка {line}, столбец {column}): "
                f"{message}"
            )
        else:
            super().__init__(f"Ошибка: {message}")


def create_parser() -> Lark:
    """Создаёт парсер на основе грамматики Lark."""
    return Lark(
        GRAMMAR,
        parser="lalr",
        transformer=ConfigTransformer(),
        propagate_positions=True,
        maybe_placeholders=False,
    )


def parse(text: str) -> dict:
    """Разбирает текст конфигурации и возвращает AST.

    Raises:
        ParseError: при синтаксических ошибках.
    """
    parser = create_parser()
    try:
        result = parser.parse(text)
        if not isinstance(result, dict):
            raise ParseError("Некорректный результат разбора")
        if result.get("root") is None:
            raise ParseError(
                "Конфигурация должна содержать итоговое значение"
            )
        return result
    except UnexpectedInput as e:
        line = getattr(e, "line", None)
        column = getattr(e, "column", None)
        raise ParseError(
            f"Синтаксическая ошибка: {e}", line, column
        ) from e
    except LarkError as e:
        raise ParseError(f"Ошибка разбора: {e}") from e