# Модульні тести класів Node, Connection, Path та Network.

import unittest

from netanalysis import Connection, Network, Node, Path
from netanalysis.exceptions import (DuplicateConnectionError, DuplicateNodeError,
                                    InvalidConnectionError, InvalidNodeError,
                                    NodeNotFoundError)
from tests.helpers import make_sample_network


class NodeTests(unittest.TestCase):
    def test_normal(self):
        node = Node("  A  ", "Аня", {"age": 20})
        self.assertEqual(node.id, "A")
        self.assertEqual(node.name, "Аня")

    def test_name_defaults_to_id(self):
        self.assertEqual(Node("X").name, "X")

    def test_attributes_are_encapsulated(self):
        node = Node("A", attributes={"k": 1})
        node.attributes["k"] = 999
        self.assertEqual(node.attributes["k"], 1)
        node.set_attribute("k", 2)
        self.assertEqual(node.attributes["k"], 2)

    def test_equality_by_id(self):
        self.assertEqual(Node("A", "one"), Node("A", "two"))
        self.assertEqual(len({Node("A"), Node("A")}), 1)

    def test_invalid_ids(self):
        for bad in ("", "   ", None, 5):
            with self.subTest(bad=bad), self.assertRaises(InvalidNodeError):
                Node(bad)


class ConnectionTests(unittest.TestCase):
    def setUp(self):
        self.a, self.b = Node("A"), Node("B")

    def test_normal_and_default_weight(self):
        self.assertEqual(Connection(self.a, self.b).weight, 1.0)
        self.assertEqual(Connection(self.a, self.b, 2).weight, 2.0)

    def test_other_and_undirected_equality(self):
        c = Connection(self.a, self.b)
        self.assertEqual(c.other(self.a), self.b)
        self.assertEqual(c.other(self.b), self.a)
        self.assertEqual(c, Connection(self.b, self.a))
        with self.assertRaises(InvalidConnectionError):
            c.other(Node("Z"))

    def test_self_loop_rejected(self):
        with self.assertRaises(InvalidConnectionError):
            Connection(self.a, Node("A"))

    def test_invalid_weights(self):
        for bad in (0, -1, float("inf"), float("nan"), "5", None, True):
            with self.subTest(bad=bad), self.assertRaises(InvalidConnectionError):
                Connection(self.a, self.b, bad)

    def test_tiny_positive_weight_is_ok(self):
        self.assertEqual(Connection(self.a, self.b, 1e-9).weight, 1e-9)

    def test_set_weight_validates(self):
        c = Connection(self.a, self.b)
        c.set_weight(7)
        self.assertEqual(c.weight, 7.0)
        with self.assertRaises(InvalidConnectionError):
            c.set_weight(-3)
        self.assertEqual(c.weight, 7.0)


class PathTests(unittest.TestCase):
    def test_properties(self):
        p = Path(("A", "B", "C"), 5.0)
        self.assertEqual((p.start, p.end, p.edge_count, len(p)), ("A", "C", 2, 3))
        self.assertIn("A → B → C", str(p))

    def test_single_node_path(self):
        self.assertEqual(Path(("A",), 0.0).edge_count, 0)

    def test_empty_path_rejected(self):
        with self.assertRaises(Exception):
            Path((), 0.0)

    def test_immutable(self):
        with self.assertRaises(Exception):
            Path(("A",), 0.0).total_weight = 5


class NetworkTests(unittest.TestCase):
    def test_counts_and_neighbors(self):
        net = make_sample_network()
        self.assertEqual(net.node_count, 8)
        self.assertEqual(net.connection_count, 6)
        self.assertEqual(net.neighbors("B"), ["A", "D", "E"])
        self.assertEqual(net.degree("B"), 3)
        self.assertEqual(net.degree("H"), 0)
        self.assertEqual(len(net.connections), 6)

    def test_empty_network(self):
        net = Network()
        self.assertEqual((net.node_count, net.connection_count), (0, 0))
        self.assertEqual(net.connections, [])

    def test_duplicate_node(self):
        net = Network(); net.add_node("A")
        with self.assertRaises(DuplicateNodeError):
            net.add_node("A")

    def test_unknown_node(self):
        net = make_sample_network()
        for action in (lambda: net.get_node("Z"), lambda: net.neighbors("Z"),
                       lambda: net.degree("Z"), lambda: net.add_connection("A", "Z"),
                       lambda: net.remove_node("Z")):
            with self.assertRaises(NodeNotFoundError):
                action()

    def test_duplicate_connection_in_both_directions(self):
        net = make_sample_network()
        for a, b in (("A", "B"), ("B", "A")):
            with self.assertRaises(DuplicateConnectionError):
                net.add_connection(a, b)

    def test_remove_connection(self):
        net = make_sample_network()
        net.remove_connection("A", "B")
        self.assertFalse(net.has_connection("B", "A"))
        self.assertEqual(net.connection_count, 5)
        with self.assertRaises(InvalidConnectionError):
            net.remove_connection("A", "B")

    def test_remove_node_removes_its_connections(self):
        net = make_sample_network()
        net.remove_node("B")
        self.assertFalse(net.has_node("B"))
        self.assertEqual(net.connection_count, 3)
        self.assertNotIn("B", net.neighbors("A"))

    def test_shared_connection_object(self):
        net = make_sample_network()
        net.get_connection("A", "B").set_weight(9)
        self.assertEqual(net.get_connection("B", "A").weight, 9.0)

    def test_is_weighted(self):
        self.assertTrue(make_sample_network().is_weighted)
        net = Network(); net.add_node("A"); net.add_node("B"); net.add_connection("A", "B")
        self.assertFalse(net.is_weighted)


if __name__ == "__main__":
    unittest.main()
