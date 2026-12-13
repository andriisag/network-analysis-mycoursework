# Пакет графічного інтерфейсу на базі PySide6.

__all__ = ["MainWindow", "run_gui"]


def __getattr__(name):
    # Відкладений імпорт модуля вікна при зверненні до MainWindow або run_gui
    if name in __all__:
        from . import window
        return getattr(window, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
