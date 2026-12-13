# Діалогові вікна на основі стандартних діалогів PySide6.

from __future__ import annotations

from PySide6.QtWidgets import QInputDialog, QLineEdit, QMessageBox, QWidget


# Обгортка над стандартними діалогами Qt для взаємодії з користувачем.
class QtDialogs:

    def __init__(self, parent: QWidget):
        self._parent = parent

    def ask_text(self, title: str, label: str, default: str = "") -> str | None:
        text, ok = QInputDialog.getText(self._parent, title, label,
                                        QLineEdit.EchoMode.Normal, default)
        return text if ok else None

    def ask_float(self, title: str, label: str, default: float) -> float | None:
        value, ok = QInputDialog.getDouble(self._parent, title, label,
                                           float(default), -1_000_000.0, 1_000_000.0, 3)
        return value if ok else None

    def ask_int(self, title: str, label: str, default: int,
                minimum: int, maximum: int) -> int | None:
        value, ok = QInputDialog.getInt(self._parent, title, label,
                                        int(default), int(minimum), int(maximum), 1)
        return value if ok else None

    def confirm(self, title: str, message: str) -> bool:
        answer = QMessageBox.question(
            self._parent, title, message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        return answer == QMessageBox.StandardButton.Yes

    def show_error(self, message: str) -> None:
        QMessageBox.warning(self._parent, "Помилка", message)

    def show_info(self, title: str, message: str) -> None:
        QMessageBox.information(self._parent, title, message)
