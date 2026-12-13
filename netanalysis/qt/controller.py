# Контролер графічного редактора мережі.

from __future__ import annotations

import pathlib
from enum import Enum

from ..analyzers import create_all, create_analyzer
from ..exceptions import DuplicateConnectionError, NetworkError, NoPathError
from ..model import Network
from ..services import AnalyzerBenchmark, generate_random_network
from .editor import GraphEditor

SAMPLE_FILE = pathlib.Path(__file__).resolve().parent.parent.parent / "data" / "social_network.json"

ALGORITHMS = {
    "BFS – у ширину": "bfs",
    "DFS – у глибину": "dfs",
    "Dijkstra – за вагою": "dijkstra",
}


# Режим роботи інструментів редактора.
class Mode(Enum):

    NODE = ("Вузол", "Клацніть на порожньому місці полотна, щоб додати вузол.")
    EDGE = ("Зв'язок", "Клацніть по черзі на два вузли, щоб з'єднати їх.")
    MOVE = ("Переміщення", "Перетягуйте вузли мишею.")
    WEIGHT = ("Вага", "Клацніть на лінії зв'язку, щоб змінити його вагу.")
    DELETE = ("Видалення", "Клацніть на вузлі або лінії, щоб видалити.")

    @property
    def label(self) -> str:
        return self.value[0]

    @property
    def hint(self) -> str:
        return self.value[1]


# Обробляє події полотна, керує станом інструментів та запускає алгоритми аналізу.
class EditorController:

    def __init__(self, editor: GraphEditor, dialogs):
        self.editor = editor
        self._dialogs = dialogs

        self.on_log = lambda text: None
        self.on_status = lambda text: None
        self.on_changed = lambda: None

        self.mode = Mode.NODE
        self.algorithm = next(iter(ALGORITHMS))
        self.source = ""
        self.target = ""
        self.pending: str | None = None
        self.drag_node: str | None = None

        self._anim_order: list[str] | None = None
        self._anim_pos = 0

    def _changed(self) -> None:
        self.on_changed()

    def _handle_error(self, exc: NetworkError) -> None:
        # Показує вікно помилки та оновлює полотно
        self._dialogs.show_error(str(exc))
        self._changed()

    def _analyzer(self):
        return create_analyzer(ALGORITHMS[self.algorithm], self.editor.network)

    def _need(self, target: bool = False) -> bool:
        # Перевіряє, чи вибрано початковий (і за потреби кінцевий) вузол
        if not self.source or (target and not self.target):
            self._dialogs.show_info(
                "Оберіть вузли",
                "Спочатку оберіть вузли «Від» і «До» у списках праворуч." if target
                else "Спочатку оберіть вузол «Від» у списку праворуч.")
            return False
        return True

    def set_mode(self, mode: Mode) -> None:
        self.mode = mode
        self.pending = self.drag_node = None
        self.on_status(mode.hint)
        self._changed()

    # Обробка подій миші на полотні
    def press(self, x: float, y: float) -> None:
        try:
            editor, mode = self.editor, self.mode
            node = editor.node_at(x, y)
            if mode is not Mode.MOVE:
                self.stop_animation()

            if mode is Mode.NODE:
                if node is None:
                    name = self._dialogs.ask_text("Новий вузол", "Назва вузла:",
                                                  editor.suggest_node_id())
                    if name is not None:
                        editor.add_node(x, y, name)
            elif mode is Mode.EDGE:
                if node is None:
                    self.pending = None
                elif self.pending is None or self.pending == node:
                    self.pending = node
                    self.on_status(f"Вузол «{node}» вибрано. Клацніть на другий вузол.")
                else:
                    first, self.pending = self.pending, None
                    self._connect(first, node)
            elif mode is Mode.MOVE:
                self.drag_node = node
            elif mode is Mode.WEIGHT:
                pair = editor.edge_at(x, y) if node is None else None
                if pair:
                    self._edit_weight(*pair)
            elif mode is Mode.DELETE:
                if node is not None:
                    editor.remove_node(node)
                    self.pending = None
                else:
                    pair = editor.edge_at(x, y)
                    if pair:
                        editor.remove_connection(*pair)
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def drag(self, x: float, y: float, width: float | None = None,
             height: float | None = None) -> None:
        if self.drag_node is None or self.mode is not Mode.MOVE:
            return
        try:
            r = GraphEditor.NODE_RADIUS
            if width:
                x = min(max(x, r), max(width - r, r))
            if height:
                y = min(max(y, r), max(height - r, r))
            self.editor.move_node(self.drag_node, x, y)
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def release(self, x: float, y: float) -> None:
        self.drag_node = None

    def _connect(self, first: str, second: str) -> None:
        if self.editor.network.has_connection(first, second):
            raise DuplicateConnectionError(f"Зв'язок '{first}' — '{second}' уже існує")
        weight = self._dialogs.ask_float("Вага зв'язку",
                                         f"Вага зв'язку «{first}» — «{second}»:", 1.0)
        if weight is not None:
            self.editor.connect(first, second, weight)
            self.on_status(Mode.EDGE.hint)

    def _edit_weight(self, first: str, second: str) -> None:
        current = self.editor.network.get_connection(first, second).weight
        weight = self._dialogs.ask_float("Нова вага",
                                         f"Вага зв'язку «{first}» — «{second}»:", current)
        if weight is not None:
            self.editor.set_weight(first, second, weight)

    # Керування покроковою анімацією обходу
    @property
    def animating(self) -> bool:
        return self._anim_order is not None

    def stop_animation(self) -> None:
        self._anim_order = None
        self._anim_pos = 0

    def advance_animation(self) -> bool:
        # Переходить до наступного кроку анімації обходу
        if self._anim_order is None:
            return False
        self._anim_pos += 1
        self.editor.visited = self._anim_order[:self._anim_pos]
        finished = self._anim_pos >= len(self._anim_order)
        if finished:
            self._anim_order = None
        self._changed()
        return not finished

    # Операції аналізу мережі
    def run_traverse(self) -> None:
        if not self._need():
            return
        try:
            analyzer = self._analyzer()
            order = analyzer.traverse(self.source)
            self.on_log(f"{analyzer.name}-обхід від «{self.source}»:\n  " + " → ".join(order))
            self.editor.clear_highlights()
            self._anim_order, self._anim_pos = order, 0
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def run_find_path(self) -> None:
        if not self._need(target=True):
            return
        self.stop_animation()
        try:
            analyzer = self._analyzer()
            self.editor.clear_highlights()
            try:
                path = analyzer.find_path(self.source, self.target)
            except NoPathError as exc:
                self.on_log(f"{analyzer.name}: {exc}")
                self._dialogs.show_info("Шляху немає", str(exc))
            else:
                self.editor.path = path
                self.on_log(f"{analyzer.name}: {path}")
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def run_compare(self) -> None:
        if not self._need(target=True):
            return
        self.stop_animation()
        try:
            analyzers = create_all(self.editor.network)
            results = AnalyzerBenchmark.compare_on_pair(analyzers, self.source, self.target)
            self.on_log(f"Порівняння «{self.source}» → «{self.target}»:")
            for name, path in results.items():
                self.on_log(f"  {name}: {path if path else 'шляху немає'}")
            if self.editor.network.node_count >= 2:
                bench = AnalyzerBenchmark(self.editor.network, analyzers).run()
                self.on_log("Продуктивність (мс/пошук):")
                for r in bench:
                    self.on_log(f"  {r.analyzer}: {r.avg_ms:.4f} мс/пошук")
            self.editor.clear_highlights()
            self.editor.path = results.get("Dijkstra")
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def run_components(self) -> None:
        self.stop_animation()
        try:
            components = self._analyzer().connected_components()
            self.editor.clear_highlights()
            self.editor.components = components
            self.on_log(f"Компонент зв'язності: {len(components)}")
            for number, component in enumerate(components, start=1):
                self.on_log(f"  {number}) {', '.join(component)}")
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def run_leaders(self) -> None:
        self.stop_animation()
        try:
            analyzer = self._analyzer()
            best, leaders = analyzer.most_connected_nodes()
            self.editor.clear_highlights()
            self.editor.leaders = set(leaders)
            if not leaders:
                self.on_log("Мережа порожня.")
            else:
                self.on_log(f"Найбільше зв'язків: {best} — {', '.join(leaders)}")
                top = ", ".join(f"{n} ({d})" for n, d in analyzer.degree_ranking(5))
                self.on_log(f"ТОП-5: {top}")
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def run_stats(self) -> None:
        try:
            info = self._analyzer().summary()
            self.on_log("Статистика мережі:")
            self.on_log(f"  вузлів: {info['nodes']}, зв'язків: {info['connections']}")
            self.on_log(f"  компонент: {info['components']}, "
                        f"{'зв’язна' if info['is_connected'] else 'не зв’язна'}")
            self.on_log(f"  середній ступінь: {info['average_degree']}, "
                        f"щільність: {info['density']}")
        except NetworkError as exc:
            self._handle_error(exc)

    def clear_highlights(self) -> None:
        self.stop_animation()
        self.editor.clear_highlights()
        self._changed()

    # Робота з файлами та генерацією мережі
    def _confirm_discard(self) -> bool:
        if self.editor.network.node_count == 0:
            return True
        return self._dialogs.confirm("Підтвердження", "Поточну мережу буде замінено. Продовжити?")

    def new_network(self) -> None:
        if self._confirm_discard():
            self.stop_animation()
            self.editor.set_network(Network("Нова мережа"))
            self.pending = None
            self._changed()

    def open_file(self, path, width: float = 800, height: float = 600,
                  confirm: bool = True) -> None:
        if confirm and not self._confirm_discard():
            return
        self.stop_animation()
        try:
            self.editor.load(path, width, height)
            self.pending = None
            self.on_log(f"Відкрито: {pathlib.Path(path).name}")
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def load_sample(self, width: float = 800, height: float = 600) -> None:
        self.open_file(SAMPLE_FILE, width, height)

    def save_file(self, path) -> None:
        try:
            saved = self.editor.save(path)
            self.on_status(f"Збережено: {saved}")
        except NetworkError as exc:
            self._handle_error(exc)

    def random_network(self, width: float = 800, height: float = 600) -> None:
        nodes = self._dialogs.ask_int("Випадкова мережа", "Кількість вузлів (1–60):", 12, 1, 60)
        if nodes is None:
            return
        max_edges = nodes * (nodes - 1) // 2
        edges = self._dialogs.ask_int("Випадкова мережа", f"Кількість зв'язків (0–{max_edges}):",
                                      min(18, max_edges), 0, max_edges)
        if edges is None or not self._confirm_discard():
            return
        self.stop_animation()
        try:
            self.editor.set_network(generate_random_network(nodes, edges), width, height)
            self._changed()
        except NetworkError as exc:
            self._handle_error(exc)

    def auto_layout(self, width: float = 800, height: float = 600) -> None:
        self.editor.auto_layout(width, height)
        self._changed()
