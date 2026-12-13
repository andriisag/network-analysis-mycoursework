# Модель зваженого ребра між вузлами мережі.

from __future__ import annotations

import math

from ..exceptions import InvalidConnectionError
from .node import Node


# Неорієнтований зв'язок між двома вузлами з додатною вагою (за замовчуванням 1.0).
class Connection:

    __slots__ = ("_source", "_target", "_weight")

    def __init__(self, source: Node, target: Node, weight: float = 1.0):
        if source == target:
            raise InvalidConnectionError(
                f"Вузол '{source.id}' не можна з'єднати сам із собою (петлі заборонені)")
        self._source = source
        self._target = target
        self._weight = self.validate_weight(weight)

    @staticmethod
    def validate_weight(weight) -> float:
        # Перевіряє, що вага є скінченним додатним числом.
        # Виключаємо bool окремо, оскільки в Python bool є підкласом int
        if isinstance(weight, bool) or not isinstance(weight, (int, float)):
            raise InvalidConnectionError(f"Вага має бути числом, отримано: {weight!r}")
        if not math.isfinite(weight) or weight <= 0:
            raise InvalidConnectionError(
                f"Вага має бути скінченним додатним числом, отримано: {weight}")
        return float(weight)

    @property
    def source(self) -> Node:
        return self._source

    @property
    def target(self) -> Node:
        return self._target

    @property
    def weight(self) -> float:
        return self._weight

    def set_weight(self, weight: float) -> None:
        # Оновлює вагу ребра після валідації
        self._weight = self.validate_weight(weight)

    def other(self, node: Node) -> Node:
        # Повертає протилежний кінець ребра відносно переданого вузла
        if node == self._source:
            return self._target
        if node == self._target:
            return self._source
        raise InvalidConnectionError(f"Вузол '{node.id}' не належить цьому зв'язку")

    @property
    def key(self) -> frozenset:
        # Невпорядкована пара ідентифікаторів кінцевих вузлів
        return frozenset((self._source.id, self._target.id))

    def __eq__(self, other) -> bool:
        return isinstance(other, Connection) and self.key == other.key

    def __hash__(self) -> int:
        return hash(self.key)

    def __repr__(self) -> str:
        return f"Connection({self._source.id!r} — {self._target.id!r}, w={self._weight:g})"
