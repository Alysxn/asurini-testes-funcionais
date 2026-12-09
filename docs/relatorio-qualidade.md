# Relatório de qualidade: React CRUD with ASP.NET Core Web API

**UNIVERSIDADE DO ESTADO DO AMAZONAS — ESCOLA SUPERIOR DE TECNOLOGIA**  
Autores: Alyson Souza Silva e Luiza Marinho Diniz Schirmer (equipe Asurini)  
Relatório de qualidade apresentado como Entrega Única (2+3) da disciplina Tópicos Especiais em Computação II – Verificação, Validação e Testes (ESTCMP069), turma ECP08_T01, 2026/02, da Escola Superior de Tecnologia da Universidade do Estado do Amazonas.  
Professor: Jonathas Silva dos Santos.  
Manaus, 2026

## 1 INTRODUÇÃO

Este relatório apresenta os resultados da Entrega Única (2+3) da disciplina Tópicos Especiais em Computação II – Verificação, Validação e Testes (ESTCMP069), cujo objetivo foi automatizar testes funcionais de interface (UI) e de API para o mesmo sistema que a equipe avaliou manualmente na Entrega 1. O sistema escolhido foi o CRUD de candidatos *React CRUD with ASP.NET Core Web API* (CODAFFECTION, [s.d.]), formado por um front-end em React com Material UI e Redux e por um back-end em ASP.NET Core 3.0 com Entity Framework Core e SQL Server.

O relatório consolida as métricas da execução das suítes, os defeitos encontrados, com severidade e status de correção, e uma análise crítica do que a automação revelou sobre a qualidade do sistema. A seção 2 descreve a metodologia, a seção 3 apresenta os resultados, a seção 4 traz a análise crítica e a seção 5 conclui com recomendações.

## 2 METODOLOGIA

Esta seção descreve o sistema sob teste, as suítes automatizadas, o ambiente da execução e as medidas adotadas para reduzir a fragilidade dos testes.

### 2.1 Sistema sob teste e escopo

O sistema sob teste é o repositório CodAffection/React-CRUD-with-Asp.Net-Core-Web-API (CODAFFECTION, [s.d.]), no commit `c18f295`, que corresponde à versão 1.0.0 testada na Entrega 1. A funcionalidade avaliada é o cadastro de candidatos, com as operações de criação, leitura, atualização e exclusão (CRUD): o front-end usa React, Material UI e Redux, e o back-end usa ASP.NET Core 3.0, EF Core e SQL Server.

### 2.2 Suítes automatizadas

A suíte de interface usa o Playwright para Python (MICROSOFT, [s.d.]) com o padrão Page Object e cobre três fluxos críticos do sistema: cadastro, edição e exclusão de candidatos. Três testes adicionais usam stubs (`page.route`) para simular respostas da API: a listagem a partir de dados simulados e a falha HTTP 500 no cadastro. A suíte de API usa o pytest (PYTEST, [s.d.]) com a biblioteca `requests` e cobre as cinco operações do controlador (GET da lista, GET por id, POST, PUT e DELETE), com verificação de status e de corpo da resposta e com cenários de erro (404, 400 e 415) e de limites dos campos.

Cada teste carrega marcadores que o ligam a um caso manual da Entrega 1 e a um requisito, o que permite gerar a tabela de rastreabilidade (`docs/rastreabilidade.md`). As duas suítes foram executadas com os comandos do README, gerando um JUnit XML por suíte (`evidencias/api/junit.xml` e `evidencias/ui/junit.xml`), e o script `scripts/gerar_metricas.py` consolidou os resultados.

### 2.3 Ambiente da execução

A execução de referência ocorreu em 09/12/2026, com o sistema sob teste no commit `c18f295`, Python 3.13, pytest 9.1.1 e Playwright 1.63.0 (Chromium).

Nesta rodada, o front-end é o build de produção do commit `c18f295` (código original do sistema), servido em `http://localhost:3000`. A API foi substituída por um simulador local que reproduz o `DCandidateController` (rotas, códigos de status, formato de erro do `[ApiController]` e o truncamento das colunas `nvarchar` do SQL Server), porque a máquina que executou esta rodada não tinha Docker nem acesso ao .NET e ao SQL Server. A execução contra o sistema completo (SQL Server + API ASP.NET Core + front-end, via `docker compose`) é feita pelo workflow `.github/workflows/testes.yml`.

### 2.4 Medidas contra a fragilidade dos testes

Nenhum teste usa espera fixa (`sleep`): todas as esperas são condicionais (auto-wait do Playwright, `expect_response`, `expect_console_message`). Os seletores usam atributos que vêm do código (`name`, o id do Material UI derivado do `name`, papéis ARIA e textos), nunca classes geradas no build (`jss123`). Cada teste cria os próprios dados com nome único e apaga o que criou, então a ordem de execução não importa; a suíte foi executada várias vezes seguidas sem alteração de resultado. Para checar se as asserções verificam efeito real e não só o status, sabotamos o simulador da API (PUT que não grava e DELETE que não apaga): 7 testes falharam (5 de API e 2 de UI).

## 3 RESULTADOS

Esta seção apresenta as métricas consolidadas da execução e os defeitos encontrados.

### 3.1 Métricas consolidadas

A Tabela 1 reúne os valores consolidados por `python scripts/gerar_metricas.py` sobre os arquivos JUnit XML das duas suítes.

**Tabela 1 – Resultado consolidado da execução das suítes de API e de UI**

| Suíte | Total | Passou | Falhou | Erro | xfail (defeito conhecido) | Pulado | Tempo (s) |
|---|---|---|---|---|---|---|---|
| API | 23 | 17 | 0 | 0 | 6 | 0 | 0,1 |
| UI | 20 | 17 | 0 | 0 | 3 | 0 | 35,5 |
| **Total** | **43** | **34** | **0** | **0** | **9** | **0** | **35,6** |

Fonte: Elaborado pelos autores (2026), com a saída de `scripts/gerar_metricas.py` sobre os arquivos JUnit XML de 09/12/2026.

A conformidade (passou ÷ executados) foi de **79,1%** (34 de 43). Não houve falha nem erro inesperado. Os 9 *xfail* são testes que descrevem o comportamento correto e falham por defeitos registrados na seção 3.2: BUG-002 (3 testes), BUG-003 (3), BUG-004 (1), BUG-005 (1) e BUG-006 (1). O BUG-001 é reproduzido por um teste que passa (a tela não pode fingir sucesso quando a API responde 500).

A Tabela 2 reúne as métricas de cobertura funcional, que não dependem do resultado da execução.

**Tabela 2 – Métricas de cobertura funcional**

| Métrica | Valor |
|---|---|
| Casos manuais da Entrega 1 cobertos por testes automatizados | 18 de 18 (100%), ver `docs/rastreabilidade.md` |
| Operações da API cobertas | 5 de 5 (GET lista, GET por id, POST, PUT, DELETE) |
| Fluxos críticos de UI cobertos | 3 (cadastro, edição, exclusão) + listagem com API simulada |
| Funções de teste com cenário negativo (erro, entrada inválida, cancelamento) | API: 8 de 15 · UI: 9 de 16 |
| Defeitos registrados | 6 (1 da Entrega 1 + 5 novos) |
| Defeitos abertos | 5 |

Fonte: Elaborado pelos autores (2026), a partir de `docs/rastreabilidade.md` e dos arquivos de teste.

### 3.2 Defeitos encontrados

Os defeitos novos ficaram fixados em testes: cada teste marcado com `xfail(strict=True)` descreve o comportamento correto e falha hoje por causa do defeito. Se o defeito for corrigido, o teste passa a dar *XPASS* e a suíte falha, avisando para remover a marcação. O defeito não some do radar em silêncio. O Quadro 1 resume os seis defeitos registrados.

**Quadro 1 – Defeitos registrados, com severidade, status e evidência automatizada**

| ID | Título | Severidade | Prioridade | Componente | Status | Evidência automatizada |
|---|---|---|---|---|---|---|
| BUG-001 | Cadastro falha com HTTP 500 quando o SQL Server configurado não é encontrado | Alta | Alta | Ambiente / configuração | Contornado (ambiente) | `test_ui_stubs.py::test_falha_500_no_cadastro_nao_exibe_sucesso_nem_insere_linha` |
| BUG-002 | API devolve 500 em vez de 400 para valores maiores que a coluna do banco | Média | Média | Back-end (Model e Controller) | Aberto | `test_api_limites.py::test_valor_acima_do_limite_superior_e_rejeitado_com_400` (3 variações) |
| BUG-003 | API aceita cadastro com campos obrigatórios vazios (validação só no front-end) | Média | Alta | Back-end (Model) | Aberto | `test_api_limites.py::test_campo_obrigatorio_vazio_e_rejeitado_pela_api` (3 variações) |
| BUG-004 | Campo *Age* aceita texto; o envio falha com 400 e a tela não avisa nada | Média | Média | Front-end (formulário) | Aberto | `test_ui_cadastro.py::test_cadastro_com_idade_nao_numerica_exibe_validacao` |
| BUG-005 | Erros da API não são mostrados ao usuário (só `console.log`) | Média | Alta | Front-end (actions Redux) | Aberto | `test_ui_stubs.py::test_falha_500_no_cadastro_informa_erro_ao_usuario` |
| BUG-006 | Botões Editar/Excluir só respondem ao clique no ícone e não têm nome acessível | Baixa | Baixa | Front-end (tabela) | Aberto | `test_ui_edicao.py::test_clicar_na_borda_do_botao_editar_tambem_abre_edicao` |

Fonte: Elaborado pelos autores (2026).

#### 3.2.1 BUG-001 – HTTP 500 no cadastro (registrado na Entrega 1)

**Causa provável.** O relatório da Entrega 1 deixou a causa raiz pendente de investigação. O `appsettings.json` do sistema usa `Server =(local)\sqlexpress; Trusted_Connection=True`, que só funciona numa máquina Windows com a instância SQL Express instalada. Sem ela, o EF Core falha com `SqlException` (*error 26 — Error Locating Server/Instance Specified*, o mesmo erro visto nos logs da Entrega 1) e a API responde 500. A leitura da configuração é consistente com a evidência, mas a causa só foi tratada, não confirmada na máquina original.

**Tratamento.** O `docker-compose.yml` provisiona o SQL Server 2019 e injeta a string de conexão por variável de ambiente (`ConnectionStrings__DevConnection`), sem alterar o código do sistema. Com isso, os 12 casos que estavam bloqueados na Entrega 1 passaram a ser executáveis.

**Comportamento residual.** Quando o 500 acontece, a tela não informa o usuário. Isso foi registrado separadamente como BUG-005. O cenário continua reproduzido de forma determinística por stub.

#### 3.2.2 BUG-002 – 500 para valores acima do limite

**Passos.** `POST /api/dcandidate` com `fullName` de 101 caracteres (ou `mobile` com 17, ou `bloodGroup` com 4).

**Esperado e obtido.** Esperava-se 400 com mensagem de validação; obteve-se 500 (`DbUpdateException` por *String or binary data would be truncated*).

**Origem.** O modelo só declara o tipo das colunas (`[Column(TypeName="nvarchar(100)")]` etc.), sem `[StringLength]`; nada valida o tamanho antes de chegar ao SQL Server.

**Correção sugerida.** Anotar o modelo com `[StringLength(100)]`, `[StringLength(16)]` e `[StringLength(3)]`. Com `[ApiController]`, a API passa a responder 400 automaticamente.

#### 3.2.3 BUG-003 – campos obrigatórios aceitos vazios pela API

**Passos.** `POST /api/dcandidate` com `fullName`, `mobile` ou `bloodGroup` vazio. **Obtido.** 201, registro gravado.

**Impacto.** Qualquer cliente que não seja o front-end (Postman, outro aplicativo) grava dados inválidos. A regra RF05 só existe no navegador.

**Correção sugerida.** Usar `[Required]` nos três campos (mesma regra do `validate()` do formulário).

#### 3.2.4 BUG-004 – idade não numérica

**Passos.** Preencher *Age* com `abc` e os demais campos com dados válidos; clicar em SUBMIT.

**Obtido.** O formulário não valida o campo. O `formateData` das actions aplica `parseInt("abc")`, que vira `NaN` e é serializado como `null`; a API responde 400 e nada aparece para o usuário. Valores como `12abc` são gravados silenciosamente como 12.

**Correção sugerida.** Validar *Age* como inteiro não negativo no `validate()` e usar `type="number"` no campo.

#### 3.2.5 BUG-005 – falhas silenciosas

**Passos.** Qualquer resposta de erro da API (simulada com stub 500 no teste).

**Obtido.** O `.catch(err => console.log(err))` das actions engole o erro. Não há toast de erro nem mensagem. Os dados ficam no formulário, mas o usuário não sabe se salvou.

**Correção sugerida.** Chamar `addToast(..., { appearance: 'error' })` num callback de erro, como já é feito para o sucesso.

#### 3.2.6 BUG-006 – botões de ação da tabela

**Obtido.** O `onClick` está no `<EditIcon />` e no `<DeleteIcon />`, não no `<Button>`. Clicar na área do botão fora do ícone não faz nada. Verificado no navegador: com o botão focado, Enter e Espaço não abrem a edição, e só o clique no ícone funciona. Os botões não têm `aria-label`, então leitores de tela os anunciam apenas como “botão”.

**Correção sugerida.** Mover o `onClick` para o `<Button>` e adicionar `aria-label="Editar"` e `aria-label="Excluir"`.

## 4 ANÁLISE CRÍTICA

Esta seção discute o que os resultados revelam sobre a qualidade do sistema e sobre a própria suíte de testes.

### 4.1 O que a automação mudou em relação à Entrega 1

Na Entrega 1, 12 dos 18 casos ficaram bloqueados pela indisponibilidade do banco; dos demais, 1 foi reprovado (o próprio BUG-001) e 5 foram aprovados, todos de forma manual. Com o ambiente reproduzível (Docker Compose) e a suíte executada a cada push pelo CI, os 18 casos passam a ser verificados automaticamente, nas duas camadas: pela API (contrato HTTP, status, corpo) e pela interface (o que o usuário vê).

### 4.2 O principal risco do sistema está na validação

Toda a regra de entrada (RF05) vive numa função `validate()` do front-end. O back-end não valida nada: aceita registros vazios (BUG-003) e responde 500 quando um texto passa do tamanho da coluna (BUG-002). Os testes de UI de validação passam, mas isso dá uma falsa sensação de segurança: os testes de API mostram que a regra pode ser contornada por qualquer cliente HTTP. Testar só pela interface teria escondido esses dois defeitos.

### 4.3 Tratamento de erro é o segundo ponto fraco

Os BUG-001, 004 e 005 têm a mesma raiz: o front-end trata erro com `console.log`. Foi isso que tornou o BUG-001 difícil de diagnosticar na Entrega 1 (a tela simplesmente não fazia nada). O uso de stubs (`page.route`) permitiu reproduzir esse cenário de forma determinística, sem precisar derrubar o banco.

### 4.4 Limitações

A rodada de referência usou um simulador no lugar da API ASP.NET Core. Os defeitos BUG-002 e BUG-003 derivam da leitura do código (modelo sem `[Required]` nem `[StringLength]`, colunas `nvarchar` de tamanho fixo) e do comportamento conhecido do SQL Server; a confirmação definitiva contra a API real depende da execução do CI com o sistema completo. A suíte roda só no Chromium: Firefox e WebKit funcionariam com `--browser firefox`, mas não fazem parte do CI. Não há testes de desempenho, de segurança (por exemplo, injeção nos campos de texto) nem de concorrência (dois usuários editando o mesmo registro; o `PUT` sobrescreve sem controle de versão). O sistema usa .NET Core 3.0, fora de suporte desde 2020, e o ambiente depende de as imagens antigas continuarem disponíveis no registro da Microsoft.

## 5 CONCLUSÃO

A automação cobriu os 18 casos manuais da Entrega 1 com 43 execuções de teste (23 de API e 20 de UI), das quais 34 passaram e 9 ficaram fixadas como defeitos conhecidos (*xfail*), sem falha nem erro inesperado. Foram registrados seis defeitos, cinco deles novos e ainda abertos; os mais relevantes são a ausência de validação no back-end (BUG-002 e BUG-003) e o tratamento silencioso de erro no front-end (BUG-005). Como a rodada de referência usou um simulador no lugar da API real, o resultado definitivo contra o sistema completo depende da execução do CI (seção 4.4).

Recomenda-se, em ordem de prioridade:

- a) incluir as anotações `[Required]` e `[StringLength]` no modelo, o que resolve BUG-002 e BUG-003 com poucas linhas;
- b) exibir um toast de erro nas actions, o que resolve BUG-005 e a parte visível do BUG-004;
- c) validar *Age* como valor numérico;
- d) ajustar a acessibilidade dos botões da tabela.

## REFERÊNCIAS

CODAFFECTION. **React-CRUD-with-Asp.Net-Core-Web-API**. [*S. l.*]: GitHub, [s.d.]. Disponível em: https://github.com/CodAffection/React-CRUD-with-Asp.Net-Core-Web-API. Acesso em: 9 dez. 2026.

MICROSOFT. **Playwright for Python**. [*S. l.*]: Microsoft, [s.d.]. Disponível em: https://playwright.dev/python/. Acesso em: 9 dez. 2026.

PYTEST. **pytest documentation**. [*S. l.*]: pytest-dev, [s.d.]. Disponível em: https://docs.pytest.org/. Acesso em: 9 dez. 2026.
