# Клас Network для представлення неорієнтованого зваженого графа.

from __future__ import annotations

from ..exceptions import (DuplicateConnectionError, DuplicateNodeError,
                          InvalidConnectionError, NodeNotFoundError)
from .connection import Connection
from .node import Node


# Неорієнтований зважений граф на основі списку суміжності.
# Вузли зберігаються у словнику _nodes, а ребра - у двовимірному словнику
# _adjacency[u][v] = Connection. Для кожної пари з'єднаних вузлів обидва
# напрямки (u -> v та v -> u) посилаються на один і той самий екземпляр Connection.
class Network:

    def __init__(self, name: str = "Мережа"):
        self._name = name
        self._nodes: dict[str, Node] = {}
        self._adjacency: dict[str, dict[str, Connection]] = {}

    # Робота з вузлами
    def add_node(self, node_or_id, name: str | None = None,
                 attributes: dict | None = None) -> Node:
        # Додає готовий об'єкт Node або створює новий за ідентифікатором
        node = node_or_id if isinstance(node_or_id, Node) else Node(node_or_id, name, attributes)
        if node.id in self._nodes:
            raise DuplicateNodeError(node.id)
        self._nodes[node.id] = node
        self._adjacency[node.id] = {}
        return node

    def get_node(self, node_id: str) -> Node:
        try:
            return self._nodes[node_id]
        except (KeyError, TypeError):
            raise NodeNotFoundError(node_id) from None

    def has_node(self, node_id: str) -> bool:
        return node_id in self._nodes

    def remove_node(self, node_id: str) -> None:
        # Видаляє вузол та всі інцидентні йому ребра
        self.get_node(node_id)
        for neighbor_id in list(self._adjacency[node_id]):
            del self._adjacency[neighbor_id][node_id]
        del self._adjacency[node_id]
        del self._nodes[node_id]

    # Робота зі зв'язками
    def add_connection(self, source_id: str, target_id: str,
                       weight: float = 1.0) -> Connection:
        # Створює неорієнтоване ребро між двома наявними вузлами
        source = self.get_node(source_id)
        target = self.get_node(target_id)
        connection = Connection(source, target, weight)
        if target_id in self._adjacency[source_id]:
            raise DuplicateConnectionError(
                f"Зв'язок '{source_id}' — '{target_id}' уже існує")
        self._adjacency[source_id][target_id] = connection
        self._adjacency[target_id][source_id] = connection
        return connection

    def get_connection(self, source_id: str, target_id: str) -> Connection:
        self.get_node(source_id)
        self.get_node(target_id)
        try:
            return self._adjacency[source_id][target_id]
        except KeyError:
            raise InvalidConnectionError(
                f"Зв'язку '{source_id}' — '{target_id}' не існує") from None

    def has_connection(self, source_id: str, target_id: str) -> bool:
        return target_id in self._adjacency.get(source_id, {})

    def remove_connection(self, source_id: str, target_id: str) -> None:
        self.get_connection(source_id, target_id)
        del self._adjacency[source_id][target_id]
        del self._adjacency[target_id][source_id]

    # Запити та властивості графа
    def neighbors(self, node_id: str) -> list[str]:
        # Повертає відсортований список id сусідніх вузлів
        self.get_node(node_id)
        return sorted(self._adjacency[node_id])

    def degree(self, node_id: str) -> int:
        # Повертає ступінь вузла (кількість інцидентних ребер)
        self.get_node(node_id)
        return len(self._adjacency[node_id])

    @property
    def name(self) -> str:
        return self._name

    @property
    def node_ids(self) -> list[str]:
        return sorted(self._nodes)

    @property
    def nodes(self) -> list[Node]:
        return [self._nodes[i] for i in self.node_ids]

    @property
    def connections(self) -> list[Connection]:
        # Повертає список усіх унікальних ребер графа
        result = []
        for node_id in self.node_ids:
            for neighbor_id, connection in sorted(self._adjacency[node_id].items()):
                if node_id < neighbor_id:
                    result.append(connection)
        return result

    @property
    def node_count(self) -> int:
        return len(self._nodes)

    @property
    def connection_count(self) -> int:
        return sum(len(n) for n in self._adjacency.values()) // 2

    @property
    def is_weighted(self) -> bool:
        return any(c.weight != 1.0 for c in self.connections)

    def __len__(self) -> int:
        return len(self._nodes)

    def __repr__(self) -> str:
        return (f"Network({self._name!r}: вузлів={self.node_count}, "
                f"зв'язків={self.connection_count})")
