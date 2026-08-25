"""Tela de atualização de patrimônio (após leitura QR ou busca por ID)."""

from kivy.clock import Clock
from kivy.uix.screenmanager import Screen
from kivymd.toast import toast
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.textfield import MDTextField
from kivymd.uix.toolbar import MDTopAppBar

from sispat.database.repository import PatrimonioRepository


class AtualizarScreen(Screen):
    def __init__(self, repo: PatrimonioRepository | None = None, **kwargs):
        super().__init__(**kwargs)
        self.name = "atualizar"
        self.repo = repo or PatrimonioRepository()
        self._pat = None
        self._estados = []
        self._setores = []
        self._sel_estado = None
        self._sel_setor = None
        self._estado_menu = None
        self._setor_menu = None

        root = MDBoxLayout(orientation="vertical")
        toolbar = MDTopAppBar(
            title="Atualizar Dados",
            elevation=2,
            left_action_items=[["arrow-left", lambda _x: self._back()]],
        )
        root.add_widget(toolbar)

        scroll = MDScrollView()
        form = MDBoxLayout(
            orientation="vertical",
            padding="16dp",
            spacing="10dp",
            size_hint_y=None,
        )
        form.bind(minimum_height=form.setter("height"))

        form.add_widget(
            MDLabel(
                text="Leia o QR ou informe o ID / barcode do patrimônio.",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="40dp",
            )
        )

        self.busca = MDTextField(
            hint_text="QR / ID / Barcode",
            icon_left="qrcode-scan",
            size_hint_x=1,
            write_tab=False,
        )
        self.busca.bind(on_text_validate=lambda *_: self._carregar())
        form.add_widget(self.busca)

        row = MDBoxLayout(orientation="horizontal", spacing="8dp", size_hint_y=None, height="44dp")
        row.add_widget(MDRaisedButton(text="Carregar", size_hint_x=1, on_release=lambda _x: self._carregar()))
        row.add_widget(MDFlatButton(text="Limpar", size_hint_x=1, on_release=lambda _x: self._limpar()))
        form.add_widget(row)

        self.info = MDLabel(text="", size_hint_y=None, height="48dp")
        form.add_widget(self.info)

        self.descricao = MDTextField(hint_text="Descrição do item", size_hint_x=1)
        self.responsavel = MDTextField(hint_text="Responsável pelo item", size_hint_x=1)
        self.end_mac = MDTextField(hint_text="Endereço MAC", size_hint_x=1)
        self.observacao = MDTextField(hint_text="Observação", size_hint_x=1)
        self.data_baixa = MDTextField(hint_text="Data da baixa (AAAAMMDD)", size_hint_x=1)

        self.btn_estado = MDRaisedButton(
            text="Estado", size_hint_x=1, on_release=self._open_estado_menu
        )
        self.btn_setor = MDRaisedButton(
            text="Setor", size_hint_x=1, on_release=self._open_setor_menu
        )

        for w in (
            self.descricao,
            self.btn_setor,
            self.btn_estado,
            self.responsavel,
            self.end_mac,
            self.data_baixa,
            self.observacao,
        ):
            form.add_widget(w)

        form.add_widget(
            MDRaisedButton(
                text="Salvar alterações",
                size_hint_x=1,
                height="52dp",
                md_bg_color=(0.0, 0.47, 0.42, 1),
                on_release=lambda _x: self._salvar(),
            )
        )

        scroll.add_widget(form)
        root.add_widget(scroll)
        self.add_widget(root)

    def on_enter(self, *_args):
        self._estados = self.repo.list_estados()
        self._setores = self.repo.list_setores()
        Clock.schedule_once(lambda _dt: setattr(self.busca, "focus", True), 0.2)

    def load_patrimonio(self, id_pat: int) -> None:
        """Pré-carrega a partir da tela de scan."""
        self.busca.text = str(id_pat)
        self._carregar()

    def _back(self):
        self.manager.current = "home"

    def _limpar(self):
        self._pat = None
        self.busca.text = ""
        self.info.text = ""
        self.descricao.text = ""
        self.responsavel.text = ""
        self.end_mac.text = ""
        self.observacao.text = ""
        self.data_baixa.text = ""
        self.btn_estado.text = "Estado"
        self.btn_setor.text = "Setor"
        self.busca.focus = True

    def _carregar(self):
        raw = (self.busca.text or "").strip()
        if not raw:
            toast("Informe o código")
            return
        pat = self.repo.find_by_qr(raw)
        if not pat:
            toast("Patrimônio não encontrado")
            self.info.text = "Não encontrado."
            return
        self._pat = pat
        self.info.text = f"Editando #{pat.id_pat:06d} — {pat.empresa}"
        self.descricao.text = pat.descricao_item
        self.responsavel.text = pat.responsavel_item
        self.end_mac.text = pat.end_mac
        self.observacao.text = pat.observacao
        self.data_baixa.text = pat.data_baixa
        self.btn_estado.text = f"Estado: {pat.estado}"
        self.btn_setor.text = f"Setor: {pat.descricao_set}"
        self._sel_estado = next(
            (e for e in self._estados if e.id_estad == pat.id_estad), None
        )
        self._sel_setor = next(
            (s for s in self._setores if s.id_set == pat.id_set), None
        )
        toast(f"Carregado #{pat.id_pat}")

    def _open_estado_menu(self, button):
        items = [
            {"text": e.descricao, "on_release": lambda x=e: self._pick_estado(x)}
            for e in self._estados
        ]
        self._estado_menu = MDDropdownMenu(caller=button, items=items, width_mult=3)
        self._estado_menu.open()

    def _pick_estado(self, estado):
        self._sel_estado = estado
        self.btn_estado.text = f"Estado: {estado.descricao}"
        if self._estado_menu:
            self._estado_menu.dismiss()

    def _open_setor_menu(self, button):
        items = [
            {"text": s.descricao_setor, "on_release": lambda x=s: self._pick_setor(x)}
            for s in self._setores
        ]
        self._setor_menu = MDDropdownMenu(caller=button, items=items or [{"text": "(nenhum)"}], width_mult=4)
        self._setor_menu.open()

    def _pick_setor(self, setor):
        self._sel_setor = setor
        self.btn_setor.text = f"Setor: {setor.descricao_setor}"
        if self._setor_menu:
            self._setor_menu.dismiss()

    def _salvar(self):
        if not self._pat:
            toast("Carregue um patrimônio primeiro")
            return
        pat = self._pat
        pat.descricao_item = (self.descricao.text or "").strip() or pat.descricao_item
        pat.responsavel_item = (self.responsavel.text or "").strip()
        pat.end_mac = (self.end_mac.text or "").strip()
        pat.observacao = (self.observacao.text or "").strip()
        pat.data_baixa = (self.data_baixa.text or "").strip()
        if self._sel_estado:
            pat.id_estad = self._sel_estado.id_estad
            pat.estado = self._sel_estado.descricao
        if self._sel_setor:
            pat.id_set = self._sel_setor.id_set
            pat.descricao_set = self._sel_setor.descricao_setor
            pat.responsavel_setor = self._sel_setor.responsavel_setor
        self.repo.update_patrimonio(pat)
        toast(f"Patrimônio #{pat.id_pat} atualizado")
        self.info.text = f"Atualizado #{pat.id_pat:06d}"
