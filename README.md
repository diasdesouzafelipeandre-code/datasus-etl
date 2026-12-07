# ETL de Dengue (SINAN/DataSUS)

Pipeline em desenvolvimento para baixar, padronizar e carregar dados de
notificações de dengue do SINAN. O escopo implementado atualmente é dengue; o
processamento do SIH não está incluído, apesar do nome do repositório.

## O que já está implementado

- Download dos arquivos anuais do SINAN por meio do PySUS.
- Padronização de colunas, datas, códigos e ano de nascimento.
- Carga em banco relacional com SQLAlchemy, em lotes e com registro das cargas.
- SQLite como banco padrão.
- Notebook de exploração e testes automatizados.

## Estrutura

```text
data/                         arquivos e banco locais (ignorados pelo Git)
├── raw/                      dados baixados, sem alteração
└── dengue.db                 banco SQLite criado pelo ETL
sql/
├── 01_schema/                definição SQL do esquema (em construção)
├── 02_staging/
├── 03_marts/
├── 04_quality_checks/
└── 05_analysis/
src/
├── extract/dengue_collector.py
├── transform/dengue_schema.py
├── load/etl_dengue_sql.py
└── utils/
notebooks/
└── 01_exploracao_inicial.ipynb
tests/                        testes automatizados
docs/                         documentação técnica em construção
```

Os diretórios `data/` e `logs/`, os ambientes virtuais e os arquivos de
configuração local são ignorados pelo Git. Não adicione arquivos de dados ou
bancos locais ao repositório.

## Requisitos

- Python 3.11–3.14; Python 3.13 é recomendado no Windows.
- Dependências listadas em `requirements.txt`.

No PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

No VS Code, selecione o interpretador Python da pasta `.venv`.

## Baixar os dados

Na raiz do projeto, execute:

```powershell
python src\extract\dengue_collector.py
```

O script baixa os arquivos de dengue de 2019 a 2023 para `data/raw/`. Os dados
não são incluídos no Git; cada pessoa deve baixá-los no próprio ambiente.

## Carregar para SQL

Para carregar somente 2019 no SQLite padrão (`data/dengue.db`):

```powershell
python src\load\etl_dengue_sql.py --arquivo data\raw\dengue_2019.csv
```

Para carregar todos os arquivos `dengue_*.csv` encontrados em `data/raw/`:

```powershell
python src\load\etl_dengue_sql.py
```

O ETL cria as tabelas e dimensões necessárias. Arquivos já carregados com
sucesso são ignorados; para substituí-los, acrescente `--sobrescrever`.
Também é possível informar outra URL SQLAlchemy com `--db-url` ou pela variável
de ambiente `DATABASE_URL`. Bancos diferentes do SQLite podem exigir um driver
adicional.

## Notebook e testes

Abra `notebooks/01_exploracao_inicial.ipynb` no VS Code com o ambiente `.venv`
selecionado. O notebook carrega o CSV de 2019 e inclui uma célula para executar
a carga SQL.

Execute os testes com:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

## Dados, privacidade e licença

Este projeto transforma dados de saúde. Verifique as condições de uso e
redistribuição da fonte antes de compartilhar os dados; não publique CSVs,
bancos de dados, credenciais ou informações pessoais.

A licença do código ainda não foi definida. Antes da publicação, escolha uma
licença e substitua o conteúdo provisório de `LICENSE`. A documentação sobre as
fontes e os termos dos dados também precisa ser completada.
