"""Suíte de API — fluxo principal das 5 operações do recurso /api/dcandidate."""
import pytest

from support.dados import novo_candidato

CAMPOS = {"id", "fullName", "mobile", "email", "age", "bloodGroup", "address"}


@pytest.mark.ct("CT-CRUD-001", "CT-CRUD-011", "CT-CRUD-015")
@pytest.mark.rf("RF01")
def test_post_cadastrar_candidato_valido_retorna_201(api):
    """POST /api/dcandidate com dados válidos cria o registro (Novo -> Persistido)."""
    dados = novo_candidato()

    resp = api.cadastrar(dados)

    assert resp.status_code == 201
    assert resp.headers["Content-Type"].startswith("application/json")
    corpo = resp.json()
    assert isinstance(corpo["id"], int) and corpo["id"] > 0
    assert {k: corpo[k] for k in dados} == dados
    assert resp.headers["Location"].lower().endswith(f"/api/dcandidate/{corpo['id']}")
    # estado seguinte: persistido e consultável
    assert api.consultar(corpo["id"]).json() == corpo


@pytest.mark.ct("CT-CRUD-015")
@pytest.mark.rf("RF02")
def test_get_listar_candidatos_retorna_200_com_registro_criado(api):
    """GET /api/dcandidate devolve a lista completa, incluindo o registro recém-criado."""
    criado = api.criar(novo_candidato())

    resp = api.listar()

    assert resp.status_code == 200
    lista = resp.json()
    assert isinstance(lista, list)
    assert all(set(item) == CAMPOS for item in lista)
    assert criado in lista


@pytest.mark.ct("CT-CRUD-016")
@pytest.mark.rf("RF02", "RF03")
def test_get_consultar_candidato_por_id_retorna_200(api):
    """GET /api/dcandidate/{id} devolve exatamente o registro (dados carregados para edição)."""
    criado = api.criar(novo_candidato(bloodGroup="O-", age=35))

    resp = api.consultar(criado["id"])

    assert resp.status_code == 200
    assert resp.json() == criado


@pytest.mark.ct("CT-CRUD-004", "CT-CRUD-013", "CT-CRUD-017")
@pytest.mark.rf("RF03")
def test_put_atualizar_candidato_valido_retorna_204(api):
    """PUT /api/dcandidate/{id} com dados válidos altera o registro (Em edição -> Atualizado)."""
    criado = api.criar(novo_candidato())
    alterado = {**criado, "mobile": "92 98888-1111", "address": "Av. Darcy Vargas, 1200", "age": 22}

    resp = api.atualizar(criado["id"], alterado)

    assert resp.status_code == 204
    assert resp.content == b""
    assert api.consultar(criado["id"]).json() == alterado


@pytest.mark.ct("CT-CRUD-018")
@pytest.mark.rf("RF04")
def test_delete_excluir_candidato_retorna_200_e_remove(api):
    """DELETE /api/dcandidate/{id} devolve o registro removido e ele deixa de existir (Persistido -> Excluído)."""
    criado = api.criar(novo_candidato())

    resp = api.excluir(criado["id"])

    assert resp.status_code == 200
    assert resp.json() == criado
    assert api.consultar(criado["id"]).status_code == 404
    assert criado not in api.listar().json()
