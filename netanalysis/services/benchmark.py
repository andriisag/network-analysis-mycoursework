# Тестування швидкодії та порівняння результатів роботи аналізаторів.

from __future__ import annotations

import random
import time
from dataclasses import dataclass

from ..analyzers.base import NetworkAnalyzer
from ..exceptions import InvalidParameterError, NoPathError
from ..model import Network, Path


# Результати вимірювання одного алгоритму пошуку шляху.
@dataclass(frozen=True)
class BenchmarkResult:
    analyzer: str
    pairs: int
    found: int
    not_found: int
    avg_ms: float
    avg_edges: float
    avg_weight: float


# Порівнює час виконання та характеристики знайдених маршрутів для списку аналізаторів.
class AnalyzerBenchmark:

    def __init__(self, network: Network, analyzers: list[NetworkAnalyzer],
                 pairs: int = 50, repeats: int = 3, seed: int = 1):
        if network.node_count < 2:
            raise InvalidParameterError("Для порівняння потрібно щонайменше 2 вузли")
        if not analyzers:
            raise InvalidParameterError("Список аналізаторів порожній")
        if pairs < 1 or repeats < 1:
            raise InvalidParameterError("pairs і repeats мають бути ≥ 1")
        self._network = network
        self._analyzers = analyzers
        self._repeats = repeats
        self._pairs = self._pick_pairs(pairs, seed)

    def _pick_pairs(self, count: int, seed: int) -> list[tuple[str, str]]:
        rng = random.Random(seed)
        ids = self._network.node_ids
        return [tuple(rng.sample(ids, 2)) for _ in range(count)]

    def run(self) -> list[BenchmarkResult]:
        return [self._measure(analyzer) for analyzer in self._analyzers]

    def _measure(self, analyzer: NetworkAnalyzer) -> BenchmarkResult:
        best_time = float("inf")
        found = not_found = 0
        total_edges = total_weight = 0.0

        for repeat in range(self._repeats):
            started = time.perf_counter()
            local_found = local_not_found = 0
            local_edges = local_weight = 0.0
            for source, target in self._pairs:
                try:
                    path = analyzer.find_path(source, target)
                except NoPathError:
                    local_not_found += 1
                else:
                    local_found += 1
                    local_edges += path.edge_count
                    local_weight += path.total_weight
            elapsed = time.perf_counter() - started
            best_time = min(best_time, elapsed)
            if repeat == 0:
                found, not_found = local_found, local_not_found
                total_edges, total_weight = local_edges, local_weight

        return BenchmarkResult(
            analyzer=analyzer.name,
            pairs=len(self._pairs),
            found=found,
            not_found=not_found,
            avg_ms=best_time / len(self._pairs) * 1000,
            avg_edges=total_edges / found if found else 0.0,
            avg_weight=total_weight / found if found else 0.0,
        )

    @staticmethod
    def compare_on_pair(analyzers: list[NetworkAnalyzer], source: str,
                        target: str) -> dict[str, Path | None]:
        # Повертає маршрути між двома вузлами для кожного переданого аналізатора
        result: dict[str, Path | None] = {}
        for analyzer in analyzers:
            try:
                result[analyzer.name] = analyzer.find_path(source, target)
            except NoPathError:
                result[analyzer.name] = None
        return result
