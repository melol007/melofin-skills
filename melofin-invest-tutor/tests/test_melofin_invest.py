"""Testes offline: nenhuma chamada de rede."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import melofin_invest as cliente  # noqa: E402


class ClienteTest(unittest.TestCase):
    def test_guia_salva_pdf_sem_sobrescrever(self):
        with tempfile.TemporaryDirectory() as pasta, mock.patch.object(cliente, "call", return_value=b"%PDF-1.4"):
            destino = str(Path(pasta) / "guia.pdf")
            self.assertEqual(cliente.guia(destino)["bytes"], 8)
            with self.assertRaises(FileExistsError):
                cliente.guia(destino)

    def test_guia_recusa_resposta_que_nao_e_pdf(self):
        with tempfile.TemporaryDirectory() as pasta, mock.patch.object(cliente, "call", return_value=b"<html>"):
            destino = Path(pasta) / "guia.pdf"
            with self.assertRaises(cliente.ApiError):
                cliente.guia(str(destino))
            self.assertFalse(destino.exists())

    def test_json_quebrado_nao_chama_a_api(self):
        with tempfile.TemporaryDirectory() as pasta, mock.patch.object(cliente, "call") as call:
            entrada = Path(pasta) / "pedido.json"
            entrada.write_text("{", encoding="utf-8")
            with self.assertRaises(cliente.ApiError):
                cliente.simular(entrada)
        call.assert_not_called()


class ExerciciosTest(unittest.TestCase):
    def test_respostas_dos_exercicios(self):
        self.assertEqual(round((1.10 / 1.05 - 1) * 100, 2), 4.76)
        self.assertEqual(100 * (1 - 0.175), 82.5)
        self.assertEqual(300000 - 250000, 50000)
        self.assertEqual(round(90 / 0.85, 1), 105.9)
        self.assertEqual(round(90 * 0.95 / 0.85, 1), 100.6)
        self.assertEqual(3000 * 6, 18000)


if __name__ == "__main__":
    unittest.main()
