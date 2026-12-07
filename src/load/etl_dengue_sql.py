"""
Pipeline ETL para ingestão dos dados tratados de Dengue (SINAN/PySUS)
em banco de dados relacional (SQLite, PostgreSQL, MySQL) via SQLAlchemy.
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import pandas as pd
from sqlalchemy import (
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    SmallInteger,
    String,
    Table,
    Text,
    create_engine,
    delete,
    insert,
    select,
)
from sqlalchemy.engine import Engine


def encontrar_raiz_projeto(inicio: Optional[Path] = None) -> Path:
    """Sobe na árvore de diretórios até localizar o README.md do projeto."""
    pasta = (inicio or Path(__file__)).resolve()
    if pasta.is_file():
        pasta = pasta.parent

    while not (pasta / "README.md").is_file():
        if pasta.parent == pasta:
            return Path.cwd().resolve()
        pasta = pasta.parent
    return pasta


RAIZ_PROJETO = encontrar_raiz_projeto()
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))

from src.transform import dengue_schema as dengue  # noqa: E402


# ---------------------------------------------------------------------------
# Definição do Schema Relacional (SQLAlchemy Core)
# ---------------------------------------------------------------------------
metadata = MetaData()

dim_sexo = Table(
    "dim_sexo",
    metadata,
    Column("id_sexo", String(1), primary_key=True),
    Column("descricao", String(20), nullable=False),
)

dim_raca = Table(
    "dim_raca",
    metadata,
    Column("id_raca", String(1), primary_key=True),
    Column("descricao", String(30), nullable=False),
)

dim_escolaridade = Table(
    "dim_escolaridade",
    metadata,
    Column("id_escol", String(2), primary_key=True),
    Column("descricao", String(60), nullable=False),
)

dim_classificacao_final = Table(
    "dim_classificacao_final",
    metadata,
    Column("id_classi_fin", String(2), primary_key=True),
    Column("descricao", String(50), nullable=False),
)

dim_evolucao = Table(
    "dim_evolucao",
    metadata,
    Column("id_evolucao", String(1), primary_key=True),
    Column("descricao", String(40), nullable=False),
)

dim_sim_nao_ignorado = Table(
    "dim_sim_nao_ignorado",
    metadata,
    Column("id_codigo", String(1), primary_key=True),
    Column("descricao", String(20), nullable=False),
)

controle_importacoes = Table(
    "controle_importacoes",
    metadata,
    Column("id_carga", Integer, primary_key=True, autoincrement=True),
    Column("arquivo_origem", String(255), nullable=False, index=True),
    Column("total_registros", Integer, nullable=False, default=0),
    Column("status", String(20), nullable=False),
    Column("mensagem_erro", Text, nullable=True),
    Column(
        "executado_em",
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    ),
)

notificacoes_dengue = Table(
    "notificacoes_dengue",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("arquivo_origem", String(255), nullable=False, index=True),
    # Identificação
    Column("tp_not", String(2), nullable=False, default="2"),
    Column("dt_notific", Date, nullable=True, index=True),
    Column("sg_uf_not", String(2), nullable=True),
    Column("id_municip", String(7), nullable=True),
    Column("id_regiona", String(10), nullable=True),
    Column("id_unidade", String(15), nullable=True),
    # Demografia
    Column("ano_nasc", SmallInteger, nullable=True),
    Column("idade_anos", SmallInteger, nullable=True),
    Column("cs_sexo", String(1), ForeignKey("dim_sexo.id_sexo"), nullable=True),
    Column("cs_raca", String(1), ForeignKey("dim_raca.id_raca"), nullable=True),
    Column("cs_escol_n", String(2), ForeignKey("dim_escolaridade.id_escol"), nullable=True),
    # Comorbidades e Internação
    Column("diabetes", String(1), ForeignKey("dim_sim_nao_ignorado.id_codigo"), nullable=True),
    Column("hipertensa", String(1), ForeignKey("dim_sim_nao_ignorado.id_codigo"), nullable=True),
    Column("hospitaliz", String(1), ForeignKey("dim_sim_nao_ignorado.id_codigo"), nullable=True),
    Column("dt_interna", Date, nullable=True),
    # Epidemiologia e Desfecho
    Column("tpautocto", String(1), ForeignKey("dim_sim_nao_ignorado.id_codigo"), nullable=True),
    Column(
        "classi_fin",
        String(2),
        ForeignKey("dim_classificacao_final.id_classi_fin"),
        nullable=True,
    ),
    Column("evolucao", String(1), ForeignKey("dim_evolucao.id_evolucao"), nullable=True),
    Column("dt_obito", Date, nullable=True),
    Column(
        "criado_em",
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    ),
    Index("idx_dengue_geo_data", "sg_uf_not", "id_municip", "dt_notific"),
    Index("idx_dengue_desfecho_data", "classi_fin", "evolucao", "dt_notific"),
)


# ---------------------------------------------------------------------------
# Carga das Tabelas de Domínio
# ---------------------------------------------------------------------------
def popular_dimensoes(engine: Engine) -> None:
    """Insere os domínios do SINAN nas tabelas dim_* de forma idempotente."""
    dominios_sim_nao = {
        **dengue.MAPAS_DOMINIO["DIABETES"],
        **dengue.MAPAS_DOMINIO["TPAUTOCTO"],
    }

    carga_dimensoes = [
        (dim_sexo, "id_sexo", dengue.MAPAS_DOMINIO["CS_SEXO"]),
        (dim_raca, "id_raca", dengue.MAPAS_DOMINIO["CS_RACA"]),
        (dim_escolaridade, "id_escol", dengue.MAPAS_DOMINIO["CS_ESCOL_N"]),
        (dim_classificacao_final, "id_classi_fin", dengue.MAPAS_DOMINIO["CLASSI_FIN"]),
        (dim_evolucao, "id_evolucao", dengue.MAPAS_DOMINIO["EVOLUCAO"]),
        (dim_sim_nao_ignorado, "id_codigo", dominios_sim_nao),
    ]

    with engine.begin() as conn:
        for tabela, col_pk, mapa in carga_dimensoes:
            existentes = set(conn.execute(select(tabela.c[col_pk])).scalars().all())
            novos = [
                {col_pk: str(codigo), "descricao": descricao}
                for codigo, descricao in mapa.items()
                if str(codigo) not in existentes
            ]
            if novos:
                conn.execute(insert(tabela), novos)


# ---------------------------------------------------------------------------
# Transformação e Carga em Lotes
# ---------------------------------------------------------------------------
DOMINIOS_VALIDOS: dict[str, set[str]] = {
    "cs_sexo": set(dengue.MAPAS_DOMINIO["CS_SEXO"].keys()),
    "cs_raca": set(dengue.MAPAS_DOMINIO["CS_RACA"].keys()),
    "cs_escol_n": set(dengue.MAPAS_DOMINIO["CS_ESCOL_N"].keys()),
    "diabetes": set(dengue.MAPAS_DOMINIO["DIABETES"].keys()),
    "hipertensa": set(dengue.MAPAS_DOMINIO["HIPERTENSA"].keys()),
    "hospitaliz": set(dengue.MAPAS_DOMINIO["HOSPITALIZ"].keys()),
    "tpautocto": set(dengue.MAPAS_DOMINIO["TPAUTOCTO"].keys()),
    "classi_fin": set(dengue.MAPAS_DOMINIO["CLASSI_FIN"].keys()),
    "evolucao": set(dengue.MAPAS_DOMINIO["EVOLUCAO"].keys()),
}


def preparar_lote_para_sql(df_bruto: pd.DataFrame, nome_arquivo: str) -> pd.DataFrame:
    """Aplica o dengue_schema, normaliza FKs e prepara colunas para o banco SQL."""
    df = dengue.preparar_dataframe_dengue(
        df_bruto,
        incluir_idade_anos=True,
        decodificar_categorias=False,
    )

    df.columns = [c.lower() for c in df.columns]

    # Garante que códigos fora do domínio oficial não quebrem as Foreign Keys
    for col_fk, validos in DOMINIOS_VALIDOS.items():
        if col_fk in df.columns:
            serie = df[col_fk].astype("string").str.strip()
            df[col_fk] = serie.where(serie.isin(validos), other=pd.NA)

    # Converte colunas de data para objetos datetime.date nativos do Python
    for col_data in ("dt_notific", "dt_interna", "dt_obito"):
        if col_data in df.columns:
            df[col_data] = df[col_data].dt.date

    # Converte tipos anuláveis do Pandas para object/None antes do to_sql
    df["tp_not"] = df["tp_not"].astype("string").fillna("2")
    df["arquivo_origem"] = nome_arquivo
    df["criado_em"] = datetime.now(timezone.utc)

    for col in df.columns:
        if str(df[col].dtype) in ("category", "string", "Int64"):
            df[col] = df[col].astype("object")

    return df.where(pd.notnull(df), None)


def arquivo_ja_importado(engine: Engine, nome_arquivo: str) -> bool:
    """Verifica se o arquivo já possui carga concluída com sucesso."""
    stmt = (
        select(controle_importacoes.c.id_carga)
        .where(controle_importacoes.c.arquivo_origem == nome_arquivo)
        .where(controle_importacoes.c.status == "SUCESSO")
        .limit(1)
    )
    with engine.connect() as conn:
        return conn.execute(stmt).first() is not None


def carregar_csv_para_sql(
    caminho_csv: Path,
    engine: Engine,
    chunksize: int = 50_000,
    sobrescrever: bool = False,
) -> int:
    """Lê um CSV bruto em chunks, aplica o schema e insere no banco SQL."""
    nome_arquivo = caminho_csv.name

    if not sobrescrever and arquivo_ja_importado(engine, nome_arquivo):
        print(f"[PULADO] {nome_arquivo} já foi importado anteriormente.")
        return 0

    if sobrescrever:
        with engine.begin() as conn:
            conn.execute(
                delete(notificacoes_dengue).where(
                    notificacoes_dengue.c.arquivo_origem == nome_arquivo
                )
            )
            conn.execute(
                delete(controle_importacoes).where(
                    controle_importacoes.c.arquivo_origem == nome_arquivo
                )
            )

    total_inserido = 0
    print(f"[INICIANDO] Processando {nome_arquivo}...")

    try:
        leitor = pd.read_csv(
            caminho_csv,
            usecols=lambda c: c in dengue.COLUNAS_DENGUE,
            dtype=str,
            chunksize=chunksize,
        )

        for idx, chunk_bruto in enumerate(leitor, start=1):
            df_limpo = preparar_lote_para_sql(chunk_bruto, nome_arquivo)
            df_limpo.to_sql(
                name="notificacoes_dengue",
                con=engine,
                if_exists="append",
                index=False,
                chunksize=5_000,
            )
            total_inserido += len(df_limpo)
            print(f"  -> Lote {idx}: {total_inserido:,} registros inseridos...")

        with engine.begin() as conn:
            conn.execute(
                insert(controle_importacoes),
                [
                    {
                        "arquivo_origem": nome_arquivo,
                        "total_registros": total_inserido,
                        "status": "SUCESSO",
                        "mensagem_erro": None,
                    }
                ],
            )

        print(f"[CONCLUÍDO] {nome_arquivo}: {total_inserido:,} registros gravados no banco.")
        return total_inserido

    except Exception as exc:
        with engine.begin() as conn:
            conn.execute(
                insert(controle_importacoes),
                [
                    {
                        "arquivo_origem": nome_arquivo,
                        "total_registros": total_inserido,
                        "status": "ERRO",
                        "mensagem_erro": str(exc),
                    }
                ],
            )
        raise


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Carrega dados de Dengue (SINAN) tratados para banco SQL."
    )
    default_db = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{(RAIZ_PROJETO / 'data' / 'dengue.db').as_posix()}",
    )
    parser.add_argument(
        "--db-url",
        default=default_db,
        help="URL de conexão SQLAlchemy (ex: postgresql+psycopg2://user:pass@localhost/dengue)",
    )
    parser.add_argument(
        "--arquivo",
        type=Path,
        default=None,
        help="Caminho para um CSV específico (padrão: todos os data/raw/dengue_*.csv)",
    )
    parser.add_argument(
        "--chunksize",
        type=int,
        default=50_000,
        help="Quantidade de linhas lidas por lote do CSV (padrão: 50000)",
    )
    parser.add_argument(
        "--sobrescrever",
        action="store_true",
        help="Reimporta arquivos já marcados como SUCESSO substituindo registros anteriores.",
    )
    args = parser.parse_args()

    engine = create_engine(args.db_url, future=True)
    metadata.create_all(engine)
    popular_dimensoes(engine)

    if args.arquivo:
        arquivos = [args.arquivo]
    else:
        pasta_raw = RAIZ_PROJETO / "data" / "raw"
        arquivos = sorted(pasta_raw.glob("dengue_*.csv"))

    if not arquivos:
        raise FileNotFoundError("Nenhum arquivo CSV encontrado para importação.")

    for csv_path in arquivos:
        carregar_csv_para_sql(
            caminho_csv=csv_path,
            engine=engine,
            chunksize=args.chunksize,
            sobrescrever=args.sobrescrever,
        )


if __name__ == "__main__":
    main()
