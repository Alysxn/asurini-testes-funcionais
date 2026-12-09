"""Gera docs/rastreabilidade.md a partir dos marcadores @pytest.mark.ct / rf / bug dos próprios testes.

Assim a tabela nunca diverge do código. Uso (na raiz do repositório):
    python scripts/gerar_rastreabilidade.py
Não executa testes nem precisa do sistema no ar (só coleta).
"""
import sys
from collections import defaultdict
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "docs" / "rastreabilidade.md"

# Casos manuais da Entrega 1 (Asurini_Matriz de rastreabilidade requisito.xlsx + documentos CT01..CT18)
CASOS = {
    "CT-CRUD-001": ("Cadastro válido", "Particionamento de Equivalência", "RF01"),
    "CT-CRUD-002": ("Campo obrigatório vazio", "Particionamento de Equivalência", "RF05"),
    "CT-CRUD-003": ("Formato inválido", "Particionamento de Equivalência", "RF05"),
    "CT-CRUD-004": ("Atualização válida", "Particionamento de Equivalência", "RF03"),
    "CT-CRUD-005": ("Registro inexistente", "Particionamento de Equivalência", "RF07"),
    "CT-CRUD-006": ("Limite inferior", "Análise de Valor Limite", "RF05"),
    "CT-CRUD-007": ("Abaixo do limite", "Análise de Valor Limite", "RF05"),
    "CT-CRUD-008": ("Limite superior", "Análise de Valor Limite", "RF05"),
    "CT-CRUD-009": ("Acima do limite", "Análise de Valor Limite", "RF05"),
    "CT-CRUD-010": ("Vazio/menor entrada", "Análise de Valor Limite", "RF05"),
    "CT-CRUD-011": ("Decisão cadastro válido", "Tabela de Decisão", "RF01 / RF05"),
    "CT-CRUD-012": ("Decisão cadastro inválido", "Tabela de Decisão", "RF05"),
    "CT-CRUD-013": ("Decisão atualização válida", "Tabela de Decisão", "RF03 / RF05"),
    "CT-CRUD-014": ("Decisão atualização inválida", "Tabela de Decisão", "RF03 / RF05"),
    "CT-CRUD-015": ("Novo → Persistido", "Transição de Estados", "RF01"),
    "CT-CRUD-016": ("Persistido → Em edição", "Transição de Estados", "RF03"),
    "CT-CRUD-017": ("Edição → Atualizado", "Transição de Estados", "RF03"),
    "CT-CRUD-018": ("Persistido → Excluído", "Transição de Estados", "RF04"),
}

REQUISITOS = {
    "RF01": "Cadastrar registro",
    "RF02": "Listar/consultar registros",
    "RF03": "Editar registro",
    "RF04": "Excluir registro",
    "RF05": "Validar dados do formulário",
    "RF07": "Operações CRUD da API",
}


class Coletor:
    def __init__(self):
        self.itens = []

    def pytest_collection_modifyitems(self, items):
        for item in items:
            nome = item.originalname if hasattr(item, "originalname") else item.name
            params = ""
            if hasattr(item, "callspec"):
                params = ", ".join(str(v) for k, v in item.callspec.params.items() if k != "browser_name")
            self.itens.append({
                "arquivo": item.path.relative_to(RAIZ).as_posix(),
                "teste": nome,
                "params": params,
                "cts": [a for m in item.iter_markers("ct") for a in m.args],
                "rfs": [a for m in item.iter_markers("rf") for a in m.args],
                "bugs": [a for m in item.iter_markers("bug") for a in m.args],
                "xfail": any(True for _ in item.iter_markers("xfail")),
                "stub": any(True for _ in item.iter_markers("stub")),
            })


def agrupar(itens):
    """Junta as variações parametrizadas de um mesmo teste numa linha."""
    grupos = {}
    for it in itens:
        chave = (it["arquivo"], it["teste"])
        g = grupos.setdefault(chave, {**it, "variacoes": []})
        if it["params"]:
            g["variacoes"].append(it["params"])
    return list(grupos.values())


def main() -> int:
    coletor = Coletor()
    codigo = pytest.main(["--collect-only", "-q", "-p", "no:cacheprovider", str(RAIZ / "tests")], plugins=[coletor])
    if codigo != 0:
        print("Falha na coleta dos testes.", file=sys.stderr)
        return 1
    testes = agrupar(coletor.itens)

    ln = ["# Rastreabilidade — testes automatizados × casos manuais (Entrega 1) × requisitos", "",
          "> Arquivo gerado por `python scripts/gerar_rastreabilidade.py` a partir dos marcadores "
          "`@pytest.mark.ct`, `@pytest.mark.rf` e `@pytest.mark.bug` de cada teste. Não edite à mão.", "",
          "Legenda da coluna *Situação*: **Passa** = comportamento conforme o esperado; "
          "**xfail (BUG-xxx)** = o teste descreve o comportamento correto e falha hoje por causa do defeito indicado "
          "(ver `docs/relatorio-qualidade.md`); **stub** = API simulada com `page.route` (sem back-end).", ""]

    for suite, prefixo in (("Suíte de API (pytest + requests)", "tests/api/"),
                           ("Suíte de UI (Playwright + pytest-playwright)", "tests/ui/")):
        ln += [f"## 1.{1 if 'API' in suite else 2} {suite}", "",
               "| # | Teste automatizado | Variações | Caso(s) manual(is) | Requisito(s) | Situação |",
               "|---|---|---|---|---|---|"]
        n = 0
        for t in testes:
            if not t["arquivo"].startswith(prefixo):
                continue
            n += 1
            situacao = f"xfail ({', '.join(t['bugs'])})" if t["xfail"] else "Passa"
            if t["stub"]:
                situacao += " · stub"
            var = "; ".join(t["variacoes"]) if t["variacoes"] else "—"
            ln.append(f"| {n} | `{t['arquivo'].split('/')[-1]}::{t['teste']}` | {var} | "
                      f"{', '.join(t['cts']) or 'novo'} | {', '.join(t['rfs'])} | {situacao} |")
        ln.append("")

    ln += ["## 2. Cobertura reversa — cada caso manual e os testes que o implementam", "",
           "| Caso manual | Título (Entrega 1) | Técnica | Requisito | Testes de API | Testes de UI |",
           "|---|---|---|---|---|---|"]
    por_ct = defaultdict(lambda: {"api": [], "ui": []})
    for t in testes:
        lado = "api" if t["arquivo"].startswith("tests/api/") else "ui"
        for ct in t["cts"]:
            por_ct[ct][lado].append(f"`{t['teste']}`")
    sem_cobertura = []
    for ct, (titulo, tecnica, rf) in CASOS.items():
        api, ui = por_ct[ct]["api"], por_ct[ct]["ui"]
        if not api and not ui:
            sem_cobertura.append(ct)
        ln.append(f"| {ct} | {titulo} | {tecnica} | {rf} | {'<br>'.join(api) or '—'} | {'<br>'.join(ui) or '—'} |")
    ln += ["", f"Casos manuais cobertos: **{len(CASOS) - len(sem_cobertura)}/{len(CASOS)}**"
           + (f" (sem cobertura: {', '.join(sem_cobertura)})" if sem_cobertura else "") + ".", ""]

    ln += ["## 3. Requisitos", "", "| Requisito | Descrição | Nº de testes automatizados |", "|---|---|---|"]
    for rf, desc in REQUISITOS.items():
        qtd = sum(1 for t in testes if rf in t["rfs"])
        ln.append(f"| {rf} | {desc} | {qtd} |")
    ln += ["", "RF02 não aparece em nenhum caso manual da Entrega 1; a descrição acima foi atribuída pela equipe "
           "para os testes de listagem/consulta. RF06 não é usado.", ""]

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text("\n".join(ln), encoding="utf-8")
    print(f"Gerado {SAIDA.relative_to(RAIZ)} ({len(testes)} testes, {len(coletor.itens)} variações)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
