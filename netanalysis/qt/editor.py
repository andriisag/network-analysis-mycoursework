# Модель стану графічного редактора: координати вузлів та виділення елементів.

from __future__ import annotations

import math
import pathlib

from ..exceptions import NodeNotFoundError
from ..model import Network, Node, Path
from ..services import NetworkStorage

PALETTE = ["#4C78A8", "#F58518", "#54A24B", "#B279A2", "#E45756",
           "#72B7B2", "#EECA3B", "#9D755D", "#BAB0AC", "#FF9DA6"]


# Кругова розкладка вузлів графа на площині [0, 1] x [0, 1].
class CircleLayout:

    @staticmethod
    def compute(network: Network) -> dict[str, tuple[float, float]]:
        ids = network.node_ids
        n = len(ids)
        if n == 0:
            return {}
        if n == 1:
            return {ids[0]: (0.5, 0.5)}
        pos = {}
        for i, node_id in enumerate(ids):
            angle = 2 * math.pi * i / n - math.pi / 2
            pos[node_id] = (0.5 + 0.42 * math.cos(angle),
                            0.5 + 0.42 * math.sin(angle))
        return pos


def _segment_distance(px: float, py: float, x1: float, y1: float,
                      x2: float, y2: float) -> float:
    # Обчислює найкоротшу відстань від точки (px, py) до відрізка (x1, y1)-(x2, y2)
    dx, dy = x2 - x1, y2 - y1
    length_sq = dx * dx + dy * dy
    if length_sq == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / length_sq))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


# Зберігає поточну мережу, координати вузлів на полотні та стан підсвічування.
class GraphEditor:

    NODE_RADIUS = 20
    EDGE_TOLERANCE = 7

    def __init__(self, network: Network | None = None):
        self._network = network if network is not None else Network("Нова мережа")
        self._positions: dict[str, tuple[float, float]] = {}
        self.path: Path | None = None
        self.visited: list[str] = []
        self.components: list[list[str]] = []
        self.leaders: set[str] = set()

    @property
    def network(self) -> Network:
        return self._network

    def position(self, node_id: str) -> tuple[float, float]:
        try:
            return self._positions[node_id]
        except KeyError:
            raise NodeNotFoundError(node_id) from None

    @property
    def component_colors(self) -> dict[str, str]:
        # Словник кольорів вузлів відповідно до їхніх компонент зв'язності
        colors = {}
        for index, component in enumerate(self.components):
            for node_id in component:
                colors[node_id] = PALETTE[index % len(PALETTE)]
        return colors

    def clear_highlights(self) -> None:
        self.path = None
        self.visited = []
        self.components = []
        self.leaders = set()

    # Редагування структури та координат
    def suggest_node_id(self) -> str:
        # Генерує вільний ідентифікатор вузла виду V1, V2, ...
        number = self._network.node_count + 1
        while self._network.has_node(f"V{number}"):
            number += 1
        return f"V{number}"

    def add_node(self, x: float, y: float, node_id: str | None = None) -> Node:
        node = self._network.add_node(node_id if node_id else self.suggest_node_id())
        self._positions[node.id] = (float(x), float(y))
        self.clear_highlights()
        return node

    def remove_node(self, node_id: str) -> None:
        self._network.remove_node(node_id)
        self._positions.pop(node_id, None)
        self.clear_highlights()

    def connect(self, source_id: str, target_id: str, weight: float = 1.0):
        connection = self._network.add_connection(source_id, target_id, weight)
        self.clear_highlights()
        return connection

    def remove_connection(self, source_id: str, target_id: str) -> None:
        self._network.remove_connection(source_id, target_id)
        self.clear_highlights()

    def set_weight(self, source_id: str, target_id: str, weight: float) -> None:
        self._network.get_connection(source_id, target_id).set_weight(weight)
        self.clear_highlights()

    def move_node(self, node_id: str, x: float, y: float) -> None:
        # Змінює координати вузла на полотні без скидання результатів аналізу
        self._network.get_node(node_id)
        self._positions[node_id] = (float(x), float(y))

    # Пошук елементів за координатами курсора
    def node_at(self, x: float, y: float) -> str | None:
        # Повертає id вузла в точці (x, y) або None
        best_id, best_dist = None, float("inf")
        for node_id, (nx, ny) in self._positions.items():
            dist = math.hypot(x - nx, y - ny)
            if dist <= self.NODE_RADIUS + 2 and dist < best_dist:
                best_id, best_dist = node_id, dist
        return best_id

    def edge_at(self, x: float, y: float) -> tuple[str, str] | None:
        # Повертає пару id вузлів ребра поблизу точки (x, y) або None
        best_pair, best_dist = None, float("inf")
        for connection in self._network.connections:
            a, b = connection.source.id, connection.target.id
            (x1, y1), (x2, y2) = self._positions[a], self._positions[b]
            dist = _segment_distance(x, y, x1, y1, x2, y2)
            if dist <= self.EDGE_TOLERANCE and dist < best_dist:
                best_pair, best_dist = (a, b), dist
        return best_pair

    # Розташування вузлів та робота з файлами
    def auto_layout(self, width: float, height: float, margin: float = 60) -> None:
        # Автоматично розраховує координати вузлів по колу у межах полотна
        raw = CircleLayout.compute(self._network)
        self._positions = {
            node_id: (margin + x * (width - 2 * margin),
                      margin + y * (height - 2 * margin))
            for node_id, (x, y) in raw.items()}

    def set_network(self, network: Network, width: float = 800, height: float = 600) -> None:
        # Встановлює нову мережу та відновлює координати з атрибутів x/y або виконує авторозкладку
        self._network = network
        self.clear_highlights()
        positions = {}
        for node in network.nodes:
            x, y = node.attributes.get("x"), node.attributes.get("y")
            if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                positions[node.id] = (float(x), float(y))
        if len(positions) == network.node_count:
            self._positions = positions
        else:
            self.auto_layout(width, height)

    def save(self, path) -> pathlib.Path:
        # Зберігає мережу у файл JSON разом із поточними координатами вузлів
        for node_id, (x, y) in self._positions.items():
            node = self._network.get_node(node_id)
            node.set_attribute("x", round(x, 1))
            node.set_attribute("y", round(y, 1))
        return NetworkStorage.save(self._network, path)

    def load(self, path, width: float = 800, height: float = 600) -> None:
        self.set_network(NetworkStorage.load(path), width, height)
