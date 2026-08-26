# SisPat — Sistema de Patrimônio para Coletor TC21

Aplicativo para inventário e gestão de patrimônios empresariais no **Honeywell TC21** (Android), com leitura de **QR Code** via scanner hardware, cadastro, atualização e relatórios sob demanda.

## Funcionalidades

| Função | Descrição |
|--------|-----------|
| **Ler QR Code** | Campo focado recebe o wedge do scanner do TC21; localiza o patrimônio |
| **Cadastrar** | Cria item + patrimônio e gera payload QR/barcode da etiqueta |
| **Atualizar** | Altera setor, estado, responsável, MAC, baixa e observações |
| **Imprimir Etiquetas QR** | Gera PNG da etiqueta para colar no equipamento |

## Formato do QR Code

Conteúdo impresso na etiqueta:

```text
SISPAT|<id_pat>|<cnpj>|<barcode>
```

Exemplo: `SISPAT|1|63400543000116|0000014300011600010600102`

## Como imprimir a etiqueta para colar no equipamento

1. Cadastre o patrimonio (a etiqueta PNG ja e gerada automaticamente).
2. No menu, abra **Imprimir Etiquetas QR**.
3. Informe o ID (ex: `1`) ou leia o QR antigo.
4. Clique **Gerar etiqueta PNG** → **Abrir etiqueta** ou **Imprimir agora**.
5. Imprima em papel adesivo (ou papel comum + fita), recorte e cole no bem.

As imagens ficam em:

```text
data/etiquetas/etiqueta_pat_000001.png
```

No Windows, apos abrir a imagem: **Ctrl+P** para imprimir. Use tamanho real / 100% para o QR nao ficar pequeno demais.

Pelo CLI:

```bat
python main.py --cli
REM opcao 7) Gerar etiqueta QR
```

O coletor tambem aceita:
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

### Windows (PC)

1. Instale **Python 3.10, 3.11 ou 3.12 (64 bits)** em https://www.python.org/downloads/
   - Marque **"Add python.exe to PATH"** na instalacao.
2. Abra o **Prompt de Comando** ou **PowerShell** na pasta do projeto.
3. Execute:

```bat
setup_windows.bat
```

4. Depois, para abrir o SisPat:

```bat
run_windows.bat
```

**Modo texto (sem interface grafica):**

```bat
run_cli_windows.bat
```

**Instalacao manual (se o .bat falhar):**

```bat
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements-windows.txt
python main.py --demo --init-db
python main.py
```

> Use `requirements-windows.txt` no Windows (inclui `kivy[base,sdl2]`).
> O `requirements.txt` generico e para Linux/macOS.

**Erros comuns no Windows:**

| Erro | Solucao |
|------|---------|
| `No module named 'sispat'` | Rode `main.py` na pasta raiz do projeto |
| `No module named 'kivy'` | `pip install -r requirements-windows.txt` |
| Janela nao abre / erro SDL2 | Reinstale com `kivy[base,sdl2]` |
| Python 3.13 ou **3.14** | **Kivy nao tem suporte.** Instale Python **3.12** e rode `setup_windows.bat` |
| Erro `kivy_deps.sdl2_dev` | Voce esta no Python 3.14 — use `py -3.12 -m venv .venv` |
| Pacotes em `Python314\site-packages` | Nao use Python global; use o `.venv` do projeto |

### Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Inicializa banco + migracao do legado
python main.py --init-db

# Dados de demonstracao (opcional)
python main.py --demo --init-db

# Interface grafica
python main.py

# Modo texto (sem display)
python main.py --cli
```

> **Nota:** o projeto usa `kivymd==1.2.0` (API estavel das telas atuais). KivyMD 2.x possui API incompativel.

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
