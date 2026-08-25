"""Repositório de acesso a dados do SisPat."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, Sequence

from sispat.database.connection import get_connection, init_db
from sispat.models.entities import (
    Contabil,
    Estabelecimento,
    Estado,
    Item,
    Patrimonio,
    Setor,
)
from sispat.services.qrcode_service import build_barcode, parse_qr_payload


class PatrimonioRepository:
    """CRUD e consultas para uso no coletor TC21."""

    def __init__(self, db_path: Optional[Path] = None, migrate_legacy: bool = True):
        self.db_path = db_path
        init_db(db_path, migrate_legacy=migrate_legacy)

    def _conn(self) -> sqlite3.Connection:
        return get_connection(self.db_path)

    # ------------------------------------------------------------------ #
    # Lookups / cadastros auxiliares
    # ------------------------------------------------------------------ #

    def list_estabelecimentos(self) -> list[Estabelecimento]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM estabelecimento ORDER BY empresa"
            ).fetchall()
        return [self._row_to_estabelecimento(r) for r in rows]

    def get_estabelecimento(self, id_est: str) -> Optional[Estabelecimento]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM estabelecimento WHERE id_est = ?",
                (id_est,),
            ).fetchone()
        return self._row_to_estabelecimento(row) if row else None

    def upsert_estabelecimento(self, est: Estabelecimento) -> Estabelecimento:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO estabelecimento
                (id_est, empresa, razao_social, telefone, endereco, bairro, cidade, uf)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id_est) DO UPDATE SET
                    empresa=excluded.empresa,
                    razao_social=excluded.razao_social,
                    telefone=excluded.telefone,
                    endereco=excluded.endereco,
                    bairro=excluded.bairro,
                    cidade=excluded.cidade,
                    uf=excluded.uf
                """,
                (
                    est.id_est,
                    est.empresa,
                    est.razao_social,
                    est.telefone,
                    est.endereco,
                    est.bairro,
                    est.cidade,
                    est.uf,
                ),
            )
            conn.commit()
        return est

    def list_setores(self) -> list[Setor]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM setor ORDER BY descricao_setor"
            ).fetchall()
        return [self._row_to_setor(r) for r in rows]

    def create_setor(self, setor: Setor) -> Setor:
        with self._conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO setor (descricao_setor, responsavel_setor, responsavel_item)
                VALUES (?, ?, ?)
                """,
                (setor.descricao_setor, setor.responsavel_setor, setor.responsavel_item),
            )
            setor.id_set = cur.lastrowid
            conn.commit()
        return setor

    def list_contabil(self) -> list[Contabil]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM contabil ORDER BY descricao"
            ).fetchall()
        return [Contabil(id_cont=r["id_cont"], descricao=r["descricao"]) for r in rows]

    def list_estados(self) -> list[Estado]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM estado ORDER BY id_estad"
            ).fetchall()
        return [Estado(id_estad=r["id_estad"], descricao=r["descricao"]) for r in rows]

    def create_item(self, item: Item) -> Item:
        with self._conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO item
                (descricao, data_compra, fabricante, modelo, observacao,
                 baixa, data_baixa, motivo_baixa, estado)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.descricao,
                    item.data_compra,
                    item.fabricante,
                    item.modelo,
                    item.observacao,
                    item.baixa,
                    item.data_baixa,
                    item.motivo_baixa,
                    item.estado,
                ),
            )
            item.id_itm = cur.lastrowid
            conn.commit()
        return item

    def get_item(self, id_itm: int) -> Optional[Item]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM item WHERE id_itm = ?", (id_itm,)
            ).fetchone()
        return self._row_to_item(row) if row else None

    def list_itens(self, apenas_ativos: bool = True) -> list[Item]:
        sql = "SELECT * FROM item"
        if apenas_ativos:
            sql += " WHERE baixa = 0"
        sql += " ORDER BY descricao"
        with self._conn() as conn:
            rows = conn.execute(sql).fetchall()
        return [self._row_to_item(r) for r in rows]

    # ------------------------------------------------------------------ #
    # Patrimônio — cadastro / atualização / consulta por QR
    # ------------------------------------------------------------------ #

    def create_patrimonio(self, pat: Patrimonio) -> Patrimonio:
        with self._conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO patrimonio (
                    empresa, cnpj, data_entrega, data_baixa,
                    id_itm, descricao_item, id_cont, descricao_cont,
                    id_set, descricao_set, responsavel_setor, responsavel_item,
                    barcode, estado, id_estad, end_mac, observacao
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pat.empresa,
                    pat.cnpj,
                    pat.data_entrega,
                    pat.data_baixa,
                    pat.id_itm,
                    pat.descricao_item,
                    pat.id_cont,
                    pat.descricao_cont,
                    pat.id_set,
                    pat.descricao_set,
                    pat.responsavel_setor,
                    pat.responsavel_item,
                    pat.barcode or None,
                    pat.estado,
                    pat.id_estad,
                    pat.end_mac,
                    pat.observacao,
                ),
            )
            pat.id_pat = cur.lastrowid
            if not pat.barcode:
                pat.barcode = build_barcode(
                    pat.id_pat, pat.cnpj, pat.id_itm, pat.id_cont, pat.id_set, pat.id_estad
                )
                conn.execute(
                    "UPDATE patrimonio SET barcode = ? WHERE id_pat = ?",
                    (pat.barcode, pat.id_pat),
                )
            conn.commit()
        return pat

    def update_patrimonio(self, pat: Patrimonio) -> Patrimonio:
        if not pat.id_pat:
            raise ValueError("id_pat é obrigatório para atualização")
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE patrimonio SET
                    empresa = ?, cnpj = ?, data_entrega = ?, data_baixa = ?,
                    id_itm = ?, descricao_item = ?, id_cont = ?, descricao_cont = ?,
                    id_set = ?, descricao_set = ?, responsavel_setor = ?,
                    responsavel_item = ?, barcode = ?, estado = ?, id_estad = ?,
                    end_mac = ?, observacao = ?, atualizado_em = ?
                WHERE id_pat = ?
                """,
                (
                    pat.empresa,
                    pat.cnpj,
                    pat.data_entrega,
                    pat.data_baixa,
                    pat.id_itm,
                    pat.descricao_item,
                    pat.id_cont,
                    pat.descricao_cont,
                    pat.id_set,
                    pat.descricao_set,
                    pat.responsavel_setor,
                    pat.responsavel_item,
                    pat.barcode,
                    pat.estado,
                    pat.id_estad,
                    pat.end_mac,
                    pat.observacao,
                    now,
                    pat.id_pat,
                ),
            )
            conn.commit()
        return pat

    def get_patrimonio(self, id_pat: int) -> Optional[Patrimonio]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM patrimonio WHERE id_pat = ?", (id_pat,)
            ).fetchone()
        return self._row_to_patrimonio(row) if row else None

    def get_by_barcode(self, barcode: str) -> Optional[Patrimonio]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM patrimonio WHERE barcode = ?",
                (barcode.strip(),),
            ).fetchone()
        return self._row_to_patrimonio(row) if row else None

    def find_by_qr(self, raw: str) -> Optional[Patrimonio]:
        """Localiza patrimônio a partir do texto lido pelo scanner do TC21."""
        text = (raw or "").strip()
        if not text:
            return None

        # 1) Match exato pelo texto lido (barcode impresso / wedge)
        found = self.get_by_barcode(text)
        if found:
            return found

        parsed = parse_qr_payload(text)
        if parsed.get("barcode") and parsed["barcode"] != text:
            found = self.get_by_barcode(str(parsed["barcode"]))
            if found:
                return found

        if parsed.get("id_pat") is not None:
            found = self.get_patrimonio(int(parsed["id_pat"]))
            if found:
                return found

        return None

    def list_patrimonios(
        self,
        *,
        cnpj: Optional[str] = None,
        id_set: Optional[int] = None,
        estado: Optional[str] = None,
        busca: Optional[str] = None,
        limit: int = 500,
    ) -> list[Patrimonio]:
        clauses: list[str] = []
        params: list[Any] = []
        if cnpj:
            clauses.append("cnpj = ?")
            params.append(cnpj)
        if id_set is not None:
            clauses.append("id_set = ?")
            params.append(id_set)
        if estado:
            clauses.append("estado = ?")
            params.append(estado)
        if busca:
            clauses.append(
                "(descricao_item LIKE ? OR barcode LIKE ? OR responsavel_item LIKE ?)"
            )
            like = f"%{busca}%"
            params.extend([like, like, like])
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM patrimonio {where} ORDER BY id_pat DESC LIMIT ?"
        params.append(limit)
        with self._conn() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_patrimonio(r) for r in rows]

    def count_by_estado(self) -> list[dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                """
                SELECT estado, COUNT(*) AS total
                FROM patrimonio
                GROUP BY estado
                ORDER BY total DESC
                """
            ).fetchall()
        return [{"estado": r["estado"], "total": r["total"]} for r in rows]

    def count_by_setor(self) -> list[dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                """
                SELECT descricao_set AS setor, COUNT(*) AS total
                FROM patrimonio
                GROUP BY descricao_set
                ORDER BY total DESC
                """
            ).fetchall()
        return [{"setor": r["setor"], "total": r["total"]} for r in rows]

    def summary(self) -> dict[str, int]:
        with self._conn() as conn:
            total = conn.execute("SELECT COUNT(*) FROM patrimonio").fetchone()[0]
            itens = conn.execute(
                "SELECT COUNT(*) FROM item WHERE baixa = 0"
            ).fetchone()[0]
            setores = conn.execute("SELECT COUNT(*) FROM setor").fetchone()[0]
            baixados = conn.execute(
                "SELECT COUNT(*) FROM patrimonio WHERE data_baixa IS NOT NULL AND data_baixa != ''"
            ).fetchone()[0]
        return {
            "patrimonios": total,
            "itens_ativos": itens,
            "setores": setores,
            "baixados": baixados,
        }

    # ------------------------------------------------------------------ #
    # Mappers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _row_to_estabelecimento(row: sqlite3.Row) -> Estabelecimento:
        return Estabelecimento(
            id_est=row["id_est"],
            empresa=row["empresa"],
            razao_social=row["razao_social"],
            telefone=row["telefone"] or "",
            endereco=row["endereco"] or "",
            bairro=row["bairro"] or "",
            cidade=row["cidade"] or "",
            uf=row["uf"] or "",
        )

    @staticmethod
    def _row_to_setor(row: sqlite3.Row) -> Setor:
        return Setor(
            id_set=row["id_set"],
            descricao_setor=row["descricao_setor"],
            responsavel_setor=row["responsavel_setor"] or "",
            responsavel_item=row["responsavel_item"] or "",
        )

    @staticmethod
    def _row_to_item(row: sqlite3.Row) -> Item:
        return Item(
            id_itm=row["id_itm"],
            descricao=row["descricao"],
            fabricante=row["fabricante"] or "",
            modelo=row["modelo"] or "",
            data_compra=row["data_compra"] or "",
            observacao=row["observacao"] or "",
            baixa=row["baixa"] or 0,
            data_baixa=row["data_baixa"] or "",
            motivo_baixa=row["motivo_baixa"] or "",
            estado=row["estado"] or "Bom",
        )

    @staticmethod
    def _row_to_patrimonio(row: sqlite3.Row) -> Patrimonio:
        return Patrimonio(
            id_pat=row["id_pat"],
            empresa=row["empresa"],
            cnpj=row["cnpj"],
            data_entrega=row["data_entrega"],
            data_baixa=row["data_baixa"] or "",
            id_itm=row["id_itm"],
            descricao_item=row["descricao_item"],
            id_cont=row["id_cont"],
            descricao_cont=row["descricao_cont"],
            id_set=row["id_set"],
            descricao_set=row["descricao_set"],
            responsavel_setor=row["responsavel_setor"] or "",
            responsavel_item=row["responsavel_item"] or "",
            barcode=row["barcode"] or "",
            estado=row["estado"] or "Bom",
            id_estad=row["id_estad"],
            end_mac=row["end_mac"] or "",
            observacao=row["observacao"] or "",
        )
