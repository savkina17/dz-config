"""Тесты синтаксического разбора."""

import pytest

from src.parser import parse, ParseError


def test_simple_number():
    ast = parse("3.14")
    assert ast["consts"] == []
    assert ast["root"] == 3.14


def test_negative_and_positive():
    assert parse("-2.5")["root"] == -2.5
    assert parse("+0.1")["root"] == 0.1


def test_simple_array():
    ast = parse("[1.0 2.0 3.0]")
    assert ast["root"] == [1.0, 2.0, 3.0]


def test_nested_array():
    ast = parse("[1.0 [2.0 3.0] 4.0]")
    assert ast["root"] == [1.0, [2.0, 3.0], 4.0]


def test_empty_array():
    ast = parse("[]")
    assert ast["root"] == []


def test_const_decl():
    ast = parse("x = 1.5\n.{x}.")
    assert len(ast["consts"]) == 1
    assert ast["consts"][0]["__const__"] == "x"
    assert ast["consts"][0]["value"] == 1.5
    assert isinstance(ast["root"], dict)
    assert ast["root"]["__postfix__"] == ["x"]


def test_eval_expr_structure():
    ast = parse(".{2.0 3.0 +}.")
    assert isinstance(ast["root"], dict)
    assert "__postfix__" in ast["root"]
    assert ast["root"]["__postfix__"] == [2.0, 3.0, "+"]


def test_comments_single():
    text = r"""
\ это комментарий
1.0
"""
    assert parse(text)["root"] == 1.0


def test_comments_multi():
    text = """
(comment
  многострочный
  комментарий
)
[1.0 2.0]
"""
    assert parse(text)["root"] == [1.0, 2.0]


def test_syntax_error_missing_bracket():
    with pytest.raises(ParseError):
        parse("[1.0 2.0")


def test_syntax_error_bad_number():
    # числа обязаны содержать точку
    with pytest.raises(ParseError):
        parse("42")


def test_syntax_error_invalid_name_start():
    with pytest.raises(ParseError):
        parse("1x = 1.0\n1.0")