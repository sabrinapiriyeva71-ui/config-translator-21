"""Узлы синтаксического дерева и типы вычисленных значений."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias


@dataclass(frozen=True)
class Name:
    """Имя и его позиция в исходном тексте."""

    text: str
    offset: int


@dataclass(frozen=True)
class Binding:
    """Пара из имени и значения в словаре или объявлении."""

    name: Name
    value: Node


@dataclass(frozen=True)
class Table:
    """Пары словаря в порядке записи, включая возможные повторы."""

    entries: tuple[Binding, ...]


@dataclass(frozen=True)
class Call:
    """Префиксная операция с аргументами и позицией в тексте."""

    operator: str
    arguments: tuple[Node, ...]
    offset: int


Node: TypeAlias = int | str | Name | Table | Call | list["Node"]
Data: TypeAlias = int | str | list["Data"] | dict[str, "Data"]


@dataclass(frozen=True)
class Document:
    """Объявления констант и итоговое значение конфигурации."""

    constants: tuple[Binding, ...]
    root: Node | None
