# datasus-etl — ETL de dados públicos de Dengue

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-data%20processing-150458?logo=pandas&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00)
![SQLite](https://img.shields.io/badge/SQLite-analytical%20database-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-unittest-success)

Pipeline de dados desenvolvido em Python para automatizar a ingestão, transformação, validação e carga de notificações de dengue do SINAN, utilizando fontes públicas disponibilizadas pelo PySUS/DataSUS.

> **Escopo atual:** apesar do nome abrangente `datasus-etl`, o fluxo implementado atualmente trata dados de **dengue/SINAN**. A integração do SIH e de outras doenças ainda não está incluída.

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
- **Análise:** nove consultas SQL com totais e taxa de óbito pelo agravo, segmentadas por diabetes, hipertensão, sexo, faixa etária, combinações de comorbidades, mês e município.
- **Visualização:** gráficos de volume de notificações e taxa de óbito por comorbidades e sexo, além da evolução mensal das notificações.
- **Exploração:** notebook Jupyter com inspeção e preparação dos dados, carga incremental para o banco e execução das consultas analíticas.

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

Os arquivos de dados, bancos locais, logs e ambientes virtuais não são versionados. O ETL de linha de comando procura todos os arquivos `dengue_*.csv` presentes em `data/raw/`; assim, novos anos podem ser incluídos na carga sem alterar a consulta SQL. No ambiente de desenvolvimento, os dados usados nas análises abrangem 2019–2024. A disponibilidade desses arquivos depende da extração ou inclusão local.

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

O coletor configurado baixa os arquivos de dengue de 2019 a 2024 para `data/raw/`. A carga SQL processa todos os arquivos `dengue_*.csv` encontrados nessa pasta.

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

Abra [notebooks/01_exploracao_inicial.ipynb](notebooks/01_exploracao_inicial.ipynb) no VS Code com o ambiente virtual selecionado. O notebook carrega os CSVs anuais de 2019 a 2024 para o banco em lotes, executa as consultas em [sql/consulta.sql](sql/consulta.sql) e apresenta os resultados. A carga é feita no banco; não é necessário manter todos os anos simultaneamente em um DataFrame Pandas. As análises implementadas são:

- total geral de notificações, óbitos pelo agravo e taxa correspondente;
- comparação de notificações e taxa de óbito para diabetes, hipertensão e presença simultânea das duas condições;
- notificações e taxa de óbito por sexo e por faixas etárias, incluindo o cruzamento entre idade e sexo;
- evolução mensal das notificações ao longo do período;
- 20 municípios com maior número de casos e suas taxas de óbito, excluindo casos descartados e mantendo classificações ausentes.

O notebook inclui gráficos de barras para comparar volume e taxa por comorbidades e sexo, e um gráfico de linha para a evolução mensal. A consulta municipal retorna códigos de UF e município; ainda não há mapa na visualização.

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

- ampliar o período do coletor para incluir os anos mais recentes e tornar os anos configuráveis;
- completar o dicionário de dados e a documentação das fontes;
- tornar o modelo SQL disponível em múltiplos dialectos;
- adicionar cobertura de testes para extração e fluxo completo;
- ampliar o conjunto de consultas e gráficos para comparar tendências e indicadores epidemiológicos;
- mapear notificações por município e estado, usando códigos geográficos e limites territoriais de referência;
- integrar dados de outras doenças para permitir comparações gerais entre agravos, documentando diferenças de período, definição e cobertura;
- avaliar a inclusão dos dados do SIH em uma etapa futura;
- organizar a automação com CI/CD.

## Dados e privacidade

Este projeto trabalha com dados de saúde. Os arquivos brutos e bancos locais não devem ser publicados sem revisar os termos da fonte e os critérios de privacidade aplicáveis.

- não compartilhe CSVs ou bancos locais contendo dados sensíveis;
- não publique credenciais;
- consulte [docs/fontes_e_licencas.md](docs/fontes_e_licencas.md) antes da redistribuição;
- a licença do código ainda não foi definida.
