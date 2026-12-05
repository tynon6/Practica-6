"""Punto de entrada para empaquetar con flet build (por ejemplo, flet build apk)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import flet as ft  # noqa: E402

from app import main  # noqa: E402

ft.run(main)
