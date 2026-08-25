"""Tela de leitura de QR Code via scanner hardware do TC21."""

from kivy.clock import Clock
from kivy.uix.screenmanager import Screen
from kivymd.toast import toast
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.toolbar import MDTopAppBar

from sispat.database.repository import PatrimonioRepository


class ScanScreen(Screen):
    """Campo focado recebe o wedge do scanner TC21 (QR/barcode + Enter)."""

    def __init__(self, repo: PatrimonioRepository | None = None, **kwargs):
        super().__init__(**kwargs)
        self.name = "scan"
        self.repo = repo or PatrimonioRepository()
        self._last_result = None

        root = MDBoxLayout(orientation="vertical")
        toolbar = MDTopAppBar(
            title="Ler QR Code",
            elevation=2,
            left_action_items=[["arrow-left", lambda _x: self._back()]],
        )
        root.add_widget(toolbar)

        body = MDBoxLayout(orientation="vertical", padding="16dp", spacing="12dp")
        body.add_widget(
            MDLabel(
                text="Aponte o coletor para a etiqueta e dispare o scanner.\nO código será preenchido automaticamente.",
                halign="center",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="56dp",
            )
        )

        self.field = MDTextField(
            hint_text="QR / Código do patrimônio",
            helper_text="Aguardando leitura do TC21…",
            helper_text_mode="on_focus",
            icon_left="qrcode-scan",
            size_hint_x=1,
            font_size="20sp",
            write_tab=False,
        )
        self.field.bind(on_text_validate=self._on_scan)
        body.add_widget(self.field)

        actions = MDBoxLayout(
            orientation="horizontal",
            spacing="8dp",
            size_hint_y=None,
            height="48dp",
        )
        actions.add_widget(
            MDRaisedButton(text="Buscar", size_hint_x=1, on_release=lambda _x: self._on_scan())
        )
        actions.add_widget(
            MDFlatButton(text="Limpar", size_hint_x=1, on_release=lambda _x: self._clear())
        )
        body.add_widget(actions)

        self.result_card = MDCard(
            orientation="vertical",
            padding="16dp",
            spacing="6dp",
            size_hint_y=None,
            height="220dp",
            radius=[8, 8, 8, 8],
        )
        self.result_label = MDLabel(
            text="Nenhum patrimônio lido ainda.",
            halign="left",
            valign="top",
        )
        self.result_card.add_widget(self.result_label)
        body.add_widget(self.result_card)

        edit_row = MDBoxLayout(
            orientation="horizontal",
            spacing="8dp",
            size_hint_y=None,
            height="48dp",
        )
        edit_row.add_widget(
            MDRaisedButton(
                text="Atualizar este item",
                size_hint_x=1,
                on_release=lambda _x: self._go_update(),
            )
        )
        body.add_widget(edit_row)

        root.add_widget(body)
        self.add_widget(root)

    def on_enter(self, *_args):
        Clock.schedule_once(lambda _dt: self._focus_field(), 0.2)

    def _focus_field(self):
        self.field.focus = True

    def _back(self):
        self.manager.current = "home"

    def _clear(self):
        self.field.text = ""
        self.result_label.text = "Nenhum patrimônio lido ainda."
        self._last_result = None
        self._focus_field()

    def _on_scan(self, *_args):
        raw = (self.field.text or "").strip()
        if not raw:
            toast("Leia ou digite um código")
            return
        pat = self.repo.find_by_qr(raw)
        if not pat:
            self.result_label.text = (
                f"Não encontrado:\n{raw}\n\n"
                "Verifique a etiqueta ou cadastre o patrimônio."
            )
            self._last_result = None
            toast("Patrimônio não encontrado")
            return
        self._last_result = pat
        self.result_label.text = (
            f"ID: #{pat.id_pat:06d}\n"
            f"Item: {pat.descricao_item}\n"
            f"Empresa: {pat.empresa}\n"
            f"Setor: {pat.descricao_set}\n"
            f"Estado: {pat.estado}\n"
            f"Responsável: {pat.responsavel_item}\n"
            f"Barcode: {pat.barcode}\n"
            f"QR: {pat.qr_payload()}"
        )
        toast(f"Patrimônio #{pat.id_pat} encontrado")
        self.field.text = ""
        Clock.schedule_once(lambda _dt: self._focus_field(), 0.15)

    def _go_update(self):
        if not self._last_result:
            toast("Leia um patrimônio primeiro")
            return
        screen = self.manager.get_screen("atualizar")
        screen.load_patrimonio(self._last_result.id_pat)
        self.manager.current = "atualizar"
