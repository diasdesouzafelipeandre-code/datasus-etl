# ETL de dados públicos de Dengue

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-data%20processing-150458?logo=pandas&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00)
![SQLite](https://img.shields.io/badge/SQLite-analytical%20database-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-unittest-success)

Pipeline de dados desenvolvido em Python para automatizar a ingestão, transformação, validação e carga de notificações de dengue do SINAN, utilizando fontes públicas disponibilizadas pelo PySUS/DataSUS.

> **Nota sobre o escopo:** este projeto implementa o fluxo de dados de **dengue/SINAN**. Apesar do nome do repositório, o processamento do Sistema de Informações Hospitalares (SIH) ainda não está incluído.

## Por que este projeto é relevante

Este repositório demonstra uma implementação prática de engenharia e análise de dados de saúde, com foco em:

- construção de um pipeline ETL organizado em etapas de extração, transformação e carga;
- padronização e validação de dados epidemiológicos reais;
- modelagem relacional com tabelas fato, dimensões e controle de cargas;
- processamento em lotes para lidar com volumes maiores de dados;
- idempotência e verificação de integridade das importações;
- testes automatizados com cenários de transformação e carga;
- documentação técnica do modelo e do fluxo de dados.

## Capacidades implementadas

- **Extração:** download dos arquivos anuais de dengue por meio do PySUS.
- **Transformação:** seleção das colunas relevantes, limpeza de valores, conversão de datas, normalização de códigos e cálculo de idade.
- **Validação:** aplicação de tipos com Pandas/Pydantic e filtragem de códigos fora dos domínios configurados.
- **Modelagem SQL:** criação de uma tabela de fatos e dimensões para sexo, raça, escolaridade, classificação final, evolução, unidade e códigos sim/não/ignorado.
- **Carga escalável:** leitura de CSV em chunks e inserção em lote por meio do SQLAlchemy.
- **Controle de execução:** registro de arquivos processados, quantidade de registros, status e mensagens de erro.
- **Reprocessamento seguro:** cargas concluídas são ignoradas por padrão e podem ser sobrescritas explicitamente.
- **Verificação de integridade:** comparação entre o CSV normalizado e os registros já existentes no banco.
- **Análise:** consultas SQL prontas para segmentação por faixa etária, sexo, comorbidades, município e período.
- **Exploração:** notebook Jupyter com exemplos de carga e consulta dos dados.

## Arquitetura do projeto

```text
PySUS/SINAN
     │
     ▼
Extração
src/extract/dengue_collector.py
     │
     ▼
Transformação
src/transform/dengue_schema.py
     │
     ▼
Carga SQLAlchemy
src/load/etl_dengue_sql.py
     │
     ├── notificacoes_dengue
     ├── dimensões de domínio
     └── controle_importacoes
     ▼
SQLite / banco SQL compatível
```

O fluxo cria um modelo relacional em que `notificacoes_dengue` representa os registros epidemiológicos e referencia dimensões codificadas. A unidade notificadora é modelada como uma chave composta, considerando unidade, UF, município e regional.

Diagramas detalhados e o modelo lógico estão em [docs/diagramas_relacionamento.md](docs/diagramas_relacionamento.md).

## Stack técnica

- **Python**
- **Pandas**
- **Pydantic**
- **PySUS**
- **SQLAlchemy 2.0**
- **SQLite**
- **Jupyter Notebook**
- **unittest**
- **SQL**

## Estrutura do repositório

```text
src/
├── extract/                 download dos dados de dengue
├── transform/               limpeza, tipagem e regras de domínio
├── load/                    modelo SQL, carga em lotes e controle
└── utils/

data/
├── raw/                     arquivos CSV originais
├── staging/                 área intermediária
└── dengue.db                banco local de exemplo

notebooks/
└── 01_exploracao_inicial.ipynb

sql/
└── consulta.sql             análises epidemiológicas

tests/
├── test_dengue_schema.py
└── test_etl_dengue_sql.py

docs/
├── diagramas_relacionamento.md
├── diagrama_er.png
├── dicionario_de_dados.md
└── fontes_e_licencas.md
```

Os arquivos de dados, bancos locais, logs e ambientes virtuais não são versionados.

## Como executar

### 1. Pré-requisitos

- Python 3.11 ou superior;
- ambiente Windows ou compatível com PowerShell;
- acesso à internet para a extração inicial.

### 2. Criar o ambiente

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

No VS Code, selecione o interpretador do diretório `.venv`.

### 3. Extrair os dados

Na raiz do projeto:

```powershell
python src\extract\dengue_collector.py
```

O coletor configurado baixa os arquivos de dengue de 2019 a 2023 para `data/raw/`.

### 4. Executar o ETL

Carregar um único arquivo no SQLite local:

```powershell
python src\load\etl_dengue_sql.py --arquivo data\raw\dengue_2019.csv
```

Carregar todos os arquivos encontrados em `data/raw/dengue_*.csv`:

```powershell
python src\load\etl_dengue_sql.py
```

Personalizar o tamanho dos lotes:

```powershell
python src\load\etl_dengue_sql.py --chunksize 50000
```

Substituir cargas já existentes:

```powershell
python src\load\etl_dengue_sql.py --sobrescrever
```

Verificar se arquivos já carregados continuam coerentes com o CSV:

```powershell
python src\load\etl_dengue_sql.py --verificar-integridade
```

### 5. Usar outro banco SQL

É possível informar uma URL SQLAlchemy:

```powershell
python src\load\etl_dengue_sql.py --db-url "postgresql+psycopg2://usuario:senha@localhost/dengue"
```

Ou definir `DATABASE_URL` no ambiente:

```powershell
$env:DATABASE_URL = "postgresql+psycopg2://usuario:senha@localhost/dengue"
python src\load\etl_dengue_sql.py
```

Bancos diferentes de SQLite podem exigir o driver SQL correspondente instalado no ambiente.

## Notebook e análises SQL

Abra [notebooks/01_exploracao_inicial.ipynb](notebooks/01_exploracao_inicial.ipynb) no VS Code com o ambiente virtual selecionado. O notebook demonstra:

- carregamento e preparação dos dados;
- execução da carga no banco;
- consultas por diabetes, hipertensão, sexo e faixa etária;
- taxa de óbito pelo agravo;
- distribuição mensal e concentração geográfica dos casos.

As consultas estão centralizadas em [sql/consulta.sql](sql/consulta.sql).

## Qualidade e testes

A suíte cobre:

- conversão de datas inteiras;
- normalização de códigos numéricos;
- preservação de valores desconhecidos;
- cálculo da idade;
- validação do modelo Pydantic;
- criação e uso da dimensão de unidade;
- carga em banco SQLite em memória;
- detecção de divergências entre CSV e banco;
- reimportação segura de registros divergentes.

Execute os testes:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

## Próximos passos

- ampliar o período de extração e tornar os anos configuráveis;
- completar o dicionário de dados e a documentação das fontes;
- tornar o modelo SQL disponível em múltiplos dialectos;
- adicionar cobertura de testes para extração e fluxo completo;
- incluir consultas analíticas por indicadores geográficos;
- evoluir o projeto para incluir os dados do SIH, alinhado ao nome do repositório;
- organizar a automação com CI/CD.

## Dados e privacidade

Este projeto trabalha com dados de saúde. Os arquivos brutos e bancos locais não devem ser publicados sem revisar os termos da fonte e os critérios de privacidade aplicáveis.

- não compartilhe CSVs ou bancos locais contendo dados sensíveis;
- não publique credenciais;
- consulte [docs/fontes_e_licencas.md](docs/fontes_e_licencas.md) antes da redistribuição;
- a licença do código ainda não foi definida.
