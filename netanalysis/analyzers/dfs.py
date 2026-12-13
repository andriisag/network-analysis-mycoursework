# Аналіз графа за допомогою пошуку в глибину (DFS).

from __future__ import annotations

from ..exceptions import NoPathError
from ..model import Path
from .base import NetworkAnalyzer


# Ітеративна реалізація обходу графа та пошуку шляху в глибину (DFS).
class DFSAnalyzer(NetworkAnalyzer):

    name = "DFS"

    def traverse(self, start: str) -> list[str]:
        self._require(start)
        visited = set()
        order = []
        stack = [start]
        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            order.append(current)
            # Додаємо сусідів у зворотному порядку, щоб зберегти лексикографічний порядок обходу
            for neighbor in reversed(self._network.neighbors(current)):
                if neighbor not in visited:
                    stack.append(neighbor)
        return order

    def find_path(self, source: str, target: str) -> Path:
        self._require(source, target)
        if source == target:
            return Path((source,), 0.0)

        parent: dict = {}
        stack = [(source, None)]
        while stack:
            current, came_from = stack.pop()
            if current in parent:
                continue
            parent[current] = came_from
            if current == target:
                break
            for neighbor in reversed(self._network.neighbors(current)):
                if neighbor not in parent:
                    stack.append((neighbor, current))

        if target not in parent:
            raise NoPathError(source, target)
        return self._build_path(self._restore(parent, target))
