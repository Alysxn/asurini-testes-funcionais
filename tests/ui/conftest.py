"""Fixtures da suíte de UI (Playwright + pytest-playwright)."""
import base64

import pytest
from playwright.sync_api import expect

from tests.ui.pages.candidatos_page import CandidatosPage

# Esperas sempre condicionais (auto-wait do Playwright); só o teto é ajustado para máquinas lentas/CI.
expect.set_options(timeout=10_000)


@pytest.fixture
def tela(page) -> CandidatosPage:
    page.set_default_timeout(10_000)
    return CandidatosPage(page)


@pytest.fixture
def requisicoes(page):
    """Registra método + URL de todas as chamadas à API feitas pelo navegador durante o teste."""
    capturadas = []
    page.on("request", lambda r: capturadas.append((r.method, r.url)) if "/api/dcandidate" in r.url.lower() else None)
    return capturadas


def escritas(requisicoes):
    return [r for r in requisicoes if r[0] in ("POST", "PUT", "DELETE")]


# Evidência: anexa ao relatório HTML um print do estado final de cada teste de UI ----------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return
    page = item.funcargs.get("page")
    if page is None:
        return
    try:
        png = page.screenshot(full_page=True)
    except Exception:  # página já fechada
        return
    pytest_html = item.config.pluginmanager.getplugin("html")
    if pytest_html is None:
        return
    extras = getattr(report, "extras", [])
    extras.append(pytest_html.extras.image(base64.b64encode(png).decode(), "Estado final da tela"))
    report.extras = extras
