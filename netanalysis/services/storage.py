# Серіалізація та десеріалізація мережі у форматі JSON.

from __future__ import annotations

import json
import pathlib

from ..exceptions import DataFormatError, NetworkError, NetworkFileError
from ..model import Network


# Читання та запис графа у файли JSON.
# JSON зберігає повну інформацію про вузли (включно з атрибутами) та ребра.
class NetworkStorage:

    SUPPORTED = (".json",)

    @classmethod
    def load(cls, path) -> Network:
        file_path = cls._check_extension(path)
        text = cls._read_text(file_path)
        return cls._parse_json(text, file_path)

    @classmethod
    def save(cls, network: Network, path) -> pathlib.Path:
        file_path = cls._check_extension(path)
        content = cls._to_json(network)
        cls.save_text(content, file_path)
        return file_path

    @staticmethod
    def save_text(content: str, path) -> pathlib.Path:
        # Записує текстовий вміст у файл, за потреби створюючи батьківські директорії
        file_path = pathlib.Path(path)
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding="utf-8", newline="")
        except OSError as exc:
            raise NetworkFileError(f"Не вдалося записати файл '{file_path}': {exc}") from exc
        return file_path

    @classmethod
    def _check_extension(cls, path) -> pathlib.Path:
        file_path = pathlib.Path(path)
        if file_path.suffix.lower() not in cls.SUPPORTED:
            raise DataFormatError(
                f"Непідтримуваний формат '{file_path.suffix}'. Допустимі: "
                f"{', '.join(cls.SUPPORTED)}")
        return file_path

    @staticmethod
    def _read_text(file_path: pathlib.Path) -> str:
        if not file_path.is_file():
            raise NetworkFileError(f"Файл '{file_path}' не знайдено")
        try:
            text = file_path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            raise DataFormatError(f"Файл '{file_path}' не є коректним UTF-8 текстом") from exc
        except OSError as exc:
            raise NetworkFileError(f"Не вдалося прочитати '{file_path}': {exc}") from exc
        if not text.strip():
            raise NetworkFileError(f"Файл '{file_path}' порожній")
        return text

    @classmethod
    def _parse_json(cls, text: str, file_path: pathlib.Path) -> Network:
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise DataFormatError(
                f"Файл '{file_path.name}': некоректний JSON (рядок {exc.lineno}): {exc.msg}") from exc

        if not isinstance(data, dict):
            raise DataFormatError("Корінь JSON має бути об'єктом {...}")
        nodes = data.get("nodes")
        connections = data.get("connections", [])
        if not isinstance(nodes, list):
            raise DataFormatError("Поле 'nodes' відсутнє або не є списком")
        if not isinstance(connections, list):
            raise DataFormatError("Поле 'connections' має бути списком")

        network = Network(str(data.get("name") or file_path.stem))
        try:
            for index, item in enumerate(nodes, start=1):
                if not isinstance(item, dict) or "id" not in item:
                    raise DataFormatError(f"Вузол №{index}: очікується об'єкт з полем 'id'")
                network.add_node(item["id"], item.get("name"), item.get("attributes"))
            for index, item in enumerate(connections, start=1):
                if (not isinstance(item, dict) or "source" not in item
                        or "target" not in item):
                    raise DataFormatError(
                        f"Зв'язок №{index}: потрібні поля 'source' і 'target'")
                network.add_connection(item["source"], item["target"],
                                       item.get("weight", 1.0))
        except DataFormatError:
            raise
        except NetworkError as exc:
            raise DataFormatError(f"Помилка в даних файлу: {exc}") from exc
        return network

    @staticmethod
    def _to_json(network: Network) -> str:
        data = {
            "name": network.name,
            "nodes": [{"id": n.id, "name": n.name, "attributes": n.attributes}
                      for n in network.nodes],
            "connections": [{"source": c.source.id, "target": c.target.id,
                             "weight": c.weight} for c in network.connections],
        }
        return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
