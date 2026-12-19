"""Testes offline do cliente: nenhuma chamada de rede."""

import io
import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib import error

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import melofin_client as cliente  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def http_error(code, headers=None):
    return error.HTTPError("u", code, "erro", headers or {}, io.BytesIO(b'{"error":{}}'))


class ClienteTest(unittest.TestCase):
    def test_multipart_inclui_campo_e_arquivo(self):
        body, content_type = cliente.encode_multipart({"seed": "42"}, {"file": FIXTURES / "nota-ok.xml"})
        self.assertIn(b'name="seed"', body)
        self.assertIn(b'filename="nota-ok.xml"', body)
        self.assertTrue(content_type.startswith("multipart/form-data; boundary="))

    def test_arquivo_acima_do_limite(self):
        with mock.patch.object(cliente.os.path, "getsize", return_value=cliente.MAX_FILE_BYTES + 1):
            with self.assertRaises(cliente.ApiError):
                cliente.encode_multipart({}, {"file": FIXTURES / "nota-ok.xml"})

    def test_field_invalido(self):
        for par in ("sem_igual", 'a"b=1'):
            with self.assertRaises(cliente.ApiError):
                cliente.parse_fields([par])

    def test_threeway_exige_dois_arquivos_sem_chamar_a_api(self):
        args = cliente.build_parser().parse_args(["threeway", "--xml", "nota.xml"])
        with mock.patch.object(cliente, "call") as call:
            with self.assertRaises(cliente.ApiError):
                cliente.run(args)
        call.assert_not_called()

    def test_erro_de_conteudo_nao_repete(self):
        with mock.patch.object(cliente.request, "urlopen", side_effect=http_error(415)) as urlopen:
            with self.assertRaises(cliente.ApiError):
                cliente.call("/x")
        self.assertEqual(urlopen.call_count, 1)

    def test_429_respeita_retry_after(self):
        respostas = [http_error(429, {"Retry-After": "7"}), io.BytesIO(b'{"ok": true}')]
        with mock.patch.object(cliente.request, "urlopen", side_effect=respostas), \
                mock.patch.object(cliente.time, "sleep") as sleep, \
                mock.patch.object(cliente.sys, "stderr", io.StringIO()):
            self.assertEqual(cliente.call("/x"), {"ok": True})
        sleep.assert_called_once_with(7)


if __name__ == "__main__":
    unittest.main()
