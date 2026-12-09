"""Fluxo crítico 1 — Cadastro de candidato pela interface (RF01, RF05)."""
import pytest
from playwright.sync_api import expect

from support.dados import novo_candidato
from tests.ui.conftest import escritas
from tests.ui.pages.candidatos_page import MSG_EMAIL_INVALIDO, MSG_OBRIGATORIO, MSG_SUCESSO


@pytest.mark.ct("CT-CRUD-001", "CT-CRUD-011", "CT-CRUD-015")
@pytest.mark.rf("RF01", "RF02")
def test_cadastro_valido_aparece_na_tabela_e_e_persistido(tela, api):
    dados = novo_candidato(bloodGroup="B-")
    tela.abrir()

    tela.preencher(dados)
    with tela.page.expect_response(lambda r: r.request.method == "POST" and "/api/dcandidate" in r.url.lower()) as resp:
        tela.enviar()
    api.rastrear(resp.value.json()["id"])

    assert resp.value.status == 201
    expect(tela.toast(MSG_SUCESSO)).to_be_visible()
    expect(tela.celulas(dados["fullName"])).to_have_text([dados["fullName"], dados["mobile"], "B-", ""])
    # formulário volta ao estado inicial após o envio
    expect(tela.campo("fullName")).to_have_value("")
    # persistência confirmada no back-end, não só no estado do Redux
    persistidos = api.buscar_por_nome(dados["fullName"])
    assert len(persistidos) == 1
    assert {k: persistidos[0][k] for k in dados} == dados


@pytest.mark.ct("CT-CRUD-006", "CT-CRUD-010")
@pytest.mark.rf("RF01", "RF05")
def test_cadastro_com_menor_entrada_valida_e_aceito(tela, api):
    """Menor entrada válida: nome com 1 caractere, demais obrigatórios mínimos, opcionais vazios."""
    tela.abrir()
    nome = "Z"
    tela.preencher({"fullName": nome, "mobile": "9", "bloodGroup": "O+"})

    with tela.page.expect_response(lambda r: r.request.method == "POST") as resp:
        tela.enviar()
    criado = api.rastrear(resp.value.json()["id"])

    assert resp.value.status == 201
    expect(tela.toast(MSG_SUCESSO)).to_be_visible()
    persistido = api.consultar(criado).json()
    assert (persistido["fullName"], persistido["mobile"], persistido["bloodGroup"]) == (nome, "9", "O+")
    assert persistido["age"] == 0  # idade vazia é enviada como 0 pelo front-end


@pytest.mark.ct("CT-CRUD-002", "CT-CRUD-007", "CT-CRUD-012")
@pytest.mark.rf("RF05")
@pytest.mark.parametrize("campo_vazio", ["fullName", "mobile", "bloodGroup"])
def test_cadastro_com_campo_obrigatorio_vazio_e_bloqueado(tela, requisicoes, campo_vazio):
    dados = novo_candidato()
    dados.pop(campo_vazio)
    tela.abrir()

    tela.preencher(dados)
    tela.enviar()

    expect(tela.mensagem_do_campo(campo_vazio)).to_have_text(MSG_OBRIGATORIO)
    for outro in {"fullName", "mobile", "bloodGroup"} - {campo_vazio}:
        expect(tela.mensagem_do_campo(outro)).to_have_count(0)
    assert escritas(requisicoes) == [], "nenhuma requisição de escrita deveria ter sido enviada à API"


@pytest.mark.ct("CT-CRUD-010", "CT-CRUD-012")
@pytest.mark.rf("RF05")
def test_formulario_totalmente_vazio_exibe_todas_as_validacoes(tela, requisicoes):
    tela.abrir()

    tela.enviar()

    for campo in ("fullName", "mobile", "bloodGroup"):
        expect(tela.mensagem_do_campo(campo)).to_have_text(MSG_OBRIGATORIO)
    expect(tela.campo("fullName")).to_have_attribute("aria-invalid", "true")
    assert escritas(requisicoes) == []


@pytest.mark.ct("CT-CRUD-003")
@pytest.mark.rf("RF05")
@pytest.mark.parametrize("email", ["email-sem-arroba", "@dominio.com", "fulano@"])
def test_cadastro_com_email_em_formato_invalido_e_bloqueado(tela, requisicoes, email):
    tela.abrir()

    tela.preencher(novo_candidato(email=email))
    tela.enviar()

    expect(tela.mensagem_do_campo("email")).to_have_text(MSG_EMAIL_INVALIDO)
    assert escritas(requisicoes) == []


@pytest.mark.ct("CT-CRUD-003", "CT-CRUD-012")
@pytest.mark.rf("RF05")
@pytest.mark.bug("BUG-004")
@pytest.mark.xfail(reason="BUG-004: idade não numérica não é validada no formulário; a API responde 400 e a tela não avisa nada", strict=True)
def test_cadastro_com_idade_nao_numerica_exibe_validacao(tela, requisicoes):
    tela.abrir()
    tela.preencher(novo_candidato(age="abc"))

    tela.enviar()

    # esperado (RF05): mensagem de validação no campo Age e nenhum envio à API
    expect(tela.mensagem_do_campo("age")).to_be_visible(timeout=3_000)
    assert escritas(requisicoes) == []
