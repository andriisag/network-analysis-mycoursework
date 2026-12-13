# Модульні тести читання/запису файлів мережі та генератора випадкових графів.

import pathlib
import tempfile
import unittest

from netanalysis import BFSAnalyzer, NetworkStorage, generate_random_network
from netanalysis.exceptions import (DataFormatError, InvalidParameterError,
                                    NetworkFileError)
from tests.helpers import make_sample_network

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"


class StorageTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_json_round_trip(self):
        original = make_sample_network()
        path = NetworkStorage.save(original, self.dir / "n.json")
        loaded = NetworkStorage.load(path)
        self.assertEqual(loaded.node_ids, original.node_ids)
        self.assertEqual([(c.key, c.weight) for c in loaded.connections],
                         [(c.key, c.weight) for c in original.connections])

    def test_bundled_json_example(self):
        net = NetworkStorage.load(DATA_DIR / "social_network.json")
        analyzer = BFSAnalyzer(net)
        self.assertEqual((net.node_count, net.connection_count), (14, 16))
        self.assertEqual([len(c) for c in analyzer.connected_components()], [10, 3, 1])
        self.assertEqual(analyzer.most_connected_nodes(), (5, ["Дмитро"]))

    def test_bom_in_json(self):
        path = self.dir / "bom.json"
        content = '\ufeff{"name": "BOM", "nodes": [{"id": "A"}, {"id": "B"}], "connections": [{"source": "A", "target": "B", "weight": 2.5}]}'
        path.write_bytes(content.encode("utf-8"))
        net = NetworkStorage.load(path)
        self.assertEqual(net.connection_count, 1)
        self.assertEqual(net.get_connection("A", "B").weight, 2.5)

    def test_save_text_creates_folders(self):
        saved = NetworkStorage.save_text("hello", self.dir / "x" / "y" / "r.txt")
        self.assertEqual(saved.read_text(encoding="utf-8"), "hello")

    def test_missing_file(self):
        with self.assertRaises(NetworkFileError):
            NetworkStorage.load(self.dir / "nope.json")

    def test_empty_files(self):
        for content in ("", "   \n\n"):
            with self.subTest(content=content), self.assertRaises(NetworkFileError):
                NetworkStorage.load(self.write("e.json", content))

    def test_unsupported_extension(self):
        with self.assertRaises(DataFormatError):
            NetworkStorage.load(self.write("n.xml", "<a/>"))

    def test_broken_json(self):
        with self.assertRaises(DataFormatError):
            NetworkStorage.load(self.write("b.json", '{"nodes": [}'))

    def test_json_wrong_structure(self):
        bad_documents = [
            "[]",
            '{"connections": []}',
            '{"nodes": "A"}',
            '{"nodes": [{"name": "no id"}]}',
            '{"nodes": [{"id": "A"}], "connections": [{"source": "A"}]}',
            '{"nodes": [{"id": "A"}, {"id": "A"}]}',
            '{"nodes": [{"id": "A"}], "connections": [{"source": "A", "target": "Z"}]}',
            '{"nodes": [{"id": "A"}, {"id": "B"}], '
            '"connections": [{"source": "A", "target": "B", "weight": -1}]}',
            '{"nodes": [{"id": "A"}], "connections": [{"source": "A", "target": "A"}]}',
        ]
        for index, text in enumerate(bad_documents):
            with self.subTest(index=index), self.assertRaises(DataFormatError):
                NetworkStorage.load(self.write(f"bad{index}.json", text))

    def test_invalid_utf8(self):
        path = self.dir / "latin.json"
        path.write_bytes(b'{"nodes": [{"id": "\xff\xfe"}]}')
        with self.assertRaises(DataFormatError):
            NetworkStorage.load(path)

    def test_save_unsupported_extension(self):
        with self.assertRaises(DataFormatError):
            NetworkStorage.save(make_sample_network(), self.dir / "n.txt")

    def test_save_to_unwritable_location(self):
        blocker = self.write("file.txt", "x")
        with self.assertRaises(NetworkFileError):
            NetworkStorage.save_text("data", blocker / "sub" / "r.txt")


class GeneratorTests(unittest.TestCase):
    def test_exact_counts_and_reproducible(self):
        a = generate_random_network(30, 50, seed=9)
        b = generate_random_network(30, 50, seed=9)
        self.assertEqual((a.node_count, a.connection_count), (30, 50))
        self.assertEqual([(c.key, c.weight) for c in a.connections],
                         [(c.key, c.weight) for c in b.connections])

    def test_boundaries(self):
        self.assertEqual(generate_random_network(1, 0).node_count, 1)
        self.assertEqual(generate_random_network(5, 10).connection_count, 10)
        self.assertEqual(generate_random_network(5, 0).connection_count, 0)

    def test_invalid_parameters(self):
        for args in ((0, 0), (-3, 1), (5, 11), (5, -1), ("5", 1)):
            with self.subTest(args=args), self.assertRaises(InvalidParameterError):
                generate_random_network(*args)

    def test_unweighted(self):
        self.assertFalse(generate_random_network(10, 15, seed=1, weighted=False).is_weighted)


if __name__ == "__main__":
    unittest.main()
