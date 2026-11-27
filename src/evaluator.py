"""Вычисление констант и постфиксных выражений."""

from __future__ import annotations

import math
from typing import Any

from .parser import ParseError


class Evaluator:
    """Вычисляет значения с учётом объявленных констант."""

    def __init__(self) -> None:
        self.constants: dict[str, Any] = {}

    def evaluate(self, ast: dict) -> Any:
        """Вычисляет итоговый AST (после разбора)."""
        for const in ast.get("consts", []):
            name = const["__const__"]
            if name in self.constants:
                raise ParseError(
                    f"Повторное объявление константы '{name}'"
                )
            value = self._eval_value(const["value"])
            self.constants[name] = value

        return self._eval_value(ast["root"])

    def _eval_value(self, value: Any) -> Any:
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, list):
            return [self._eval_value(v) for v in value]
        if isinstance(value, dict) and "__postfix__" in value:
            return self._eval_postfix(value["__postfix__"])
        raise ParseError(f"Недопустимое значение: {value!r}")

    def _eval_postfix(self, items: list) -> float:
        """Вычисляет постфиксное выражение.

        Поддерживаемые операции:
        - бинарный +
        - sqrt (унарный)
        Операнды: числа или имена констант.
        """
        stack: list[float] = []

        for item in items:
            if isinstance(item, (int, float)):
                stack.append(float(item))
            elif isinstance(item, str):
                if item == "+":
                    if len(stack) < 2:
                        raise ParseError(
                            "Недостаточно операндов "
                            "для операции '+'"
                        )
                    b = stack.pop()
                    a = stack.pop()
                    stack.append(a + b)
                elif item == "sqrt":
                    if len(stack) < 1:
                        raise ParseError(
                            "Недостаточно операндов "
                            "для функции 'sqrt'"
                        )
                    a = stack.pop()
                    if a < 0:
                        raise ParseError(
                            "Корень из отрицательного "
                            f"числа: {a}"
                        )
                    stack.append(math.sqrt(a))
                else:
                    # имя константы
                    if item not in self.constants:
                        raise ParseError(
                            "Необъявленная константа "
                            f"'{item}'"
                        )
                    const_val = self.constants[item]
                    if not isinstance(const_val, (int, float)):
                        raise ParseError(
                            f"Константа '{item}' не является "
                            "числом (получено "
                            f"{type(const_val).__name__})"
                        )
                    stack.append(float(const_val))
            else:
                raise ParseError(
                    f"Недопустимый элемент постфикса: {item!r}"
                )

        if len(stack) != 1:
            raise ParseError(
                "Постфиксное выражение должно оставлять "
                "одно значение на стеке "
                f"(осталось {len(stack)})"
            )
        return stack[0]