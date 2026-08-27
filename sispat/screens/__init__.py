"""Telas do SisPat para coletor TC21."""

from .atualizar import AtualizarScreen
from .cadastro import CadastroScreen
from .etiquetas import EtiquetasScreen
from .home import HomeScreen
from .relatorios import RelatoriosScreen
from .scan import ScanScreen

__all__ = [
    "HomeScreen",
    "ScanScreen",
    "CadastroScreen",
    "AtualizarScreen",
    "RelatoriosScreen",
    "EtiquetasScreen",
]
