"""Leitura e geração de payloads QR Code / barcode para o TC21.

No Honeywell TC21 o scanner hardware costuma operar em modo wedge:
o código lido é injetado como teclado no campo focado + Enter.
Este módulo apenas interpreta o texto recebido.
"""

from __future__ import annotations

from typing import Any

from sispat.config import QR_PREFIX


def build_barcode(
    id_pat: int,
    cnpj: str,
    id_itm: int,
    id_cont: int,
    id_set: int,
    id_estad: int,
) -> str:
    """Gera código interno único (compatível com etiquetas numéricas)."""
    cnpj_digits = "".join(ch for ch in str(cnpj) if ch.isdigit())
    return f"{id_pat:06d}{cnpj_digits[-8:]}{id_itm:04d}{id_cont:02d}{id_set:03d}{id_estad:02d}"


def build_qr_payload(
    id_pat: int,
    cnpj: str,
    barcode: str = "",
) -> str:
    """Monta o texto a ser impresso no QR Code da etiqueta de patrimônio."""
    parts = [QR_PREFIX, str(id_pat), str(cnpj)]
    if barcode:
        parts.append(barcode)
    return "|".join(parts)


def parse_qr_payload(raw: str) -> dict[str, Any]:
    """Extrai id_pat / cnpj / barcode do texto lido pelo coletor."""
    text = (raw or "").strip()
    result: dict[str, Any] = {"raw": text, "id_pat": None, "cnpj": None, "barcode": None}

    if not text:
        return result

    # Formato padrão: SISPAT|<id_pat>|<cnpj>|<barcode?>
    if "|" in text:
        parts = [p.strip() for p in text.split("|")]
        if parts and parts[0].upper() == QR_PREFIX:
            if len(parts) >= 2 and parts[1].isdigit():
                result["id_pat"] = int(parts[1])
            if len(parts) >= 3:
                result["cnpj"] = parts[2]
            if len(parts) >= 4:
                result["barcode"] = parts[3]
            return result
        # formato alternativo sem prefixo: id|cnpj|barcode
        if parts[0].isdigit():
            result["id_pat"] = int(parts[0])
            if len(parts) >= 2:
                result["cnpj"] = parts[1]
            if len(parts) >= 3:
                result["barcode"] = parts[2]
            return result

    # PAT:123
    upper = text.upper()
    if upper.startswith("PAT:"):
        num = text.split(":", 1)[1].strip()
        if num.isdigit():
            result["id_pat"] = int(num)
            return result

    # Apenas ID numérico curto (IDs de patrimônio); códigos longos = barcode
    if text.isdigit():
        if len(text) <= 9:
            result["id_pat"] = int(text)
        result["barcode"] = text
        return result

    # Trata como barcode livre
    result["barcode"] = text
    return result
