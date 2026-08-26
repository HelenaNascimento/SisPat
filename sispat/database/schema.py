"""Schema SQLite do SisPat (corrigido e normalizado)."""

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS estabelecimento (
    id_est TEXT PRIMARY KEY NOT NULL,
    empresa TEXT UNIQUE NOT NULL,
    razao_social TEXT NOT NULL,
    telefone TEXT DEFAULT '',
    endereco TEXT DEFAULT '',
    bairro TEXT DEFAULT '',
    cidade TEXT DEFAULT '',
    uf TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS setor (
    id_set INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao_setor TEXT NOT NULL,
    responsavel_setor TEXT DEFAULT '',
    responsavel_item TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS contabil (
    id_cont INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS estado (
    id_estad INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS item (
    id_itm INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao TEXT NOT NULL,
    data_compra TEXT DEFAULT '',
    fabricante TEXT DEFAULT '',
    modelo TEXT DEFAULT '',
    observacao TEXT DEFAULT '',
    baixa INTEGER DEFAULT 0,
    data_baixa TEXT DEFAULT '',
    motivo_baixa TEXT DEFAULT '',
    estado TEXT DEFAULT 'Bom'
);

CREATE TABLE IF NOT EXISTS patrimonio (
    id_pat INTEGER PRIMARY KEY AUTOINCREMENT,
    empresa TEXT NOT NULL,
    cnpj TEXT NOT NULL,
    data_entrega TEXT NOT NULL,
    data_baixa TEXT DEFAULT '',
    id_itm INTEGER NOT NULL,
    descricao_item TEXT NOT NULL,
    id_cont INTEGER NOT NULL,
    descricao_cont TEXT NOT NULL,
    id_set INTEGER NOT NULL,
    descricao_set TEXT NOT NULL,
    responsavel_setor TEXT DEFAULT '',
    responsavel_item TEXT DEFAULT '',
    barcode TEXT UNIQUE,
    estado TEXT DEFAULT 'Bom',
    id_estad INTEGER NOT NULL,
    end_mac TEXT DEFAULT '',
    observacao TEXT DEFAULT '',
    criado_em TEXT DEFAULT (datetime('now', 'localtime')),
    atualizado_em TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (cnpj) REFERENCES estabelecimento (id_est),
    FOREIGN KEY (id_itm) REFERENCES item (id_itm),
    FOREIGN KEY (id_cont) REFERENCES contabil (id_cont),
    FOREIGN KEY (id_set) REFERENCES setor (id_set),
    FOREIGN KEY (id_estad) REFERENCES estado (id_estad)
);

CREATE INDEX IF NOT EXISTS idx_patrimonio_barcode ON patrimonio (barcode);
CREATE INDEX IF NOT EXISTS idx_patrimonio_cnpj ON patrimonio (cnpj);
CREATE INDEX IF NOT EXISTS idx_patrimonio_setor ON patrimonio (id_set);
CREATE INDEX IF NOT EXISTS idx_patrimonio_estado ON patrimonio (estado);
"""

SEED_ESTADOS = [
    "Novo",
    "Bom",
    "Regular",
    "Ruim",
    "Inservível",
]

SEED_CONTABIL = [
    "Móveis e Utensílios",
    "Máquinas",
    "Ferramentas",
    "Veículos",
    "Computadores e Periféricos",
    "Coletores e Periféricos",
    "Impressoras e Periféricos",
]
