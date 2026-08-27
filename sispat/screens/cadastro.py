"""Tela de cadastro de patrimônio."""

from datetime import date

from kivy.uix.screenmanager import Screen
from kivymd.toast import toast
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.textfield import MDTextField

from sispat.database.repository import PatrimonioRepository
from sispat.models.entities import Item, Patrimonio, Setor
from sispat.screens.widgets import make_back_button, make_toolbar
from sispat.services import label_service
from sispat.services.qrcode_service import build_qr_payload


class CadastroScreen(Screen):
    def __init__(self, repo: PatrimonioRepository | None = None, **kwargs):
        super().__init__(**kwargs)
        self.name = "cadastro"
        self.repo = repo or PatrimonioRepository()
        self._estabs = []
        self._setores = []
        self._contabeis = []
        self._estados = []
        self._sel_estab = None
        self._sel_setor = None
        self._sel_cont = None
        self._sel_estado = None

        root = MDBoxLayout(orientation="vertical")
        root.add_widget(make_toolbar("Cadastrar Patrimônio", self._back))

        scroll = MDScrollView()
        form = MDBoxLayout(
            orientation="vertical",
            padding="16dp",
            spacing="10dp",
            size_hint_y=None,
        )
        form.bind(minimum_height=form.setter("height"))

        form.add_widget(make_back_button(self._back))
        form.add_widget(
            MDLabel(
                text="Preencha os dados do bem e gere a etiqueta QR.",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="36dp",
            )
        )

        self.descricao = MDTextField(hint_text="Descrição do item *", size_hint_x=1)
        self.fabricante = MDTextField(hint_text="Fabricante", size_hint_x=1)
        self.modelo = MDTextField(hint_text="Modelo", size_hint_x=1)
        self.responsavel = MDTextField(hint_text="Responsável pelo item", size_hint_x=1)
        self.end_mac = MDTextField(hint_text="Endereço MAC (opcional)", size_hint_x=1)
        self.observacao = MDTextField(hint_text="Observação", size_hint_x=1)
        self.data_entrega = MDTextField(
            hint_text="Data entrega (AAAAMMDD)",
            text=date.today().strftime("%Y%m%d"),
            size_hint_x=1,
        )
        self.novo_setor = MDTextField(
            hint_text="Novo setor (se não existir na lista)",
            size_hint_x=1,
        )

        self.btn_estab = MDRaisedButton(
            text="Empresa *", size_hint_x=1, on_release=self._open_estab_menu
        )
        self.btn_setor = MDRaisedButton(
            text="Setor *", size_hint_x=1, on_release=self._open_setor_menu
        )
        self.btn_cont = MDRaisedButton(
            text="Conta contábil *", size_hint_x=1, on_release=self._open_cont_menu
        )
        self.btn_estado = MDRaisedButton(
            text="Estado: Bom", size_hint_x=1, on_release=self._open_estado_menu
        )

        for w in (
            self.descricao,
            self.fabricante,
            self.modelo,
            self.btn_estab,
            self.btn_setor,
            self.novo_setor,
            self.btn_cont,
            self.btn_estado,
            self.responsavel,
            self.data_entrega,
            self.end_mac,
            self.observacao,
        ):
            form.add_widget(w)

        form.add_widget(
            MDRaisedButton(
                text="Salvar patrimônio",
                size_hint_x=1,
                height="52dp",
                md_bg_color=(0.0, 0.47, 0.42, 1),
                on_release=lambda _x: self._salvar(),
            )
        )
        self.qr_label = MDLabel(
            text="",
            halign="center",
            theme_text_color="Primary",
            size_hint_y=None,
            height="72dp",
        )
        form.add_widget(self.qr_label)

        scroll.add_widget(form)
        root.add_widget(scroll)
        self.add_widget(root)

        self._estab_menu = None
        self._setor_menu = None
        self._cont_menu = None
        self._estado_menu = None

    def on_enter(self, *_args):
        self._reload_lookups()

    def _back(self):
        self.manager.current = "home"

    def _reload_lookups(self):
        self._estabs = self.repo.list_estabelecimentos()
        self._setores = self.repo.list_setores()
        self._contabeis = self.repo.list_contabil()
        self._estados = self.repo.list_estados()
        if self._estabs and not self._sel_estab:
            self._sel_estab = self._estabs[0]
            self.btn_estab.text = f"Empresa: {self._sel_estab.empresa}"
        if self._estados and not self._sel_estado:
            bom = next((e for e in self._estados if e.descricao == "Bom"), self._estados[0])
            self._sel_estado = bom
            self.btn_estado.text = f"Estado: {bom.descricao}"

    def _open_estab_menu(self, button):
        items = [
            {
                "text": f"{e.empresa} ({e.id_est})",
                "on_release": lambda x=e: self._pick_estab(x),
            }
            for e in self._estabs
        ]
        self._estab_menu = MDDropdownMenu(caller=button, items=items)
        self._estab_menu.open()

    def _pick_estab(self, estab):
        self._sel_estab = estab
        self.btn_estab.text = f"Empresa: {estab.empresa}"
        if self._estab_menu:
            self._estab_menu.dismiss()

    def _open_setor_menu(self, button):
        items = [
            {
                "text": s.descricao_setor,
                "on_release": lambda x=s: self._pick_setor(x),
            }
            for s in self._setores
        ]
        self._setor_menu = MDDropdownMenu(caller=button, items=items or [{"text": "(nenhum)"}])
        self._setor_menu.open()

    def _pick_setor(self, setor):
        self._sel_setor = setor
        self.btn_setor.text = f"Setor: {setor.descricao_setor}"
        self.novo_setor.text = ""
        if self._setor_menu:
            self._setor_menu.dismiss()

    def _open_cont_menu(self, button):
        items = [
            {
                "text": c.descricao,
                "on_release": lambda x=c: self._pick_cont(x),
            }
            for c in self._contabeis
        ]
        self._cont_menu = MDDropdownMenu(caller=button, items=items)
        self._cont_menu.open()

    def _pick_cont(self, cont):
        self._sel_cont = cont
        self.btn_cont.text = f"Contábil: {cont.descricao}"
        if self._cont_menu:
            self._cont_menu.dismiss()

    def _open_estado_menu(self, button):
        items = [
            {
                "text": e.descricao,
                "on_release": lambda x=e: self._pick_estado(x),
            }
            for e in self._estados
        ]
        self._estado_menu = MDDropdownMenu(caller=button, items=items)
        self._estado_menu.open()

    def _pick_estado(self, estado):
        self._sel_estado = estado
        self.btn_estado.text = f"Estado: {estado.descricao}"
        if self._estado_menu:
            self._estado_menu.dismiss()

    def _salvar(self):
        desc = (self.descricao.text or "").strip()
        if not desc:
            toast("Informe a descrição do item")
            return
        if not self._sel_estab:
            toast("Selecione a empresa")
            return
        if not self._sel_cont:
            toast("Selecione a conta contábil")
            return
        if not self._sel_estado:
            toast("Selecione o estado")
            return

        setor = self._sel_setor
        novo = (self.novo_setor.text or "").strip()
        if novo:
            setor = self.repo.create_setor(
                Setor(id_set=None, descricao_setor=novo, responsavel_setor="", responsavel_item="")
            )
            self._setores = self.repo.list_setores()
        if not setor:
            toast("Selecione ou informe um setor")
            return

        item = self.repo.create_item(
            Item(
                id_itm=None,
                descricao=desc,
                fabricante=(self.fabricante.text or "").strip(),
                modelo=(self.modelo.text or "").strip(),
                observacao=(self.observacao.text or "").strip(),
                estado=self._sel_estado.descricao,
                data_compra=(self.data_entrega.text or "").strip(),
            )
        )

        pat = self.repo.create_patrimonio(
            Patrimonio(
                id_pat=None,
                empresa=self._sel_estab.empresa,
                cnpj=self._sel_estab.id_est,
                data_entrega=(self.data_entrega.text or date.today().strftime("%Y%m%d")).strip(),
                id_itm=item.id_itm,
                descricao_item=item.descricao,
                id_cont=self._sel_cont.id_cont,
                descricao_cont=self._sel_cont.descricao,
                id_set=setor.id_set,
                descricao_set=setor.descricao_setor,
                responsavel_setor=setor.responsavel_setor,
                responsavel_item=(self.responsavel.text or "").strip(),
                estado=self._sel_estado.descricao,
                id_estad=self._sel_estado.id_estad,
                end_mac=(self.end_mac.text or "").strip(),
                observacao=(self.observacao.text or "").strip(),
            )
        )
        qr = build_qr_payload(pat.id_pat, pat.cnpj, pat.barcode)
        try:
            label_path = label_service.save_label(pat)
            self.qr_label.text = (
                f"Salvo #{pat.id_pat:06d}\nQR: {qr}\n"
                f"Etiqueta: {label_path}\n"
                "Abra Imprimir Etiquetas QR para ver a preview.\n"
                "No coletor: Arquivos → Download → SisPat → etiquetas"
            )
        except Exception as exc:  # noqa: BLE001
            self.qr_label.text = (
                f"Salvo #{pat.id_pat:06d}\nQR: {qr}\n"
                f"Barcode: {pat.barcode}\n(Etiqueta nao gerada: {exc})"
            )
        toast(f"Patrimonio #{pat.id_pat} cadastrado")
        self.descricao.text = ""
        self.fabricante.text = ""
        self.modelo.text = ""
        self.responsavel.text = ""
        self.end_mac.text = ""
        self.observacao.text = ""
        self.novo_setor.text = ""
