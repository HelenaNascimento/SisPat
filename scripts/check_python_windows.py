"""Verifica se a versao do Python e compativel com Kivy/KivyMD no Windows."""

from __future__ import annotations

import sys

MIN_VERSION = (3, 10)
MAX_VERSION = (3, 12)  # Kivy 2.3 nao tem wheels para Python 3.13+ no Windows


def python_version_ok() -> bool:
    v = sys.version_info[:2]
    return MIN_VERSION <= v <= MAX_VERSION


def check_message() -> str | None:
    v = sys.version_info
    tag = f"{v.major}.{v.minor}.{v.micro}"
    if v[:2] < MIN_VERSION:
        return (
            f"Python {tag} e muito antigo.\n"
            f"Instale Python 3.12 (64 bits): https://www.python.org/downloads/release/python-3120/"
        )
    if v[:2] > MAX_VERSION:
        return (
            f"Python {tag} NAO e suportado pelo Kivy no Windows.\n"
            f"Voce esta usando Python {v.major}.{v.minor} — por isso aparece erro em kivy_deps.sdl2_dev.\n\n"
            "SOLUCAO:\n"
            "  1. Instale Python 3.12 (64 bits) em https://www.python.org/downloads/release/python-3120/\n"
            "  2. Marque 'Add python.exe to PATH'\n"
            "  3. Na pasta do SisPat, apague a pasta .venv (se existir)\n"
            "  4. Execute: setup_windows.bat\n\n"
            "Ou manualmente:\n"
            "  py -3.12 -m venv .venv\n"
            "  .venv\\Scripts\\activate\n"
            "  pip install -r requirements-windows.txt\n"
        )
    return None


def main() -> int:
    msg = check_message()
    if msg:
        print(msg, file=sys.stderr)
        return 1
    v = sys.version_info
    print(f"Python {v.major}.{v.minor}.{v.micro} OK para SisPat/Kivy")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
