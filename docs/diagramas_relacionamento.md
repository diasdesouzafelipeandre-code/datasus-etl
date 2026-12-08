# Diagramas de relacionamento

Os diagramas abaixo refletem as tabelas e chaves definidas em
`src/load/etl_dengue_sql.py`.

## Modelo relacional

![Diagrama entidade-relacionamento](./diagrama_er.png)

```mermaid
erDiagram
    NOTIFICACOES_DENGUE {
        int id PK
        string arquivo_origem
        string tp_not
        date dt_notific
        string sg_uf_not FK
        string id_municip FK
        string id_regiona FK
        string id_unidade FK
        int ano_nasc
        int idade_anos
        string cs_sexo FK
        string cs_raca FK
        string cs_escol_n FK
        string diabetes FK
        string hipertensa FK
        string hospitaliz FK
        date dt_interna
        string tpautocto FK
        string classi_fin FK
        string evolucao FK
        date dt_obito
        datetime criado_em
    }

    DIM_SEXO {
        string id_sexo PK
        string descricao
    }

    DIM_RACA {
        string id_raca PK
        string descricao
    }

    DIM_ESCOLARIDADE {
        string id_escol PK
        string descricao
    }

    DIM_CLASSIFICACAO_FINAL {
        string id_classi_fin PK
        string descricao
    }

    DIM_EVOLUCAO {
        string id_evolucao PK
        string descricao
    }

    DIM_SIM_NAO_IGNORADO {
        string id_codigo PK
        string descricao
    }

    DIM_UNIDADE {
        string id_unidade PK
        string sg_uf_not PK
        string id_municip PK
        string id_regiona PK
    }

    CONTROLE_IMPORTACOES {
        int id_carga PK
        string arquivo_origem
        int total_registros
        string status
        string mensagem_erro
        datetime executado_em
    }

    DIM_SEXO ||--o{ NOTIFICACOES_DENGUE : cs_sexo
    DIM_RACA ||--o{ NOTIFICACOES_DENGUE : cs_raca
    DIM_ESCOLARIDADE ||--o{ NOTIFICACOES_DENGUE : cs_escol_n
    DIM_CLASSIFICACAO_FINAL ||--o{ NOTIFICACOES_DENGUE : classi_fin
    DIM_EVOLUCAO ||--o{ NOTIFICACOES_DENGUE : evolucao
    DIM_SIM_NAO_IGNORADO ||--o{ NOTIFICACOES_DENGUE : "4 FKs"
    DIM_UNIDADE ||--o{ NOTIFICACOES_DENGUE : "FK composta"
```

Uma notificação pode não ter o código de uma dimensão; por isso, as
referências nas notificações são opcionais. Quando preenchida, cada referência
aponta para um registro da dimensão correspondente.

A relação com `DIM_UNIDADE` usa uma única chave estrangeira composta por
`id_unidade`, `sg_uf_not`, `id_municip` e `id_regiona`. Os quatro campos
identificam a unidade em sua localidade.

`DIM_SIM_NAO_IGNORADO` é referenciada por quatro campos da tabela de fatos:
`diabetes`, `hipertensa`, `hospitaliz` e `tpautocto`.

## Fluxo de carga e controle

```mermaid
flowchart LR
    CSV["CSV anual<br/>dengue_YYYY.csv"] --> ETL["ETL de Dengue"]
    ETL --> FATO["notificacoes_dengue"]
    ETL --> DIM["dimensões<br/>sexo, raça, escolaridade,<br/>classificação, evolução,<br/>sim/não e unidade"]
    ETL --> CTRL["controle_importacoes"]
    FATO -.-> CTRL
```

`controle_importacoes.arquivo_origem` e
`notificacoes_dengue.arquivo_origem` permitem relacionar os registros à carga
de origem, mas não existe uma chave estrangeira entre essas tabelas. A linha
tracejada representa somente essa correspondência lógica.
