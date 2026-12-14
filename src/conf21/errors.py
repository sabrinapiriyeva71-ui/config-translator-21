"""Сообщения транслятора с указателем на исходный текст."""


class ConfigError(ValueError):
    """Ошибка в исходной конфигурации или в представлении TOML."""


def at(source: str, offset: int, message: str) -> ConfigError:
    """Добавить к сообщению строку, столбец и указатель на место ошибки."""
    start = source.rfind("\n", 0, offset) + 1
    end = source.find("\n", offset)
    line = source[start : len(source) if end < 0 else end].rstrip("\r")
    number = source.count("\n", 0, offset) + 1
    column = offset - start + 1
    indent = " " * len(source[start:offset].expandtabs(4))
    return ConfigError(
        f"Строка {number}, столбец {column}: {message}\n"
        f"{line.expandtabs(4)}\n{indent}^"
    )
