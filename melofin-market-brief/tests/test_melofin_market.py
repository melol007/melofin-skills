"""Testes offline do cliente de mercado: nenhuma chamada de rede."""

import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib import error

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import melofin_market as cliente  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def fixture(nome):
    return json.loads((FIXTURES / f"{nome}.json").read_text(encoding="utf-8"))


class ClienteTest(unittest.TestCase):
    def test_tudo_consulta_as_quatro_rotas(self):
        with mock.patch.object(cliente, "call", side_effect=lambda p: fixture(p.rsplit("/", 1)[1])) as call:
            r = cliente.consultar("tudo")
        self.assertEqual(list(r), list(cliente.ROTAS))
        self.assertEqual(call.call_count, 4)

    def test_falha_em_uma_rota_nao_derruba_as_outras(self):
        def responder(path):
            if path.endswith("stocks"):
                raise cliente.ApiError("HTTP 500")
            return {}

        with mock.patch.object(cliente, "call", side_effect=responder):
            r = cliente.consultar("tudo")
        self.assertEqual(r["stocks"], {"erro": "HTTP 500"})
        self.assertEqual(r["currencies"], {})

    def test_500_nao_repete(self):
        erro = error.HTTPError("u", 500, "erro", {}, io.BytesIO(b""))
        with mock.patch.object(cliente.request, "urlopen", side_effect=erro) as urlopen:
            with self.assertRaises(cliente.ApiError):
                cliente.call("/x")
        self.assertEqual(urlopen.call_count, 1)

    def test_fixtures_de_demonstracao_so_tem_demo(self):
        for nome, chave in (("stocks", "items"), ("currencies", "items"), ("quotes", "quotes")):
            r = fixture(nome)
            self.assertEqual(r["mode"], "demonstration")
            self.assertEqual({i["status"] for i in r[chave]}, {"demo"})

    def test_fixture_de_indicador_indisponivel_sem_valor(self):
        itens = [i for i in fixture("indicators")["items"] if i["status"] == "unavailable"]
        self.assertTrue(itens)
        self.assertTrue(all(i["value"] is None for i in itens))


if __name__ == "__main__":
    unittest.main()
