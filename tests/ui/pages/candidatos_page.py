"""Page Object da tela única do SUT (formulário de cadastro/edição + tabela de candidatos).

Seletores escolhidos por estabilidade:
- campos de texto: atributo name (vem do código, não muda com estilo);
- select de tipo sanguíneo: id gerado pelo Material UI a partir do name (mui-component-select-bloodGroup)
  e opções pelo papel ARIA "option";
- botões: texto visível (Submit/Reset);
- linhas da tabela: filtradas pelo nome único gerado em cada teste.
Classes "jss###" (geradas em build) nunca são usadas.
"""
from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from support.dados import TIPOS_SANGUINEOS

MSG_OBRIGATORIO = "This field is required."
MSG_EMAIL_INVALIDO = "Email is not valid."
MSG_SUCESSO = "Submitted successfully"
MSG_EXCLUIDO = "Deleted successfully"
MSG_CONFIRMA_EXCLUSAO = "Are you sure to delete this record?"


class CandidatosPage:
    CAMPOS_TEXTO = ("fullName", "email", "mobile", "age", "address")

    def __init__(self, page: Page):
        self.page = page
        self.form = page.locator("form")
        self.tabela = page.locator("table tbody")
        self.botao_submit = page.get_by_role("button", name="Submit")
        self.botao_reset = page.get_by_role("button", name="Reset")

    # navegação -----------------------------------------------------------
    def abrir(self) -> "CandidatosPage":
        with self.page.expect_response(lambda r: "/api/dcandidate" in r.url.lower() and r.request.method == "GET"):
            self.page.goto("/")
        expect(self.campo("fullName")).to_be_visible()
        return self

    # formulário ----------------------------------------------------------
    def campo(self, nome: str) -> Locator:
        return self.form.locator(f"input[name='{nome}']")

    def controle(self, nome: str) -> Locator:
        """FormControl do Material UI que envolve o campo (contém rótulo e mensagem de ajuda)."""
        return self.form.locator(".MuiFormControl-root", has=self.page.locator(f"input[name='{nome}']"))

    def mensagem_do_campo(self, nome: str) -> Locator:
        return self.controle(nome).locator(".MuiFormHelperText-root")

    def preencher(self, dados: dict) -> None:
        for nome in self.CAMPOS_TEXTO:
            if nome in dados:
                self.campo(nome).fill(str(dados[nome]))
        if dados.get("bloodGroup"):
            self.selecionar_tipo_sanguineo(dados["bloodGroup"])

    def selecionar_tipo_sanguineo(self, valor: str) -> None:
        self.page.locator("#mui-component-select-bloodGroup").click()
        self.page.get_by_role("option", name=TIPOS_SANGUINEOS[valor], exact=True).click()
        expect(self.campo("bloodGroup")).to_have_value(valor)

    def enviar(self) -> None:
        self.botao_submit.click()

    # tabela --------------------------------------------------------------
    def linha(self, nome: str) -> Locator:
        return self.tabela.locator("tr", has=self.page.get_by_role("cell", name=nome, exact=True))

    def celulas(self, nome: str) -> Locator:
        return self.linha(nome).locator("td")

    def editar(self, nome: str) -> None:
        # O onClick do SUT está no ícone (svg), não no <button>; por isso o clique vai no ícone.
        self.linha(nome).locator("button").nth(0).locator("svg").click()

    def excluir(self, nome: str) -> None:
        self.linha(nome).locator("button").nth(1).locator("svg").click()

    # feedback ------------------------------------------------------------
    def toast(self, texto: str) -> Locator:
        return self.page.get_by_text(texto, exact=True)
