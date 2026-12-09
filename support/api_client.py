"""Cliente fino da API /api/dcandidate, usado pelos testes de API e para preparar/limpar dados nos testes de UI."""
from __future__ import annotations

import requests

TIMEOUT = 15


class CandidatoApi:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.criados: set[int] = set()

    def url(self, id_=None) -> str:
        return self.base_url + "/" if id_ is None else f"{self.base_url}/{id_}"

    # operações -------------------------------------------------------------
    def listar(self) -> requests.Response:
        return self.session.get(self.url(), timeout=TIMEOUT)

    def consultar(self, id_) -> requests.Response:
        return self.session.get(self.url(id_), timeout=TIMEOUT)

    def cadastrar(self, dados=None, **kwargs) -> requests.Response:
        resp = self.session.post(self.url(), json=dados, timeout=TIMEOUT, **kwargs)
        self._rastrear(resp)
        return resp

    def atualizar(self, id_, dados=None, **kwargs) -> requests.Response:
        return self.session.put(self.url(id_), json=dados, timeout=TIMEOUT, **kwargs)

    def excluir(self, id_) -> requests.Response:
        resp = self.session.delete(self.url(id_), timeout=TIMEOUT)
        if resp.status_code == 200:
            self.criados.discard(int(id_))
        return resp

    # apoio -----------------------------------------------------------------
    def criar(self, dados: dict) -> dict:
        """Cadastra e devolve o registro criado; falha se a API não responder 201."""
        resp = self.cadastrar(dados)
        assert resp.status_code == 201, f"pré-condição: cadastro falhou com {resp.status_code}: {resp.text[:300]}"
        return resp.json()

    def id_inexistente(self) -> int:
        """Cria e exclui um registro: o id devolvido certamente não existe mais."""
        registro = self.criar({"fullName": "Temporario", "age": 1})
        self.excluir(registro["id"])
        return registro["id"]

    def buscar_por_nome(self, nome: str) -> list[dict]:
        return [r for r in self.listar().json() if r.get("fullName") == nome]

    def rastrear(self, id_) -> int:
        """Marca um registro criado fora do cliente (ex.: pela UI) para exclusão no teardown."""
        self.criados.add(int(id_))
        return int(id_)

    def rastrear_por_nome(self, nome: str) -> None:
        for r in self.buscar_por_nome(nome):
            self.criados.add(r["id"])

    def limpar(self) -> None:
        for id_ in list(self.criados):
            try:
                self.session.delete(self.url(id_), timeout=TIMEOUT)
            except requests.RequestException:
                pass
        self.criados.clear()

    def _rastrear(self, resp: requests.Response) -> None:
        if resp.status_code == 201:
            try:
                self.criados.add(int(resp.json()["id"]))
            except (ValueError, KeyError, TypeError):
                pass
