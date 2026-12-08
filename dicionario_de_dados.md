# Dicionário de dados

Descreve as tabelas do banco criado por `src/load/etl_dengue_sql.py` (o modelo está em [diagramas_relacionamento.md](diagramas_relacionamento.md)) e as definições usadas nas análises.

Última revisão: 08/12/2026.

## Como ler este documento

A coluna **Origem** indica de onde vem cada definição:

| Origem | Significado |
| --- | --- |
| **Oficial** | Conferida no [dicionário de dados SINAN Dengue/Chikungunya](https://portalsinan.saude.gov.br/images/documentos/Agravos/Dengue/DIC_DADOS_ONLINE.pdf), revisado em 21/10/2015. |
| **Padrão SINAN** | Campo da ficha de notificação individual do SINAN, com a definição habitual. O dicionário de notificação individual não pôde ser reconferido ao escrever este documento. |
| **ETL** | Coluna criada ou transformada por este projeto. |

Pontos que dependem de como o ETL foi implementado estão listados em [Pendências de conferência](#pendências-de-conferência).

## Tabelas

| Tabela | Tipo | Descrição |
| --- | --- | --- |
| `notificacoes_dengue` | Fato | Uma linha por notificação de dengue do SINAN. |
| `dim_sexo` | Dimensão | Códigos de sexo. |
| `dim_raca` | Dimensão | Códigos de raça/cor. |
| `dim_escolaridade` | Dimensão | Códigos de escolaridade. |
| `dim_classificacao_final` | Dimensão | Classificação final do caso. |
| `dim_evolucao` | Dimensão | Evolução do caso. |
| `dim_sim_nao_ignorado` | Dimensão | Domínio compartilhado por `diabetes`, `hipertensa`, `hospitaliz` e `tpautocto`. |
| `dim_unidade` | Dimensão | Unidade notificadora, com chave composta pela localidade. |
| `controle_importacoes` | Controle | Registro de cada carga de arquivo. |

## `notificacoes_dengue`

`FK*` indica a chave estrangeira composta para `dim_unidade` (`id_unidade` + `sg_uf_not` + `id_municip` + `id_regiona`). Referências a dimensões são opcionais: uma notificação pode não ter o código.

| Coluna | Tipo | Chave | Descrição | Domínio e observações | Origem |
| --- | --- | --- | --- | --- | --- |
| `id` | int | PK | Identificador sequencial da linha, gerado pelo banco. | Sem significado epidemiológico. | ETL |
| `arquivo_origem` | string | | Nome do CSV de onde veio a linha (por exemplo, `dengue_2019.csv`). | Corresponde logicamente a `controle_importacoes.arquivo_origem`; não há chave estrangeira. | ETL |
| `tp_not` | string | | Tipo de notificação. | Em microdados de dengue espera-se o código 2 (notificação individual). Confira no banco (ver pendências). | Padrão SINAN |
| `dt_notific` | date | | Data da notificação. | Base das análises mensais. No banco atual, vai de dez/2018 a abr/2025. | Padrão SINAN |
| `sg_uf_not` | string | FK* | Código da UF de notificação. | Código numérico do IBGE. Nos resultados do README aparecem 35, 53 e 31 (SP, DF e MG). | Padrão SINAN |
| `id_municip` | string | FK* | Código IBGE do município de notificação. | Aparece com 7 dígitos nos resultados do README (por exemplo, 3550308). Ver pendências. | Padrão SINAN |
| `id_regiona` | string | FK* | Código da regional de saúde de notificação. | Compõe a chave de `dim_unidade`. | Padrão SINAN |
| `id_unidade` | string | FK* | Código da unidade de saúde (ou outra fonte notificadora), em geral o CNES. | Compõe a chave de `dim_unidade`. | Padrão SINAN |
| `ano_nasc` | int | | Ano de nascimento do paciente. | Ver pendências: confirmar se vem da fonte ou é derivado pelo ETL. | Padrão SINAN / ETL |
| `idade_anos` | int | | Idade do paciente em anos. | Calculada pelo ETL; a regra exata deve ser registrada (ver pendências). Base das faixas etárias nas consultas. | ETL |
| `cs_sexo` | string | FK | Sexo do paciente. | `M` masculino, `F` feminino, `I` ignorado. Ver `dim_sexo`. | Padrão SINAN |
| `cs_raca` | string | FK | Raça/cor autodeclarada. | Ver `dim_raca`. | Padrão SINAN |
| `cs_escol_n` | string | FK | Escolaridade do paciente. | Ver `dim_escolaridade`. | Padrão SINAN |
| `diabetes` | string | FK | Doença pré-existente: diabetes. | `1` sim, `2` não; o domínio do projeto também aceita `9` ignorado. Campo obrigatório na ficha, mas confira a proporção de nulos e ignorados antes de interpretar comparações. | Oficial |
| `hipertensa` | string | FK | Doença pré-existente: hipertensão arterial. | Mesmo domínio e mesma ressalva de `diabetes`. | Oficial |
| `hospitaliz` | string | FK | Ocorreu hospitalização? | `1` sim, `2` não, `9` ignorado. | Oficial |
| `dt_interna` | date | | Data da internação. | "Informar a data de internação do paciente" (dicionário oficial). | Oficial |
| `tpautocto` | string | FK | O caso é autóctone de residência? | `1` sim, `2` não, `3` indeterminado. O código 3 não faz parte do domínio sim/não/ignorado; ver pendências. | Oficial |
| `classi_fin` | string | FK | Classificação final do caso. | Ver `dim_classificacao_final`. | Oficial |
| `evolucao` | string | FK | Evolução do caso. | Ver `dim_evolucao`. | Oficial |
| `dt_obito` | date | | Data do óbito. | "Informar a data do óbito" (dicionário oficial). | Oficial |
| `criado_em` | datetime | | Momento em que a linha foi inserida no banco. | Útil para auditar reprocessamentos. | ETL |

## Dimensões

### `dim_sexo`

| `id_sexo` | `descricao` |
| --- | --- |
| M | Masculino |
| F | Feminino |
| I | Ignorado |

### `dim_raca`

| `id_raca` | `descricao` |
| --- | --- |
| 1 | Branca |
| 2 | Preta |
| 3 | Amarela |
| 4 | Parda |
| 5 | Indígena |
| 9 | Ignorado |

### `dim_escolaridade`

| `id_escol` | `descricao` |
| --- | --- |
| 0 | Analfabeto |
| 1 | 1ª a 4ª série incompleta do ensino fundamental |
| 2 | 4ª série completa do ensino fundamental |
| 3 | 5ª a 8ª série incompleta do ensino fundamental |
| 4 | Ensino fundamental completo |
| 5 | Ensino médio incompleto |
| 6 | Ensino médio completo |
| 7 | Educação superior incompleta |
| 8 | Educação superior completa |
| 9 | Ignorado |
| 10 | Não se aplica |

### `dim_classificacao_final` (oficial)

| `id_classi_fin` | `descricao` |
| --- | --- |
| 5 | Descartado |
| 10 | Dengue |
| 11 | Dengue com sinais de alarme |
| 12 | Dengue grave |
| 13 | Chikungunya |

O código 13 consta no dicionário porque a ficha é compartilhada com a chikungunya. Verifique se existem registros com esse código no banco e se devem entrar nas análises de dengue.

### `dim_evolucao` (oficial)

| `id_evolucao` | `descricao` |
| --- | --- |
| 1 | Cura |
| 2 | Óbito pelo agravo |
| 3 | Óbito por outras causas |
| 4 | Óbito em investigação |
| 9 | Ignorado |

As análises deste projeto contam como óbito apenas o código 2.

### `dim_sim_nao_ignorado`

| `id_codigo` | `descricao` |
| --- | --- |
| 1 | Sim |
| 2 | Não |
| 9 | Ignorado |

Usada por `diabetes`, `hipertensa`, `hospitaliz` e `tpautocto`. Para `tpautocto`, o dicionário oficial define o código 3 como "indeterminado"; ver pendências.

### `dim_unidade`

| Coluna | Tipo | Chave | Descrição |
| --- | --- | --- | --- |
| `id_unidade` | string | PK | Código da unidade notificadora. |
| `sg_uf_not` | string | PK | Código da UF da unidade. |
| `id_municip` | string | PK | Código IBGE do município da unidade. |
| `id_regiona` | string | PK | Código da regional de saúde da unidade. |

A chave é composta pelos quatro campos, porque o mesmo código de unidade pode aparecer em localidades diferentes.

## `controle_importacoes`

| Coluna | Tipo | Chave | Descrição |
| --- | --- | --- | --- |
| `id_carga` | int | PK | Identificador da carga. |
| `arquivo_origem` | string | índice | Nome do arquivo processado. |
| `total_registros` | int | | Quantidade de registros inseridos na carga. |
| `status` | string | | Situação da carga. Os valores usados pelo ETL devem ser listados aqui (ver pendências). |
| `mensagem_erro` | string | | Mensagem registrada quando a carga falha. |
| `executado_em` | datetime | | Momento da execução. |

Cargas concluídas são ignoradas por padrão e só são refeitas com `--sobrescrever`.

## Definições usadas nas análises

- **Notificação:** uma linha de `notificacoes_dengue`. Inclui casos suspeitos, descartados e confirmados.
- **Óbito pelo agravo:** `evolucao` = 2.
- **Taxa de óbito:** óbitos pelo agravo ÷ notificações do grupo × 100. É a letalidade entre notificações, não uma taxa de mortalidade (que exigiria a população) nem a letalidade entre casos confirmados. O denominador inclui notificações descartadas e com evolução ignorada ou em investigação.
- **Grupos por comorbidade:** diabetes (`diabetes` = 1), hipertensão (`hipertensa` = 1) e ambas. Os grupos se sobrepõem: quem tem as duas condições está em todos os três.
- **Grupo geral:** todas as notificações. Serve como referência, não como grupo de comparação.
- **Faixa etária:** derivada de `idade_anos` nas consultas (ver `sql/consulta.sql`).
- **Tempo:** as análises mensais usam `dt_notific`, não a data de início dos sintomas.

## Pendências de conferência

Itens que dependem do código do ETL. Confira e atualize este documento:

- [ ] Regra de cálculo de `idade_anos` e origem de `ano_nasc` (campo da fonte ou derivado de outra data), em `src/transform/dengue_schema.py`.
- [ ] Formato dos códigos armazenados (texto com ou sem zero à esquerda, como `'1'` e `'01'`) e como o sexo é gravado.
- [ ] Tratamento de `tpautocto` = 3 (indeterminado): se o código é descartado, vira nulo ou tem registro próprio.
- [ ] Se `id_municip` preserva o dígito verificador (7 dígitos) ou usa 6 dígitos.
- [ ] Valores de `controle_importacoes.status`.
- [ ] Proporção de nulos e de código 9 em `diabetes` e `hipertensa`.
- [ ] Existência de registros com `classi_fin` = 13 ou `tp_not` diferente de 2.

Consultas para os dois últimos itens:

```sql
SELECT tp_not, COUNT(*) AS n FROM notificacoes_dengue GROUP BY tp_not;
SELECT classi_fin, COUNT(*) AS n FROM notificacoes_dengue GROUP BY classi_fin;
SELECT diabetes, COUNT(*) AS n FROM notificacoes_dengue GROUP BY diabetes;
SELECT tpautocto, COUNT(*) AS n FROM notificacoes_dengue GROUP BY tpautocto;
```

## Referências

- [Dicionário de dados SINAN Dengue/Chikungunya](https://portalsinan.saude.gov.br/images/documentos/Agravos/Dengue/DIC_DADOS_ONLINE.pdf) (Ministério da Saúde, revisado em 21/10/2015).
- [Dicionário de dados SINAN, notificação individual](http://portalsinan.saude.gov.br/images/documentos/Agravos/NINDIV/DIC_DADOS_Notificacao_Individual_v5.pdf) (Ministério da Saúde, revisado em julho/2010), para os campos de identificação da notificação.
- [Microdados de agravos de notificação (gov.br)](https://www.gov.br/saude/pt-br/acesso-a-informacao/sic/dados-em-transparencia-ativa/svsa/agravos-de-notificacoes): procedimento de acesso e dicionários na modalidade "documentação".
