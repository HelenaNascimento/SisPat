"""Testes unitários da camada de dados e serviços (sem GUI)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sispat.database.repository import PatrimonioRepository
from sispat.models.entities import Estabelecimento, Item, Patrimonio, Setor
from sispat.services.qrcode_service import build_qr_payload, parse_qr_payload
from sispat.services.report_service import ReportService


class QrCodeTests(unittest.TestCase):
    def test_parse_standard_payload(self):
        parsed = parse_qr_payload("SISPAT|42|63400543000116|0000424300011600010100102")
        self.assertEqual(parsed["id_pat"], 42)
        self.assertEqual(parsed["cnpj"], "63400543000116")
        self.assertTrue(parsed["barcode"])

    def test_parse_pat_prefix(self):
        self.assertEqual(parse_qr_payload("PAT:7")["id_pat"], 7)

    def test_parse_plain_id(self):
        self.assertEqual(parse_qr_payload("15")["id_pat"], 15)

    def test_build_payload(self):
        self.assertEqual(
            build_qr_payload(1, "123", "abc"),
            "SISPAT|1|123|abc",
        )


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.db"
        # Não migrar legado neste teste isolado
        self.repo = PatrimonioRepository(self.db, migrate_legacy=False)
        self.repo.upsert_estabelecimento(
            Estabelecimento(
                id_est="12345678000199",
                empresa="ACME",
                razao_social="ACME LTDA",
                cidade="Fortaleza",
                uf="CE",
            )
        )
        self.setor = self.repo.create_setor(Setor(None, "TI", "Coord TI", ""))
        self.cont = self.repo.list_contabil()[0]
        self.estado = next(e for e in self.repo.list_estados() if e.descricao == "Bom")

    def tearDown(self):
        self.tmp.cleanup()

    def _create_pat(self, desc: str = "Notebook Dell") -> Patrimonio:
        item = self.repo.create_item(
            Item(None, desc, fabricante="Dell", modelo="Latitude", estado="Bom")
        )
        return self.repo.create_patrimonio(
            Patrimonio(
                id_pat=None,
                empresa="ACME",
                cnpj="12345678000199",
                data_entrega="20260325",
                id_itm=item.id_itm,
                descricao_item=item.descricao,
                id_cont=self.cont.id_cont,
                descricao_cont=self.cont.descricao,
                id_set=self.setor.id_set,
                descricao_set=self.setor.descricao_setor,
                responsavel_setor=self.setor.responsavel_setor,
                responsavel_item="João",
                estado=self.estado.descricao,
                id_estad=self.estado.id_estad,
            )
        )

    def test_create_and_find_by_qr(self):
        pat = self._create_pat()
        self.assertIsNotNone(pat.id_pat)
        self.assertTrue(pat.barcode)

        found = self.repo.find_by_qr(pat.qr_payload())
        self.assertIsNotNone(found)
        self.assertEqual(found.id_pat, pat.id_pat)

        found2 = self.repo.find_by_qr(pat.barcode)
        self.assertEqual(found2.id_pat, pat.id_pat)

        found3 = self.repo.find_by_qr(str(pat.id_pat))
        self.assertEqual(found3.id_pat, pat.id_pat)

    def test_update_patrimonio(self):
        pat = self._create_pat()
        pat.responsavel_item = "Maria"
        pat.estado = "Regular"
        regular = next(e for e in self.repo.list_estados() if e.descricao == "Regular")
        pat.id_estad = regular.id_estad
        self.repo.update_patrimonio(pat)
        again = self.repo.get_patrimonio(pat.id_pat)
        self.assertEqual(again.responsavel_item, "Maria")
        self.assertEqual(again.estado, "Regular")

    def test_reports(self):
        self._create_pat("Monitor")
        self._create_pat("Teclado")
        reports = ReportService(self.repo)
        resumo = reports.resumo_geral()
        self.assertIn("Total de patrimônios: 2", resumo)
        lista = reports.lista_patrimonios()
        self.assertIn("Monitor", lista)
        csv_path = reports.export_csv(Path(self.tmp.name) / "out.csv")
        self.assertTrue(csv_path.exists())
        content = csv_path.read_text(encoding="utf-8")
        self.assertIn("id_pat", content)
        self.assertIn("Monitor", content)


if __name__ == "__main__":
    unittest.main()
