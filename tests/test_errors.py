"""Проверки синтаксических и семантических ошибок."""

import unittest

from conf21.compiler import translate
from conf21.errors import ConfigError


class ErrorTests(unittest.TestCase):
    """Проверить отказ с диагностикой вместо частичного результата."""

    def test_invalid_integer_notation(self):
        for value in ["01", "00", "-01", "+02", "1.5", "1e2", "+", "2x"]:
            with self.subTest(value=value), self.assertRaises(ConfigError):
                translate(f"$[key:{value}]")

    def test_invalid_names(self):
        for name in ["2port", "x-y", "имя", "a.b"]:
            with self.subTest(name=name), self.assertRaises(ConfigError):
                translate(f"$[{name}:1]")

    def test_broken_separators_brackets_and_trailing_text(self):
        cases = [
            "<<1 2>>", "<<,3>>", "<<1,>>", "<<1,2>", "$[x:1,]",
            "$[x 1]", "$[x:]", "$[x:<<1>>", "n is 1 $[]", "n is ;",
            "$[] $[]", "$[];", "5 trailing", "$[a:1 a:2]",
        ]
        for text in cases:
            with self.subTest(text=text), self.assertRaises(ConfigError):
                translate(text)

    def test_invalid_expression_operators_and_arity(self):
        cases = ["|* 1 2|", "|+ 1|", "|+ 1 2 3|", "|min(1)|",
                 "|min()|", "|min 1|", "|min(1,2,)|", "|+ 1 2"]
        for text in cases:
            with self.subTest(text=text), self.assertRaises(ConfigError):
                translate(text)

    def test_missing_operand_points_to_closing_bar(self):
        cases = [("|+ 1|", 5), ("|min 5|", 7), ("|+ 1 |min 3||", 12)]
        for text, column in cases:
            with self.subTest(text=text):
                message = f"столбец {column}: пропущен аргумент"
                with self.assertRaisesRegex(ConfigError, message):
                    translate(text)

    def test_unterminated_lexemes(self):
        for text, fragment in [
            ("\n{{! строка", "Строка 2, столбец 1: незакрытый комментарий"),
            ("$[x:q(текст", "Строка 1, столбец 5: незакрытая строка"),
        ]:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, fragment):
                    translate(text)

    def test_unknown_self_and_forward_references(self):
        for text in ["missing", "x is x; x", "x is y; y is 1; x"]:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, "неизвестная"):
                    translate(text)

    def test_duplicate_keys_and_constant_definitions(self):
        for text, cause in [
            ("x is 1; x is 2; x", "константы 'x'"),
            ("<<$[x:1,x:2]>>", "ключа 'x'"),
        ]:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, cause):
                    translate(text)

    def test_operations_accept_only_integers(self):
        for text in ["|+ q(1) 3|", "|min(<<1>>, 4)|",
                     "d is $[x:1]; |min d 1|"]:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, "целые числа"):
                    translate(text)

    def test_reports_position_source_line_and_caret(self):
        with self.assertRaises(ConfigError) as caught:
            translate("$[a:1,\n  b:missing]")
        self.assertEqual(str(caught.exception).splitlines(), [
            "Строка 2, столбец 5: неизвестная константа 'missing'",
            "  b:missing]", "    ^",
        ])

    def test_output_integer_range(self):
        for text in [str(-(2**63) - 1), f"|+ {2**63 - 1} 1|"]:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, "диапазона TOML"):
                    translate(text)
