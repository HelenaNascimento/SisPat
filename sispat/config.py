"""Configuração do SisPat."""

from pathlib import Path

APP_NAME = "SisPat"
APP_TITLE = "SisPat - Patrimonio"

# Diretório raiz do projeto e banco de dados
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "sispat.db"
LEGACY_DB_PATH = BASE_DIR / "ini.sqlite"
LABELS_DIR = DATA_DIR / "etiquetas"

# Prefixo do payload impresso no QR Code das etiquetas
QR_PREFIX = "SISPAT"

# Dimensões típicas de tela do coletor (modo desktop/dev)
WINDOW_WIDTH = 480
WINDOW_HEIGHT = 800

# Tema industrial — alto contraste para uso em campo
PRIMARY_PALETTE = "Teal"
ACCENT_PALETTE = "Amber"
THEME_STYLE = "Light"
