"""Tela para gerar e imprimir etiquetas QR dos patrimônios."""

from kivy.uix.screenmanager import Screen
from kivymd.toast import toast
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField

from sispat.config import get_labels_dir
from sispat.database.repository import PatrimonioRepository
from sispat.screens.widgets import make_back_button, make_toolbar
from sispat.services import label_service


class EtiquetasScreen(Screen):
    def __init__(self, repo: PatrimonioRepository | None = None, **kwargs):
        super().__init__(**kwargs)
        self.name = "etiquetas"
        self.repo = repo or PatrimonioRepository()
        self._pat = None
        self._last_path = None

        root = MDBoxLayout(orientation="vertical")
        root.add_widget(make_toolbar("Etiquetas QR", self._back))

        body = MDBoxLayout(orientation="vertical", padding="16dp", spacing="12dp")
        body.add_widget(make_back_button(self._back))
        body.add_widget(
            MDLabel(
                text=(
                    "Gere a etiqueta com QR Code para colar no equipamento.\n"
                    "Depois abra/imprima o PNG e recorte."
                ),
                theme_text_color="Secondary",
                size_hint_y=None,
                height="56dp",
            )
        )

        self.busca = MDTextField(
            hint_text="ID / QR / Barcode do patrimonio",
            icon_left="qrcode",
            size_hint_x=1,
            write_tab=False,
        )
        self.busca.bind(on_text_validate=lambda *_: self._carregar())
        body.add_widget(self.busca)

        body.add_widget(
            MDRaisedButton(
                text="Carregar patrimonio",
                size_hint=(1, None),
                height="48dp",
                on_release=lambda *_: self._carregar(),
            )
        )

        self.info = MDLabel(
            text="Informe o ID ou leia o QR para gerar a etiqueta.",
            size_hint_y=None,
            height="72dp",
        )
        body.add_widget(self.info)

        body.add_widget(
            MDRaisedButton(
                text="Gerar etiqueta PNG",
                size_hint=(1, None),
                height="52dp",
                md_bg_color=(0.0, 0.47, 0.42, 1),
                on_release=lambda *_: self._gerar(),
            )
        )
        body.add_widget(
            MDRaisedButton(
                text="Abrir etiqueta (visualizar/imprimir)",
                size_hint=(1, None),
                height="48dp",
                on_release=lambda *_: self._abrir(),
            )
        )
        body.add_widget(
            MDRaisedButton(
                text="Imprimir agora",
                size_hint=(1, None),
                height="48dp",
                on_release=lambda *_: self._imprimir(),
            )
        )
        body.add_widget(
            MDRaisedButton(
                text="Gerar folha (ultimos 4)",
                size_hint=(1, None),
                height="48dp",
                on_release=lambda *_: self._folha(),
            )
        )
        body.add_widget(
            MDRaisedButton(
                text="Abrir pasta de etiquetas",
                size_hint=(1, None),
                height="48dp",
                on_release=lambda *_: self._pasta(),
            )
        )

        self.status = MDLabel(text="", size_hint_y=None, height="64dp")
        body.add_widget(self.status)

        root.add_widget(body)
        self.add_widget(root)

    def load_patrimonio(self, id_pat: int) -> None:
        self.busca.text = str(id_pat)
        self._carregar()

    def _back(self):
        self.manager.current = "home"

    def _carregar(self):
        raw = (self.busca.text or "").strip()
        if not raw:
            toast("Informe o codigo")
            return
        pat = self.repo.find_by_qr(raw)
        if not pat:
            toast("Patrimonio nao encontrado")
            self.info.text = "Nao encontrado."
            self._pat = None
            return
        self._pat = pat
        self.info.text = (
            f"#{pat.id_pat:06d} — {pat.descricao_item}\n"
            f"{pat.empresa} | {pat.descricao_set}\n"
            f"QR: {pat.qr_payload()}"
        )
        toast(f"Carregado #{pat.id_pat}")

    def _gerar(self):
        if not self._pat:
            toast("Carregue um patrimonio primeiro")
            return
        path = label_service.save_label(self._pat)
        self._last_path = path
        self.status.text = f"Etiqueta salva:\n{path}"
        toast("Etiqueta gerada")

    def _abrir(self):
        if not self._last_path:
            if self._pat:
                self._gerar()
            else:
                toast("Gere a etiqueta primeiro")
                return
        try:
            label_service.open_file(self._last_path)
            toast("Arquivo aberto — use Ctrl+P para imprimir")
        except OSError as exc:
            toast(f"Nao foi possivel abrir: {exc}")

    def _imprimir(self):
        if not self._last_path:
            if self._pat:
                self._gerar()
            else:
                toast("Gere a etiqueta primeiro")
                return
        try:
            label_service.print_file(self._last_path)
            toast("Enviado para impressao")
        except OSError as exc:
            # Fallback: abrir para o usuario imprimir manualmente
            try:
                label_service.open_file(self._last_path)
                toast("Abra a imagem e use Ctrl+P para imprimir")
            except OSError:
                toast(f"Falha ao imprimir: {exc}")

    def _folha(self):
        pats = self.repo.list_patrimonios(limit=4)
        if not pats:
            toast("Nenhum patrimonio cadastrado")
            return
        path = label_service.save_labels_sheet(pats)
        self._last_path = path
        self.status.text = f"Folha salva ({len(pats)} etiquetas):\n{path}"
        try:
            label_service.open_file(path)
        except OSError:
            pass
        toast("Folha gerada")

    def _pasta(self):
        label_service.ensure_labels_dir()
        try:
            label_service.open_labels_folder()
            toast(f"Pasta: {get_labels_dir()}")
        except OSError as exc:
            self.status.text = f"Pasta: {get_labels_dir()}\n({exc})"
            toast("Pasta criada — abra manualmente data/etiquetas")
