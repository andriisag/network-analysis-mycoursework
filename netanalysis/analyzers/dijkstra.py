# Пошук шляху з мінімальною сумарною вагою за алгоритмом Дейкстри.

from __future__ import annotations

import heapq

from ..exceptions import NoPathError
from ..model import Path
from .bfs import BFSAnalyzer


# Пошук найкоротшого шляху у зваженому графі з додатними вагами ребер.
class DijkstraAnalyzer(BFSAnalyzer):

    name = "Dijkstra"

    def find_path(self, source: str, target: str) -> Path:
        self._require(source, target)
        if source == target:
            return Path((source,), 0.0)

        distance = {source: 0.0}
        parent = {source: None}
        done = set()
        heap = [(0.0, source)]

        while heap:
            dist, current = heapq.heappop(heap)
            if current in done:
                continue
            done.add(current)
            if current == target:
                break
            for neighbor in self._network.neighbors(current):
                if neighbor in done:
                    continue
                new_dist = dist + self._network.get_connection(current, neighbor).weight
                if new_dist < distance.get(neighbor, float("inf")):
                    distance[neighbor] = new_dist
                    parent[neighbor] = current
                    heapq.heappush(heap, (new_dist, neighbor))

        if target not in done:
            raise NoPathError(source, target)
        return self._build_path(self._restore(parent, target))
