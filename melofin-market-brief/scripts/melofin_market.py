#!/usr/bin/env python3
"""Consulta as rotas de mercado da API MeloFin. Só biblioteca padrão, somente GET.

Uso: python melofin_market.py {indicators,stocks,currencies,quotes,tudo}
"""

import argparse
import json
import os
import sys
import time
from urllib import error, request

BASE_URL = os.environ.get("MELOFIN_API_URL", "https://api.melofin.tech").rstrip("/")
TIMEOUT = 120
RETRY_STATUS = {429, 502, 503, 504}
ROTAS = ("indicators", "stocks", "currencies", "quotes")


class ApiError(Exception):
    pass


def call(path, attempts=4):
    req = request.Request(BASE_URL + path, headers={"Accept": "application/json", "User-Agent": "melofin-skill/1.0"})
    for attempt in range(1, attempts + 1):
        try:
            with request.urlopen(req, timeout=TIMEOUT) as response:
                return json.load(response)
        except error.HTTPError as exc:
            if exc.code not in RETRY_STATUS or attempt == attempts:
                raise ApiError(f"HTTP {exc.code}") from None
            retry_after = exc.headers.get("Retry-After", "")
            wait = int(retry_after) if retry_after.isdigit() else 15 * attempt
        except (error.URLError, TimeoutError, ValueError) as exc:
            if attempt == attempts:
                raise ApiError(f"falha de rede ou resposta inválida: {exc}") from None
            wait = 15 * attempt
        print(f"API indisponível, nova tentativa em {wait}s...", file=sys.stderr)
        time.sleep(wait)


def consultar(secao):
    """Devolve {rota: resposta}; uma falha não derruba as demais."""
    resultado = {}
    for rota in ROTAS if secao == "tudo" else (secao,):
        try:
            resultado[rota] = call(f"/api/v1/market/{rota}")
        except ApiError as exc:
            resultado[rota] = {"erro": str(exc)}
    return resultado


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Mercado pela API MeloFin")
    parser.add_argument("secao", choices=[*ROTAS, "tudo"])
    resultado = consultar(parser.parse_args().secao)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 1 if all("erro" in r for r in resultado.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
