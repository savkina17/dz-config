"""Тесты синтаксического разбора."""

import pytest

from src.parser import parse, ParseError

"""Константы для избежания магических чисел (правило М1)"""
NUM_PI = 3.14
NUM_NEG_2_5 = -2.5
NUM_0_1 = 0.1
NUM_1_5 = 1.5
ARRAY_SIMPLE = [1.0, 2.0, 3.0]
ARRAY_NESTED = [1.0, [2.0, 3.0], 4.0]
ARRAY_EMPTY = []


def test_simple_number():
    """Тестирует парсинг простого числа."""
    ast = parse("3.14")
    assert ast["consts"] == []
    assert ast["root"] == NUM_PI


def test_negative_and_positive():
    """Тестирует парсинг отрицательных и положительных чисел."""
    assert parse("-2.5")["root"] == NUM_NEG_2_5
    assert parse("+0.1")["root"] == NUM_0_1


def test_simple_array():
    """Тестирует парсинг простого массива."""
    ast = parse("[1.0 2.0 3.0]")
    assert ast["root"] == ARRAY_SIMPLE


def test_nested_array():
    """Тестирует парсинг вложенных массивов."""
    ast = parse("[1.0 [2.0 3.0] 4.0]")
    assert ast["root"] == ARRAY_NESTED


def test_empty_array():
    """Тестирует парсинг пустого массива."""
    ast = parse("[]")
    assert ast["root"] == ARRAY_EMPTY


def test_const_decl():
    """Тестирует объявление константы."""
    ast = parse("x = 1.5\n.{x}.")
    assert len(ast["consts"]) == 1
    assert ast["consts"][0]["__const__"] == "x"
    assert ast["consts"][0]["value"] == NUM_1_5
    assert isinstance(ast["root"], dict)
    assert ast["root"]["__postfix__"] == ["x"]


def test_eval_expr_structure():
    """Тестирует структуру постфиксного выражения."""
    ast = parse(".{2.0 3.0 +}.")
    assert isinstance(ast["root"], dict)
    assert "__postfix__" in ast["root"]
    assert ast["root"]["__postfix__"] == [2.0, 3.0, "+"]


def test_comments_single():
    """Тестирует однострочные комментарии."""
    text = r"""
\ это комментарий
1.0
"""
    assert parse(text)["root"] == 1.0


def test_comments_multi():
    """Тестирует многострочные комментарии."""
    text = """
(comment
  многострочный
  комментарий
)
[1.0 2.0]
"""
    assert parse(text)["root"] == [1.0, 2.0]


def test_syntax_error_missing_bracket():
    """Тестирует ошибку при незакрытой скобке."""
    with pytest.raises(ParseError):
        parse("[1.0 2.0")


def test_syntax_error_bad_number():
    """Тестирует ошибку, если число без точки."""
    with pytest.raises(ParseError):
        parse("42")


def test_syntax_error_invalid_name_start():
    """Тестирует ошибку, если имя начинается с цифры."""
    with pytest.raises(ParseError):
        parse("1x = 1.0\n1.0")