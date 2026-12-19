"""Testes offline do cliente PF: nenhuma chamada de rede."""

import io
import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib import error

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import melofin_pf as cliente  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def argumentos(*partes):
    return cliente.build_parser().parse_args([str(p) for p in partes])


class ClienteTest(unittest.TestCase):
    def test_multipart_repete_o_campo_files(self):
        csv = FIXTURES / "fatura-sintetica.csv"
        body, _ = cliente.encode_multipart({"monthly_income": "5000"}, [csv, csv])
        self.assertEqual(body.count(b'name="files"'), 2)
        self.assertIn(b'name="monthly_income"', body)

    def test_recusa_extensao_nao_aceita(self):
        with self.assertRaises(cliente.ApiError):
            cliente.encode_multipart({}, [FIXTURES / "metas.json"])

    def test_field_invalido(self):
        for par in ("sem_igual", "a=1\r\nb"):
            with self.assertRaises(cliente.ApiError):
                cliente.parse_fields([par])

    def test_recusas_antes_de_chamar_a_api(self):
        casos = (argumentos("metas", "x.json", "--formato", "excel", "--out", "x"),
                 argumentos("financiamento", "x.json", "--formato", "pdf"))
        with mock.patch.object(cliente, "call") as call:
            for args in casos:
                with self.assertRaises(cliente.ApiError):
                    cliente.run(args)
        call.assert_not_called()

    def test_envia_json_e_resume(self):
        resposta = b'{"results": [{"system": "sac", "schedule": [1]}]}'
        with mock.patch.object(cliente, "call", return_value=resposta) as call:
            r = cliente.run(argumentos("financiamento", FIXTURES / "financiamento.json", "--resumo"))
        self.assertEqual(r, {"results": [{"system": "sac"}]})
        self.assertEqual(call.call_args.args[0], "/api/v1/pf/financiamento")
        self.assertEqual(call.call_args.args[2], "application/json")

    def test_422_nao_repete(self):
        erro = error.HTTPError("u", 422, "erro", {}, io.BytesIO(b"{}"))
        with mock.patch.object(cliente.request, "urlopen", side_effect=erro) as urlopen:
            with self.assertRaises(cliente.ApiError):
                cliente.call("/x")
        self.assertEqual(urlopen.call_count, 1)


if __name__ == "__main__":
    unittest.main()
