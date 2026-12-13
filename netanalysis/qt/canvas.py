# Віджет полотна для відмальовування графа засобами QPainter.

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QWidget

from .controller import EditorController
from .editor import GraphEditor
from .theme import THEME

LEADER_RING = "#FFC53D"
VISITED_FILL = "#FF9F43"


# Віджет полотна графа з обробкою кліків та переміщення мишею.
class CanvasWidget(QWidget):

    def __init__(self, controller: EditorController):
        super().__init__()
        self._controller = controller
        self.setMinimumSize(480, 360)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            point = event.position()
            self._controller.press(point.x(), point.y())

    def mouseMoveEvent(self, event):
        point = event.position()
        self._controller.drag(point.x(), point.y(), self.width(), self.height())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            point = event.position()
            self._controller.release(point.x(), point.y())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        t, editor = THEME, self._controller.editor

        painter.fillRect(self.rect(), QColor(t.bg))
        self._draw_grid(painter)

        if editor.network.node_count == 0:
            painter.setPen(QColor(t.muted))
            font = QFont(painter.font())
            font.setPointSize(13)
            painter.setFont(font)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                             "Порожньо. Оберіть інструмент «Вузол» і клацніть тут,\n"
                             "щоб додати перший вузол, або відкрийте файл через меню.")
            return

        path_edges, path_nodes = set(), set()
        if editor.path is not None:
            path_nodes = set(editor.path.nodes)
            path_edges = {frozenset(pair) for pair in zip(editor.path.nodes, editor.path.nodes[1:])}

        self._draw_edges(painter, path_edges)
        self._draw_weights(painter)
        self._draw_nodes(painter, path_nodes)

    def _draw_grid(self, painter: QPainter) -> None:
        painter.setPen(QPen(QColor(THEME.dot), 2))
        step = 28
        for x in range(step // 2, self.width(), step):
            for y in range(step // 2, self.height(), step):
                painter.drawPoint(x, y)

    def _draw_edges(self, painter: QPainter, path_edges: set) -> None:
        t, editor = THEME, self._controller.editor
        for connection in editor.network.connections:
            a, b = connection.source.id, connection.target.id
            on_path = connection.key in path_edges
            pen = QPen(QColor(t.edge_path if on_path else t.edge), 5 if on_path else 2.2)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.drawLine(QPointF(*editor.position(a)), QPointF(*editor.position(b)))

    def _draw_weights(self, painter: QPainter) -> None:
        # Малює підписи ваг посередині кожного ребра
        t, editor = THEME, self._controller.editor
        font = QFont(painter.font())
        font.setBold(True)
        font.setPointSize(9)
        painter.setFont(font)
        metrics = QFontMetrics(font)
        for connection in editor.network.connections:
            x1, y1 = editor.position(connection.source.id)
            x2, y2 = editor.position(connection.target.id)
            text = f"{connection.weight:g}"
            width = metrics.horizontalAdvance(text) + 14
            height = metrics.height() + 4
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            pill = QRectF(cx - width / 2, cy - height / 2, width, height)
            painter.setPen(QPen(QColor(t.border), 1))
            painter.setBrush(QBrush(QColor(t.pill)))
            painter.drawRoundedRect(pill, height / 2, height / 2)
            painter.setPen(QColor(t.text))
            painter.drawText(pill, Qt.AlignmentFlag.AlignCenter, text)

    def _draw_nodes(self, painter: QPainter, path_nodes: set) -> None:
        t, ctrl = THEME, self._controller
        editor, network = ctrl.editor, ctrl.editor.network
        colors = editor.component_colors
        radius = GraphEditor.NODE_RADIUS

        name_font = QFont(painter.font())
        name_font.setPointSize(10)
        name_font.setBold(False)
        inner_font = QFont(name_font)
        inner_font.setBold(True)
        name_metrics = QFontMetrics(name_font)
        inner_metrics = QFontMetrics(inner_font)

        for node_id in network.node_ids:
            x, y = editor.position(node_id)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(0, 0, 0, t.shadow_alpha)))
            painter.drawEllipse(QPointF(x + 1.5, y + 3), radius, radius)

            fill = VISITED_FILL if node_id in editor.visited else colors.get(node_id, t.node)
            ring, ring_width = QColor(t.node_ring), 2.0
            if node_id in path_nodes:
                ring, ring_width = QColor(t.edge_path), 4.0
            if node_id in editor.leaders:
                ring, ring_width = QColor(LEADER_RING), 5.0
            if node_id == ctrl.pending:
                ring, ring_width = QColor(t.accent), 5.0
            painter.setPen(QPen(ring, ring_width))
            painter.setBrush(QBrush(QColor(fill)))
            painter.drawEllipse(QPointF(x, y), radius, radius)

            inside = (str(editor.visited.index(node_id) + 1) if node_id in editor.visited
                      else str(network.degree(node_id)))
            painter.setFont(inner_font)
            painter.setPen(QColor(t.node_text))
            painter.drawText(QPointF(x - inner_metrics.horizontalAdvance(inside) / 2,
                                     y + (inner_metrics.ascent() - inner_metrics.descent()) / 2),
                             inside)

            painter.setFont(name_font)
            painter.setPen(QColor(t.text))
            painter.drawText(QPointF(x - name_metrics.horizontalAdvance(node_id) / 2,
                                     y + radius + name_metrics.ascent() + 4), node_id)
