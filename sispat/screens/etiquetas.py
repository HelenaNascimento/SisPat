"""Tela para gerar e imprimir etiquetas QR dos patrimônios."""

from kivy.uix.image import Image
from kivy.uix.screenmanager import Screen
from kivymd.toast import toast
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivy.uix.scrollview import ScrollView
from kivymd.uix.textfield import MDTextField

from sispat.config import get_labels_dir, is_android, labels_dir_hint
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

        scroll = ScrollView(do_scroll_x=False)
        body = MDBoxLayout(
            orientation="vertical",
            padding="16dp",
            spacing="10dp",
            size_hint_y=None,
        )
        body.bind(minimum_height=body.setter("height"))

        body.add_widget(make_back_button(self._back))
        body.add_widget(
            MDLabel(
                text=(
                    "Gere a etiqueta com QR Code para colar no equipamento.\n"
                    "No coletor a imagem aparece abaixo e tambem em:\n"
                    f"{labels_dir_hint()}"
                ),
                theme_text_color="Secondary",
                size_hint_y=None,
                height="88dp",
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

        self.preview = Image(
            source="",
            allow_stretch=True,
            keep_ratio=True,
            size_hint=(1, None),
            height="280dp",
            opacity=0,
        )
        body.add_widget(self.preview)

        body.add_widget(
            MDRaisedButton(
                text="Abrir / compartilhar etiqueta",
                size_hint=(1, None),
                height="48dp",
                on_release=lambda *_: self._abrir(),
            )
        )
        body.add_widget(
            MDRaisedButton(
                text="Compartilhar (WhatsApp / impressora)",
                size_hint=(1, None),
                height="48dp",
                on_release=lambda *_: self._compartilhar(),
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

        self.status = MDLabel(text="", size_hint_y=None, height="96dp")
        body.add_widget(self.status)

        scroll.add_widget(body)
        root.add_widget(scroll)
        self.add_widget(root)

    def load_patrimonio(self, id_pat: int) -> None:
        self.busca.text = str(id_pat)
        self._carregar()

    def _back(self):
        self.manager.current = "home"

    def _show_preview(self, path) -> None:
        """Mostra a etiqueta na propria tela (funciona no coletor sem app externo)."""
        self._last_path = path
        # Forca reload do cache do Kivy ao regenerar o mesmo nome
        self.preview.source = ""
        self.preview.reload()
        self.preview.source = str(path)
        self.preview.reload()
        self.preview.opacity = 1
        hint = labels_dir_hint()
        self.status.text = f"Etiqueta salva:\n{path}\n\nOnde achar: {hint}"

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
        self._show_preview(path)
        toast("Etiqueta gerada — veja a preview abaixo")

    def _abrir(self):
        if not self._last_path:
            if self._pat:
                self._gerar()
            else:
                toast("Gere a etiqueta primeiro")
                return
        # Preview ja e a forma principal no coletor
        self._show_preview(self._last_path)
        try:
            if is_android():
                label_service.share_file(self._last_path)
                toast("Escolha um app para abrir/compartilhar")
            else:
                label_service.open_file(self._last_path)
                toast("Arquivo aberto — use Ctrl+P para imprimir")
        except OSError as exc:
            toast(f"Preview ok. Externo: {exc}")

    def _compartilhar(self):
        if not self._last_path:
            if self._pat:
                self._gerar()
            else:
                toast("Gere a etiqueta primeiro")
                return
        try:
            label_service.share_file(self._last_path)
            toast("Escolha o app (WhatsApp, Drive, impressora...)")
        except OSError as exc:
            toast(f"Nao foi possivel compartilhar: {exc}")

    def _imprimir(self):
        if not self._last_path:
            if self._pat:
                self._gerar()
            else:
                toast("Gere a etiqueta primeiro")
                return
        try:
            label_service.print_file(self._last_path)
            if is_android():
                toast("Compartilhe com o app da impressora")
            else:
                toast("Enviado para impressao")
        except OSError as exc:
            try:
                label_service.open_file(self._last_path)
                toast("Abra a imagem e imprima pelo visualizador")
            except OSError:
                toast(f"Falha ao imprimir: {exc}")

    def _folha(self):
        pats = self.repo.list_patrimonios(limit=4)
        if not pats:
            toast("Nenhum patrimonio cadastrado")
            return
        path = label_service.save_labels_sheet(pats)
        self._show_preview(path)
        toast("Folha gerada — veja a preview")

    def _pasta(self):
        label_service.ensure_labels_dir()
        hint = labels_dir_hint()
        path = get_labels_dir()
        self.status.text = f"Pasta das etiquetas:\n{path}\n\nNo coletor: {hint}"
        try:
            label_service.open_labels_folder()
            toast(hint)
        except OSError as exc:
            toast("Veja o caminho na tela — pasta criada")
            self.status.text = f"Pasta: {path}\n{hint}\n({exc})"
