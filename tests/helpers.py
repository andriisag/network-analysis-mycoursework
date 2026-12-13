# Допоміжні функції для створення тестових графів.

from netanalysis import Network


def make_sample_network() -> Network:
    # Створює тестовий граф із трьома компонентами зв'язності: {A,B,C,D,E}, {F,G} та {H}
    net = Network("Тестова")
    for node_id in "ABCDEFGH":
        net.add_node(node_id)
    net.add_connection("A", "B", 2)
    net.add_connection("A", "C", 1)
    net.add_connection("B", "D", 1)
    net.add_connection("C", "D", 10)
    net.add_connection("B", "E", 3)
    net.add_connection("F", "G", 5)
    return net


def make_weight_trap_network() -> Network:
    # Граф, у якому пряме ребро S-T має більшу вагу (10), ніж обхідний шлях S-X-Y-T (3)
    net = Network("Пастка ваг")
    for node_id in "SXYT":
        net.add_node(node_id)
    net.add_connection("S", "T", 10)
    net.add_connection("S", "X", 1)
    net.add_connection("X", "Y", 1)
    net.add_connection("Y", "T", 1)
    return net
