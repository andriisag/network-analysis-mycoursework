# Структура даних для збереження знайденого маршруту в графі.

from __future__ import annotations

from dataclasses import dataclass

from ..exceptions import NetworkError


# Маршрут у графі: кортеж ідентифікаторів вузлів у порядку проходження та загальна вага.
@dataclass(frozen=True)
class Path:

    nodes: tuple
    total_weight: float

    def __post_init__(self):
        if len(self.nodes) == 0:
            raise NetworkError("Шлях має містити щонайменше один вузол")

    @property
    def start(self) -> str:
        return self.nodes[0]

    @property
    def end(self) -> str:
        return self.nodes[-1]

    @property
    def edge_count(self) -> int:
        # Кількість переходів (ребер) у маршруті
        return len(self.nodes) - 1

    def __len__(self) -> int:
        return len(self.nodes)

    def __str__(self) -> str:
        route = " → ".join(self.nodes)
        return f"{route}  [ребер: {self.edge_count}, вага: {self.total_weight:g}]"
