"""Tela inicial / menu principal."""

from kivy.uix.screenmanager import Screen
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.toolbar import MDTopAppBar


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "home"
        root = MDBoxLayout(orientation="vertical", spacing=0)

        toolbar = MDTopAppBar(title="SisPat", elevation=2)
        root.add_widget(toolbar)

        body = MDBoxLayout(
            orientation="vertical",
            padding="24dp",
            spacing="16dp",
            adaptive_height=False,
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

        buttons = [
            ("Ler QR Code", "scan"),
            ("Cadastrar Patrimônio", "cadastro"),
            ("Atualizar Dados", "atualizar"),
            ("Relatórios", "relatorios"),
        ]
        for text, screen_name in buttons:
            btn = MDRaisedButton(
                text=text,
                size_hint_x=1,
                height="56dp",
                font_size="18sp",
                on_release=lambda _x, s=screen_name: self._go(s),
            )
            body.add_widget(btn)

        root.add_widget(body)
        self.add_widget(root)

    def _go(self, screen_name: str) -> None:
        self.manager.current = screen_name
