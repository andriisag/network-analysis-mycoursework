# Модульні тести алгоритмів обходу та пошуку шляху (BFS, DFS, Dijkstra).

import unittest

from netanalysis import (BFSAnalyzer, DFSAnalyzer, DijkstraAnalyzer, Network,
                         NetworkAnalyzer, create_all, create_analyzer,
                         generate_random_network)
from netanalysis.exceptions import (InvalidParameterError, NoPathError,
                                    NodeNotFoundError)
from tests.helpers import make_sample_network, make_weight_trap_network


# Перевірка ієрархії аналізаторів та фабричних функцій.
class PolymorphismTests(unittest.TestCase):

    def test_abstract_class_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            NetworkAnalyzer(Network())

    def test_all_are_subclasses(self):
        for analyzer in create_all(make_sample_network()):
            self.assertIsInstance(analyzer, NetworkAnalyzer)

    def test_inheritance_chain(self):
        self.assertTrue(issubclass(DijkstraAnalyzer, BFSAnalyzer))

    def test_same_operation_different_behavior(self):
        net = make_weight_trap_network()
        paths = {a.name: a.find_path("S", "T") for a in create_all(net)}
        self.assertEqual(paths["BFS"].nodes, ("S", "T"))
        self.assertEqual(paths["Dijkstra"].nodes, ("S", "X", "Y", "T"))
        self.assertEqual(paths["BFS"].total_weight, 10.0)
        self.assertEqual(paths["Dijkstra"].total_weight, 3.0)

    def test_factory(self):
        self.assertIsInstance(create_analyzer("BFS", Network()), BFSAnalyzer)
        self.assertIsInstance(create_analyzer(" dfs ", Network()), DFSAnalyzer)
        with self.assertRaises(InvalidParameterError):
            create_analyzer("unknown", Network())


class TraversalTests(unittest.TestCase):
    def setUp(self):
        self.net = make_sample_network()

    def test_bfs_order(self):
        self.assertEqual(BFSAnalyzer(self.net).traverse("A"), ["A", "B", "C", "D", "E"])

    def test_dfs_order(self):
        self.assertEqual(DFSAnalyzer(self.net).traverse("A"), ["A", "B", "D", "C", "E"])

    def test_traverse_stays_in_component(self):
        for analyzer in create_all(self.net):
            self.assertEqual(sorted(analyzer.traverse("F")), ["F", "G"])
            self.assertEqual(analyzer.traverse("H"), ["H"])

    def test_traverse_same_set_for_all(self):
        net = generate_random_network(80, 100, seed=11)
        sets = [set(a.traverse("N00")) for a in create_all(net)]
        self.assertEqual(sets[0], sets[1])
        self.assertEqual(sets[0], sets[2])

    def test_unknown_start(self):
        for analyzer in create_all(self.net):
            with self.assertRaises(NodeNotFoundError):
                analyzer.traverse("Z")

    def test_long_chain_does_not_overflow(self):
        net = Network()
        for i in range(5000):
            net.add_node(f"v{i}")
        for i in range(4999):
            net.add_connection(f"v{i}", f"v{i+1}")
        self.assertEqual(len(DFSAnalyzer(net).traverse("v0")), 5000)


class PathTests(unittest.TestCase):
    def setUp(self):
        self.net = make_sample_network()

    def test_known_shortest_path(self):
        for analyzer in (BFSAnalyzer(self.net), DijkstraAnalyzer(self.net)):
            path = analyzer.find_path("A", "D")
            self.assertEqual(path.nodes, ("A", "B", "D"))
            self.assertEqual(path.total_weight, 3.0)
            self.assertEqual(path.edge_count, 2)

    def test_dfs_finds_valid_path(self):
        path = DFSAnalyzer(self.net).find_path("A", "E")
        self.assertEqual((path.start, path.end), ("A", "E"))
        for a, b in zip(path.nodes, path.nodes[1:]):
            self.assertTrue(self.net.has_connection(a, b))

    def test_path_to_itself(self):
        for analyzer in create_all(self.net):
            path = analyzer.find_path("A", "A")
            self.assertEqual((path.nodes, path.total_weight), (("A",), 0.0))

    def test_adjacent_nodes(self):
        for analyzer in create_all(self.net):
            self.assertEqual(analyzer.find_path("F", "G").total_weight, 5.0)

    def test_no_path_between_components(self):
        for analyzer in create_all(self.net):
            for target in ("F", "H"):
                with self.assertRaises(NoPathError):
                    analyzer.find_path("A", target)

    def test_unknown_nodes(self):
        for analyzer in create_all(self.net):
            for args in (("Z", "A"), ("A", "Z"), ("Y", "Z")):
                with self.assertRaises(NodeNotFoundError):
                    analyzer.find_path(*args)

    def test_dijkstra_matches_bruteforce_on_random_graphs(self):
        for seed in range(5):
            net = generate_random_network(8, 12, seed=seed)
            dijkstra = DijkstraAnalyzer(net)
            for target in net.node_ids[1:]:
                try:
                    expected = self._brute_force("N0", target, net)
                except ValueError:
                    with self.assertRaises(NoPathError):
                        dijkstra.find_path("N0", target)
                else:
                    self.assertAlmostEqual(dijkstra.find_path("N0", target).total_weight,
                                           expected)

    def test_bfs_has_minimum_edges(self):
        net = generate_random_network(40, 80, seed=5)
        bfs, dijkstra = BFSAnalyzer(net), DijkstraAnalyzer(net)
        for target in net.node_ids[1:]:
            try:
                d_path = dijkstra.find_path("N00", target)
            except NoPathError:
                continue
            self.assertLessEqual(bfs.find_path("N00", target).edge_count, d_path.edge_count)
            self.assertLessEqual(d_path.total_weight, bfs.find_path("N00", target).total_weight)

    @staticmethod
    def _brute_force(source, target, net):
        # Пошук мінімальної ваги простого шляху повним перебором для малих графів
        best = [float("inf")]

        def go(node, visited, weight):
            if node == target:
                best[0] = min(best[0], weight)
                return
            for nb in net.neighbors(node):
                if nb not in visited:
                    go(nb, visited | {nb}, weight + net.get_connection(node, nb).weight)

        go(source, {source}, 0.0)
        if best[0] == float("inf"):
            raise ValueError("немає шляху")
        return best[0]


class ComponentsAndDegreeTests(unittest.TestCase):
    def setUp(self):
        self.net = make_sample_network()

    def test_components_known(self):
        for analyzer in create_all(self.net):
            self.assertEqual(analyzer.connected_components(),
                             [["A", "B", "C", "D", "E"], ["F", "G"], ["H"]])

    def test_is_connected(self):
        self.assertFalse(BFSAnalyzer(self.net).is_connected())
        self.net.remove_node("F"); self.net.remove_node("G"); self.net.remove_node("H")
        self.assertTrue(BFSAnalyzer(self.net).is_connected())

    def test_dynamic_change_merges_components(self):
        analyzer = BFSAnalyzer(self.net)
        self.assertEqual(len(analyzer.connected_components()), 3)
        self.net.add_connection("E", "F", 1)
        self.assertEqual(len(analyzer.connected_components()), 2)
        self.net.add_connection("H", "A", 1)
        self.assertEqual(len(analyzer.connected_components()), 1)

    def test_most_connected(self):
        for analyzer in create_all(self.net):
            self.assertEqual(analyzer.most_connected_nodes(), (3, ["B"]))

    def test_most_connected_with_tie(self):
        net = Network()
        for n in "ABC":
            net.add_node(n)
        net.add_connection("A", "B"); net.add_connection("B", "C"); net.add_connection("C", "A")
        self.assertEqual(BFSAnalyzer(net).most_connected_nodes(), (2, ["A", "B", "C"]))

    def test_degree_ranking(self):
        ranking = BFSAnalyzer(self.net).degree_ranking()
        self.assertEqual(ranking[0], ("B", 3))
        self.assertEqual(ranking[-1], ("H", 0))
        self.assertEqual(BFSAnalyzer(self.net).degree_ranking(top=2), [("B", 3), ("A", 2)])
        self.assertEqual(BFSAnalyzer(self.net).degree_ranking(top=0), [])

    def test_empty_network(self):
        analyzer = BFSAnalyzer(Network())
        self.assertEqual(analyzer.connected_components(), [])
        self.assertEqual(analyzer.most_connected_nodes(), (0, []))
        self.assertEqual(analyzer.summary()["density"], 0.0)

    def test_single_node_network(self):
        net = Network(); net.add_node("solo")
        analyzer = DFSAnalyzer(net)
        self.assertEqual(analyzer.connected_components(), [["solo"]])
        self.assertEqual(analyzer.most_connected_nodes(), (0, ["solo"]))

    def test_summary(self):
        info = BFSAnalyzer(self.net).summary()
        self.assertEqual((info["nodes"], info["connections"], info["components"]), (8, 6, 3))
        self.assertEqual(info["largest_component"], 5)
        self.assertEqual(info["average_degree"], 1.5)
        self.assertEqual(info["density"], round(12 / 56, 4))


if __name__ == "__main__":
    unittest.main()
