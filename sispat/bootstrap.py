"""Inicialização multiplataforma (Windows/Linux/Android)."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def ensure_project_on_path() -> Path:
    """Garante que `import sispat` funcione ao rodar main.py no Windows."""
    root = project_root()
    root_str = str(root)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)
    return root


def configure_windows_console() -> None:
    if sys.platform != "win32":
        return
    os.environ.setdefault("PYTHONUTF8", "1")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def bootstrap() -> Path:
    root = ensure_project_on_path()
    configure_windows_console()
    _warn_unsupported_python_on_windows()
    return root


def _warn_unsupported_python_on_windows() -> None:
    if sys.platform != "win32":
        return
    v = sys.version_info[:2]
    if v <= (3, 12):
        return
    print(
        f"\nAVISO: Python {sys.version_info.major}.{sys.version_info.minor} "
        "nao e suportado pelo Kivy no Windows.\n"
        "Instale Python 3.12 e use: py -3.12 -m venv .venv\n"
        "Depois execute setup_windows.bat\n",
        file=sys.stderr,
    )
