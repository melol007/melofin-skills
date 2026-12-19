"""Consistência das referências do tax tutor. Sem rede."""

import json
import unittest
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "references"


def carregar(nome):
    return json.loads((REF / nome).read_text(encoding="utf-8"))


REGIMES = carregar("regimes-tributarios.json")
REFORMA = carregar("reforma-transicao-2026-2033.json")
CARTOES = carregar("flashcards-transicao.json")
ITENS = {item["id"]: item for item in REGIMES["items"]}


def vigente(item, data):
    return item["valid_from"] <= data and (item["valid_until"] is None or data <= item["valid_until"])


class ReferenciasTest(unittest.TestCase):
    def test_fontes_citadas_existem(self):
        for doc, registros in ((REGIMES, REGIMES["items"]), (REFORMA, REFORMA["years"])):
            fontes = {f["id"] for f in doc["sources"]}
            for registro in registros:
                self.assertLessEqual(set(registro["source_ids"]), fontes)
        fontes = {f["id"] for f in CARTOES["sources"]}
        for cartao in CARTOES["cards"]:
            self.assertIn(cartao["source_id"], fontes)

    def test_vigencias_em_ordem(self):
        for registro in [*REGIMES["items"], *REFORMA["years"], *CARTOES["cards"]]:
            if registro["valid_until"]:
                self.assertLessEqual(registro["valid_from"], registro["valid_until"])

    def test_transicao_cobre_2026_a_2033(self):
        self.assertEqual([a["year"] for a in REFORMA["years"]], list(range(2026, 2034)))

    def test_cartoes_sem_id_repetido(self):
        ids = [c["id"] for c in CARTOES["cards"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_itens_que_vencem_em_2026(self):
        for nome in ("simples-anexos", "pis-cofins-cumulativo", "pis-cofins-nao-cumulativo"):
            self.assertTrue(vigente(ITENS[nome], "2026-12-31"), nome)
            self.assertFalse(vigente(ITENS[nome], "2027-01-01"), nome)

    def test_exemplo_do_caso_1(self):
        faixa = next(f for f in ITENS["simples-anexos"]["anexo_I_comercio"] if 500000 <= f["rbt12_ate"])
        efetiva = (500000 * faixa["aliquota_nominal"] - faixa["parcela_deduzir"]) / 500000
        self.assertAlmostEqual(efetiva, 0.06728)


if __name__ == "__main__":
    unittest.main()
