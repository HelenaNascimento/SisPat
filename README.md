# SisPat — Sistema de Patrimônio para Coletor TC21

Aplicativo para inventário e gestão de patrimônios empresariais no **Honeywell TC21** (Android), com leitura de **QR Code** via scanner hardware, cadastro, atualização e relatórios sob demanda.

## Funcionalidades

| Função | Descrição |
|--------|-----------|
| **Ler QR Code** | Campo focado recebe o wedge do scanner do TC21; localiza o patrimônio |
| **Cadastrar** | Cria item + patrimônio e gera payload QR/barcode da etiqueta |
| **Atualizar** | Altera setor, estado, responsável, MAC, baixa e observações |
| **Relatórios** | Resumo geral, lista filtrável e exportação CSV |

## Formato do QR Code

Conteúdo impresso na etiqueta:

```text
SISPAT|<id_pat>|<cnpj>|<barcode>
```

Exemplo: `SISPAT|1|63400543000116|0000014300011600010600102`

O coletor também aceita:
- ID numérico (`1`)
- Barcode interno
- `PAT:1`

## Estrutura

```text
main.py                 # entrada (GUI ou --cli)
sispat/
  app.py                # KivyMD / telas TC21
  cli.py                # modo texto
  config.py
  database/             # SQLite + repositório
  models/               # entidades
  screens/              # home, scan, cadastro, atualizar, relatórios
  services/             # QR + relatórios
data/sispat.db          # banco (criado na 1ª execução; migra ini.sqlite)
legacy/                 # protótipo Kivy antigo
tests/
```

## Banco de dados

Schema normalizado a partir do `ini.sqlite` legado (`Estabelecimento`, `CONTABIL`, `Estado`, `Setor`, `ITEM`, `PATRIMONIO`). Na primeira execução os cadastros auxiliares do arquivo legado são migrados automaticamente.

## Como executar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Inicializa banco + migração do legado
python main.py --init-db

# Dados de demonstração (opcional)
python main.py --demo --init-db

# Interface gráfica (desktop / TC21) — use o venv com KivyMD 1.2.0
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py

# Modo texto (sem display)
python main.py --cli
```

> **Nota:** o projeto usa `kivymd==1.2.0` (API estável das telas atuais). KivyMD 2.x possui API incompatível.

Testes:

```bash
python -m unittest discover -s tests -v
```

## Deploy no TC21

1. Gere o APK com [Buildozer](https://buildozer.readthedocs.io/) (`buildozer.spec` incluso).
2. No coletor, configure o scanner Honeywell em **keyboard wedge** (padrão em muitos perfis).
3. Abra **Ler QR Code** ou **Atualizar** — o campo fica focado e recebe a leitura automaticamente.

## Uso em campo

1. Cadastre o patrimônio e imprima a etiqueta com o QR gerado.
2. No inventário, leia o QR → confira os dados → atualize estado/setor se necessário.
3. Em **Relatórios**, gere o resumo ou exporte o CSV quando solicitado.
