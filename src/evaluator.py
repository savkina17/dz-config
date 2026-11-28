"""Вычисление констант и постфиксных выражений."""

from __future__ import annotations

import math
from typing import Any

from .parser import ParseError

# Константы для избавления от магических чисел (правило М1)
MIN_ADD_ARGS = 2
MIN_SQRT_ARGS = 1
EXPECTED_STACK_SIZE = 1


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
        """Рекурсивно вычисляет значение (число, массив, постфикс)."""
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, list):
            return [self._eval_value(v) for v in value]
        if isinstance(value, dict) and "__postfix__" in value:
            return self._eval_postfix(value["__postfix__"])
        raise ParseError(f"Недопустимое значение: {value!r}")

    def _eval_postfix(self, items: list) -> float:
        """Вычисляет постфиксное выражение (короткая функция)."""
        stack: list[float] = []

        for item in items:
            self._process_item(item, stack)

        if len(stack) != EXPECTED_STACK_SIZE:
            raise ParseError(
                "Постфиксное выражение должно оставлять "
                "одно значение на стеке "
                f"(осталось {len(stack)})"
            )
        return stack[0]

    def _process_item(self, item: Any, stack: list) -> None:
        """Обрабатывает один элемент постфиксной записи."""
        if isinstance(item, (int, float)):
            stack.append(float(item))
        elif isinstance(item, str):
            self._handle_string(item, stack)
        else:
            raise ParseError(f"Недопустимый элемент: {item!r}")

    def _handle_string(self, item: str, stack: list) -> None:
        """Определяет, является ли строка операцией или константой."""
        if item == "+":
            self._apply_add(stack)
        elif item == "sqrt":
            self._apply_sqrt(stack)
        else:
            self._apply_const(item, stack)

    def _apply_add(self, stack: list) -> None:
        """Выполняет операцию сложения."""
        if len(stack) < MIN_ADD_ARGS:
            raise ParseError("Недостаточно операндов для '+'")
        b = stack.pop()
        a = stack.pop()
        stack.append(a + b)

    def _apply_sqrt(self, stack: list) -> None:
        """Выполняет операцию извлечения корня."""
        if len(stack) < MIN_SQRT_ARGS:
            raise ParseError("Недостаточно операндов для 'sqrt'")
        a = stack.pop()
        if a < 0:
            raise ParseError(f"Корень из отрицательного числа: {a}")
        stack.append(math.sqrt(a))

    def _apply_const(self, name: str, stack: list) -> None:
        """Извлекает значение константы и кладёт его в стек."""
        if name not in self.constants:
            raise ParseError(f"Необъявленная константа '{name}'")
        
        const_val = self.constants[name]
        if not isinstance(const_val, (int, float)):
            raise ParseError(
                f"Константа '{name}' не является числом "
                f"(получено {type(const_val).__name__})"
            )
        stack.append(float(const_val))