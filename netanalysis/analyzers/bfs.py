# Аналіз графа за допомогою пошуку в ширину (BFS).

from __future__ import annotations

from collections import deque

from ..exceptions import NoPathError
from ..model import Path
from .base import NetworkAnalyzer


# Реалізація обходу графа та пошуку найкоротшого за кількістю ребер шляху (BFS).
class BFSAnalyzer(NetworkAnalyzer):

    name = "BFS"

    def traverse(self, start: str) -> list[str]:
        self._require(start)
        visited = {start}
        order = []
        queue = deque([start])
        while queue:
            current = queue.popleft()
            order.append(current)
            for neighbor in self._network.neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return order

    def find_path(self, source: str, target: str) -> Path:
        self._require(source, target)
        if source == target:
            return Path((source,), 0.0)

        # Словник попередніх вершин водночас використовується для відстеження відвіданих вузлів
        parent = {source: None}
        queue = deque([source])
        while queue:
            current = queue.popleft()
            if current == target:
                break
            for neighbor in self._network.neighbors(current):
                if neighbor not in parent:
                    parent[neighbor] = current
                    queue.append(neighbor)

        if target not in parent:
            raise NoPathError(source, target)
        return self._build_path(self._restore(parent, target))
