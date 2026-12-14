"""Запись типов учебного языка в переносимое представление TOML."""

import json

from .errors import ConfigError
from .model import Data

MIN_INTEGER = -(2**63)
MAX_INTEGER = 2**63 - 1


def _inline(value: Data) -> str:
    """Записать число, строку, массив или словарь внутри массива."""
    if isinstance(value, int):
        if not MIN_INTEGER <= value <= MAX_INTEGER:
            raise ConfigError("целое число вне 64-битного диапазона TOML")
        return str(value)
    if isinstance(value, str):
        quoted = json.dumps(value, ensure_ascii=False)
        return quoted.replace("\x7f", "\\u007f")
    if isinstance(value, list):
        return "[" + ", ".join(_inline(item) for item in value) + "]"
    pairs = [f"{key} = {_inline(item)}" for key, item in value.items()]
    return "{ " + ", ".join(pairs) + " }" if pairs else "{}"


def _sections(table: dict[str, Data], path: tuple[str, ...]):
    """Выдать секции словарей, сохраняя пустые таблицы и порядок ключей."""
    lines = ["[" + ".".join(path) + "]"] if path else []
    for key, value in table.items():
        if not isinstance(value, dict):
            lines.append(f"{key} = {_inline(value)}")
    if lines:
        yield "\n".join(lines)
    for key, value in table.items():
        if isinstance(value, dict):
            yield from _sections(value, (*path, key))


def dumps(table: dict[str, Data]) -> str:
    """Сформировать полный TOML-документ с переводами строк LF."""
    text = "\n\n".join(_sections(table, ()))
    return text + "\n" if text else ""
