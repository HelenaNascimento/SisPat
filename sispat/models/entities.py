"""Modelos de domínio do SisPat."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


@dataclass
class Estabelecimento:
    id_est: str  # CNPJ
    empresa: str
    razao_social: str
    telefone: str = ""
    endereco: str = ""
    bairro: str = ""
    cidade: str = ""
    uf: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Setor:
    id_set: Optional[int]
    descricao_setor: str
    responsavel_setor: str = ""
    responsavel_item: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Contabil:
    id_cont: Optional[int]
    descricao: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Estado:
    id_estad: Optional[int]
    descricao: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Item:
    id_itm: Optional[int]
    descricao: str
    fabricante: str = ""
    modelo: str = ""
    data_compra: str = ""
    observacao: str = ""
    baixa: int = 0
    data_baixa: str = ""
    motivo_baixa: str = ""
    estado: str = "Bom"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Patrimonio:
    id_pat: Optional[int]
    empresa: str
    cnpj: str
    data_entrega: str
    id_itm: int
    descricao_item: str
    id_cont: int
    descricao_cont: str
    id_set: int
    descricao_set: str
    responsavel_setor: str = ""
    responsavel_item: str = ""
    barcode: str = ""
    estado: str = "Bom"
    id_estad: int = 2
    end_mac: str = ""
    data_baixa: str = ""
    observacao: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def qr_payload(self) -> str:
        """Conteúdo impresso no QR Code da etiqueta."""
        from sispat.config import QR_PREFIX

        return f"{QR_PREFIX}|{self.id_pat}|{self.cnpj}|{self.barcode}"
