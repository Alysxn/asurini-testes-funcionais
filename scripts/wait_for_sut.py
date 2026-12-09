"""Aguarda a API e o front-end do SUT responderem (polling com prazo, sem espera fixa).

Uso: python scripts/wait_for_sut.py [--timeout 300]
URLs: variáveis API_URL e UI_URL (padrão: http://localhost:60671/api/dcandidate e http://localhost:3000)
"""
import argparse
import os
import sys
import time

import requests

API_URL = os.environ.get("API_URL", "http://localhost:60671/api/dcandidate")
UI_URL = os.environ.get("UI_URL", "http://localhost:3000")


def pronto(url: str) -> bool:
    try:
        return requests.get(url, timeout=5).status_code == 200
    except requests.RequestException:
        return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=int, default=300, help="segundos")
    args = parser.parse_args()
    prazo = time.monotonic() + args.timeout
    pendentes = {"API": API_URL, "UI": UI_URL}
    while pendentes and time.monotonic() < prazo:
        for nome, url in list(pendentes.items()):
            if pronto(url):
                print(f"[ok] {nome} respondendo em {url}")
                del pendentes[nome]
        if pendentes:
            time.sleep(2)
    if pendentes:
        print(f"[erro] Sem resposta após {args.timeout}s: {', '.join(pendentes.values())}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
