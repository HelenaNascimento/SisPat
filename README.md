# SisPat ÔÇö Sistema de Patrim├┤nio para Coletor TC21

Aplicativo para invent├írio e gest├úo de patrim├┤nios empresariais no **Honeywell TC21** (Android), com leitura de **QR Code** via scanner hardware, cadastro, atualiza├º├úo e relat├│rios sob demanda.

## Funcionalidades

| Fun├º├úo | Descri├º├úo |
|--------|-----------|
| **Ler QR Code** | Campo focado recebe o wedge do scanner do TC21; localiza o patrim├┤nio |
| **Cadastrar** | Cria item + patrim├┤nio e gera payload QR/barcode da etiqueta |
| **Atualizar** | Altera setor, estado, respons├ível, MAC, baixa e observa├º├Áes |
| **Imprimir Etiquetas QR** | Gera PNG da etiqueta para colar no equipamento |
| **Relatórios** | Resumo geral, lista filtrável e exportação CSV |

## Formato do QR Code

Conte├║do impresso na etiqueta:

```text
SISPAT|<id_pat>|<cnpj>|<barcode>
```

Exemplo: `SISPAT|1|63400543000116|0000014300011600010600102`

## Como imprimir a etiqueta para colar no equipamento

1. Cadastre o patrimonio (a etiqueta PNG ja e gerada automaticamente).
2. No menu, abra **Imprimir Etiquetas QR**.
3. Informe o ID (ex: `1`) ou leia o QR antigo.
4. Clique **Gerar etiqueta PNG** ÔåÆ **Abrir etiqueta** ou **Imprimir agora**.
5. Imprima em papel adesivo (ou papel comum + fita), recorte e cole no bem.

As imagens ficam em:

```text
# Windows / PC
data/etiquetas/etiqueta_pat_000001.png

# Coletor TC21 (Android) — pasta publica
Download/SisPat/etiquetas/etiqueta_pat_000001.png
```

No **coletor**, a etiqueta aparece na propria tela apos gerar. Use **Compartilhar** para WhatsApp/impressora, ou abra o app **Arquivos → Download → SisPat → etiquetas**.

No Windows, apos abrir a imagem: **Ctrl+P** para imprimir. Use tamanho real / 100% para o QR nao ficar pequeno demais.

Pelo CLI:

```bat
python main.py --cli
REM opcao 7) Gerar etiqueta QR
```

O coletor tambem aceita:
- ID num├®rico (`1`)
- Barcode interno
- `PAT:1`

## Estrutura

```text
main.py                 # entrada (GUI ou --cli)
sispat/
  app.py                # KivyMD / telas TC21
  cli.py                # modo texto
  config.py
  database/             # SQLite + reposit├│rio
  models/               # entidades
  screens/              # home, scan, cadastro, atualizar, relat├│rios
  services/             # QR + relat├│rios
data/sispat.db          # banco (criado na 1┬¬ execu├º├úo; migra ini.sqlite)
legacy/                 # prot├│tipo Kivy antigo
tests/
```

## Banco de dados

Schema normalizado a partir do `ini.sqlite` legado (`Estabelecimento`, `CONTABIL`, `Estado`, `Setor`, `ITEM`, `PATRIMONIO`). Na primeira execu├º├úo os cadastros auxiliares do arquivo legado s├úo migrados automaticamente.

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
| Erro `kivy_deps.sdl2_dev` | Voce esta no Python 3.14 ÔÇö use `py -3.12 -m venv .venv` |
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

## Deploy no TC21 (APK)

### Gerar o APK

**Opcao A — Docker no Windows** (Docker Desktop ligado):

```bat
build_apk.bat
```

O script copia o codigo para um **volume Linux** (`sispat-workspace`) e usa o SDK/NDK em `sispat-buildozer-home`. Gradle falha com frequencia no mount NTFS do Windows — nao use `docker run ... -v %cd%:/home/user/hostcwd` direto.

Log completo: `build_apk_log.txt`.

Se o build falhar no `gradlew` ou o dist estiver corrompido:

```bat
docker volume rm sispat-workspace
build_apk.bat
```

**Opcao B — GitHub Actions**

1. Envie o codigo ao GitHub.
2. Em **Actions** → **Build SisPat APK** → **Run workflow**.
3. Baixe o artifact `sispat-apk`.

### Instalar no coletor Honeywell TC21

1. No TC21, ative **Fontes desconhecidas** / instalar apps via USB.
2. Conecte o USB e copie o APK, ou use:
   ```bat
   adb install -r bin\sispat-*.apk
   ```
3. Abra o app **SisPat**.
4. Configure o scanner Honeywell em **keyboard wedge** (DataWedge / perfil padrao).
5. Em **Ler QR Code**, o campo recebe a leitura automaticamente.

> O banco no coletor fica no armazenamento interno do app (nao e o `ini.sqlite` do PC).

## Uso em campo

1. Cadastre o patrimonio e imprima a etiqueta com o QR gerado.
2. No inventario, leia o QR ÔåÆ confira os dados ÔåÆ atualize estado/setor se necessario.
3. Em **Relatorios**, gere o resumo ou exporte o CSV quando solicitado.
