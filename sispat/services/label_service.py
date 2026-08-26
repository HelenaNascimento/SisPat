"""Gera etiquetas QR Code para colar nos patrimônios."""

from __future__ import annotations

import os
import platform
import subprocess
from pathlib import Path
from typing import Optional, Sequence

from PIL import Image, ImageDraw, ImageFont

from sispat.config import get_labels_dir
from sispat.models.entities import Patrimonio
from sispat.services.qrcode_service import build_qr_payload

try:
    import qrcode
    from qrcode.constants import ERROR_CORRECT_M
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "Pacote 'qrcode' nao instalado. Rode: pip install 'qrcode[pil]'"
    ) from exc


# Tamanho aproximado de etiqueta adesiva ~50x70 mm em 203 dpi (impressora térmica comum)
LABEL_W = 400
LABEL_H = 560
QR_BOX = 10
MARGIN = 20


def ensure_labels_dir(destino: Optional[Path] = None) -> Path:
    path = Path(destino or get_labels_dir())
    path.mkdir(parents=True, exist_ok=True)
    return path


def make_qr_image(payload: str, box_size: int = QR_BOX) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_M,
        box_size=box_size,
        border=2,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white").convert("RGB")


def _load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "arial.ttf",
        "Arial.ttf",
        "DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
    ]
    for name in candidates:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _fit_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    if draw.textlength(text, font=font) <= max_w:
        return text
    ell = "..."
    while text and draw.textlength(text + ell, font=font) > max_w:
        text = text[:-1]
    return text + ell if text else ell


def build_label_image(pat: Patrimonio) -> Image.Image:
    """Monta etiqueta com QR + ID + descricao para colar no equipamento."""
    payload = build_qr_payload(pat.id_pat or 0, pat.cnpj, pat.barcode)
    qr_img = make_qr_image(payload)

    canvas = Image.new("RGB", (LABEL_W, LABEL_H), "white")
    draw = ImageDraw.Draw(canvas)

    font_title = _load_font(22)
    font_body = _load_font(18)
    font_small = _load_font(14)

    y = MARGIN
    draw.text((MARGIN, y), "SisPat", fill="black", font=font_title)
    y += 28
    draw.text(
        (MARGIN, y),
        _fit_text(draw, pat.empresa or "", font_small, LABEL_W - 2 * MARGIN),
        fill="black",
        font=font_small,
    )
    y += 24

    # QR centralizado
    qr_w, qr_h = qr_img.size
    max_qr = LABEL_W - 2 * MARGIN
    if qr_w > max_qr:
        ratio = max_qr / qr_w
        qr_img = qr_img.resize((int(qr_w * ratio), int(qr_h * ratio)))
        qr_w, qr_h = qr_img.size
    x_qr = (LABEL_W - qr_w) // 2
    canvas.paste(qr_img, (x_qr, y))
    y += qr_h + 12

    id_txt = f"PAT #{(pat.id_pat or 0):06d}"
    draw.text((MARGIN, y), id_txt, fill="black", font=font_title)
    y += 30

    desc = _fit_text(draw, pat.descricao_item or "", font_body, LABEL_W - 2 * MARGIN)
    draw.text((MARGIN, y), desc, fill="black", font=font_body)
    y += 26

    setor = _fit_text(
        draw,
        f"Setor: {pat.descricao_set or '-'}",
        font_small,
        LABEL_W - 2 * MARGIN,
    )
    draw.text((MARGIN, y), setor, fill="black", font=font_small)
    y += 20

    bc = _fit_text(draw, pat.barcode or "", font_small, LABEL_W - 2 * MARGIN)
    draw.text((MARGIN, y), bc, fill="black", font=font_small)

    # Borda para corte
    draw.rectangle(
        [1, 1, LABEL_W - 2, LABEL_H - 2],
        outline="black",
        width=2,
    )
    return canvas


def save_label(
    pat: Patrimonio,
    destino: Optional[Path] = None,
) -> Path:
    folder = ensure_labels_dir(destino.parent if destino else None)
    if destino is None:
        destino = folder / f"etiqueta_pat_{pat.id_pat:06d}.png"
    else:
        destino = Path(destino)
        destino.parent.mkdir(parents=True, exist_ok=True)

    img = build_label_image(pat)
    img.save(destino, format="PNG")
    return destino


def save_labels_sheet(
    patrimonios: Sequence[Patrimonio],
    destino: Optional[Path] = None,
    cols: int = 2,
    rows: int = 2,
) -> Path:
    """Gera folha A4 aproximada com varias etiquetas para impressao."""
    folder = ensure_labels_dir()
    if destino is None:
        destino = folder / "folha_etiquetas.png"
    else:
        destino = Path(destino)

    # A4 ~ 1240x1754 @ 150 dpi
    page_w, page_h = 1240, 1754
    pad = 30
    cell_w = (page_w - pad * (cols + 1)) // cols
    cell_h = (page_h - pad * (rows + 1)) // rows

    page = Image.new("RGB", (page_w, page_h), "white")
    capacity = cols * rows
    for idx, pat in enumerate(list(patrimonios)[:capacity]):
        label = build_label_image(pat)
        label = label.resize((cell_w, cell_h))
        r, c = divmod(idx, cols)
        # layout linha a linha
        r, c = idx // cols, idx % cols
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + pad)
        page.paste(label, (x, y))

    page.save(destino, format="PNG")
    return destino


def open_file(path: Path) -> None:
    """Abre o arquivo no visualizador padrao (Windows: prontos para imprimir)."""
    path = Path(path).resolve()
    system = platform.system()
    if system == "Windows":
        os.startfile(str(path))  # type: ignore[attr-defined]
    elif system == "Darwin":
        subprocess.run(["open", str(path)], check=False)
    else:
        subprocess.run(["xdg-open", str(path)], check=False)


def print_file(path: Path) -> None:
    """Envia para impressao padrao do sistema (Windows: verb print)."""
    path = Path(path).resolve()
    system = platform.system()
    if system == "Windows":
        os.startfile(str(path), "print")  # type: ignore[attr-defined]
    elif system == "Darwin":
        subprocess.run(["lp", str(path)], check=False)
    else:
        subprocess.run(["lp", str(path)], check=False)


def open_labels_folder() -> Path:
    folder = ensure_labels_dir()
    open_file(folder)
    return folder
