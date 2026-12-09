# Evidências de execução

Relatórios gerados pelas próprias ferramentas (pytest, pytest-html, pytest-playwright) na rodada de 01/12/2026, com o resultado de cada teste.

| Arquivo | Conteúdo |
|---|---|
| `api/relatorio.html` | Relatório HTML da suíte de API: resultado de cada teste, com colunas de caso manual, requisito e defeito |
| `api/junit.xml` | Mesmo resultado em JUnit XML |
| `api/console.log` | Saída do `pytest -v` da suíte de API |
| `ui/relatorio.html` | Relatório HTML da suíte de UI, com **print do estado final da tela em cada teste** (clique na linha para abrir) |
| `ui/junit.xml` | Mesmo resultado em JUnit XML |
| `ui/console.log` | Saída do `pytest -v` da suíte de UI |
| `metricas.md` | Tabela consolidada, saída de `python scripts/gerar_metricas.py` sobre os dois `junit.xml` |

## Como ler

- No JUnit XML, o pytest registra os testes `xfail` (defeito conhecido) como `skipped`. O `gerar_metricas.py` os separa pelo tipo `pytest.xfail`, por isso `skipped="6"` no XML da API corresponde a 6 *xfail* e 0 pulados na tabela.
- Resultado desta rodada: **34 passaram, 9 xfail, 0 falhas e 0 erros** (API: 17 + 6; UI: 17 + 3). Cada *xfail* é um defeito documentado em [`docs/relatorio-qualidade.md`](../docs/relatorio-qualidade.md).

## Ambiente desta rodada

- **Front-end:** build de produção do commit `c18f295` do sistema (código original), em `http://localhost:3000`.
- **API:** simulador local que reproduz o `DCandidateController` (rotas, status, formato de erro e truncamento de colunas do SQL Server). A máquina da rodada não tinha Docker nem acesso ao .NET e ao SQL Server, então a API ASP.NET Core real não foi executada nela.
- **Ferramentas:** Python 3.13, pytest 9.1.1, Playwright 1.63.0 (Chromium), instaladas num ambiente virtual novo com `pip install -r requirements.txt`.

A execução contra o sistema completo (SQL Server + API ASP.NET Core + front-end) é feita pelo workflow `.github/workflows/testes.yml` a cada push. Os relatórios dessa execução ficam no artefato **evidencias-execucao** da página da execução no GitHub Actions e têm os mesmos nomes de arquivo desta pasta.

## Como gerar de novo

Siga o README principal (seções 1 e 2). Os mesmos relatórios saem em `reports/`; para atualizar esta pasta, copie `reports/api/` e `reports/ui/` para cá.
