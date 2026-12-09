"""Suíte de API — cenários de erro (registro inexistente, payload inválido, tipo de conteúdo)."""
import pytest

from support.dados import novo_candidato


def _assert_problem_details(resp, status):
    """ASP.NET Core devolve erros no formato RFC 7807 (application/problem+json)."""
    assert resp.headers["Content-Type"].startswith("application/problem+json")
    corpo = resp.json()
    assert corpo["status"] == status
    assert corpo["title"]
    return corpo


@pytest.mark.ct("CT-CRUD-005")
@pytest.mark.rf("RF07")
@pytest.mark.parametrize("operacao", ["GET", "PUT", "DELETE"])
def test_operacao_em_registro_inexistente_retorna_404(api, operacao):
    """Operações por id sobre um registro que não existe devolvem 404 sem efeito colateral."""
    id_ = api.id_inexistente()
    total_antes = len(api.listar().json())

    if operacao == "GET":
        resp = api.consultar(id_)
    elif operacao == "PUT":
        resp = api.atualizar(id_, novo_candidato())
    else:
        resp = api.excluir(id_)

    assert resp.status_code == 404
    corpo = _assert_problem_details(resp, 404)
    assert corpo["title"] == "Not Found"
    assert len(api.listar().json()) == total_antes  # PUT não criou registro "fantasma"


@pytest.mark.ct("CT-CRUD-005")
@pytest.mark.rf("RF07")
def test_get_com_id_nao_numerico_retorna_400(api):
    resp = api.consultar("abc")

    assert resp.status_code == 400
    corpo = _assert_problem_details(resp, 400)
    assert "id" in corpo["errors"]


@pytest.mark.ct("CT-CRUD-003", "CT-CRUD-012")
@pytest.mark.rf("RF05")
def test_post_com_idade_nao_numerica_retorna_400_e_nao_cria(api):
    """Formato inválido (age = texto) é rejeitado na desserialização e nada é gravado."""
    dados = novo_candidato(age="vinte e um")

    resp = api.cadastrar(dados)

    assert resp.status_code == 400
    corpo = _assert_problem_details(resp, 400)
    assert any("age" in chave for chave in corpo["errors"])
    assert api.buscar_por_nome(dados["fullName"]) == []


@pytest.mark.ct("CT-CRUD-012")
@pytest.mark.rf("RF05")
def test_post_sem_corpo_retorna_400(api):
    resp = api.session.post(api.url(), data="", headers={"Content-Type": "application/json"}, timeout=15)

    assert resp.status_code == 400
    _assert_problem_details(resp, 400)


@pytest.mark.ct("CT-CRUD-012")
@pytest.mark.rf("RF07")
def test_post_com_content_type_nao_suportado_retorna_415(api):
    resp = api.session.post(api.url(), data="fullName=Teste", headers={"Content-Type": "text/plain"}, timeout=15)

    assert resp.status_code == 415


@pytest.mark.ct("CT-CRUD-014")
@pytest.mark.rf("RF03", "RF05")
def test_put_com_dados_invalidos_retorna_400_e_preserva_registro(api):
    """Registro existente + dado inválido: a atualização é bloqueada e o original não muda."""
    criado = api.criar(novo_candidato())

    resp = api.atualizar(criado["id"], {**criado, "age": "abc"})

    assert resp.status_code == 400
    _assert_problem_details(resp, 400)
    assert api.consultar(criado["id"]).json() == criado
