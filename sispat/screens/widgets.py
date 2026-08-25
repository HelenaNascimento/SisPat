"""Widgets auxiliares para o coletor TC21 (botões grandes / navegação)."""

from __future__ import annotations

from kivymd.uix.button import MDRaisedButton
from kivymd.uix.toolbar import MDTopAppBar


def make_toolbar(title: str, on_back=None) -> MDTopAppBar:
    """Toolbar padrão. O botão Voltar grande na tela é o principal no TC21."""
    bar = MDTopAppBar(title=title, elevation=2)
    if on_back is not None:
        bar.left_action_items = [["arrow-left", lambda *_a: on_back()]]
    return bar


def make_back_button(on_back) -> MDRaisedButton:
    btn = MDRaisedButton(
        text="Voltar ao menu",
        size_hint=(1, None),
        height="48dp",
        md_bg_color=(0.35, 0.35, 0.35, 1),
    )
    btn.bind(on_release=lambda *_a: on_back())
    return btn


def make_primary_button(text: str, on_release, **kwargs) -> MDRaisedButton:
    opts = {
        "text": text,
        "size_hint": (1, None),
        "height": "56dp",
        "font_size": "18sp",
    }
    opts.update(kwargs)
    btn = MDRaisedButton(**opts)
    btn.bind(on_release=lambda *_a: on_release())
    return btn
