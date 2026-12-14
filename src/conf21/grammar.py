"""Рекурсивная грамматика варианта 21, реализованная средствами pyparsing."""

from decimal import Decimal

import pyparsing as pp

from .errors import at
from .model import Binding, Call, Document, Name, Table


def _mark(symbol: str) -> pp.ParserElement:
    """Распознать служебный знак и убрать его из синтаксического дерева."""
    return pp.Suppress(symbol).set_name(repr(symbol))


def _string(source, offset, tokens):
    """Сохранить содержимое q(...) буквально, включая отступы и переносы."""
    literal = tokens[0]
    if not literal.endswith(")"):
        raise at(source, offset, "незакрытая строка q(...), ожидается ')'")
    return literal[2:-1]


def _comment(source, offset, tokens):
    """Диагностировать незакрытый комментарий у его начала."""
    if not tokens[0].endswith("}}"):
        raise at(source, offset, "незакрытый комментарий, ожидается '}}'")


def _collection(opening, item, closing):
    """Распознать пустую или разделённую запятыми коллекцию."""
    nonempty = item + pp.ZeroOrMore(_mark(",") - item)
    items = (pp.FollowedBy(closing) | nonempty).set_name(
        f"{item.name} или {closing!r}"
    )
    return _mark(opening) - items - _mark(closing)


def _missing_argument(source, offset, tokens):
    """Указать на закрывающую черту, встретившуюся вместо аргумента."""
    raise at(source, offset, "пропущен аргумент перед '|'")


def _expression(value):
    """Разобрать сложение и две записи функции min."""
    plus, minimum_op = pp.Literal("+"), pp.Keyword("min")
    closing = pp.Literal("|") + ~(plus | minimum_op)
    argument = closing.set_parse_action(_missing_argument) | value
    add = plus - argument - argument
    more = pp.ZeroOrMore(_mark(",") - value)
    call = _mark("(") - value - _mark(",") - value - more - _mark(")")
    minimum = minimum_op - (call | (argument - argument))
    body = (add | minimum).set_name("'+' или 'min'")
    expression = _mark("|") - body - _mark("|")
    return expression.set_parse_action(
        lambda s, pos, t: Call(t[0], tuple(t[1:]), pos)
    )


def _grammar():
    """Построить правила для значений, объявлений и полного документа."""
    value = pp.Forward().set_name("значение")
    name = pp.Regex(r"[_a-zA-Z][_a-zA-Z0-9]*").set_name("имя")
    name.set_parse_action(lambda s, pos, t: Name(t[0], pos))
    integer = pp.Regex(r"[+-]?(?:[1-9][0-9]*|0)(?![_a-zA-Z0-9])")
    integer.set_parse_action(lambda t: int(Decimal(t[0])))
    string = pp.Regex(r"q\([^)]*(?:\)|\Z)").set_parse_action(_string)
    entry = (name - _mark(":") - value).set_parse_action(
        lambda t: Binding(t[0], t[1])
    )
    entry.set_name("имя ключа")
    table = _collection("$[", entry, "]").set_parse_action(
        lambda t: Table(tuple(t))
    )
    array = _collection("<<", value, ">>").set_parse_action(
        lambda t: [list(t)]
    )
    alternatives = string | integer | array | table | _expression(value) | name
    value <<= alternatives.set_name("значение")
    declaration = (name + pp.Suppress(pp.Keyword("is"))) - value - _mark(";")
    declaration.set_parse_action(lambda t: Binding(t[0], t[1]))
    end = pp.StringEnd().set_name("конец ввода")
    tail = (end | (value - end)).set_name("значение или конец ввода")
    document = pp.Group(pp.ZeroOrMore(declaration)) + tail
    comment = pp.Regex(r"\{\{![\s\S]*?(?:\}\}|\Z)").set_parse_action(_comment)
    document.ignore(comment)
    return document.parse_with_tabs()


_GRAMMAR = _grammar()


def parse(source: str) -> Document:
    """Разобрать весь документ или сообщить позицию синтаксической ошибки."""
    try:
        tokens = _GRAMMAR.parse_string(source)
    except pp.ParseBaseException as error:
        expected = error.msg.removeprefix("Expected ")
        message = f"синтаксическая ошибка, ожидается {expected}"
        raise at(source, error.loc, message) from None
    declarations, *values = tokens
    return Document(tuple(declarations), values[0] if values else None)
