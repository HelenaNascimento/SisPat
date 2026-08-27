"""Aplicação SisPat (KivyMD) para coletor Honeywell TC21."""

from __future__ import annotations

import os

from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager
from kivy.utils import platform
from kivymd.app import MDApp

from sispat import config as app_config
from sispat.config import (
    APP_TITLE,
    PRIMARY_PALETTE,
    THEME_STYLE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from sispat.database.repository import PatrimonioRepository
from sispat.screens import (
    AtualizarScreen,
    CadastroScreen,
    EtiquetasScreen,
    HomeScreen,
    RelatoriosScreen,
    ScanScreen,
)
from sispat.services.report_service import ReportService


class SisPatApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = APP_TITLE
        app_config.refresh_runtime_paths()
        self.repo = PatrimonioRepository(app_config.get_db_path())
        self.reports = ReportService(self.repo)

    def build(self):
        # Em desktop usa janela no formato do coletor; no Android fica fullscreen.
        if platform != "android" and os.environ.get("SISPAT_FULLSCREEN", "").lower() not in (
            "1",
            "true",
        ):
            Window.size = (WINDOW_WIDTH, WINDOW_HEIGHT)

        self.theme_cls.theme_style = THEME_STYLE
        self.theme_cls.primary_palette = PRIMARY_PALETTE
        self.theme_cls.material_style = "M3"

        sm = ScreenManager()
        sm.add_widget(HomeScreen())
        sm.add_widget(ScanScreen(repo=self.repo))
        sm.add_widget(CadastroScreen(repo=self.repo))
        sm.add_widget(AtualizarScreen(repo=self.repo))
        sm.add_widget(EtiquetasScreen(repo=self.repo))
        sm.add_widget(RelatoriosScreen(repo=self.repo, reports=self.reports))
        return sm


def run():
    SisPatApp().run()


if __name__ == "__main__":
    run()
