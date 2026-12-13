# Кольорова схема інтерфейсу та таблиця стилів QSS.

from __future__ import annotations

from dataclasses import dataclass


# Параметри кольорової палітри для віджетів та елементів графа.
@dataclass(frozen=True)
class Theme:
    bg: str = "#11131B"
    dot: str = "#252A3A"
    panel: str = "#191C28"
    card: str = "#222637"
    border: str = "#2D3246"
    text: str = "#E7EAF3"
    muted: str = "#8B93A9"
    accent: str = "#8080F2"
    accent_hover: str = "#9696F6"
    accent_text: str = "#0E1020"
    edge: str = "#586078"
    edge_path: str = "#FF6B6B"
    node: str = "#5B8DEF"
    node_ring: str = "#191C28"
    node_text: str = "#FFFFFF"
    pill: str = "#222637"
    shadow_alpha: int = 140


THEME = Theme()

STYLESHEET = f"""
QMainWindow, QDialog {{ background: {THEME.bg}; }}
QWidget {{ color: {THEME.text}; font-size: 13px; }}
QWidget#sidePanel {{ background: {THEME.panel}; border-left: 1px solid {THEME.border}; }}
QWidget#sidePanel QLabel {{ background: transparent; }}
QFrame#toolPanel {{ background: {THEME.panel}; border-right: 1px solid {THEME.border}; }}
QFrame#toolPanel QLabel {{ background: transparent; }}

QLabel#title {{ font-size: 19px; font-weight: 700; }}
QLabel#section {{ color: {THEME.muted}; font-size: 11px; font-weight: 600; margin-top: 6px; }}

QFrame#card {{ background: {THEME.card}; border: 1px solid {THEME.border}; border-radius: 12px; }}
QFrame#card QLabel {{ background: transparent; border: none; }}
QLabel#cardValue {{ font-size: 21px; font-weight: 700; }}
QLabel#cardCaption {{ color: {THEME.muted}; font-size: 11px; }}

QPushButton {{ background: {THEME.card}; border: 1px solid {THEME.border}; border-radius: 9px; padding: 8px 12px; }}
QPushButton:hover {{ border-color: {THEME.accent}; }}
QPushButton:pressed {{ background: {THEME.border}; }}
QPushButton#primary {{ background: {THEME.accent}; color: {THEME.accent_text}; border: none; font-weight: 600; }}
QPushButton#primary:hover {{ background: {THEME.accent_hover}; }}
QPushButton#tool {{ background: transparent; border: 1px solid transparent;
                    border-radius: 10px; text-align: left; padding: 9px 12px; }}
QPushButton#tool:hover {{ background: {THEME.card}; }}
QPushButton#tool:checked {{ background: {THEME.accent}; color: {THEME.accent_text}; font-weight: 600; }}

QComboBox {{ background: {THEME.card}; border: 1px solid {THEME.border}; border-radius: 9px; padding: 6px 10px; }}
QComboBox:hover {{ border-color: {THEME.accent}; }}
QComboBox QAbstractItemView {{ background: {THEME.panel}; border: 1px solid {THEME.border};
    selection-background-color: {THEME.accent}; selection-color: {THEME.accent_text}; outline: 0; }}

QPlainTextEdit {{ background: {THEME.card}; border: 1px solid {THEME.border}; border-radius: 10px; padding: 8px;
    font-family: "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace; font-size: 12px; }}
QLineEdit, QSpinBox, QDoubleSpinBox {{ background: {THEME.card}; border: 1px solid {THEME.border};
    border-radius: 8px; padding: 5px 8px; }}

QMenuBar {{ background: {THEME.panel}; border-bottom: 1px solid {THEME.border}; padding: 2px 6px; }}
QMenuBar::item {{ padding: 6px 12px; background: transparent; border-radius: 6px; }}
QMenuBar::item:selected {{ background: {THEME.card}; }}
QMenu {{ background: {THEME.panel}; border: 1px solid {THEME.border}; padding: 6px; }}
QMenu::item {{ padding: 7px 24px; border-radius: 6px; }}
QMenu::item:selected {{ background: {THEME.accent}; color: {THEME.accent_text}; }}
QMenu::separator {{ height: 1px; background: {THEME.border}; margin: 5px 8px; }}

QStatusBar {{ background: {THEME.panel}; border-top: 1px solid {THEME.border}; color: {THEME.muted}; }}
QToolTip {{ background: {THEME.panel}; color: {THEME.text}; border: 1px solid {THEME.border}; padding: 4px; }}
"""
