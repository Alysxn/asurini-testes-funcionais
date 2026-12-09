"""Fluxo crítico 2 — Edição de candidato pela interface (RF03, RF05).

Pré-condição preparada pela API (mais rápido e independente de outros testes de UI):
cada teste cria o seu próprio registro e ele é removido no teardown.
"""
import pytest
from playwright.sync_api import expect

from support.dados import novo_candidato
from tests.ui.conftest import escritas
from tests.ui.pages.candidatos_page import MSG_OBRIGATORIO, MSG_SUCESSO


@pytest.fixture
def registro(api):
    return api.criar(novo_candidato(bloodGroup="AB+", age=30))


@pytest.mark.ct("CT-CRUD-016")
@pytest.mark.rf("RF03")
def test_clicar_em_editar_carrega_dados_no_formulario(tela, registro):
    tela.abrir()

    tela.editar(registro["fullName"])

    for campo in ("fullName", "email", "mobile", "address"):
        expect(tela.campo(campo)).to_have_value(registro[campo])
    expect(tela.campo("age")).to_have_value(str(registro["age"]))
    expect(tela.campo("bloodGroup")).to_have_value("AB+")


@pytest.mark.ct("CT-CRUD-004", "CT-CRUD-013", "CT-CRUD-017")
@pytest.mark.rf("RF03")
def test_edicao_valida_atualiza_tabela_e_persiste(tela, api, registro):
    novo_mobile, novo_tipo = "92 97777-2222", "O-"
    tela.abrir()
    tela.editar(registro["fullName"])
    expect(tela.campo("fullName")).to_have_value(registro["fullName"])

    tela.campo("mobile").fill(novo_mobile)
    tela.selecionar_tipo_sanguineo(novo_tipo)
    with tela.page.expect_response(lambda r: r.request.method == "PUT") as resp:
        tela.enviar()

    assert resp.value.status == 204
    assert resp.value.request.url.rstrip("/").endswith(f"/{registro['id']}")
    expect(tela.toast(MSG_SUCESSO)).to_be_visible()
    expect(tela.celulas(registro["fullName"])).to_have_text([registro["fullName"], novo_mobile, novo_tipo, ""])
    expect(tela.campo("fullName")).to_have_value("")  # sai do modo edição
    persistido = api.consultar(registro["id"]).json()
    assert persistido == {**registro, "mobile": novo_mobile, "bloodGroup": novo_tipo}


@pytest.mark.ct("CT-CRUD-014")
@pytest.mark.rf("RF03", "RF05")
def test_edicao_com_campo_obrigatorio_apagado_e_bloqueada(tela, api, requisicoes, registro):
    tela.abrir()
    tela.editar(registro["fullName"])
    expect(tela.campo("fullName")).to_have_value(registro["fullName"])

    tela.campo("fullName").fill("")
    tela.enviar()

    expect(tela.mensagem_do_campo("fullName")).to_have_text(MSG_OBRIGATORIO)
    assert escritas(requisicoes) == []
    assert api.consultar(registro["id"]).json() == registro  # original intacto
    expect(tela.celulas(registro["fullName"]).first).to_have_text(registro["fullName"])


@pytest.mark.ct("CT-CRUD-016")
@pytest.mark.rf("RF03")
@pytest.mark.bug("BUG-006")
@pytest.mark.xfail(reason="BUG-006: o onClick está no ícone; clicar na área do botão fora do ícone não faz nada", strict=True)
def test_clicar_na_borda_do_botao_editar_tambem_abre_edicao(tela, registro):
    tela.abrir()
    botao_editar = tela.linha(registro["fullName"]).locator("button").nth(0)

    botao_editar.click(position={"x": 3, "y": 3})  # dentro do botão, fora do ícone

    expect(tela.campo("fullName")).to_have_value(registro["fullName"], timeout=3_000)


@pytest.mark.ct("CT-CRUD-016")
@pytest.mark.rf("RF03")
def test_reset_cancela_edicao_sem_alterar_registro(tela, api, requisicoes, registro):
    tela.abrir()
    tela.editar(registro["fullName"])
    tela.campo("mobile").fill("00000")

    tela.botao_reset.click()

    expect(tela.campo("fullName")).to_have_value("")
    expect(tela.campo("mobile")).to_have_value("")
    assert escritas(requisicoes) == []
    assert api.consultar(registro["id"]).json() == registro
