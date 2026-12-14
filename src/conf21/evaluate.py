"""Подстановка констант и вычисление выражений до записи TOML."""

from .errors import at
from .model import Binding, Call, Data, Document, Name, Node, Table


class Evaluator:
    """Область констант одного документа и привязка ошибок к его тексту."""

    def __init__(self, source: str):
        self.source = source
        self.constants: dict[str, Data] = {}

    def _bind(self, entries: tuple[Binding, ...], target, kind: str) -> None:
        """Последовательно вычислить именованные значения без повторов."""
        for entry in entries:
            name = entry.name
            if name.text in target:
                raise at(
                    self.source, name.offset,
                    f"повторное определение {kind} '{name.text}'",
                )
            target[name.text] = self.value(entry.value)

    def _call(self, node: Call) -> int:
        """Сложить два целых числа или найти минимум среди аргументов."""
        operands = [self.value(argument) for argument in node.arguments]
        if not all(isinstance(item, int) for item in operands):
            raise at(
                self.source, node.offset,
                f"операция '{node.operator}' принимает только целые числа",
            )
        return sum(operands) if node.operator == "+" else min(operands)

    def value(self, node: Node) -> Data:
        """Вычислить узел дерева с учётом уже объявленных констант."""
        if isinstance(node, Name):
            if node.text not in self.constants:
                raise at(
                    self.source, node.offset,
                    f"неизвестная константа '{node.text}'",
                )
            return self.constants[node.text]
        if isinstance(node, Call):
            return self._call(node)
        if isinstance(node, list):
            return [self.value(item) for item in node]
        if isinstance(node, Table):
            result: dict[str, Data] = {}
            self._bind(node.entries, result, "ключа")
            return result
        return node

    def document(self, document: Document) -> dict[str, Data]:
        """Вычислить объявления по порядку и сформировать корневую таблицу."""
        self._bind(document.constants, self.constants, "константы")
        if document.root is None:
            return {}
        root = self.value(document.root)
        return root if isinstance(root, dict) else {"value": root}
