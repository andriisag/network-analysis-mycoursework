# Модель вузла графа.

from __future__ import annotations

from ..exceptions import InvalidNodeError


# Представляє окремий вузол мережі з унікальним ідентифікатором,
# назвою та словником додаткових атрибутів.
class Node:

    __slots__ = ("_id", "_name", "_attributes")

    def __init__(self, node_id: str, name: str | None = None,
                 attributes: dict | None = None):
        self._id = self.validate_id(node_id)
        # За відсутності окремої назви використовуємо id
        self._name = name.strip() if isinstance(name, str) and name.strip() else self._id
        self._attributes = dict(attributes) if attributes else {}

    @staticmethod
    def validate_id(node_id) -> str:
        # Перевіряє, що ідентифікатор є непорожнім рядком
        if not isinstance(node_id, str) or not node_id.strip():
            raise InvalidNodeError(
                f"Ідентифікатор вузла має бути непорожнім рядком, отримано: {node_id!r}")
        return node_id.strip()

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def attributes(self) -> dict:
        # Повертаємо поверхневу копію словника атрибутів
        return dict(self._attributes)

    def set_attribute(self, key: str, value) -> None:
        # Встановлює або оновлює значення атрибута вузла
        self._attributes[key] = value

    def __eq__(self, other) -> bool:
        return isinstance(other, Node) and self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)

    def __repr__(self) -> str:
        return f"Node({self._id!r})"

    def __str__(self) -> str:
        return self._name
