"""Interface de linha de comando para testes e operação sem display."""

from __future__ import annotations

from pathlib import Path

from sispat.config import DATA_DIR
from sispat.database.repository import PatrimonioRepository
from sispat.models.entities import Item, Patrimonio, Setor
from sispat.services.qrcode_service import build_qr_payload
from sispat.services.report_service import ReportService


MENU = """
========== SisPat CLI (TC21) ==========
1) Ler QR / buscar patrimônio
2) Cadastrar patrimônio
3) Atualizar patrimônio
4) Relatório resumo
5) Relatório lista
6) Exportar CSV
0) Sair
=======================================
"""


def run_cli(repo: PatrimonioRepository | None = None) -> int:
    repo = repo or PatrimonioRepository()
    reports = ReportService(repo)

    while True:
        print(MENU)
        op = input("Opção: ").strip()
        if op == "0":
            print("Até logo.")
            return 0
        if op == "1":
            _cmd_scan(repo)
        elif op == "2":
            _cmd_cadastro(repo)
        elif op == "3":
            _cmd_atualizar(repo)
        elif op == "4":
            print(reports.resumo_geral())
        elif op == "5":
            print(reports.lista_patrimonios())
        elif op == "6":
            path = reports.export_csv(DATA_DIR / "relatorios" / "patrimonios.csv")
            print(f"CSV salvo em: {path}")
        else:
            print("Opção inválida.")


def _cmd_scan(repo: PatrimonioRepository) -> None:
    raw = input("Cole/digite o QR ou barcode: ").strip()
    pat = repo.find_by_qr(raw)
    if not pat:
        print("Patrimônio não encontrado.")
        return
    print(
        f"#{pat.id_pat:06d} | {pat.descricao_item}\n"
        f"Empresa: {pat.empresa} | Setor: {pat.descricao_set}\n"
        f"Estado: {pat.estado} | Resp: {pat.responsavel_item}\n"
        f"Barcode: {pat.barcode}\nQR: {pat.qr_payload()}"
    )


def _cmd_cadastro(repo: PatrimonioRepository) -> None:
    estabs = repo.list_estabelecimentos()
    setores = repo.list_setores()
    conts = repo.list_contabil()
    estados = repo.list_estados()

    if not estabs:
        print("Nenhuma empresa cadastrada. Migre o ini.sqlite ou cadastre uma.")
        return

    print("Empresas:")
    for i, e in enumerate(estabs, 1):
        print(f"  {i}) {e.empresa} ({e.id_est})")
    estab = estabs[int(input("Empresa nº: ")) - 1]

    if not setores:
        nome = input("Nome do novo setor: ").strip()
        setor = repo.create_setor(Setor(None, nome))
    else:
        print("Setores:")
        for i, s in enumerate(setores, 1):
            print(f"  {i}) {s.descricao_setor}")
        print(f"  {len(setores)+1}) + Novo setor")
        idx = int(input("Setor nº: "))
        if idx == len(setores) + 1:
            setor = repo.create_setor(Setor(None, input("Nome do setor: ").strip()))
        else:
            setor = setores[idx - 1]

    print("Contábil:")
    for i, c in enumerate(conts, 1):
        print(f"  {i}) {c.descricao}")
    cont = conts[int(input("Contábil nº: ")) - 1]

    print("Estado:")
    for i, e in enumerate(estados, 1):
        print(f"  {i}) {e.descricao}")
    estado = estados[int(input("Estado nº: ")) - 1]

    desc = input("Descrição do item: ").strip()
    fab = input("Fabricante: ").strip()
    modelo = input("Modelo: ").strip()
    resp = input("Responsável: ").strip()
    data = input("Data entrega AAAAMMDD (Enter=hoje): ").strip()
    if not data:
        from datetime import date

        data = date.today().strftime("%Y%m%d")

    item = repo.create_item(
        Item(None, desc, fabricante=fab, modelo=modelo, estado=estado.descricao, data_compra=data)
    )
    pat = repo.create_patrimonio(
        Patrimonio(
            id_pat=None,
            empresa=estab.empresa,
            cnpj=estab.id_est,
            data_entrega=data,
            id_itm=item.id_itm,
            descricao_item=item.descricao,
            id_cont=cont.id_cont,
            descricao_cont=cont.descricao,
            id_set=setor.id_set,
            descricao_set=setor.descricao_setor,
            responsavel_setor=setor.responsavel_setor,
            responsavel_item=resp,
            estado=estado.descricao,
            id_estad=estado.id_estad,
        )
    )
    qr = build_qr_payload(pat.id_pat, pat.cnpj, pat.barcode)
    print(f"\nCadastrado #{pat.id_pat:06d}")
    print(f"QR para etiqueta: {qr}")
    print(f"Barcode: {pat.barcode}")


def _cmd_atualizar(repo: PatrimonioRepository) -> None:
    raw = input("QR / ID / barcode: ").strip()
    pat = repo.find_by_qr(raw)
    if not pat:
        print("Não encontrado.")
        return
    print(f"Atual: {pat.descricao_item} | Estado={pat.estado} | Resp={pat.responsavel_item}")
    desc = input(f"Nova descrição [{pat.descricao_item}]: ").strip()
    resp = input(f"Novo responsável [{pat.responsavel_item}]: ").strip()
    estados = repo.list_estados()
    for i, e in enumerate(estados, 1):
        print(f"  {i}) {e.descricao}")
    est_in = input("Novo estado nº (Enter=manter): ").strip()
    if desc:
        pat.descricao_item = desc
    if resp:
        pat.responsavel_item = resp
    if est_in:
        e = estados[int(est_in) - 1]
        pat.id_estad = e.id_estad
        pat.estado = e.descricao
    repo.update_patrimonio(pat)
    print(f"Atualizado #{pat.id_pat}")
