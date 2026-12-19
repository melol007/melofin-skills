#!/usr/bin/env python3
"""Indicadores, simulação didática e guia em PDF pela API MeloFin. Só biblioteca padrão."""

import argparse
import json
import os
import sys
import time
from urllib import error, request

BASE_URL = os.environ.get("MELOFIN_API_URL", "https://api.melofin.tech").rstrip("/")
TIMEOUT = 120
RETRY_STATUS = {429, 502, 503, 504}


class ApiError(Exception):
    pass


def call(path, body=None, attempts=4):
    headers = {"User-Agent": "melofin-skill/1.0"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(1, attempts + 1):
        req = request.Request(BASE_URL + path, data=body, headers=headers)
        try:
            with request.urlopen(req, timeout=TIMEOUT) as response:
                return response.read()
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            if exc.code not in RETRY_STATUS or attempt == attempts:
                raise ApiError(f"HTTP {exc.code}: {detail}") from None
            retry_after = exc.headers.get("Retry-After", "")
            wait = int(retry_after) if retry_after.isdigit() else 15 * attempt
        except (error.URLError, TimeoutError) as exc:
            if attempt == attempts:
                raise ApiError(f"falha de rede: {exc}") from None
            wait = 15 * attempt
        print(f"API indisponível, nova tentativa em {wait}s...", file=sys.stderr)
        time.sleep(wait)


def indicadores():
    return json.loads(call("/api/v1/market/indicators"))


def simular(caminho):
    with open(caminho, encoding="utf-8-sig") as handle:
        try:
            pedido = json.load(handle)
        except json.JSONDecodeError as exc:
            raise ApiError(f"JSON inválido: linha {exc.lineno}") from None
    data = json.loads(call("/api/v1/pf/metas", json.dumps(pedido).encode()))
    for cenario in data.get("scenarios", []):
        cenario.pop("evolution", None)
    return data


def guia(destino):
    conteudo = call("/api/v1/educacao/guia-pdf")
    if not conteudo.startswith(b"%PDF"):
        raise ApiError("a resposta não é um PDF")
    with open(destino, "xb") as handle:  # não sobrescreve arquivo existente
        handle.write(conteudo)
    return {"salvo_em": destino, "bytes": len(conteudo)}


def build_parser():
    parser = argparse.ArgumentParser(description="Invest tutor MeloFin")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("indicadores")
    sub.add_parser("simular").add_argument("entrada")
    sub.add_parser("guia").add_argument("--out", required=True)
    return parser


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
    try:
        if args.command == "indicadores":
            result = indicadores()
        elif args.command == "simular":
            result = simular(args.entrada)
        else:
            result = guia(args.out)
    except (ApiError, OSError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
