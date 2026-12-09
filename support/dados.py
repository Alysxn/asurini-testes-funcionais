"""Fábrica de dados de teste. Cada chamada gera valores únicos para que os testes não dependam uns dos outros."""
import uuid

# Limites extraídos do código do SUT (Models/DCandidate.cs -> colunas nvarchar no SQL Server)
LIMITE_FULL_NAME = 100
LIMITE_MOBILE = 16
LIMITE_EMAIL = 100
LIMITE_BLOOD_GROUP = 3
LIMITE_ADDRESS = 100

# Valores do <Select> de tipo sanguíneo no front-end: valor enviado -> texto exibido
TIPOS_SANGUINEOS = {
    "A+": "A +ve", "A-": "A -ve", "B+": "B +ve", "B-": "B -ve",
    "AB+": "AB +ve", "AB-": "AB -ve", "O+": "O +ve", "O-": "O -ve",
}


def sufixo() -> str:
    return uuid.uuid4().hex[:8]


def novo_candidato(**sobrescritas) -> dict:
    s = sufixo()
    dados = {
        "fullName": f"Asurini Teste {s}",
        "mobile": "92 99999-0000",
        "email": f"teste.{s}@asurini.test",
        "age": 21,
        "bloodGroup": "A+",
        "address": "Rua 1, 1",
    }
    dados.update(sobrescritas)
    return dados
