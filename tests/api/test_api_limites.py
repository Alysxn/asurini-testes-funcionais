"""Suíte de API — análise de valor limite e validação no servidor.

Os limites vêm do próprio código do SUT (Models/DCandidate.cs): fullName nvarchar(100),
mobile nvarchar(16), bloodGroup nvarchar(3). O controller não valida nada, então valores
acima do limite estouram no SQL Server (500) em vez de serem rejeitados com 400.
Esses casos ficam marcados como xfail(strict) e apontam para o defeito registrado:
a suíte continua verde, o defeito aparece no relatório, e o teste passa a falhar
(XPASS) quando o defeito for corrigido, lembrando de remover a marcação.
"""
import pytest

from support.dados import (LIMITE_BLOOD_GROUP, LIMITE_FULL_NAME, LIMITE_MOBILE,
                           novo_candidato, sufixo)


def _nome_com_tamanho(n: int) -> str:
    base = f"Asurini {sufixo()} "
    return (base + "x" * n)[:n]


@pytest.mark.ct("CT-CRUD-006", "CT-CRUD-010")
@pytest.mark.rf("RF05")
def test_full_name_com_1_caractere_limite_inferior_e_aceito(api):
    dados = novo_candidato(fullName="A")

    resp = api.cadastrar(dados)

    assert resp.status_code == 201
    assert resp.json()["fullName"] == "A"


@pytest.mark.ct("CT-CRUD-008")
@pytest.mark.rf("RF05")
@pytest.mark.parametrize("campo,tamanho", [
    ("fullName", LIMITE_FULL_NAME),
    ("mobile", LIMITE_MOBILE),
    ("bloodGroup", LIMITE_BLOOD_GROUP),
])
def test_valor_no_limite_superior_e_aceito(api, campo, tamanho):
    valor = {"fullName": _nome_com_tamanho(tamanho), "mobile": "9" * tamanho, "bloodGroup": "AB+"}[campo]
    assert len(valor) == tamanho

    resp = api.cadastrar(novo_candidato(**{campo: valor}))

    assert resp.status_code == 201
    assert api.consultar(resp.json()["id"]).json()[campo] == valor


@pytest.mark.ct("CT-CRUD-009")
@pytest.mark.rf("RF05")
@pytest.mark.bug("BUG-002")
@pytest.mark.xfail(reason="BUG-002: API devolve 500 (truncamento no SQL Server) em vez de 400", strict=True)
@pytest.mark.parametrize("campo,tamanho", [
    ("fullName", LIMITE_FULL_NAME + 1),
    ("mobile", LIMITE_MOBILE + 1),
    ("bloodGroup", LIMITE_BLOOD_GROUP + 1),
])
def test_valor_acima_do_limite_superior_e_rejeitado_com_400(api, campo, tamanho):
    valor = {"fullName": _nome_com_tamanho(tamanho), "mobile": "9" * tamanho, "bloodGroup": "AB+X"}[campo]
    assert len(valor) == tamanho

    resp = api.cadastrar(novo_candidato(**{campo: valor}))

    assert resp.status_code == 400


@pytest.mark.ct("CT-CRUD-007", "CT-CRUD-002")
@pytest.mark.rf("RF05")
@pytest.mark.bug("BUG-003")
@pytest.mark.xfail(reason="BUG-003: a API aceita cadastro sem campos obrigatórios (validação só no front-end)", strict=True)
@pytest.mark.parametrize("campo", ["fullName", "mobile", "bloodGroup"])
def test_campo_obrigatorio_vazio_e_rejeitado_pela_api(api, campo):
    resp = api.cadastrar(novo_candidato(**{campo: ""}))

    assert resp.status_code == 400
