"""Tela de relatórios sob demanda."""

from pathlib import Path

from kivy.uix.screenmanager import Screen
from kivymd.toast import toast
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.toolbar import MDTopAppBar

from sispat.config import DATA_DIR
from sispat.database.repository import PatrimonioRepository
from sispat.services.report_service import ReportService


class RelatoriosScreen(Screen):
    def __init__(
        self,
        repo: PatrimonioRepository | None = None,
        reports: ReportService | None = None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.name = "relatorios"
        self.repo = repo or PatrimonioRepository()
        self.reports = reports or ReportService(self.repo)

        root = MDBoxLayout(orientation="vertical")
        toolbar = MDTopAppBar(
            title="Relatórios",
            elevation=2,
            left_action_items=[["arrow-left", lambda _x: self._back()]],
        )
        root.add_widget(toolbar)

        body = MDBoxLayout(orientation="vertical", padding="16dp", spacing="12dp")
        body.add_widget(
            MDLabel(
                text="Gere o relatório solicitado no coletor.",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="36dp",
            )
        )

        body.add_widget(
            MDRaisedButton(
                text="Resumo geral",
                size_hint_x=1,
                height="52dp",
                on_release=lambda _x: self._mostrar(self.reports.resumo_geral()),
            )
        )
        body.add_widget(
            MDRaisedButton(
                text="Lista de patrimônios",
                size_hint_x=1,
                height="52dp",
                on_release=lambda _x: self._mostrar(self.reports.lista_patrimonios()),
            )
        )
        body.add_widget(
            MDRaisedButton(
                text="Exportar CSV",
                size_hint_x=1,
                height="52dp",
                on_release=lambda _x: self._export_csv(),
            )
        )

        scroll = MDScrollView(size_hint_y=1)
        self.output = MDLabel(
            text="Selecione um relatório acima.",
            size_hint_y=None,
            markup=False,
        )
        self.output.bind(texture_size=self._sync_height)
        scroll.add_widget(self.output)
        body.add_widget(scroll)

        root.add_widget(body)
        self.add_widget(root)

    def _sync_height(self, *_args):
        self.output.height = max(self.output.texture_size[1], 120)
        self.output.text_size = (self.output.width, None)

    def _back(self):
        self.manager.current = "home"

    def _mostrar(self, texto: str):
        self.output.text = texto
        toast("Relatório gerado")

    def _export_csv(self):
        destino = DATA_DIR / "relatorios" / "patrimonios.csv"
        path = self.reports.export_csv(destino)
        self.output.text = (
            f"CSV exportado com sucesso.\n\nArquivo:\n{path}\n\n"
            f"{self.reports.export_csv_text()[:2000]}"
        )
        toast("CSV exportado")
