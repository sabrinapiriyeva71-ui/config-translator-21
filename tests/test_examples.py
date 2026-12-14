"""Независимые ожидаемые данные для двух предметных областей."""

import tomllib
import unittest
from pathlib import Path

from conf21.compiler import translate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def example(name):
    """Прочитать демонстрационный файл и вернуть разобранный TOML."""
    source = (EXAMPLES / name).read_text(encoding="utf-8")
    return tomllib.loads(translate(source))


class ExampleTests(unittest.TestCase):
    """Сверить каждое поле примеров с ожидаемым значением."""

    def test_library_loan_rules(self):
        self.assertEqual(example("library.cfg"), {
            "branch": "Центральная",
            "rooms": ["Абонемент", "Читальный зал"],
            "loan": {"standard": 14, "extended": 18},
        })

    def test_greenhouse_temperatures(self):
        self.assertEqual(example("greenhouse.cfg"), {
            "zone": "Теплица № 2",
            "sensors": [{"name": "Воздух", "shift": -2},
                        {"name": "Грунт", "shift": 0}],
            "temperature": {"night": 20, "day": 22},
        })
