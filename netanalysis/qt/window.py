# Головне вікно графічного застосунку на PySide6.

from __future__ import annotations

import sys

from PySide6.QtCore import QTimer
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (QApplication, QButtonGroup, QComboBox, QFileDialog, QFrame,
                               QHBoxLayout, QLabel, QMainWindow, QMessageBox,
                               QPlainTextEdit, QPushButton, QVBoxLayout, QWidget)

from ..analyzers import BFSAnalyzer
from .canvas import CanvasWidget
from .controller import ALGORITHMS, EditorController, Mode
from .dialogs import QtDialogs
from .editor import GraphEditor
from .theme import STYLESHEET

HELP_TEXT = (
    "Як користуватися\n\n"
    "1. Оберіть інструмент ліворуч (або натисніть клавіші 1–5).\n"
    "2. «Вузол» – клацніть на полотні. «Зв'язок» – клацніть по черзі на два вузли "
    "і вкажіть вагу.\n"
    "3. Праворуч оберіть алгоритм, вузли «Від» і «До» та натисніть потрібну кнопку.\n\n"
    "Позначки на малюнку\n"
    "• число в колі – кількість зв'язків вузла (під час обходу – номер кроку);\n"
    "• число на лінії – вага зв'язку;\n"
    "• червона лінія – знайдений шлях;\n"
    "• жовта рамка – вузол із найбільшою кількістю зв'язків;\n"
    "• однаковий колір – одна компонента зв'язності."
)


class MainWindow(QMainWindow):
    ANIMATION_STEP_MS = 450

    def __init__(self, load_path=None):
        super().__init__()
        self.setWindowTitle("Аналіз мережі взаємозв'язків")
        self.resize(1280, 780)
        self.setMinimumSize(1020, 620)

        self.editor = GraphEditor()
        self.controller = EditorController(self.editor, QtDialogs(self))
        self._known_ids: list[str] | None = None

        self._timer = QTimer(self)
        self._timer.setInterval(self.ANIMATION_STEP_MS)
        self._timer.timeout.connect(self._tick)

        self._build_ui()
        self._build_menu()

        self.controller.on_log = self._log.appendPlainText
        self.controller.on_status = self.statusBar().showMessage
        self.controller.on_changed = self._on_changed

        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(STYLESHEET)

        self.controller.set_mode(Mode.NODE)
        self._refresh_nodes()
        if load_path:
            QTimer.singleShot(150, lambda: self._open_path(load_path))

    # Побудова віджетів та меню
    @staticmethod
    def _label(text: str, name: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName(name)
        return label

    def _stat_card(self, caption: str) -> tuple[QFrame, QLabel]:
        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(0)
        value = self._label("0", "cardValue")
        layout.addWidget(value)
        layout.addWidget(self._label(caption, "cardCaption"))
        return card, value

    def _build_ui(self) -> None:
        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.setCentralWidget(central)

        tools = QFrame()
        tools.setObjectName("toolPanel")
        tools.setFixedWidth(200)
        tools_layout = QVBoxLayout(tools)
        tools_layout.setContentsMargins(12, 14, 12, 14)
        tools_layout.setSpacing(4)
        tools_layout.addWidget(self._label("ІНСТРУМЕНТИ", "section"))
        self._mode_group = QButtonGroup(self)
        self._mode_group.setExclusive(True)
        for number, mode in enumerate(Mode, start=1):
            button = QPushButton(mode.label)
            button.setObjectName("tool")
            button.setCheckable(True)
            button.setShortcut(QKeySequence(str(number)))
            button.setToolTip(f"{mode.hint}  [{number}]")
            button.setChecked(mode is Mode.NODE)
            button.clicked.connect(lambda _checked=False, m=mode: self.controller.set_mode(m))
            self._mode_group.addButton(button)
            tools_layout.addWidget(button)
        tools_layout.addSpacing(10)
        tools_layout.addWidget(self._label("МЕРЕЖА", "section"))
        for text, slot in (("Розставити автоматично", self._auto_layout),
                           ("Очистити полотно", self.controller.new_network)):
            button = QPushButton(text)
            button.clicked.connect(slot)
            tools_layout.addWidget(button)
        tools_layout.addStretch(1)
        root.addWidget(tools)

        self.canvas = CanvasWidget(self.controller)
        root.addWidget(self.canvas, stretch=1)

        panel = QFrame()
        panel.setObjectName("sidePanel")
        panel.setFixedWidth(330)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(6)
        layout.addWidget(self._label("Аналіз мережі", "title"))

        cards = QHBoxLayout()
        cards.setSpacing(8)
        card, self._nodes_value = self._stat_card("вузлів")
        cards.addWidget(card)
        card, self._edges_value = self._stat_card("зв'язків")
        cards.addWidget(card)
        card, self._components_value = self._stat_card("компонент")
        cards.addWidget(card)
        layout.addLayout(cards)

        layout.addWidget(self._label("АЛГОРИТМ", "section"))
        self._algorithm_box = QComboBox()
        self._algorithm_box.addItems(list(ALGORITHMS))
        self._algorithm_box.currentTextChanged.connect(self._sync_selection)
        layout.addWidget(self._algorithm_box)

        layout.addWidget(self._label("ВІД (ПОЧАТОК)", "section"))
        self._source_box = QComboBox()
        self._source_box.currentTextChanged.connect(self._sync_selection)
        layout.addWidget(self._source_box)

        layout.addWidget(self._label("ДО (КІНЕЦЬ)", "section"))
        self._target_box = QComboBox()
        self._target_box.currentTextChanged.connect(self._sync_selection)
        layout.addWidget(self._target_box)
        layout.addSpacing(4)

        actions = [
            ("Знайти шлях", self.controller.run_find_path, "primary"),
            ("Обхід мережі (анімація)", self._do_traverse, "primary"),
            ("Порівняти всі алгоритми", self.controller.run_compare, None),
            ("Компоненти зв'язності", self.controller.run_components, None),
            ("Вузли з макс. зв'язками", self.controller.run_leaders, None),
            ("Статистика мережі", self.controller.run_stats, None),
            ("Скинути виділення", self.controller.clear_highlights, None),
        ]
        for text, slot, style in actions:
            button = QPushButton(text)
            if style:
                button.setObjectName(style)
            button.clicked.connect(slot)
            layout.addWidget(button)

        layout.addWidget(self._label("РЕЗУЛЬТАТИ", "section"))
        self._log = QPlainTextEdit()
        self._log.setReadOnly(True)
        layout.addWidget(self._log, stretch=1)
        root.addWidget(panel)

    def _build_menu(self) -> None:
        bar = self.menuBar()

        def add(menu, text, slot, shortcut=None):
            action = QAction(text, self)
            if shortcut:
                action.setShortcut(QKeySequence(shortcut))
            action.triggered.connect(slot)
            menu.addAction(action)

        file_menu = bar.addMenu("Файл")
        add(file_menu, "Нова мережа", self.controller.new_network, "Ctrl+N")
        add(file_menu, "Відкрити…", self._open, "Ctrl+O")
        add(file_menu, "Зберегти…", self._save, "Ctrl+S")
        add(file_menu, "Зберегти малюнок (PNG)…", self._export_png)
        file_menu.addSeparator()
        add(file_menu, "Вихід", self.close, "Ctrl+Q")

        net_menu = bar.addMenu("Мережа")
        add(net_menu, "Завантажити приклад", self._load_sample)
        add(net_menu, "Випадкова мережа…", self._random_network)
        add(net_menu, "Автоматично розставити вузли", self._auto_layout, "Ctrl+L")

        help_menu = bar.addMenu("Довідка")
        add(help_menu, "Як користуватися", self._show_help, "F1")

    # Синхронізація стану вікна з контролером
    def _on_changed(self) -> None:
        self._refresh_nodes()
        self._refresh_stats()
        self.canvas.update()

    def _refresh_stats(self) -> None:
        network = self.editor.network
        self._nodes_value.setText(str(network.node_count))
        self._edges_value.setText(str(network.connection_count))
        self._components_value.setText(
            str(len(BFSAnalyzer(network).connected_components())))

    def _refresh_nodes(self) -> None:
        ids = self.editor.network.node_ids
        if ids == self._known_ids:
            return
        self._known_ids = ids
        for box, default_index in ((self._source_box, 0), (self._target_box, len(ids) - 1)):
            previous = box.currentText()
            box.clear()
            box.addItems(ids)
            index = box.findText(previous)
            box.setCurrentIndex(index if index >= 0 else (default_index if ids else -1))
        self._sync_selection()

    def _sync_selection(self, *_args) -> None:
        self.controller.algorithm = self._algorithm_box.currentText()
        self.controller.source = self._source_box.currentText()
        self.controller.target = self._target_box.currentText()

    def _canvas_size(self) -> tuple[int, int]:
        return max(self.canvas.width(), 400), max(self.canvas.height(), 300)

    def _do_traverse(self) -> None:
        self.controller.run_traverse()
        if self.controller.animating:
            self._timer.start()

    def _tick(self) -> None:
        if not self.controller.advance_animation():
            self._timer.stop()

    def _open(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Відкрити мережу", "",
                                              "Мережа (*.json);;Усі файли (*)")
        if path:
            self._open_path(path)

    def _open_path(self, path) -> None:
        width, height = self._canvas_size()
        self.controller.open_file(path, width, height)

    def _save(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти мережу", "network.json",
            "JSON – з розташуванням вузлів (*.json)")
        if path:
            if not path.lower().endswith(".json"):
                path += ".json"
            self.controller.save_file(path)

    def _export_png(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Зберегти малюнок", "network.png",
                                              "PNG (*.png)")
        if path:
            if not path.lower().endswith(".png"):
                path += ".png"
            if self.canvas.grab().save(path, "PNG"):
                self.statusBar().showMessage(f"Малюнок збережено: {path}")
            else:
                QMessageBox.warning(self, "Помилка", f"Не вдалося зберегти малюнок '{path}'")

    def _load_sample(self) -> None:
        width, height = self._canvas_size()
        self.controller.load_sample(width, height)

    def _random_network(self) -> None:
        width, height = self._canvas_size()
        self.controller.random_network(width, height)

    def _auto_layout(self) -> None:
        width, height = self._canvas_size()
        self.controller.auto_layout(width, height)

    def _show_help(self) -> None:
        QMessageBox.information(self, "Довідка", HELP_TEXT)

    def closeEvent(self, event):
        self._timer.stop()
        super().closeEvent(event)


def run_gui(load_path=None) -> int:
    # Створює екземпляр QApplication та відкриває головне вікно
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setStyle("Fusion")
    window = MainWindow(load_path)
    window.show()
    return app.exec()
