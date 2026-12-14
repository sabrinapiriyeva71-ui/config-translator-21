"""Проверки конструкций языка через независимое чтение TOML."""

import tomllib
import unittest

from conf21.compiler import translate


def read_config(source):
    """Транслировать текст и разобрать результат стандартным TOML-парсером."""
    return tomllib.loads(translate(source))


class LanguageTests(unittest.TestCase):
    """Проверить синтаксис значений и вычислительную семантику."""

    def test_signed_integers_and_zero(self):
        for literal in ["0", "+0", "-0", "7", "+13", "-345"]:
            with self.subTest(literal=literal):
                self.assertEqual(read_config(literal), {"value": int(literal)})

    def test_identifier_alphabet(self):
        text = "$[_:1, _aZ09:2, a1:3, A1:4, is:5, min:6]"
        self.assertEqual(read_config(text), {
            "_": 1, "_aZ09": 2, "a1": 3, "A1": 4, "is": 5, "min": 6,
        })

    def test_literal_string_characters(self):
        value = '  Текст "я" \\ 🪴\t\n\r\b\f\x00\x1f\x7f  '
        self.assertEqual(read_config(f"q({value})"), {"value": value})

    def test_empty_string_and_literal_delimiters(self):
        text = "$[a:q(), b:q(<<, $[ : |+ x 1| {{! внутри }} )]"
        self.assertEqual(read_config(text), {
            "a": "", "b": "<<, $[ : |+ x 1| {{! внутри }} ",
        })

    def test_multiline_comments_and_token_boundaries(self):
        text = "a{{!\nпояснение\n}}is 6;{{!следом}}$[x:{{!}}a]{{!}}"
        self.assertEqual(read_config(text), {"x": 6})

    def test_empty_collections(self):
        for source, expected in [("$[]", {}), ("<<>>", {"value": []})]:
            with self.subTest(source=source):
                self.assertEqual(read_config(source), expected)

    def test_nested_arrays_tables_and_empty_values(self):
        text = "$[a: <<1, <<q(я), $[b: <<>>, c:$[]]>>, $[]>>, t: $[s:$[]]]"
        expected = {"a": [1, ["я", {"b": [], "c": {}}], {}],
                    "t": {"s": {}}}
        self.assertEqual(read_config(text), expected)

    def test_all_constant_types_and_aliases(self):
        text = ("n is 3; s is q(зал); a is <<n, s>>; d is $[x:a]; "
                "alias is d; $[num:n, label:s, arr:a, copy:alias]")
        self.assertEqual(read_config(text), {
            "num": 3, "label": "зал", "arr": [3, "зал"],
            "copy": {"x": [3, "зал"]},
        })

    def test_constants_are_local_to_each_translation(self):
        self.assertEqual(read_config("a is 7; a"), {"value": 7})
        self.assertEqual(read_config("a is 9; a"), {"value": 9})

    def test_constant_expression_in_declaration(self):
        self.assertEqual(read_config("n is 3; m is |+ n -4|; m"),
                         {"value": -1})

    def test_prefix_min_and_nested_addition(self):
        self.assertEqual(read_config("n is 4; |+ |min n 2| |+ 1 5||"),
                         {"value": 8})

    def test_function_min_with_nested_arguments(self):
        self.assertEqual(read_config("n is 8; |min(n, |+ -6 2|, 0)|"),
                         {"value": -4})

    def test_nested_expressions_in_compound_values(self):
        text = "$[a:<<|+ +2 -1|, $[b:|min |+ 8 1| 6|]>>]"
        self.assertEqual(read_config(text), {"a": [1, {"b": 6}]})

    def test_names_that_resemble_keywords(self):
        text = "is is 2; min is 3; q is min; $[min:|min is q|, q:q]"
        self.assertEqual(read_config(text), {"min": 2, "q": 3})

    def test_empty_input_and_declarations_only(self):
        for text in ["", " \n ", "{{! примечание }}", "n is 9;"]:
            with self.subTest(text=text):
                self.assertEqual(read_config(text), {})

    def test_toml_integer_endpoints_and_larger_intermediate(self):
        low, high = -(2**63), 2**63 - 1
        self.assertEqual(read_config(f"<<{low}, {high}>>"),
                         {"value": [low, high]})
        self.assertEqual(read_config(f"n is {high + 1}; |+ n -1|"),
                         {"value": high})
