#!/usr/bin/env python3
"""Cliente das rotas de Pessoa Física da API MeloFin. Só biblioteca padrão.

Uso: python melofin_pf.py {indicadores,financiamento,metas,fatura} ...
Envie faturas somente após autorização do titular.
"""

import argparse
import json
import os
import sys
import time
import uuid
from urllib import error, request

BASE_URL = os.environ.get("MELOFIN_API_URL", "https://api.melofin.tech").rstrip("/")
TIMEOUT = 120
RETRY_STATUS = {429, 502, 503, 504}
FORMATOS = {"pdf": "/pdf", "excel": "/excel"}
EXTENSOES = (".csv", ".ofx", ".qfx", ".pdf")


class ApiError(Exception):
    pass


def call(path, body=None, content_type=None, attempts=4):
    """Devolve os bytes da resposta, repetindo em falha temporária."""
    headers = {"User-Agent": "melofin-skill/1.0"}
    if content_type:
        headers["Content-Type"] = content_type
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


def parse_fields(pairs):
    fields = {}
    for pair in pairs:
        name, sep, value = pair.partition("=")
        if not sep or not name.replace("_", "").isalnum() or "\r" in value or "\n" in value:
            raise ApiError(f"--field inválido: {pair!r} (use nome=valor)")
        fields[name] = value
    return fields


def encode_multipart(fields, paths):
    boundary = uuid.uuid4().hex
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
        for n, v in fields.items()
    ]
    for path in paths:
        name = os.path.basename(path).replace('"', "_").replace("\r", "_").replace("\n", "_")
        if not name.lower().endswith(EXTENSOES):
            raise ApiError(f"{name}: envie CSV, OFX, QFX ou PDF com texto")
        with open(path, "rb") as handle:
            content = handle.read()
        header = (f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="{name}"\r\n'
                  "Content-Type: application/octet-stream\r\n\r\n")
        parts.append(header.encode() + content + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def resumir(data):
    """Remove cronograma e evolução mês a mês, que são longos."""
    if isinstance(data, dict):
        return {k: resumir(v) for k, v in data.items() if k not in ("schedule", "evolution")}
    if isinstance(data, list):
        return [resumir(v) for v in data]
    return data


def build_parser():
    parser = argparse.ArgumentParser(description="Cliente PF da API MeloFin")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("indicadores")
    for name in ("financiamento", "metas", "fatura"):
        cmd = sub.add_parser(name)
        if name == "fatura":
            cmd.add_argument("files", nargs="+")
            cmd.add_argument("--field", action="append", default=[], metavar="NOME=VALOR")
        else:
            cmd.add_argument("entrada", help="arquivo JSON do pedido")
            cmd.add_argument("--resumo", action="store_true", help="omite tabelas mês a mês")
        cmd.add_argument("--formato", choices=["json", *FORMATOS], default="json")
        cmd.add_argument("--out", help="arquivo de saída (obrigatório em pdf e excel)")
    return parser


def run(args):
    """Devolve bytes (pdf, excel) ou o JSON já interpretado."""
    if args.command == "indicadores":
        return json.loads(call("/api/v1/market/indicators"))
    if args.formato == "excel" and args.command != "fatura":
        raise ApiError("excel existe apenas para fatura")
    if args.formato != "json" and not args.out:
        raise ApiError("informe --out para salvar o arquivo")
    path = f"/api/v1/pf/{args.command}" + FORMATOS.get(args.formato, "")
    if args.command == "fatura":
        body, content_type = encode_multipart(parse_fields(args.field), args.files)
    else:
        with open(args.entrada, encoding="utf-8-sig") as handle:
            try:
                pedido = json.load(handle)
            except json.JSONDecodeError as exc:
                raise ApiError(f"JSON inválido em {args.entrada}: linha {exc.lineno}") from None
        body, content_type = json.dumps(pedido).encode(), "application/json"
    call("/healthz")  # acorda o serviço antes de enviar os dados
    raw = call(path, body, content_type)
    if args.formato != "json":
        return raw
    data = json.loads(raw)
    return resumir(data) if getattr(args, "resumo", False) else data


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
    try:
        result = run(args)
        out = getattr(args, "out", None)
        if not isinstance(result, bytes):
            result_text = json.dumps(result, ensure_ascii=False, indent=2)
            if not out:
                print(result_text)
                return 0
            result = (result_text + "\n").encode()
        with open(out, "wb") as handle:
            handle.write(result)
        print(f"Resposta salva em {out}")
    except (ApiError, OSError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
