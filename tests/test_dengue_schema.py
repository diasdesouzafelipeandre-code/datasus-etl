from datetime import date
import importlib.util
from pathlib import Path
import unittest

import pandas as pd


SCHEMA_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "transform"
    / "dengue_schema.py"
)
SPEC = importlib.util.spec_from_file_location("dengue_schema", SCHEMA_PATH)
if SPEC is None or SPEC.loader is None:
    raise ImportError(f"Não foi possível carregar o esquema em {SCHEMA_PATH}")

dengue_schema = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(dengue_schema)


class PrepararDataFrameDengueTests(unittest.TestCase):
    def test_parses_integer_dates_as_calendar_dates(self) -> None:
        raw = pd.DataFrame(
            {
                "DT_NOTIFIC": [20191128, 20191129, None],
                "DT_INTERNA": [20191127.0, None, None],
                "DT_OBITO": [None, None, 20191201.0],
            }
        )

        prepared = dengue_schema.preparar_dataframe_dengue(raw)

        self.assertEqual(prepared.loc[0, "DT_NOTIFIC"], pd.Timestamp("2019-11-28"))
        self.assertEqual(prepared.loc[0, "DT_INTERNA"], pd.Timestamp("2019-11-27"))
        self.assertEqual(prepared.loc[2, "DT_OBITO"], pd.Timestamp("2019-12-01"))
        self.assertTrue(pd.isna(prepared.loc[2, "DT_NOTIFIC"]))

    def test_decodes_float_codes_and_preserves_unmapped_values(self) -> None:
        raw = pd.DataFrame(
            {
                "CS_ESCOL_N": [6.0, None, 11.0],
                "DIABETES": [2.0, None, 0.0],
            }
        )

        prepared = dengue_schema.preparar_dataframe_dengue(
            raw,
            incluir_idade_anos=False,
            decodificar_categorias=True,
        )

        self.assertEqual(prepared.loc[0, "CS_ESCOL_N"], "Ensino médio completo")
        self.assertEqual(prepared.loc[0, "DIABETES"], "Não")
        self.assertEqual(prepared.loc[2, "CS_ESCOL_N"], "11")
        self.assertEqual(prepared.loc[2, "DIABETES"], "0")
        self.assertTrue(pd.isna(prepared.loc[1, "CS_ESCOL_N"]))
        self.assertTrue(pd.isna(prepared.loc[1, "DIABETES"]))

    def test_keeps_identifiers_as_strings_without_float_suffixes(self) -> None:
        raw = pd.DataFrame(
            {
                "ID_MUNICIP": [3201209, None],
                "ID_REGIONA": [32004.0, None],
                "ID_UNIDADE": ["9132813.0", None],
            }
        )

        prepared = dengue_schema.preparar_dataframe_dengue(
            raw,
            incluir_idade_anos=False,
        )

        for column in ("ID_MUNICIP", "ID_REGIONA", "ID_UNIDADE"):
            self.assertEqual(str(prepared[column].dtype), "string")
            self.assertTrue(pd.isna(prepared.loc[1, column]))
        self.assertEqual(prepared.loc[0, "ID_MUNICIP"], "3201209")
        self.assertEqual(prepared.loc[0, "ID_REGIONA"], "32004")
        self.assertEqual(prepared.loc[0, "ID_UNIDADE"], "9132813")

    def test_pydantic_model_keeps_identifiers_as_strings(self) -> None:
        notification = dengue_schema.NotificacaoDengue(
            DT_NOTIFIC=date(2019, 11, 28),
            SG_UF_NOT="32",
            ID_MUNICIP="3201209",
            ID_REGIONA="32004",
            ID_UNIDADE="9132813",
        )

        self.assertIsInstance(notification.ID_MUNICIP, str)
        self.assertIsInstance(notification.ID_REGIONA, str)
        self.assertIsInstance(notification.ID_UNIDADE, str)

    def test_dataframe_calculates_age_from_birth_year(self) -> None:
        raw = pd.DataFrame(
            {
                "DT_NOTIFIC": [20191128, 20191128, 20191128, 20191128],
                "ANO_NASC": [1988.0, 2019.0, None, 2020.0],
                "NU_IDADE_N": [4031, 4031, 4031, 4031],
            }
        )

        prepared = dengue_schema.preparar_dataframe_dengue(raw)

        self.assertEqual(prepared.loc[0, "IDADE_ANOS"], 31)
        self.assertEqual(prepared.loc[1, "IDADE_ANOS"], 0)
        self.assertTrue(pd.isna(prepared.loc[2, "IDADE_ANOS"]))
        self.assertTrue(pd.isna(prepared.loc[3, "IDADE_ANOS"]))
        self.assertEqual(str(prepared["IDADE_ANOS"].dtype), "Int64")
        self.assertNotIn("NU_IDADE_N", prepared.columns)

    def test_model_calculates_age_from_birth_year(self) -> None:
        notification = dengue_schema.NotificacaoDengue(
            DT_NOTIFIC=date(2019, 11, 28),
            SG_UF_NOT="32",
            ID_MUNICIP="3201209",
            ANO_NASC=1988,
        )

        self.assertEqual(notification.idade_anos, 31)


if __name__ == "__main__":
    unittest.main()
