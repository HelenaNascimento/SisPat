#!/usr/bin/env python3
"""Ponto de entrada do SisPat.

Uso:
  python main.py              # abre a interface KivyMD (TC21 / desktop)
  python main.py --cli        # modo texto para testes sem display
  python main.py --init-db    # só inicializa / migra o banco
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Antes de importar sispat (necessario no Windows)
_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from sispat.bootstrap import bootstrap

bootstrap()


def _print_gui_help(exc: BaseException) -> None:
    print("\nErro ao abrir a interface grafica (Kivy/KivyMD).", file=sys.stderr)
    print(f"Detalhe: {exc}", file=sys.stderr)
    print(
        "\nNo Windows, instale as dependencias com:\n"
        "  python -m venv .venv\n"
        "  .venv\\Scripts\\activate\n"
        "  pip install -r requirements-windows.txt\n"
        "\nOu execute: setup_windows.bat\n"
        "\nPara testar sem interface grafica:\n"
        "  python main.py --cli\n",
        file=sys.stderr,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SisPat - Patrimonio para TC21")
    parser.add_argument("--cli", action="store_true", help="Interface de texto")
    parser.add_argument("--init-db", action="store_true", help="Inicializa o banco e sai")
    parser.add_argument("--demo", action="store_true", help="Insere dados de demonstracao")
    args = parser.parse_args(argv)

    from sispat import config as app_config
    from sispat.database import PatrimonioRepository, init_db

    app_config.refresh_runtime_paths()
    path = init_db()
    repo = PatrimonioRepository(app_config.get_db_path())

    if args.demo:
        _seed_demo(repo)
        print("Dados de demonstracao inseridos.")

    if args.init_db:
        print(f"Banco pronto em: {path}")
        return 0

    if args.cli:
        from sispat.cli import run_cli

        return run_cli(repo)

    try:
        from sispat.app import run

        run()
    except ImportError as exc:
        _print_gui_help(exc)
        return 1
    except Exception as exc:  # noqa: BLE001 - mensagem amigavel para o usuario
        _print_gui_help(exc)
        return 1
    return 0


def _seed_demo(repo: PatrimonioRepository) -> None:
    from datetime import date

    from sispat.models.entities import Item, Patrimonio, Setor

    if repo.summary()["patrimonios"] > 0:
        return

    if not repo.list_setores():
        repo.create_setor(
            Setor(
                id_set=None,
                descricao_setor="TI / Informatica",
                responsavel_setor="Coordenador TI",
                responsavel_item="",
            )
        )
        repo.create_setor(
            Setor(
                id_set=None,
                descricao_setor="Administrativo",
                responsavel_setor="Gerente Admin",
                responsavel_item="",
            )
        )

    estabs = repo.list_estabelecimentos()
    conts = repo.list_contabil()
    estados = repo.list_estados()
    setores = repo.list_setores()
    if not (estabs and conts and estados and setores):
        print("Cadastros auxiliares incompletos; rode a migracao do ini.sqlite.")
        return

    estab = estabs[0]
    cont = next((c for c in conts if "Coletores" in c.descricao), conts[0])
    estado = next((e for e in estados if e.descricao == "Bom"), estados[0])
    setor = setores[0]

    item = repo.create_item(
        Item(
            id_itm=None,
            descricao="Coletor Honeywell TC21",
            fabricante="Honeywell",
            modelo="TC21",
            data_compra=date.today().strftime("%Y%m%d"),
            estado=estado.descricao,
        )
    )
    repo.create_patrimonio(
        Patrimonio(
            id_pat=None,
            empresa=estab.empresa,
            cnpj=estab.id_est,
            data_entrega=date.today().strftime("%Y%m%d"),
            id_itm=item.id_itm,
            descricao_item=item.descricao,
            id_cont=cont.id_cont,
            descricao_cont=cont.descricao,
            id_set=setor.id_set,
            descricao_set=setor.descricao_setor,
            responsavel_setor=setor.responsavel_setor,
            responsavel_item="Operador Campo",
            estado=estado.descricao,
            id_estad=estado.id_estad,
        )
    )


if __name__ == "__main__":
    sys.exit(main())
