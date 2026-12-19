#!/usr/bin/env python3
"""Estimativa do ajuste anual do IRPF (ano-calendário 2026). Só biblioteca padrão.

Lê os valores de ../references/valores-e-fontes.json. Roda localmente, sem enviar dados.
"""

import argparse
import json
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

DADOS = Path(__file__).resolve().parent.parent / "references" / "valores-e-fontes.json"
ITENS = json.loads(DADOS.read_text(encoding="utf-8"), parse_float=Decimal)["itens"]


def valor(nome):
    return ITENS[nome]["valor"]


def centavos(x):
    return Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)


def imposto(base, rendimentos):
    """Imposto da tabela anual, já com a redução da Lei 15.270/2025."""
    for faixa in valor("tabela_anual_2026"):
        if faixa["ate"] is None or base <= faixa["ate"]:
            bruto = max(Decimal(0), base * faixa["aliquota"] - faixa["parcela_deduzir"])
            break
    r = valor("reducao_anual")
    if rendimentos <= r["isento_ate"]:
        reducao = r["reducao_maxima"]
    elif rendimentos <= r["fim"]:
        reducao = r["constante"] - r["coeficiente"] * rendimentos
    else:
        reducao = Decimal(0)
    return centavos(bruto - min(bruto, max(Decimal(0), reducao)))


def estimar(a):
    renda = a.rendimentos
    dependentes = valor("dependente_anual") * a.dependentes
    instrucao = sum(min(v, valor("instrucao_limite_anual_por_pessoa")) for v in a.instrucao)
    pgbl = min(a.pgbl, renda * valor("pgbl_limite_percentual"))
    deducoes = a.inss + dependentes + instrucao + a.medicas + pgbl + a.pensao
    simplificado = min(renda * valor("desconto_simplificado_percentual"),
                       valor("desconto_simplificado_teto_2026"))
    modelos = {}
    for nome, desconto in (("completa", deducoes), ("simplificada", simplificado)):
        base = max(Decimal(0), renda - desconto)
        devido = imposto(base, renda)
        saldo = centavos(devido - a.irrf - a.carne_leao)
        modelos[nome] = {"desconto": str(centavos(desconto)), "base": str(centavos(base)),
                         "imposto_devido": str(devido), "saldo": str(saldo),
                         "resultado": "pagar" if saldo > 0 else "restituir" if saldo < 0 else "zero"}
    melhor = min(modelos, key=lambda m: Decimal(modelos[m]["saldo"]))
    return {
        "ano_calendario": 2026,
        "modelos": modelos,
        "mais_vantajosa": melhor,
        "avisos": [
            "Estimativa educacional: informe apenas rendimentos tributáveis; 13º e PLR ficam fora.",
            "Não calcula doações, livro-caixa, ganhos de capital, bolsa nem tributação mínima.",
        ] + (["Renda acima de R$ 600 mil: avaliar a tributação mínima com contador."]
             if renda > valor("tributacao_minima")["a_partir_de"] else []),
    }


def dinheiro(texto):
    erro = argparse.ArgumentTypeError("use um número não negativo, com ponto decimal (ex.: 72000.50)")
    try:
        x = Decimal(texto)
    except InvalidOperation:
        raise erro from None
    if not x.is_finite() or x < 0:
        raise erro
    return x


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--rendimentos", type=dinheiro, required=True, help="tributáveis no ano, todas as fontes")
    for nome in ("irrf", "inss", "medicas", "pgbl", "pensao", "carne-leao"):
        p.add_argument(f"--{nome}", type=dinheiro, default=Decimal(0))
    p.add_argument("--dependentes", type=int, default=0)
    p.add_argument("--instrucao", type=dinheiro, action="append", default=[], help="repetir por pessoa")
    a = p.parse_args()
    if a.dependentes < 0:
        p.error("--dependentes não pode ser negativo")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(estimar(a), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
