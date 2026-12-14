"""Публичная функция перевода исходного текста в TOML."""

from .errors import ConfigError
from .evaluate import Evaluator
from .grammar import parse
from .toml_writer import dumps


def translate(source: str) -> str:
    """Разобрать и вычислить конфигурацию, затем сериализовать результат."""
    try:
        tree = parse(source)
        return dumps(Evaluator(source).document(tree))
    except RecursionError:
        raise ConfigError("превышена допустимая глубина вложенности") from None
