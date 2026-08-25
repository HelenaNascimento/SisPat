"""Conexão e inicialização do banco SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from sispat.config import DATA_DIR, DB_PATH, LEGACY_DB_PATH
from sispat.database.schema import SCHEMA_SQL, SEED_CONTABIL, SEED_ESTADOS


def get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    path = Path(db_path or DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: Optional[Path] = None, migrate_legacy: bool = True) -> Path:
    """Cria schema, seeds e migra dados do ini.sqlite legado se existir."""
    path = Path(db_path or DB_PATH)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with get_connection(path) as conn:
        conn.executescript(SCHEMA_SQL)
        _seed_defaults(conn)
        if migrate_legacy and LEGACY_DB_PATH.exists():
            _migrate_from_legacy(conn, LEGACY_DB_PATH)
        conn.commit()
    return path


def _seed_defaults(conn: sqlite3.Connection) -> None:
    for desc in SEED_ESTADOS:
        conn.execute(
            "INSERT OR IGNORE INTO estado (descricao) VALUES (?)",
            (desc,),
        )
    for desc in SEED_CONTABIL:
        conn.execute(
            "INSERT OR IGNORE INTO contabil (descricao) VALUES (?)",
            (desc,),
        )


def _migrate_from_legacy(conn: sqlite3.Connection, legacy_path: Path) -> None:
    """Importa estabelecimento / contas / estados do banco antigo."""
    if conn.execute("SELECT COUNT(*) FROM estabelecimento").fetchone()[0] > 0:
        return  # já migrado

    legacy = sqlite3.connect(str(legacy_path))
    legacy.row_factory = sqlite3.Row
    try:
        for row in legacy.execute("SELECT * FROM Estabelecimento"):
            conn.execute(
                """
                INSERT OR IGNORE INTO estabelecimento
                (id_est, empresa, razao_social, telefone, endereco, bairro, cidade, uf)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(row["IdEst"]),
                    row["Empresa"],
                    row["Razao_Social"],
                    str(row["Telefone"] or ""),
                    row["Endereco"] or "",
                    row["Bairro"] or "",
                    row["Cidade"] or "",
                    row["UF"] or "",
                ),
            )

        for row in legacy.execute("SELECT * FROM CONTABIL"):
            conn.execute(
                "INSERT OR IGNORE INTO contabil (id_cont, descricao) VALUES (?, ?)",
                (row["IdCont"], row["Descricao"]),
            )

        for row in legacy.execute("SELECT * FROM Estado"):
            conn.execute(
                "INSERT OR IGNORE INTO estado (id_estad, descricao) VALUES (?, ?)",
                (row["IdEstad"], row["Descricao"]),
            )

        for row in legacy.execute("SELECT * FROM Setor"):
            conn.execute(
                """
                INSERT OR IGNORE INTO setor
                (id_set, descricao_setor, responsavel_setor, responsavel_item)
                VALUES (?, ?, ?, ?)
                """,
                (
                    row["IdSet"],
                    row["Descricao_Setor"],
                    row["Responsavel_Setor"] or "",
                    row["Responsavel_Item"] or "",
                ),
            )
    finally:
        legacy.close()
