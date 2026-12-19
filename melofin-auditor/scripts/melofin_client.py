#!/usr/bin/env python3
"""Cliente mínimo da API MeloFin usando apenas a biblioteca padrão.

Uso: python melofin_client.py {health,nfe,rtc,reconcile,journal,threeway} ...
Envie arquivos somente após autorização do titular dos dados.
"""

import argparse
import json
import mimetypes
import os
import sys
import time
import uuid
from urllib import error, request

BASE_URL = os.environ.get("MELOFIN_API_URL", "https://api.melofin.tech").rstrip("/")
TIMEOUT = 120
MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_REQUEST_BYTES = 10 * 1024 * 1024
RETRY_STATUS = {429, 502, 503, 504}


class ApiError(Exception):
    pass


def encode_multipart(fields, files):
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
        )
    for name, path in files.items():
        if os.path.getsize(path) > MAX_FILE_BYTES:
            raise ApiError(f"{os.path.basename(path)} excede 5 MB")
        filename = os.path.basename(path).replace('"', "_").replace("\r", "_").replace("\n", "_")
        mime = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        with open(path, "rb") as handle:
            content = handle.read()
        header = (
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; '
            f'filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'
        )
        parts.append(header.encode() + content + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    body = b"".join(parts)
    if len(body) > MAX_REQUEST_BYTES:
        raise ApiError("requisição excede 10 MB")
    return body, f"multipart/form-data; boundary={boundary}"


def call(path, body=None, content_type=None, attempts=4):
    headers = {"Accept": "application/json", "User-Agent": "melofin-skill/1.0"}
    if content_type:
        headers["Content-Type"] = content_type
    for attempt in range(1, attempts + 1):
        req = request.Request(BASE_URL + path, data=body, headers=headers)
        try:
            with request.urlopen(req, timeout=TIMEOUT) as response:
                return json.load(response)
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
        if not sep or not name.replace("_", "").isalnum():
            raise ApiError(f"--field inválido: {pair!r} (use nome=valor)")
        fields[name] = value
    return fields


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--field", action="append", default=[], metavar="NOME=VALOR")
    common.add_argument("--out", help="salva o JSON neste arquivo")
    parser = argparse.ArgumentParser(description="Cliente da API MeloFin")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("health", parents=[common])
    for name in ("nfe", "rtc", "journal"):
        sub.add_parser(name, parents=[common]).add_argument("file")
    reconcile = sub.add_parser("reconcile", parents=[common])
    reconcile.add_argument("ofx_file")
    reconcile.add_argument("csv_file")
    threeway = sub.add_parser("threeway", parents=[common])
    threeway.add_argument("--xml")
    threeway.add_argument("--csv")
    threeway.add_argument("--ofx")
    return parser


def run(args):
    if args.command == "health":
        return call("/healthz")
    routes = {
        "nfe": "/api/v1/fiscal/nfe/analyze",
        "rtc": "/api/v1/rtc/check",
        "journal": "/api/v1/audit/journal-anomalies",
        "reconcile": "/api/v1/reconciliation/ofx-csv",
        "threeway": "/api/v1/ap/three-way-match",
    }
    if args.command == "reconcile":
        files = {"ofx_file": args.ofx_file, "csv_file": args.csv_file}
    elif args.command == "threeway":
        pairs = {"xml_file": args.xml, "csv_file": args.csv, "ofx_file": args.ofx}
        files = {name: path for name, path in pairs.items() if path}
        if len(files) < 2:
            raise ApiError("informe ao menos dois entre --xml, --csv e --ofx")
    else:
        files = {"file": args.file}
    body, content_type = encode_multipart(parse_fields(args.field), files)
    call("/healthz")  # acorda o serviço antes de enviar o arquivo
    return call(routes[args.command], body, content_type)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
    try:
        result = run(args)
    except (ApiError, OSError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
        print(f"Resposta salva em {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
