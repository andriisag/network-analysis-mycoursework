# Реєстр доступних аналізаторів мережі та функції їх створення.

from __future__ import annotations

from ..exceptions import InvalidParameterError
from ..model import Network
from .base import NetworkAnalyzer
from .bfs import BFSAnalyzer
from .dfs import DFSAnalyzer
from .dijkstra import DijkstraAnalyzer

_REGISTRY: dict[str, type[NetworkAnalyzer]] = {
    "bfs": BFSAnalyzer,
    "dfs": DFSAnalyzer,
    "dijkstra": DijkstraAnalyzer,
}


def available_analyzers() -> list[str]:
    # Повертає список ключів зареєстрованих алгоритмів аналізу
    return list(_REGISTRY)


def create_analyzer(kind: str, network: Network) -> NetworkAnalyzer:
    # Створює екземпляр аналізатора за його назвою ('bfs', 'dfs', 'dijkstra')
    try:
        return _REGISTRY[kind.strip().lower()](network)
    except (KeyError, AttributeError):
        raise InvalidParameterError(
            f"Невідомий аналізатор {kind!r}. Доступні: {', '.join(_REGISTRY)}") from None


def create_all(network: Network) -> list[NetworkAnalyzer]:
    # Створює екземпляри всіх доступних аналізаторів для заданої мережі
    return [cls(network) for cls in _REGISTRY.values()]


__all__ = ["NetworkAnalyzer", "BFSAnalyzer", "DFSAnalyzer", "DijkstraAnalyzer",
           "available_analyzers", "create_analyzer", "create_all"]
