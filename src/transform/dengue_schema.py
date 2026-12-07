"""
Transformação, esquema, dicionários de domínio e validação para dados do SINAN
para dados de notificação de Dengue do SINAN/PySUS.
"""

from datetime import date
from typing import Literal, Optional

import pandas as pd
from pydantic import BaseModel, Field, computed_field


# Lista ordenada das colunas selecionadas
COLUNAS_DENGUE: list[str] = [
    "TP_NOT",
    "DT_NOTIFIC",
    "SG_UF_NOT",
    "ID_MUNICIP",
    "ID_REGIONA",
    "ID_UNIDADE",
    "ANO_NASC",
    "CS_SEXO",
    "CS_RACA",
    "CS_ESCOL_N",
    "DIABETES",
    "HIPERTENSA",
    "HOSPITALIZ",
    "DT_INTERNA",
    "TPAUTOCTO",
    "CLASSI_FIN",
    "EVOLUCAO",
    "DT_OBITO",
]

# Tipagem ideal para padronização em DataFrames Pandas
SCHEMA_PANDAS: dict[str, str] = {
    # Identificação
    "TP_NOT": "category",
    "DT_NOTIFIC": "datetime64[ns]",
    "SG_UF_NOT": "category",
    "ID_MUNICIP": "string",
    "ID_REGIONA": "string",
    "ID_UNIDADE": "string",
    # Demografia
    "ANO_NASC": "Int64",
    "CS_SEXO": "category",
    "CS_RACA": "category",
    "CS_ESCOL_N": "category",
    # Comorbidades e Internação
    "DIABETES": "category",
    "HIPERTENSA": "category",
    "HOSPITALIZ": "category",
    "DT_INTERNA": "datetime64[ns]",
    # Epidemiologia e Desfecho
    "TPAUTOCTO": "category",
    "CLASSI_FIN": "category",
    "EVOLUCAO": "category",
    "DT_OBITO": "datetime64[ns]",
}

# Dicionários de domínio para decodificação dos valores categóricos
MAPAS_DOMINIO: dict[str, dict[str, str]] = {
    "TP_NOT": {
        "2": "Individual",
    },
    "CS_SEXO": {
        "M": "Masculino",
        "F": "Feminino",
        "I": "Ignorado",
    },
    "CS_RACA": {
        "1": "Branca",
        "2": "Preta",
        "3": "Amarela",
        "4": "Parda",
        "5": "Indígena",
        "9": "Ignorado",
    },
    "CS_ESCOL_N": {
        "0": "Analfabeto",
        "1": "1ª a 4ª série incompleta do EF",
        "2": "4ª série completa do EF",
        "3": "5ª a 8ª série incompleta do EF",
        "4": "Ensino fundamental completo",
        "5": "Ensino médio incompleto",
        "6": "Ensino médio completo",
        "7": "Educação superior incompleta",
        "8": "Educação superior completa",
        "9": "Ignorado",
        "10": "Não se aplica",
    },
    "DIABETES": {
        "1": "Sim",
        "2": "Não",
        "9": "Ignorado",
    },
    "HIPERTENSA": {
        "1": "Sim",
        "2": "Não",
        "9": "Ignorado",
    },
    "HOSPITALIZ": {
        "1": "Sim",
        "2": "Não",
        "9": "Ignorado",
    },
    "TPAUTOCTO": {
        "1": "Sim",
        "2": "Não",
        "3": "Indeterminado",
    },
    "CLASSI_FIN": {
        "5": "Descartado",
        "10": "Dengue",
        "11": "Dengue com Sinais de Alarme",
        "12": "Dengue Grave",
        "13": "Chikungunya",
    },
    "EVOLUCAO": {
        "1": "Cura",
        "2": "Óbito pelo agravo",
        "3": "Óbito por outras causas",
        "4": "Óbito em investigação",
        "9": "Ignorado",
    },
}


class NotificacaoDengue(BaseModel):
    """Modelo de validação registro a registro para notificação de Dengue (SINAN)."""

    # Identificação
    TP_NOT: str = Field(default="2", description="Tipo de notificação (2 = Individual)")
    DT_NOTIFIC: date = Field(..., description="Data da notificação")
    SG_UF_NOT: str = Field(..., max_length=2, description="UF de notificação")
    ID_MUNICIP: str = Field(..., min_length=6, max_length=7, description="Código IBGE do município")
    ID_REGIONA: Optional[str] = Field(None, description="Código da Regional de Saúde")
    ID_UNIDADE: Optional[str] = Field(None, description="Código CNES da unidade notificadora")

    # Demografia
    ANO_NASC: Optional[int] = Field(None, description="Ano de nascimento do paciente")
    CS_SEXO: Literal["M", "F", "I"] = Field("I", description="Sexo do paciente")
    CS_RACA: Optional[str] = Field("9", description="Raça/Cor (1-5, 9)")
    CS_ESCOL_N: Optional[str] = Field("9", description="Escolaridade (0-10)")

    # Comorbidades e Internação
    DIABETES: Optional[str] = Field("9", description="1=Sim, 2=Não, 9=Ignorado")
    HIPERTENSA: Optional[str] = Field("9", description="1=Sim, 2=Não, 9=Ignorado")
    HOSPITALIZ: Optional[str] = Field("9", description="1=Sim, 2=Não, 9=Ignorado")
    DT_INTERNA: Optional[date] = Field(None, description="Data da internação hospitalar")

    # Epidemiologia e Desfecho
    TPAUTOCTO: Optional[str] = Field("3", description="1=Sim, 2=Não, 3=Indeterminado")
    CLASSI_FIN: Optional[str] = Field(None, description="Classificação final do caso")
    EVOLUCAO: Optional[str] = Field("9", description="Evolução do caso")
    DT_OBITO: Optional[date] = Field(None, description="Data do óbito")

    @computed_field
    @property
    def idade_anos(self) -> Optional[int]:
        """Estima a idade no ano da notificação a partir de ANO_NASC."""
        if self.ANO_NASC is None:
            return None
        idade = self.DT_NOTIFIC.year - self.ANO_NASC
        return idade if idade >= 0 else None

def preparar_dataframe_dengue(
    df_bruto: pd.DataFrame,
    incluir_idade_anos: bool = True,
    decodificar_categorias: bool = False,
) -> pd.DataFrame:
    """
    Filtra, limpa e aplica a tipagem padronizada em um DataFrame bruto do PySUS.
    """
    colunas_presentes = [c for c in COLUNAS_DENGUE if c in df_bruto.columns]
    df = df_bruto[colunas_presentes].copy()

    # Normaliza strings vazias e espaços em branco vindos do .dbc
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .replace({"": pd.NA, "None": pd.NA, "nan": pd.NA, "NaN": pd.NA})
        )

    # Converte colunas de data
    for col_data in ["DT_NOTIFIC", "DT_INTERNA", "DT_OBITO"]:
        if col_data in df.columns:
            valores_data = (
                df[col_data]
                .astype("string")
                .str.strip()
                .str.replace(r"\.0+$", "", regex=True)
            )
            df[col_data] = pd.to_datetime(
                valores_data,
                format="mixed",
                errors="coerce",
            )

    if "ANO_NASC" in df.columns:
        df["ANO_NASC"] = pd.to_numeric(df["ANO_NASC"], errors="coerce").astype("Int64")
        if incluir_idade_anos and "DT_NOTIFIC" in df.columns:
            ano_notificacao = df["DT_NOTIFIC"].dt.year.astype("Int64")
            idade_anos = ano_notificacao - df["ANO_NASC"]
            df["IDADE_ANOS"] = idade_anos.where(idade_anos.ge(0).fillna(False))

    for col_id in ("ID_MUNICIP", "ID_REGIONA", "ID_UNIDADE"):
        if col_id in df.columns:
            df[col_id] = (
                df[col_id]
                .astype("string")
                .str.strip()
                .str.replace(r"^([+-]?\d+)\.0+$", r"\1", regex=True)
            )

    # Aplica tipos finais e opcionalmente substitui códigos pelos rótulos
    for col, dtype in SCHEMA_PANDAS.items():
        if col not in df.columns or dtype == "datetime64[ns]":
            continue
        if decodificar_categorias and col in MAPAS_DOMINIO:
            codigos = (
                df[col]
                .astype("string")
                .str.strip()
                .str.replace(r"^([+-]?\d+)\.0+$", r"\1", regex=True)
            )
            rotulos = codigos.map(MAPAS_DOMINIO[col]).fillna(codigos)
            df[col] = rotulos.astype("category")
        else:
            df[col] = df[col].astype(dtype)

    return df