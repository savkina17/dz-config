"""Тесты вычисления констант и постфиксных выражений."""

import pytest

from src.parser import parse, ParseError
from src.evaluator import Evaluator


def evaluate(text: str):
    ast = parse(text)
    return Evaluator().evaluate(ast)


def test_plain_number():
    assert evaluate("5.0") == 5.0


def test_array_of_numbers():
    assert evaluate("[1.0 2.5 -3.0]") == [1.0, 2.5, -3.0]


def test_nested_arrays():
    result = evaluate("[1.0 [2.0 [3.0]] 4.0]")
    assert result == [1.0, [2.0, [3.0]], 4.0]


def test_const_simple():
    result = evaluate("pi = 3.14\n.{pi}.")
    assert result == 3.14


def test_const_in_array():
    result = evaluate("""
a = 10.0
b = 20.0
[.{a}. .{b}. .{a b +}.]
""")
    assert result == [10.0, 20.0, 30.0]


def test_postfix_add():
    assert evaluate(".{1.5 2.5 +}.") == 4.0


def test_postfix_sqrt():
    assert evaluate(".{16.0 sqrt}.") == 4.0


def test_postfix_combined():
    assert evaluate(".{9.0 16.0 + sqrt}.") == 5.0


def test_const_in_postfix():
    result = evaluate("""
x = 9.0
.{x sqrt}.
""")
    assert result == 3.0


def test_undefined_const():
    with pytest.raises(ParseError, match="Необъявленная константа"):
        evaluate(".{unknown 1.0 +}.")


def test_redeclare_const():
    with pytest.raises(ParseError, match="Повторное объявление"):
        evaluate("a = 1.0\na = 2.0\n1.0")


def test_sqrt_negative():
    with pytest.raises(ParseError, match="отрицательного"):
        evaluate(".{-1.0 sqrt}.")


def test_not_enough_operands_plus():
    with pytest.raises(ParseError, match="Недостаточно операндов"):
        evaluate(".{1.0 +}.")


def test_not_enough_operands_sqrt():
    with pytest.raises(ParseError, match="Недостаточно операндов"):
        evaluate(".{sqrt}.")


def test_stack_not_empty():
    with pytest.raises(ParseError, match="одно значение"):
        evaluate(".{1.0 2.0}.")


def test_const_array_declaration():
    # Константу-массив можно объявить; root — литерал
    result = evaluate("""
coords = [1.0 2.0 3.0]
[1.0 2.0 3.0]
""")
    assert result == [1.0, 2.0, 3.0]