"""Преобразование вычисленного значения в JSON."""

from __future__ import annotations

import json
from typing import Any


def to_json(value: Any, indent: int = 2) -> str:
    """Сериализует значение в JSON-строку."""
    return json.dumps(value, ensure_ascii=False, indent=indent)