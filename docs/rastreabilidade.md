# Rastreabilidade — testes automatizados × casos manuais (Entrega 1) × requisitos

> Arquivo gerado por `python scripts/gerar_rastreabilidade.py` a partir dos marcadores `@pytest.mark.ct`, `@pytest.mark.rf` e `@pytest.mark.bug` de cada teste. Não edite à mão.

Legenda da coluna *Situação*: **Passa** = comportamento conforme o esperado; **xfail (BUG-xxx)** = o teste descreve o comportamento correto e falha hoje por causa do defeito indicado (ver `docs/relatorio-qualidade.md`); **stub** = API simulada com `page.route` (sem back-end).

## 1.1 Suíte de API (pytest + requests)

| # | Teste automatizado | Variações | Caso(s) manual(is) | Requisito(s) | Situação |
|---|---|---|---|---|---|
| 1 | `test_api_crud.py::test_post_cadastrar_candidato_valido_retorna_201` | — | CT-CRUD-001, CT-CRUD-011, CT-CRUD-015 | RF01 | Passa |
| 2 | `test_api_crud.py::test_get_listar_candidatos_retorna_200_com_registro_criado` | — | CT-CRUD-015 | RF02 | Passa |
| 3 | `test_api_crud.py::test_get_consultar_candidato_por_id_retorna_200` | — | CT-CRUD-016 | RF02, RF03 | Passa |
| 4 | `test_api_crud.py::test_put_atualizar_candidato_valido_retorna_204` | — | CT-CRUD-004, CT-CRUD-013, CT-CRUD-017 | RF03 | Passa |
| 5 | `test_api_crud.py::test_delete_excluir_candidato_retorna_200_e_remove` | — | CT-CRUD-018 | RF04 | Passa |
| 6 | `test_api_erros.py::test_operacao_em_registro_inexistente_retorna_404` | GET; PUT; DELETE | CT-CRUD-005 | RF07 | Passa |
| 7 | `test_api_erros.py::test_get_com_id_nao_numerico_retorna_400` | — | CT-CRUD-005 | RF07 | Passa |
| 8 | `test_api_erros.py::test_post_com_idade_nao_numerica_retorna_400_e_nao_cria` | — | CT-CRUD-003, CT-CRUD-012 | RF05 | Passa |
| 9 | `test_api_erros.py::test_post_sem_corpo_retorna_400` | — | CT-CRUD-012 | RF05 | Passa |
| 10 | `test_api_erros.py::test_post_com_content_type_nao_suportado_retorna_415` | — | CT-CRUD-012 | RF07 | Passa |
| 11 | `test_api_erros.py::test_put_com_dados_invalidos_retorna_400_e_preserva_registro` | — | CT-CRUD-014 | RF03, RF05 | Passa |
| 12 | `test_api_limites.py::test_full_name_com_1_caractere_limite_inferior_e_aceito` | — | CT-CRUD-006, CT-CRUD-010 | RF05 | Passa |
| 13 | `test_api_limites.py::test_valor_no_limite_superior_e_aceito` | fullName, 100; mobile, 16; bloodGroup, 3 | CT-CRUD-008 | RF05 | Passa |
| 14 | `test_api_limites.py::test_valor_acima_do_limite_superior_e_rejeitado_com_400` | fullName, 101; mobile, 17; bloodGroup, 4 | CT-CRUD-009 | RF05 | xfail (BUG-002) |
| 15 | `test_api_limites.py::test_campo_obrigatorio_vazio_e_rejeitado_pela_api` | fullName; mobile; bloodGroup | CT-CRUD-007, CT-CRUD-002 | RF05 | xfail (BUG-003) |

## 1.2 Suíte de UI (Playwright + pytest-playwright)

| # | Teste automatizado | Variações | Caso(s) manual(is) | Requisito(s) | Situação |
|---|---|---|---|---|---|
| 1 | `test_ui_cadastro.py::test_cadastro_valido_aparece_na_tabela_e_e_persistido` | — | CT-CRUD-001, CT-CRUD-011, CT-CRUD-015 | RF01, RF02 | Passa |
| 2 | `test_ui_cadastro.py::test_cadastro_com_menor_entrada_valida_e_aceito` | — | CT-CRUD-006, CT-CRUD-010 | RF01, RF05 | Passa |
| 3 | `test_ui_cadastro.py::test_cadastro_com_campo_obrigatorio_vazio_e_bloqueado` | fullName; mobile; bloodGroup | CT-CRUD-002, CT-CRUD-007, CT-CRUD-012 | RF05 | Passa |
| 4 | `test_ui_cadastro.py::test_formulario_totalmente_vazio_exibe_todas_as_validacoes` | — | CT-CRUD-010, CT-CRUD-012 | RF05 | Passa |
| 5 | `test_ui_cadastro.py::test_cadastro_com_email_em_formato_invalido_e_bloqueado` | email-sem-arroba; @dominio.com; fulano@ | CT-CRUD-003 | RF05 | Passa |
| 6 | `test_ui_cadastro.py::test_cadastro_com_idade_nao_numerica_exibe_validacao` | — | CT-CRUD-003, CT-CRUD-012 | RF05 | xfail (BUG-004) |
| 7 | `test_ui_edicao.py::test_clicar_em_editar_carrega_dados_no_formulario` | — | CT-CRUD-016 | RF03 | Passa |
| 8 | `test_ui_edicao.py::test_edicao_valida_atualiza_tabela_e_persiste` | — | CT-CRUD-004, CT-CRUD-013, CT-CRUD-017 | RF03 | Passa |
| 9 | `test_ui_edicao.py::test_edicao_com_campo_obrigatorio_apagado_e_bloqueada` | — | CT-CRUD-014 | RF03, RF05 | Passa |
| 10 | `test_ui_edicao.py::test_clicar_na_borda_do_botao_editar_tambem_abre_edicao` | — | CT-CRUD-016 | RF03 | xfail (BUG-006) |
| 11 | `test_ui_edicao.py::test_reset_cancela_edicao_sem_alterar_registro` | — | CT-CRUD-016 | RF03 | Passa |
| 12 | `test_ui_exclusao.py::test_exclusao_confirmada_remove_da_tabela_e_do_banco` | — | CT-CRUD-018 | RF04 | Passa |
| 13 | `test_ui_exclusao.py::test_exclusao_cancelada_mantem_registro` | — | CT-CRUD-018 | RF04 | Passa |
| 14 | `test_ui_stubs.py::test_listagem_renderiza_dados_vindos_da_api_stub` | — | CT-CRUD-015 | RF02 | Passa · stub |
| 15 | `test_ui_stubs.py::test_falha_500_no_cadastro_nao_exibe_sucesso_nem_insere_linha` | — | CT-CRUD-001 | RF01 | Passa · stub |
| 16 | `test_ui_stubs.py::test_falha_500_no_cadastro_informa_erro_ao_usuario` | — | CT-CRUD-001 | RF01 | xfail (BUG-005) · stub |

## 2. Cobertura reversa — cada caso manual e os testes que o implementam

| Caso manual | Título (Entrega 1) | Técnica | Requisito | Testes de API | Testes de UI |
|---|---|---|---|---|---|
| CT-CRUD-001 | Cadastro válido | Particionamento de Equivalência | RF01 | `test_post_cadastrar_candidato_valido_retorna_201` | `test_cadastro_valido_aparece_na_tabela_e_e_persistido`<br>`test_falha_500_no_cadastro_nao_exibe_sucesso_nem_insere_linha`<br>`test_falha_500_no_cadastro_informa_erro_ao_usuario` |
| CT-CRUD-002 | Campo obrigatório vazio | Particionamento de Equivalência | RF05 | `test_campo_obrigatorio_vazio_e_rejeitado_pela_api` | `test_cadastro_com_campo_obrigatorio_vazio_e_bloqueado` |
| CT-CRUD-003 | Formato inválido | Particionamento de Equivalência | RF05 | `test_post_com_idade_nao_numerica_retorna_400_e_nao_cria` | `test_cadastro_com_email_em_formato_invalido_e_bloqueado`<br>`test_cadastro_com_idade_nao_numerica_exibe_validacao` |
| CT-CRUD-004 | Atualização válida | Particionamento de Equivalência | RF03 | `test_put_atualizar_candidato_valido_retorna_204` | `test_edicao_valida_atualiza_tabela_e_persiste` |
| CT-CRUD-005 | Registro inexistente | Particionamento de Equivalência | RF07 | `test_operacao_em_registro_inexistente_retorna_404`<br>`test_get_com_id_nao_numerico_retorna_400` | — |
| CT-CRUD-006 | Limite inferior | Análise de Valor Limite | RF05 | `test_full_name_com_1_caractere_limite_inferior_e_aceito` | `test_cadastro_com_menor_entrada_valida_e_aceito` |
| CT-CRUD-007 | Abaixo do limite | Análise de Valor Limite | RF05 | `test_campo_obrigatorio_vazio_e_rejeitado_pela_api` | `test_cadastro_com_campo_obrigatorio_vazio_e_bloqueado` |
| CT-CRUD-008 | Limite superior | Análise de Valor Limite | RF05 | `test_valor_no_limite_superior_e_aceito` | — |
| CT-CRUD-009 | Acima do limite | Análise de Valor Limite | RF05 | `test_valor_acima_do_limite_superior_e_rejeitado_com_400` | — |
| CT-CRUD-010 | Vazio/menor entrada | Análise de Valor Limite | RF05 | `test_full_name_com_1_caractere_limite_inferior_e_aceito` | `test_cadastro_com_menor_entrada_valida_e_aceito`<br>`test_formulario_totalmente_vazio_exibe_todas_as_validacoes` |
| CT-CRUD-011 | Decisão cadastro válido | Tabela de Decisão | RF01 / RF05 | `test_post_cadastrar_candidato_valido_retorna_201` | `test_cadastro_valido_aparece_na_tabela_e_e_persistido` |
| CT-CRUD-012 | Decisão cadastro inválido | Tabela de Decisão | RF05 | `test_post_com_idade_nao_numerica_retorna_400_e_nao_cria`<br>`test_post_sem_corpo_retorna_400`<br>`test_post_com_content_type_nao_suportado_retorna_415` | `test_cadastro_com_campo_obrigatorio_vazio_e_bloqueado`<br>`test_formulario_totalmente_vazio_exibe_todas_as_validacoes`<br>`test_cadastro_com_idade_nao_numerica_exibe_validacao` |
| CT-CRUD-013 | Decisão atualização válida | Tabela de Decisão | RF03 / RF05 | `test_put_atualizar_candidato_valido_retorna_204` | `test_edicao_valida_atualiza_tabela_e_persiste` |
| CT-CRUD-014 | Decisão atualização inválida | Tabela de Decisão | RF03 / RF05 | `test_put_com_dados_invalidos_retorna_400_e_preserva_registro` | `test_edicao_com_campo_obrigatorio_apagado_e_bloqueada` |
| CT-CRUD-015 | Novo → Persistido | Transição de Estados | RF01 | `test_post_cadastrar_candidato_valido_retorna_201`<br>`test_get_listar_candidatos_retorna_200_com_registro_criado` | `test_cadastro_valido_aparece_na_tabela_e_e_persistido`<br>`test_listagem_renderiza_dados_vindos_da_api_stub` |
| CT-CRUD-016 | Persistido → Em edição | Transição de Estados | RF03 | `test_get_consultar_candidato_por_id_retorna_200` | `test_clicar_em_editar_carrega_dados_no_formulario`<br>`test_clicar_na_borda_do_botao_editar_tambem_abre_edicao`<br>`test_reset_cancela_edicao_sem_alterar_registro` |
| CT-CRUD-017 | Edição → Atualizado | Transição de Estados | RF03 | `test_put_atualizar_candidato_valido_retorna_204` | `test_edicao_valida_atualiza_tabela_e_persiste` |
| CT-CRUD-018 | Persistido → Excluído | Transição de Estados | RF04 | `test_delete_excluir_candidato_retorna_200_e_remove` | `test_exclusao_confirmada_remove_da_tabela_e_do_banco`<br>`test_exclusao_cancelada_mantem_registro` |

Casos manuais cobertos: **18/18**.

## 3. Requisitos

| Requisito | Descrição | Nº de testes automatizados |
|---|---|---|
| RF01 | Cadastrar registro | 5 |
| RF02 | Listar/consultar registros | 4 |
| RF03 | Editar registro | 8 |
| RF04 | Excluir registro | 3 |
| RF05 | Validar dados do formulário | 13 |
| RF07 | Operações CRUD da API | 3 |

RF02 não aparece em nenhum caso manual da Entrega 1; a descrição acima foi atribuída pela equipe para os testes de listagem/consulta. RF06 não é usado.
