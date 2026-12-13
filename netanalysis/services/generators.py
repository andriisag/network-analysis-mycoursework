# Генерація випадкових графів заданого розміру.

from __future__ import annotations

import random

from ..exceptions import InvalidParameterError
from ..model import Network


def generate_random_network(nodes: int, edges: int, seed: int | None = None,
                            weighted: bool = True, max_weight: int = 10) -> Network:
    # Генерує випадковий неорієнтований граф із вказаною кількістю вузлів та ребер
    if not isinstance(nodes, int) or nodes < 1:
        raise InvalidParameterError("Кількість вузлів має бути цілим числом ≥ 1")
    if not isinstance(edges, int) or edges < 0:
        raise InvalidParameterError("Кількість зв'язків має бути цілим числом ≥ 0")
    if max_weight < 1:
        raise InvalidParameterError("max_weight має бути ≥ 1")
    max_edges = nodes * (nodes - 1) // 2
    if edges > max_edges:
        raise InvalidParameterError(
            f"Для {nodes} вузлів можливо щонайбільше {max_edges} зв'язків, запитано {edges}")

    rng = random.Random(seed)
    network = Network(f"Випадкова мережа ({nodes} вузлів)")
    width = len(str(nodes - 1))
    ids = [f"N{i:0{width}d}" for i in range(nodes)]
    for node_id in ids:
        network.add_node(node_id)

    all_pairs = [(i, j) for i in range(nodes) for j in range(i + 1, nodes)]
    for i, j in sorted(rng.sample(all_pairs, edges)):
        weight = rng.randint(1, max_weight) if weighted else 1
        network.add_connection(ids[i], ids[j], weight)
    return network
