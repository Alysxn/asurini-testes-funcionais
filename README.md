# Asurini — Testes funcionais automatizados

![Testes funcionais](https://github.com/<OWNER>/<REPO>/actions/workflows/testes.yml/badge.svg)

Entrega Única (2+3) da disciplina **Tópicos Especiais em Computação II — Verificação, Validação e Testes (ESTCMP069)** (UEA/EST, 2026/02,
Prof. Jonathas Silva dos Santos). Equipe **Asurini**: Alyson Souza Silva e Luiza Marinho Diniz Schirmer.

Suítes de testes funcionais automatizados, de interface e de API, para o mesmo sistema da Entrega 1:

| | |
|---|---|
| **Sistema sob teste** | [React CRUD with ASP.NET Core Web API](https://github.com/CodAffection/React-CRUD-with-Asp.Net-Core-Web-API), commit `c18f295` (v1.0.0) — cadastro de candidatos |
| **Stack do sistema** | React 16 + Material UI + Redux · ASP.NET Core 3.0 Web API + EF Core · SQL Server |
| **Testes de UI** | Playwright (Python) + pytest-playwright — 3 fluxos críticos: cadastro, edição, exclusão |
| **Testes de API** | pytest + requests — 5 operações: `GET /api/dcandidate`, `GET /{id}`, `POST`, `PUT /{id}`, `DELETE /{id}` |
| **Rastreabilidade** | [`docs/rastreabilidade.md`](docs/rastreabilidade.md) — cada teste → caso manual CT-CRUD-001…018 → requisito |
| **Evidência** | [`evidencias/`](evidencias/) — relatórios HTML, JUnit XML e métricas consolidadas das duas suítes |

## Estrutura

```
.
├── docker-compose.yml          # sobe o sistema: SQL Server + API + front-end (sem alterar o código dele)
├── sut/                        # Dockerfiles do sistema (clonado no commit fixado) e script do banco
├── tests/
│   ├── api/                    # suíte de API
│   │   ├── test_api_crud.py        # 5 operações, caminho feliz
│   │   ├── test_api_erros.py       # 404, 400, 415
│   │   └── test_api_limites.py     # análise de valor limite e validação no servidor
│   └── ui/                     # suíte de UI
│       ├── pages/candidatos_page.py  # Page Object da tela
│       ├── test_ui_cadastro.py       # fluxo 1: cadastro
│       ├── test_ui_edicao.py         # fluxo 2: edição
│       ├── test_ui_exclusao.py       # fluxo 3: exclusão
│       └── test_ui_stubs.py          # API simulada (mocks/stubs)
├── support/                    # cliente da API e fábrica de dados de teste
├── scripts/                    # espera do sistema, métricas, geração da rastreabilidade
├── docs/                       # rastreabilidade e relatório de qualidade
├── evidencias/                 # relatórios HTML e JUnit XML, métricas consolidadas
└── .github/workflows/testes.yml  # pipeline de CI
```

## Pré-requisitos

- **Git**
- **Docker Desktop** (Windows/macOS) ou Docker Engine com Compose v2 (Linux), com pelo menos 4 GB de RAM livres para o SQL Server
- **Python 3.10 ou superior**
- Portas livres: **3000** (front-end), **60671** (API) e **14333** (SQL Server)

Não é preciso instalar .NET, Node.js nem SQL Server na máquina: tudo roda em containers.

## Instalação

```bash
git clone https://github.com/<OWNER>/<REPO>.git
cd <REPO>

python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# Linux/macOS:           source .venv/bin/activate

pip install -r requirements.txt
python -m playwright install chromium
```

## 1. Subir o sistema sob teste

```bash
docker compose up -d --build
python scripts/wait_for_sut.py
```

O primeiro `up` demora alguns minutos (baixa as imagens e compila API e front-end). O compose:

1. sobe o SQL Server 2019 e espera ele ficar saudável;
2. cria o banco `DonationDB` e a tabela `DCandidates` (`sut/db/init.sql`, equivalente à migration do projeto);
3. compila e sobe a API em `http://localhost:60671` com a string de conexão apontando para o container do banco;
4. compila e serve o front-end em `http://localhost:3000`.

O código do sistema não é alterado: a API escuta na porta que o front-end já usa (`src/actions/api.js`) e o
front-end fica na única origem liberada no CORS da API (`Startup.cs`). `wait_for_sut.py` termina com
`[ok]` para API e UI quando os dois estão respondendo.

## 2. Executar as suítes

**Suíte de API**

```bash
pytest tests/api -v --html=reports/api/relatorio.html --self-contained-html --junitxml=reports/api/junit.xml
```

**Suíte de UI**

```bash
pytest tests/ui -v --browser chromium --screenshot only-on-failure --tracing retain-on-failure --output reports/ui/artefatos --html=reports/ui/relatorio.html --self-contained-html --junitxml=reports/ui/junit.xml
```

**As duas de uma vez (sem relatórios):** `pytest`

Dicas: `--headed --slowmo 500` mostra o navegador executando os testes de UI; `pytest -k edicao` roda só os testes
cujo nome contém "edicao".

**Resultado esperado:** as duas suítes terminam com código 0: API `17 passed, 6 xfailed` e UI `17 passed, 3 xfailed` (43 testes, nenhum com falha ou erro).
Cada `xfailed` é um defeito conhecido do sistema, documentado no [relatório de qualidade](docs/relatorio-qualidade.md):
o teste descreve o comportamento correto e falha hoje por causa do defeito (veja a seção *Decisões* abaixo).

**Métricas consolidadas:** `python scripts/gerar_metricas.py` (lê os dois `junit.xml`).

## 3. Encerrar

```bash
docker compose down -v
```

## Onde ficam os resultados

| Caminho | O que é |
|---|---|
| `reports/api/relatorio.html` | Resultado de cada teste de API, com colunas de caso manual, requisito e defeito |
| `reports/ui/relatorio.html` | Resultado de cada teste de UI, com print do estado final da tela anexado a cada teste |
| `reports/*/junit.xml` | Mesmos resultados em JUnit XML |
| `reports/ui/artefatos/` | Prints e traces do Playwright dos testes que falharem (`playwright show-trace <arquivo>.zip`) |
| `evidencias/` | Cópia versionada dos relatórios (HTML, JUnit XML, métricas); o ambiente de cada rodada está descrito em `evidencias/README.md` |

## Alternativa sem Docker

Se a equipe já tiver o sistema rodando como na Entrega 1 (SQL Server local + `dotnet run` + `npm start`):

1. Suba a API na porta que o front-end espera: `dotnet run --urls http://localhost:60671` (pasta `WebAPI/WebAPI`).
2. Suba o front-end: `npm start` (pasta `react-app`, abre em `http://localhost:3000`).
3. Rode as suítes com os mesmos comandos acima.

Se a API estiver em outra porta, informe a URL: `pytest tests/api --api-url http://localhost:5000/api/dcandidate`
(ou variável de ambiente `API_URL`). Para a UI, `--base-url` muda o endereço do front-end.

## Decisões de qualidade

- **Independência:** cada teste cria os próprios dados (nomes com sufixo aleatório) e remove o que criou no teardown.
  A ordem de execução não importa e a suíte pode rodar repetidas vezes sobre o mesmo banco.
- **Sem esperas fixas:** nenhum `sleep`. As esperas são condicionais: auto-wait do Playwright, `expect(...)`,
  `expect_response` (aguarda a resposta HTTP do fluxo) e `expect_console_message`. O teto padrão é 10 s.
- **Seletores estáveis:** atributo `name` dos campos, id do Material UI derivado do `name`, papéis ARIA e textos visíveis.
  Classes geradas no build (`jss123`) nunca são usadas. Os seletores estão concentrados no Page Object.
- **Asserções no efeito, não só na tela:** os testes de UI conferem também o estado no back-end pela API
  (registro persistido, alterado, removido). Os testes de API conferem status, cabeçalhos e corpo.
- **Cenários negativos:** campos obrigatórios vazios, e-mail e idade em formato inválido, registro inexistente,
  id não numérico, corpo vazio, content-type não suportado, valores acima do limite, exclusão cancelada, falha 500 da API.
- **Defeitos fixados em testes (`xfail(strict=True)`):** quando o sistema não se comporta como deveria, o teste descreve
  o comportamento correto, é marcado com o defeito (`@pytest.mark.bug("BUG-00x")`) e aparece como `xfailed`.
  Com `strict=True`, se o defeito for corrigido o teste vira *XPASS* e a suíte falha, lembrando de atualizar a marcação.

## Extras

| Item extra | Bônus | Onde está |
|---|---|---|
| **Pipeline de CI/CD** | +0,75 | [`.github/workflows/testes.yml`](.github/workflows/testes.yml) roda a cada push e PR: sobe o sistema com Docker Compose, executa as suítes de API e UI, publica as métricas no resumo do job e os relatórios como artefato (*evidencias-execucao*). Badge de status no topo deste README. |
| **Mocks ou stubs** | +0,25 | [`tests/ui/test_ui_stubs.py`](tests/ui/test_ui_stubs.py) isola a dependência externa do front-end (a Web API, e o SQL Server por trás dela) com `page.route` do Playwright: a listagem é renderizada a partir de dados simulados e uma resposta 500 simulada reproduz de forma determinística o BUG-001 da Entrega 1, sem precisar derrubar o banco. Testes marcados com `@pytest.mark.stub` (`pytest -m stub`). |
| **Relatório de qualidade** | +0,5 | [`docs/relatorio-qualidade.md`](docs/relatorio-qualidade.md): métricas consolidadas, 6 defeitos com severidade, status de correção e evidência automatizada, e análise crítica. |

## Rastreabilidade

A tabela completa (teste → caso manual → requisito, e a cobertura reversa dos 18 casos da Entrega 1) está em
[`docs/rastreabilidade.md`](docs/rastreabilidade.md). Ela é gerada a partir dos marcadores dos próprios testes:

```bash
python scripts/gerar_rastreabilidade.py
```

## Problemas comuns

- **Porta em uso** (`bind: address already in use`): feche o que estiver usando 3000, 60671 ou 14333
  (por exemplo, um `npm start` ou `dotnet run` da Entrega 1) e rode `docker compose up -d` de novo.
- **`wait_for_sut.py` estourou o tempo:** veja `docker compose ps -a` e `docker compose logs api db-init`.
  O SQL Server pode levar mais de um minuto na primeira subida em máquinas com pouca memória; rode
  `python scripts/wait_for_sut.py --timeout 600`.
- **Falha ao baixar a imagem `mcr.microsoft.com/dotnet/core/sdk:3.0`:** a versão 3.0 do .NET está fora de suporte.
  Se a imagem deixar de estar disponível, troque os argumentos de build em `sut/api.Dockerfile` para
  `mcr.microsoft.com/dotnet/core/sdk:3.1` (o SDK 3.1 compila projetos 3.0) e mantenha o runtime 3.0.
- **Erro `\r: command not found` no container `db-init` (Windows):** o `.gitattributes` força LF nos scripts;
  se o repositório foi clonado antes dele existir, rode `git rm --cached -r . && git reset --hard`.
