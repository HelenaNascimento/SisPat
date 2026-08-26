"""Configuração do SisPat."""

from __future__ import annotations

from pathlib import Path

APP_NAME = "SisPat"
APP_TITLE = "SisPat - Patrimonio"

# Diretório do código (no APK fica somente leitura)
BASE_DIR = Path(__file__).resolve().parent.parent

# Prefixo do payload impresso no QR Code das etiquetas
QR_PREFIX = "SISPAT"

# Dimensões típicas de tela do coletor (modo desktop/dev)
WINDOW_WIDTH = 480
WINDOW_HEIGHT = 800

# Tema industrial — alto contraste para uso em campo
PRIMARY_PALETTE = "Teal"
ACCENT_PALETTE = "Amber"
THEME_STYLE = "Light"

_data_dir: Path | None = None


def _android_files_dir() -> Path | None:
    """Pasta gravável do app no Android (TC21)."""
    try:
        from kivy.utils import platform as kivy_platform
    except Exception:
        return None
    if kivy_platform != "android":
        return None
    try:
        from android.storage import app_storage_path

        return Path(app_storage_path()) / "sispat_data"
    except Exception:
        try:
            from jnius import autoclass

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            activity = PythonActivity.mActivity
            return Path(activity.getFilesDir().getAbsolutePath()) / "sispat_data"
        except Exception:
            return None


def get_data_dir() -> Path:
    """Diretório gravável: app storage no Android, ./data no desktop."""
    global _data_dir
    if _data_dir is not None:
        return _data_dir
    android_dir = _android_files_dir()
    if android_dir is not None:
        _data_dir = android_dir
    else:
        _data_dir = BASE_DIR / "data"
    _data_dir.mkdir(parents=True, exist_ok=True)
    return _data_dir


def get_db_path() -> Path:
    return get_data_dir() / "sispat.db"


def get_labels_dir() -> Path:
    path = get_data_dir() / "etiquetas"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_legacy_db_path() -> Path:
    """ini.sqlite empacotado no APK (somente leitura) ou na pasta do projeto."""
    return BASE_DIR / "ini.sqlite"


# Valores iniciais (desktop). No Android chamar refresh_runtime_paths() no start.
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "sispat.db"
LEGACY_DB_PATH = BASE_DIR / "ini.sqlite"
LABELS_DIR = DATA_DIR / "etiquetas"


def refresh_runtime_paths() -> None:
    """Atualiza DATA_DIR/DB_PATH após o Kivy iniciar (importante no APK)."""
    global DATA_DIR, DB_PATH, LABELS_DIR, LEGACY_DB_PATH, _data_dir
    _data_dir = None
    DATA_DIR = get_data_dir()
    DB_PATH = get_db_path()
    LABELS_DIR = get_labels_dir()
    LEGACY_DB_PATH = get_legacy_db_path()
