"""Geração de relatórios de patrimônio."""

from __future__ import annotations

import csv
import io
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Optional, Sequence

from sispat.models.entities import Patrimonio

if TYPE_CHECKING:
    from sispat.database.repository import PatrimonioRepository


class ReportService:
    def __init__(self, repo: Optional["PatrimonioRepository"] = None):
        if repo is None:
            from sispat.database.repository import PatrimonioRepository as _Repo

            repo = _Repo()
        self.repo = repo

    def resumo_geral(self) -> str:
        s = self.repo.summary()
        por_estado = self.repo.count_by_estado()
        por_setor = self.repo.count_by_setor()
        lines = [
            "RELATÓRIO RESUMO — SisPat",
            f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            "",
            f"Total de patrimônios: {s['patrimonios']}",
            f"Itens ativos:         {s['itens_ativos']}",
            f"Setores:              {s['setores']}",
            f"Baixados:             {s['baixados']}",
            "",
            "Por estado de conservação:",
        ]
        if por_estado:
            for row in por_estado:
                lines.append(f"  - {row['estado']}: {row['total']}")
        else:
            lines.append("  (sem registros)")
        lines.append("")
        lines.append("Por setor:")
        if por_setor:
            for row in por_setor:
                lines.append(f"  - {row['setor']}: {row['total']}")
        else:
            lines.append("  (sem registros)")
        return "\n".join(lines)

    def lista_patrimonios(
        self,
        *,
        cnpj: Optional[str] = None,
        id_set: Optional[int] = None,
        estado: Optional[str] = None,
    ) -> str:
        items = self.repo.list_patrimonios(cnpj=cnpj, id_set=id_set, estado=estado)
        lines = [
            "RELATÓRIO DE PATRIMÔNIOS — SisPat",
            f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            f"Filtros: CNPJ={cnpj or 'todos'} | Setor={id_set or 'todos'} | Estado={estado or 'todos'}",
            f"Total: {len(items)}",
            "-" * 72,
        ]
        for p in items:
            lines.append(
                f"#{p.id_pat:06d} | {p.descricao_item[:40]:<40} | "
                f"{p.descricao_set[:18]:<18} | {p.estado}"
            )
            lines.append(f"         QR/Barcode: {p.barcode} | Resp: {p.responsavel_item}")
        return "\n".join(lines)

    def export_csv(
        self,
        destino: Path | str,
        patrimonios: Optional[Sequence[Patrimonio]] = None,
    ) -> Path:
        path = Path(destino)
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = list(patrimonios) if patrimonios is not None else self.repo.list_patrimonios()
        fieldnames = [
            "id_pat",
            "empresa",
            "cnpj",
            "descricao_item",
            "descricao_set",
            "descricao_cont",
            "estado",
            "barcode",
            "responsavel_item",
            "data_entrega",
            "data_baixa",
            "observacao",
        ]
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            for p in rows:
                writer.writerow({k: getattr(p, k) for k in fieldnames})
        return path

    def export_csv_text(self, patrimonios: Optional[Sequence[Patrimonio]] = None) -> str:
        rows = list(patrimonios) if patrimonios is not None else self.repo.list_patrimonios()
        buf = io.StringIO()
        fieldnames = [
            "id_pat",
            "empresa",
            "cnpj",
            "descricao_item",
            "descricao_set",
            "estado",
            "barcode",
            "responsavel_item",
            "data_entrega",
        ]
        writer = csv.DictWriter(buf, fieldnames=fieldnames)
        writer.writeheader()
        for p in rows:
            writer.writerow({k: getattr(p, k) for k in fieldnames})
        return buf.getvalue()
