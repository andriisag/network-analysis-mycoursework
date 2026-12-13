# Точка входу програми.
# Режими запуску:
#     python main.py              - графічний інтерфейс (PySide6)
#     python main.py --load FILE  - відкрити вказаний файл мережі при старті

from __future__ import annotations

import argparse
import sys

from netanalysis.exceptions import NetworkError


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Аналіз мережі взаємозв'язків (граф)")
    parser.add_argument("--load", default=None, help="файл мережі (JSON)")
    args = parser.parse_args(argv)

    try:
        from netanalysis.qt import run_gui
    except ImportError:
        print("Для роботи програми потрібна бібліотека PySide6: pip install PySide6")
        return 1

    try:
        return run_gui(args.load)
    except NetworkError as exc:
        print(f"Помилка: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
