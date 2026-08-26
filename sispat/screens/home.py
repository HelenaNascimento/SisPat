"""Tela inicial / menu principal."""

from kivy.uix.screenmanager import Screen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.toolbar import MDTopAppBar

from sispat.screens.widgets import make_primary_button


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "home"
        root = MDBoxLayout(orientation="vertical", spacing=0)
        root.add_widget(MDTopAppBar(title="SisPat", elevation=2))

        body = MDBoxLayout(
            orientation="vertical",
            padding="24dp",
            spacing="14dp",
            size_hint=(1, 1),
        )
        body.add_widget(
            MDLabel(
                text="Patrimônio · Coletor TC21",
                halign="center",
                font_style="H5",
                size_hint_y=None,
                height="48dp",
            )
        )
        body.add_widget(
            MDLabel(
                text="Leia o QR Code da etiqueta, cadastre, atualize\ne solicite relatórios em campo.",
                halign="center",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="64dp",
            )
        )

        for text, screen_name in (
            ("Ler QR Code", "scan"),
            ("Cadastrar Patrimonio", "cadastro"),
            ("Atualizar Dados", "atualizar"),
            ("Imprimir Etiquetas QR", "etiquetas"),
            ("Relatorios", "relatorios"),
        ):
            body.add_widget(
                make_primary_button(text, lambda s=screen_name: self._go(s))
            )

        # Empurra conteúdo para o topo em telas altas do coletor
        body.add_widget(MDLabel(text="", size_hint_y=1))

        root.add_widget(body)
        self.add_widget(root)

    def _go(self, screen_name: str) -> None:
        self.manager.current = screen_name
