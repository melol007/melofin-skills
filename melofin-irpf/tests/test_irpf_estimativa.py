"""Testes do cálculo de IRPF. Sem rede."""

import argparse
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import irpf_estimativa as irpf  # noqa: E402


def estimar(rendimentos, **extra):
    campos = dict(irrf=0, inss=0, medicas=0, pgbl=0, pensao=0, carne_leao=0, dependentes=0, instrucao=[])
    campos.update(extra)
    args = {k: v if k in ("dependentes", "instrucao") else Decimal(v) for k, v in campos.items()}
    return irpf.estimar(argparse.Namespace(rendimentos=Decimal(rendimentos), **args))


class EstimativaTest(unittest.TestCase):
    def test_compara_modelos(self):
        r = estimar(72000, irrf=3000, inss=7000)
        self.assertEqual(r["mais_vantajosa"], "simplificada")
        self.assertEqual(r["modelos"]["simplificada"]["saldo"], "387.01")
        self.assertEqual(r["modelos"]["completa"]["saldo"], "2422.01")

    def test_isento_ate_60_mil_na_simplificada(self):
        self.assertEqual(estimar(60000)["modelos"]["simplificada"]["saldo"], "0.00")

    def test_restituicao(self):
        self.assertEqual(estimar(30000, irrf=500)["modelos"]["simplificada"]["resultado"], "restituir")

    def test_aviso_de_tributacao_minima(self):
        self.assertEqual(len(estimar(700000)["avisos"]), 3)
        self.assertEqual(len(estimar(600000)["avisos"]), 2)

    def test_entradas_invalidas(self):
        for texto in ("abc", "72.000,50", "-1", "nan", "inf", ""):
            with self.subTest(texto=texto), self.assertRaises(argparse.ArgumentTypeError):
                irpf.dinheiro(texto)


if __name__ == "__main__":
    unittest.main()
