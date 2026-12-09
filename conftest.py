"""Configuração comum às suítes de API e UI."""
import os

import pytest

from support.api_client import CandidatoApi

API_URL_PADRAO = "http://localhost:60671/api/dcandidate"


def pytest_addoption(parser):
    parser.addoption(
        "--api-url",
        default=os.environ.get("API_URL", API_URL_PADRAO),
        help="URL do recurso DCandidate (padrão: env API_URL ou %s)" % API_URL_PADRAO,
    )


def pytest_collection_modifyitems(items):
    """Copia os marcadores de rastreabilidade para o relatório HTML e o JUnit XML."""
    for item in items:
        cts = [ct for m in item.iter_markers("ct") for ct in m.args]
        rfs = [rf for m in item.iter_markers("rf") for rf in m.args]
        bugs = [b for m in item.iter_markers("bug") for b in m.args]
        if cts:
            item.user_properties.append(("casos_manuais", ", ".join(cts)))
        if rfs:
            item.user_properties.append(("requisitos", ", ".join(rfs)))
        if bugs:
            item.user_properties.append(("defeito", ", ".join(bugs)))


# Colunas extras no relatório do pytest-html --------------------------------
def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Casos manuais (Entrega 1)</th>")
    cells.insert(3, "<th>Requisito</th>")
    cells.insert(4, "<th>Defeito</th>")


def pytest_html_results_table_row(report, cells):
    props = dict(getattr(report, "user_properties", []))
    cells.insert(2, f"<td>{props.get('casos_manuais', '')}</td>")
    cells.insert(3, f"<td>{props.get('requisitos', '')}</td>")
    cells.insert(4, f"<td>{props.get('defeito', '')}</td>")


def pytest_html_report_title(report):
    report.title = "Asurini — Testes funcionais automatizados (React CRUD + ASP.NET Core Web API)"


# Fixtures ------------------------------------------------------------------
@pytest.fixture(scope="session")
def api_url(pytestconfig) -> str:
    return pytestconfig.getoption("--api-url")


@pytest.fixture
def api(api_url):
    """Cliente da API com limpeza automática de tudo que o teste criou."""
    cliente = CandidatoApi(api_url)
    yield cliente
    cliente.limpar()
