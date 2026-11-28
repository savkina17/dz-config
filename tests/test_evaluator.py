"""Тесты вычисления констант и постфиксных выражений."""

import pytest

from src.parser import parse, ParseError
from src.evaluator import Evaluator

"""Константы для избежания магических чисел (правило М1)."""
NUM_5 = 5.0
NUM_1 = 1.0
NUM_2_5 = 2.5
NUM_3 = 3.0
NUM_4 = 4.0
NUM_10 = 10.0
NUM_20 = 20.0
NUM_30 = 30.0
NUM_16 = 16.0
NUM_9 = 9.0
NUM_PI = 3.14
ARRAY_NUMBERS = [1.0, 2.5, -3.0]
ARRAY_NESTED = [1.0, [2.0, [3.0]], 4.0]
ARRAY_COORDS = [1.0, 2.0, 3.0]


def evaluate(text: str):
    """Вспомогательная функция: парсит текст и вычисляет результат."""
    ast = parse(text)
    return Evaluator().evaluate(ast)


def test_plain_number():
    """Тестирует парсинг и вычисление простого числа."""
    assert evaluate("5.0") == NUM_5


def test_array_of_numbers():
    """Тестирует массив чисел."""
    assert evaluate("[1.0 2.5 -3.0]") == ARRAY_NUMBERS


def test_nested_arrays():
    """Тестирует вложенные массивы."""
    result = evaluate("[1.0 [2.0 [3.0]] 4.0]")
    assert result == ARRAY_NESTED


def test_const_simple():
    """Тестирует объявление и использование простой константы."""
    result = evaluate("pi = 3.14\n.{pi}.")
    assert result == NUM_PI


def test_const_in_array():
    """Тестирует использование констант внутри массива."""
    result = evaluate("""
a = 10.0
b = 20.0
[.{a}. .{b}. .{a b +}.]
""")
    assert result == [NUM_10, NUM_20, NUM_30]


def test_postfix_add():
    """Тестирует постфиксную операцию сложения."""
    assert evaluate(".{1.5 2.5 +}.") == NUM_4


def test_postfix_sqrt():
    """Тестирует постфиксную функцию sqrt."""
    assert evaluate(".{16.0 sqrt}.") == NUM_4


def test_postfix_combined():
    """Тестирует комбинацию сложения и sqrt."""
    assert evaluate(".{9.0 16.0 + sqrt}.") == NUM_5


def test_const_in_postfix():
    """Тестирует использование константы в постфиксном выражении."""
    result = evaluate("""
x = 9.0
.{x sqrt}.
""")
    assert result == NUM_3


def test_undefined_const():
    """Тестирует ошибку при использовании необъявленной константы."""
    with pytest.raises(ParseError, match="Необъявленная константа"):
        evaluate(".{unknown 1.0 +}.")


def test_redeclare_const():
    """Тестирует ошибку при повторном объявлении константы."""
    with pytest.raises(ParseError, match="Повторное объявление"):
        evaluate("a = 1.0\na = 2.0\n1.0")


def test_sqrt_negative():
    """Тестирует ошибку при извлечении корня из отрицательного числа."""
    with pytest.raises(ParseError, match="отрицательного"):
        evaluate(".{-1.0 sqrt}.")


def test_not_enough_operands_plus():
    """Тестирует ошибку при недостатке операндов для сложения."""
    with pytest.raises(ParseError, match="Недостаточно операндов"):
        evaluate(".{1.0 +}.")


def test_not_enough_operands_sqrt():
    """Тестирует ошибку при недостатке операндов для sqrt."""
    with pytest.raises(ParseError, match="Недостаточно операндов"):
        evaluate(".{sqrt}.")


def test_stack_not_empty():
    """Тестирует ошибку, если на стеке остается более одного значения."""
    with pytest.raises(ParseError, match="одно значение"):
        evaluate(".{1.0 2.0}.")


def test_const_array_declaration():
    """Тестирует объявление константы-массива."""
    result = evaluate("""
coords = [1.0 2.0 3.0]
[1.0 2.0 3.0]
""")
    assert result == ARRAY_COORDS