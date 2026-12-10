# datasus-etl — ETL de dados públicos de Dengue

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-data%20processing-150458?logo=pandas&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00)
![SQLite](https://img.shields.io/badge/SQLite-analytical%20database-003B57?logo=sqlite&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-interactive%20map-3F4F75?logo=plotly&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-unittest-success)

Pipeline de dados desenvolvido em Python para automatizar a ingestão, transformação, validação e carga de notificações de dengue do SINAN, utilizando fontes públicas disponibilizadas pelo PySUS/DataSUS. A análise em SQL e um mapa interativo por município completam o fluxo, da coleta à visualização.

> **Escopo atual:** apesar do nome abrangente `datasus-etl`, o fluxo implementado atualmente trata dados de **dengue/SINAN**. A integração do SIH e de outras doenças ainda não está incluída.

## Mapa interativo

[![Mapa de incidência de dengue por município](docs/mapa_preview.png)](https://diasdesouzafelipeandre-code.github.io/datasus-etl/mapa.html)

**[Abrir o mapa interativo](https://diasdesouzafelipeandre-code.github.io/datasus-etl/mapa.html)** — incidência de dengue por município, com controle de ano de 2019 a 2024.

Como ler o mapa:

- **Unidade geográfica:** município de **notificação** (`id_municip`). O modelo atual não guarda o município de residência, que costuma ser o usado em análises epidemiológicas; a diferença pode distorcer municípios que concentram atendimento de pessoas de fora. A [verificação exploratória](#momento-exploratório-notificação-residência-e-local-de-infecção) abaixo dimensiona essa diferença no agregado nacional.
- **Indicador:** casos por 100 mil habitantes. "Casos" são as notificações com classificação final de dengue (códigos 10, 11 e 12, sem descartados). A contagem total de notificações aparece junto, ao passar o mouse.
- **População:** Censo Demográfico 2022 do IBGE, aplicado a todos os anos. É uma simplificação: a população real varia entre 2019 e 2024.
- **Escala de cores:** o limite superior da escala é o percentil 95 da incidência, para que poucos municípios extremos não escureçam o resto do mapa. Municípios acima desse valor aparecem com a cor máxima.
- **Números pequenos:** em municípios com poucos casos, a incidência varia muito de um ano para outro; interprete com cautela.
- **Malha territorial:** limites municipais do IBGE obtidos pelo pacote [geobr](https://github.com/ipeaGIT/geobr), com geometria simplificada para manter o arquivo leve.
- **Fontes:** SINAN/DataSUS (notificações) e IBGE (população e malhas). Detalhes em [fontes_e_licencas.md](fontes_e_licencas.md).

### Momento exploratório: notificação, residência e local de infecção

Para dimensionar a limitação de usar o município de notificação, foi feita uma verificação exploratória diretamente nos CSVs brutos de 2019–2024, comparando `ID_MUNICIP` (notificação), `ID_MN_RESI` (residência) e `COMUNINF` (município provável de infecção). A conferência foi executada localmente, em lotes, e produziu apenas contagens agregadas. Os códigos foram normalizados para 6 dígitos, e valores vazios ou inválidos foram tratados como ausentes, não como divergentes.

| Grupo | Registros | Notificação = residência | Local de infecção preenchido | Notificação = infecção¹ | Residência = infecção¹ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Casos (classificação 10, 11 e 12) | 11.270.285 | 95,1% | 72,1% | 95,2% | 99,2% |
| Demais notificações | 1.407.833 | 83,9% | 8,6% | 90,7% | 98,9% |

¹ Calculado apenas entre os registros com local de infecção preenchido.

Leitura e limites:

- No agregado nacional, a notificação coincide com o município de residência em cerca de 95% dos casos, o que sustenta o uso do município de notificação como aproximação.
- Entre os casos com local de infecção preenchido, a residência coincide com esse local mais do que a notificação (99,2% contra 95,2%). A residência seria, portanto, a aproximação mais próxima do local de infecção.
- O preenchimento do local de infecção é parcial (72,1% nos casos) e pode refletir preenchimento padrão com o município de residência, o que não é possível verificar com os dados disponíveis.
- Os percentuais são nacionais e **não foram calculados por município**. Um desvio médio pequeno pode coexistir com distorções relevantes em municípios que atendem moradores de outras cidades.

Os resultados são descritivos e servem para delimitar a interpretação do mapa; não substituem uma análise por município de residência.

O mapa é uma visualização descritiva e não demonstra causalidade.

## Por que este projeto é relevante

Este repositório demonstra uma implementação prática de engenharia e análise de dados de saúde, com foco em:

- construção de um pipeline ETL organizado em etapas de extração, transformação e carga;
- padronização e validação de dados epidemiológicos reais;
- modelagem relacional com tabelas fato, dimensões e controle de cargas;
- processamento em lotes para lidar com volumes maiores de dados;
- idempotência e verificação de integridade das importações;
- testes automatizados com cenários de transformação e carga;
- integração de dados de saúde com dados demográficos e geográficos do IBGE;
- visualização geoespacial interativa publicada na web;
- documentação técnica do modelo e do fluxo de dados.

## Capacidades implementadas

- **Extração:** download dos arquivos anuais de dengue por meio do PySUS e da população municipal por meio da API do SIDRA/IBGE.
- **Transformação:** seleção das colunas relevantes, limpeza de valores, conversão de datas, normalização de códigos e cálculo de idade.
- **Validação:** aplicação de tipos com Pandas/Pydantic e filtragem de códigos fora dos domínios configurados.
- **Modelagem SQL:** criação de uma tabela de fatos e dimensões para sexo, raça, escolaridade, classificação final, evolução, unidade e códigos sim/não/ignorado.
- **Carga escalável:** leitura de CSV em chunks e inserção em lote por meio do SQLAlchemy.
- **Controle de execução:** registro de arquivos processados, quantidade de registros, status e mensagens de erro.
- **Reprocessamento seguro:** cargas concluídas são ignoradas por padrão e podem ser sobrescritas explicitamente.
- **Verificação de integridade:** comparação entre o CSV normalizado e os registros já existentes no banco.
- **Análise:** nove consultas SQL com totais e taxa de óbito pelo agravo, segmentadas por diabetes, hipertensão, sexo, faixa etária, combinações de comorbidades, mês e município.
- **Agregação geográfica:** consulta SQL que resume notificações e casos por município e ano, sem registros individuais, como base do mapa.
- **Visualização:** gráficos de volume de notificações e taxa de óbito por comorbidades e sexo, evolução mensal das notificações e mapa interativo de incidência por município.
- **Exploração:** notebook Jupyter com inspeção e preparação dos dados, carga incremental para o banco e execução das consultas analíticas.

## Arquitetura do projeto

```text
PySUS/SINAN                         SIDRA/IBGE            geobr/IBGE
     │                                   │                     │
     ▼                                   ▼                     ▼
Extração                            População             Malha municipal
src/extract/dengue_collector.py     src/extract/          (carregada no
     │                              populacao_ibge.py      script do mapa)
     ▼                                   │                     │
Transformação                            │                     │
src/transform/dengue_schema.py           │                     │
     │                                   │                     │
     ▼                                   │                     │
Carga SQLAlchemy                         │                     │
src/load/etl_dengue_sql.py               │                     │
     │                                   │                     │
     ├── notificacoes_dengue             │                     │
     ├── dimensões de domínio            │                     │
     └── controle_importacoes            │                     │
     ▼                                   │                     │
SQLite / banco SQL compatível            │                     │
     │                                   │                     │
     ▼                                   ▼                     ▼
Agregação por município e ano ──► Mapa interativo (Plotly) ──► docs/mapa.html
(data/processed)                  src/viz/mapa_dengue.py       (GitHub Pages)
```

O fluxo cria um modelo relacional em que `notificacoes_dengue` representa os registros epidemiológicos e referencia dimensões codificadas. A unidade notificadora é modelada como uma chave composta, considerando unidade, UF, município e regional.

Diagramas detalhados e o modelo lógico estão em [docs/diagramas_relacionamento.md](docs/diagramas_relacionamento.md).

## Documentação de referência

- [Dicionário de dados](dicionario_de_dados.md): tabelas, colunas, dimensões, domínios e definições usadas nas consultas, incluindo pendências de conferência.
- [Fontes e licenças](fontes_e_licencas.md): origem e obtenção dos dados, considerações de uso e redistribuição, regras de privacidade e forma de citação. O documento também esclarece que a MIT se aplica ao código e à documentação, não aos dados nem às dependências.
- [LICENSE](LICENSE): texto da licença MIT deste projeto.

## Stack técnica

- **Python**
- **Pandas**
- **Pydantic**
- **PySUS**
- **SQLAlchemy 2.0**
- **SQLite**
- **Plotly** (mapa coroplético interativo)
- **geobr / GeoPandas** (malhas territoriais do IBGE)
- **Requests** (API do SIDRA/IBGE)
- **Jupyter Notebook**
- **unittest**
- **SQL**

## Estrutura do repositório

```text
LICENSE                     licença MIT do código e da documentação
dicionario_de_dados.md      dicionário de tabelas, campos e domínios
fontes_e_licencas.md        fontes, uso dos dados e licenças

src/
├── extract/                 download dos dados de dengue e da população (IBGE)
├── transform/               limpeza, tipagem e regras de domínio
├── load/                    modelo SQL, carga em lotes e controle
├── viz/                     agregação por município e geração do mapa
└── utils/

data/
├── raw/                     arquivos CSV originais
├── staging/                 área intermediária
├── external/                população municipal (IBGE)
├── processed/               agregados por município e ano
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
├── mapa.html                mapa interativo publicado via GitHub Pages
├── mapa_preview.png         imagem de pré-visualização usada neste README
├── images/                  gráficos da exploração
├── dicionario_de_dados.md     placeholder pendente
└── fontes_e_licencas.md       placeholder pendente
```

As versões completas do dicionário e das fontes/licenças estão na raiz do projeto, nos links acima.

Os arquivos de dados, bancos locais, logs e ambientes virtuais não são versionados, incluindo `data/external/` e `data/processed/`. O único artefato derivado publicado é `docs/mapa.html`, que contém apenas valores agregados por município e ano. O ETL de linha de comando procura todos os arquivos `dengue_*.csv` presentes em `data/raw/`; assim, novos anos podem ser incluídos na carga sem alterar a consulta SQL. No ambiente de desenvolvimento, os dados usados nas análises abrangem 2019–2024. A disponibilidade desses arquivos depende da extração ou inclusão local.

## Como executar

### 1. Pré-requisitos

- Python 3.11 ou superior;
- ambiente Windows ou compatível com PowerShell;
- acesso à internet para a extração inicial, para a população do IBGE e para o download das malhas.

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

### 6. Gerar o mapa interativo

Com o banco já carregado, a sequência é: agregar por município e ano, baixar a população e gerar o HTML.

```powershell
python src\viz\agregar_dengue_municipio.py   # grava data\processed\dengue_municipio_ano.csv
python src\extract\populacao_ibge.py         # grava data\external\populacao_municipios.csv
python src\viz\mapa_dengue.py                # grava docs\mapa.html
```

O script de população valida o número de municípios e o total antes de gravar o arquivo. Se o arquivo de população não existir, o mapa usa a contagem bruta de casos e avisa no terminal; essa versão não é comparável entre municípios e serve apenas para teste.

Para publicar, versione `docs/mapa.html` e ative o GitHub Pages em *Settings → Pages*, com a branch principal e a pasta `/docs`.

## Notebook, perguntas e resultados

Abra [notebooks/01_exploracao_inicial.ipynb](notebooks/01_exploracao_inicial.ipynb) no VS Code com o ambiente virtual selecionado. O notebook carrega os CSVs de 2019 a 2024 para o banco em lotes e executa as consultas definidas em [sql/consulta.sql](sql/consulta.sql). A carga é feita no banco, sem manter todos os anos simultaneamente em um DataFrame Pandas.

### Registros carregados

Na execução registrada no notebook, o arquivo de 2019 já estava carregado. Os demais arquivos foram importados assim:

| Arquivo | Registros inseridos |
| --- | ---: |
| `dengue_2019.csv` | Já carregado; ignorado nessa execução |
| `dengue_2020.csv` | 975.842 |
| `dengue_2021.csv` | 540.049 |
| `dengue_2022.csv` | 1.405.095 |
| `dengue_2023.csv` | 1.645.956 |
| `dengue_2024.csv` | 6.564.924 |
| **Total inserido nessa execução** | **11.131.866** |

### Perguntas analíticas e respostas

Os resultados abaixo reproduzem a saída salva no notebook e representam uma fotografia do banco local naquela execução. O código de evolução `2` representa óbito pelo agravo; as taxas são calculadas como `óbitos / notificações do grupo × 100`. Rode novamente a carga e as consultas para atualizar os valores. As comparações são descritivas e não demonstram causalidade.

| # | Pergunta | Resultado registrado |
| ---: | --- | --- |
| 1 | Qual é o total geral de notificações, óbitos pelo agravo e taxa? | 12.678.118 notificações; 10.294 óbitos; taxa de 0,08%. |
| 2 | Qual é o total e a taxa entre notificações de pessoas com diabetes? | 486.909 notificações; 2.499 óbitos; taxa de 0,51%. |
| 3 | Qual é o total e a taxa entre notificações de pessoas com hipertensão? | 1.148.143 notificações; 4.666 óbitos; taxa de 0,41%. |
| 4 | Como notificações e taxa variam por sexo? | Feminino: 6.917.119; 5.205 óbitos; 0,08%. Masculino: 5.743.780; 5.080; 0,09%. Ignorado: 17.158; 8; 0,05%. |
| 5 | Como os resultados variam por faixa etária? | Maior volume: 20–29 anos, com 2.377.322 notificações. Maior taxa: 60 anos ou mais, com 6.341 óbitos e taxa de 0,36%. |
| 6 | Como os resultados variam ao cruzar faixa etária e sexo? | A maior taxa registrada foi entre homens com 60 anos ou mais: 3.322 óbitos em 733.177 notificações (0,45%). |
| 7 | Qual é o total e a taxa entre pessoas com diabetes e hipertensão? | 307.420 notificações; 1.990 óbitos; taxa de 0,65%. |
| 8 | Como as notificações se distribuem por mês? | 77 combinações de ano e mês, de dezembro de 2018 a abril de 2025, conforme a data de notificação disponível nos registros. |
| 9 | Quais são os municípios com mais casos? | A consulta retorna os 20 primeiros. No resultado salvo, os três maiores códigos UF/município foram 35/3550308 (718.966 casos), 53/5300108 (502.464) e 31/3106200 (407.647). |

### Gráficos da exploração

O primeiro gráfico compara a população geral — usada apenas como referência — com os grupos de diabetes, hipertensão e presença simultânea das duas condições.

![Total de notificações e taxa de óbito por comorbidade](docs/images/notificacoes_comorbidades.png)

O gráfico por sexo apresenta os volumes de notificações e as taxas calculadas dentro de cada categoria.

![Total de notificações e taxa de óbito por sexo](docs/images/notificacoes_por_sexo.png)

A série mensal mostra a variação das contagens ao longo do tempo; não representa incidência ajustada pelo tamanho da população.

![Evolução mensal de notificações de dengue](docs/images/evolucao_mensal_notificacoes.png)

A distribuição geográfica, normalizada pela população, está no [mapa interativo](#mapa-interativo).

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

Os scripts de população e de geração do mapa ainda não têm testes automatizados; o de população valida o número de municípios e o total antes de gravar.

Execute os testes:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

## Próximos passos

**Prioridade: integração e cruzamento de novos dados.** A próxima fase do projeto é **integrar dados de outras doenças e cruzá-los com os de dengue**, para permitir comparações gerais entre agravos, documentando diferenças de período, definição e cobertura.

Demais passos:

- usar estimativas anuais de população, em vez do Censo 2022 fixo, no cálculo da incidência;
- adicionar uma versão do mapa por UF e filtros por classificação, sexo e faixa etária;
- suprimir ou agrupar municípios com poucos casos no mapa publicado;
- comparar taxas de óbito entre grupos com ajuste ou estratificação por idade;
- completar o dicionário de dados e a documentação das fontes;
- adicionar cobertura de testes para extração, população, mapa e fluxo completo;
- ampliar o conjunto de consultas e gráficos para comparar tendências e indicadores epidemiológicos.

## Dados e privacidade

Este projeto trabalha com dados de saúde. Os arquivos brutos e bancos locais não devem ser publicados sem revisar os termos da fonte e os critérios de privacidade aplicáveis.

- não compartilhe CSVs ou bancos locais contendo dados sensíveis;
- o mapa publicado contém apenas valores agregados por município e ano, sem registros individuais, e não deve ser acompanhado de tentativas de reidentificação;
- não publique credenciais;
- consulte [fontes_e_licencas.md](fontes_e_licencas.md) antes da redistribuição;
- o código e a documentação do projeto estão sob a [Licença MIT](LICENSE); essa licença não cobre os dados nem as dependências.