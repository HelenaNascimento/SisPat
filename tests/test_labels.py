"""Testes de geracao de etiquetas QR."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sispat.database.repository import PatrimonioRepository
from sispat.models.entities import Estabelecimento, Item, Patrimonio, Setor
from sispat.services import label_service
from sispat.services.qrcode_service import build_qr_payload


class LabelServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "t.db"
        self.repo = PatrimonioRepository(self.db, migrate_legacy=False)
        self.repo.upsert_estabelecimento(
            Estabelecimento("123", "ACME", "ACME SA")
        )
        setor = self.repo.create_setor(Setor(None, "TI"))
        cont = self.repo.list_contabil()[0]
        estado = next(e for e in self.repo.list_estados() if e.descricao == "Bom")
        item = self.repo.create_item(Item(None, "Notebook", fabricante="Dell"))
        self.pat = self.repo.create_patrimonio(
            Patrimonio(
                None,
                "ACME",
                "123",
                "20260826",
                item.id_itm,
                item.descricao,
                cont.id_cont,
                cont.descricao,
                setor.id_set,
                setor.descricao_setor,
                estado=estado.descricao,
                id_estad=estado.id_estad,
            )
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_label_png(self):
        out = Path(self.tmp.name) / "etq.png"
        path = label_service.save_label(self.pat, out)
        self.assertTrue(path.exists())
        self.assertGreater(path.stat().st_size, 500)
        from PIL import Image

        with Image.open(path) as img:
            self.assertEqual(img.size[0], label_service.LABEL_W)

    def test_sheet(self):
        out = Path(self.tmp.name) / "folha.png"
        path = label_service.save_labels_sheet([self.pat], out)
        self.assertTrue(path.exists())

    def test_payload_in_qr(self):
        payload = build_qr_payload(self.pat.id_pat, self.pat.cnpj, self.pat.barcode)
        self.assertTrue(payload.startswith("SISPAT|"))


if __name__ == "__main__":
    unittest.main()
