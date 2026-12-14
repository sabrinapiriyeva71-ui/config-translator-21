"""Командная строка: UTF-8 из stdin, TOML в указанный файл."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from .compiler import translate
from .errors import ConfigError


def write_output(path: Path, text: str) -> None:
    """Заменить файл только после успешной записи всего результата."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n",
            dir=path.parent, delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(text)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Прочитать вход, выполнить трансляцию и вернуть код завершения."""
    parser = argparse.ArgumentParser(
        prog="cfg21", description="Перевод учебного языка в TOML из stdin."
    )
    parser.add_argument(
        "-o", "--output", required=True, type=Path, metavar="ФАЙЛ",
        help="путь к выходному файлу TOML",
    )
    options = parser.parse_args(argv)
    try:
        source = sys.stdin.buffer.read().decode("utf-8-sig")
        write_output(options.output, translate(source))
    except UnicodeDecodeError:
        print("Ошибка: входной текст должен быть в UTF-8", file=sys.stderr)
        return 1
    except (ConfigError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0
