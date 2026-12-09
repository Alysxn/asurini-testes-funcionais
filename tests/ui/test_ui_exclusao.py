"""Fluxo crítico 3 — Exclusão de candidato pela interface (RF04)."""
import pytest
from playwright.sync_api import expect

from support.dados import novo_candidato
from tests.ui.conftest import escritas
from tests.ui.pages.candidatos_page import MSG_CONFIRMA_EXCLUSAO, MSG_EXCLUIDO


@pytest.fixture
def registro(api):
    return api.criar(novo_candidato())


@pytest.mark.ct("CT-CRUD-018")
@pytest.mark.rf("RF04")
def test_exclusao_confirmada_remove_da_tabela_e_do_banco(tela, api, registro):
    tela.abrir()
    expect(tela.linha(registro["fullName"])).to_have_count(1)
    mensagens = []

    def aceitar(dialogo):
        mensagens.append(dialogo.message)
        dialogo.accept()

    tela.page.once("dialog", aceitar)
    with tela.page.expect_response(lambda r: r.request.method == "DELETE") as resp:
        tela.excluir(registro["fullName"])

    assert mensagens == [MSG_CONFIRMA_EXCLUSAO]
    assert resp.value.status == 200
    expect(tela.toast(MSG_EXCLUIDO)).to_be_visible()
    expect(tela.linha(registro["fullName"])).to_have_count(0)
    assert api.consultar(registro["id"]).status_code == 404
    # após recarregar a página o registro continua ausente (não é só estado local)
    tela.abrir()
    expect(tela.linha(registro["fullName"])).to_have_count(0)


@pytest.mark.ct("CT-CRUD-018")
@pytest.mark.rf("RF04")
def test_exclusao_cancelada_mantem_registro(tela, api, requisicoes, registro):
    tela.abrir()
    mensagens = []

    def cancelar(dialogo):
        mensagens.append(dialogo.message)
        dialogo.dismiss()

    tela.page.once("dialog", cancelar)
    tela.excluir(registro["fullName"])

    assert mensagens == [MSG_CONFIRMA_EXCLUSAO]
    expect(tela.linha(registro["fullName"])).to_have_count(1)
    assert escritas(requisicoes) == []
    assert api.consultar(registro["id"]).status_code == 200
