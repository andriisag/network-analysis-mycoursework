# Базовий абстрактний клас для алгоритмів аналізу мережі.

from __future__ import annotations

from abc import ABC, abstractmethod

from ..exceptions import NodeNotFoundError
from ..model import Network, Path


# Базовий клас аналізатора графа.
# Визначає інтерфейс обходу (traverse) та пошуку маршруту (find_path),
# а також спільні методи розрахунку компонент зв'язності, ступенів вузлів
# та зведеної статистики мережі.
class NetworkAnalyzer(ABC):

    name = "Абстрактний аналізатор"

    def __init__(self, network: Network):
        self._network = network

    @property
    def network(self) -> Network:
        return self._network

    @abstractmethod
    def traverse(self, start: str) -> list[str]:
        # Повертає список вузлів компоненти зв'язності у порядку їх обходу від start
        pass

    @abstractmethod
    def find_path(self, source: str, target: str) -> Path:
        # Шукає шлях між source і target або генерує NoPathError
        pass

    def _require(self, *node_ids: str) -> None:
        # Перевіряє наявність переданих вузлів у мережі
        for node_id in node_ids:
            if not self._network.has_node(node_id):
                raise NodeNotFoundError(node_id)

    def _build_path(self, node_ids: list[str]) -> Path:
        # Формує об'єкт Path із послідовності вузлів та підраховує сумарну вагу
        total = 0.0
        for a, b in zip(node_ids, node_ids[1:]):
            total += self._network.get_connection(a, b).weight
        return Path(tuple(node_ids), total)

    @staticmethod
    def _restore(parent: dict, target: str) -> list[str]:
        # Відновлює послідовність вузлів маршруту за словником попередніх вершин
        route = []
        current = target
        while current is not None:
            route.append(current)
            current = parent[current]
        route.reverse()
        return route

    def connected_components(self) -> list[list[str]]:
        # Знаходить усі компоненти зв'язності графа.
        # Компоненти сортуються за спаданням розміру, а при рівній кількості
        # елементів - за лексикографічним порядком першого вузла.
        visited: set[str] = set()
        components: list[list[str]] = []
        for node_id in self._network.node_ids:
            if node_id in visited:
                continue
            component = self.traverse(node_id)
            visited.update(component)
            components.append(sorted(component))
        components.sort(key=lambda c: (-len(c), c[0]))
        return components

    def is_connected(self) -> bool:
        # Перевіряє, чи є граф зв'язним (порожній граф або з однією компонентою)
        return len(self.connected_components()) <= 1

    def degree_ranking(self, top: int | None = None) -> list[tuple[str, int]]:
        # Повертає список пар (id_вузла, ступінь), відсортований за спаданням ступеня
        ranking = [(nid, self._network.degree(nid)) for nid in self._network.node_ids]
        ranking.sort(key=lambda pair: (-pair[1], pair[0]))
        return ranking if top is None else ranking[:max(top, 0)]

    def most_connected_nodes(self) -> tuple[int, list[str]]:
        # Повертає максимальний ступінь у графі та список усіх вузлів із цим ступенем
        ranking = self.degree_ranking()
        if not ranking:
            return 0, []
        best = ranking[0][1]
        return best, [nid for nid, degree in ranking if degree == best]

    def summary(self) -> dict:
        # Повертає словник з основними метриками графа
        n = self._network.node_count
        m = self._network.connection_count
        components = self.connected_components()
        max_degree, leaders = self.most_connected_nodes()
        return {
            "nodes": n,
            "connections": m,
            "components": len(components),
            "largest_component": len(components[0]) if components else 0,
            "is_connected": len(components) <= 1,
            "max_degree": max_degree,
            "most_connected": leaders,
            "average_degree": round(2 * m / n, 3) if n else 0.0,
            "density": round(2 * m / (n * (n - 1)), 4) if n > 1 else 0.0,
        }
