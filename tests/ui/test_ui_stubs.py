"""Testes de UI com a API isolada por stubs (page.route do Playwright).

A dependência externa do front-end é a Web API (e, por trás dela, o SQL Server). Aqui o navegador
nunca chega ao back-end: as respostas são simuladas. Isso permite:
- verificar a renderização da listagem com dados controlados, sem depender do banco;
- reproduzir de forma determinística a falha do BUG-001 da Entrega 1 (HTTP 500 no cadastro),
  que no ambiente real depende de o SQL Server estar indisponível.
"""
import json

import pytest
from playwright.sync_api import expect

from support.dados import novo_candidato
from tests.ui.pages.candidatos_page import MSG_SUCESSO



def _cors(req):
    """Cabeçalhos CORS para a origem do próprio front-end (o navegador aplica CORS também a respostas simuladas)."""
    return {
        "Access-Control-Allow-Origin": req.headers.get("origin", "*"),
        "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE",
        "Access-Control-Allow-Headers": "content-type",
    }

LISTA_STUB = [
    {"id": 901, "fullName": "Stub Ana Tikuna", "mobile": "92 90000-0001", "email": "ana@stub.test",
     "age": 30, "bloodGroup": "O+", "address": "Rua Stub, 1"},
    {"id": 902, "fullName": "Stub Bruno Baré", "mobile": "92 90000-0002", "email": "bruno@stub.test",
     "age": 41, "bloodGroup": "AB-", "address": "Rua Stub, 2"},
]


def _instalar_stub(page, *, lista, status_post=None, corpo_post=None):
    """Intercepta /api/dcandidate: GET devolve `lista`; POST devolve `status_post`."""
    chamadas = []

    def tratar(route):
        req = route.request
        chamadas.append(req.method)
        if req.method == "OPTIONS":
            return route.fulfill(status=204, headers=_cors(req))
        if req.method == "GET":
            return route.fulfill(status=200, headers=_cors(req), content_type="application/json",
                                 body=json.dumps(lista))
        if req.method == "POST" and status_post is not None:
            return route.fulfill(status=status_post, headers=_cors(req),
                                 content_type="application/json", body=json.dumps(corpo_post or {}))
        return route.abort()

    page.route("**/api/dcandidate/**", tratar)
    page.route("**/api/dcandidate", tratar)
    return chamadas


@pytest.mark.stub
@pytest.mark.ct("CT-CRUD-015")
@pytest.mark.rf("RF02")
def test_listagem_renderiza_dados_vindos_da_api_stub(tela):
    chamadas = _instalar_stub(tela.page, lista=LISTA_STUB)

    tela.abrir()

    expect(tela.tabela.locator("tr")).to_have_count(len(LISTA_STUB))
    for item in LISTA_STUB:
        expect(tela.celulas(item["fullName"])).to_have_text(
            [item["fullName"], item["mobile"], item["bloodGroup"], ""])
    assert "GET" in chamadas


@pytest.mark.stub
@pytest.mark.ct("CT-CRUD-001")
@pytest.mark.rf("RF01")
@pytest.mark.bug("BUG-001")
def test_falha_500_no_cadastro_nao_exibe_sucesso_nem_insere_linha(tela):
    """Reproduz o BUG-001: a API responde 500 ao POST. A tela não pode fingir sucesso."""
    _instalar_stub(tela.page, lista=[], status_post=500, corpo_post={"title": "Simulated SQL Server failure"})
    dados = novo_candidato()
    tela.abrir()
    tela.preencher(dados)

    # sinal determinístico de que o front-end processou a falha: o axios loga o erro no console
    with tela.page.expect_console_message(lambda m: "status code 500" in m.text):
        tela.enviar()

    expect(tela.toast(MSG_SUCESSO)).to_have_count(0)
    expect(tela.tabela.locator("tr")).to_have_count(0)
    expect(tela.campo("fullName")).to_have_value(dados["fullName"])  # dados não foram descartados


@pytest.mark.stub
@pytest.mark.ct("CT-CRUD-001")
@pytest.mark.rf("RF01")
@pytest.mark.bug("BUG-005")
@pytest.mark.xfail(reason="BUG-005: erros da API só vão para o console; o usuário não recebe nenhuma mensagem", strict=True)
def test_falha_500_no_cadastro_informa_erro_ao_usuario(tela):
    _instalar_stub(tela.page, lista=[], status_post=500)
    tela.abrir()
    tela.preencher(novo_candidato())

    with tela.page.expect_console_message(lambda m: "status code 500" in m.text):
        tela.enviar()

    # esperado: algum aviso visível de erro (toast de erro ou alerta)
    expect(tela.page.locator(".react-toast-notifications__toast--error, [role='alert']")).to_be_visible(timeout=3_000)
