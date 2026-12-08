import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, select, text


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.load import etl_dengue_sql as etl


class PrepararLoteParaSqlTests(unittest.TestCase):
    def test_batch_includes_created_timestamp_required_by_sql_table(self) -> None:
        raw = pd.DataFrame(
            {
                "TP_NOT": ["2"],
                "DT_NOTIFIC": ["20190101"],
            }
        )
        prepared = etl.preparar_lote_para_sql(raw, "dengue_test.csv")

        engine = create_engine("sqlite:///:memory:", future=True)
        etl.metadata.create_all(engine)
        prepared.to_sql(
            name="notificacoes_dengue",
            con=engine,
            if_exists="append",
            index=False,
        )

        with engine.connect() as conn:
            row = conn.execute(
                text("SELECT criado_em FROM notificacoes_dengue")
            ).one()

        self.assertIsNotNone(row.criado_em)
        engine.dispose()

    def test_populates_unit_dimension_by_unit_and_locality(self) -> None:
        engine = create_engine("sqlite:///:memory:", future=True)
        etl.metadata.create_all(engine)
        frame = pd.DataFrame(
            {
                "id_unidade": ["1234567", "1234567", "7654321", None],
                "sg_uf_not": ["32", "33", "32", "32"],
                "id_municip": ["3201209", "3304557", "3201209", "3201209"],
                "id_regiona": ["32001", "33001", "32001", "32001"],
            }
        )

        etl.popular_dim_unidade(engine, frame)
        etl.popular_dim_unidade(engine, frame)

        with engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT id_unidade, sg_uf_not, id_municip, id_regiona "
                    "FROM dim_unidade ORDER BY id_unidade, sg_uf_not"
                )
            ).all()

        self.assertEqual(
            rows,
            [
                ("1234567", "32", "3201209", "32001"),
                ("1234567", "33", "3304557", "33001"),
                ("7654321", "32", "3201209", "32001"),
            ],
        )
        engine.dispose()

    def test_backfills_unit_dimension_from_existing_notifications(self) -> None:
        engine = create_engine("sqlite:///:memory:", future=True)
        etl.metadata.create_all(engine)
        with engine.begin() as conn:
            conn.execute(
                etl.notificacoes_dengue.insert(),
                [
                    {
                        "arquivo_origem": "dengue_test.csv",
                        "tp_not": "2",
                        "id_unidade": "1234567",
                        "sg_uf_not": "32",
                        "id_municip": "3201209",
                        "id_regiona": "32001",
                    }
                ],
            )

        etl.popular_dim_unidade(engine)

        with engine.connect() as conn:
            row = conn.execute(
                text("SELECT id_unidade, sg_uf_not, id_municip, id_regiona FROM dim_unidade")
            ).one()

        self.assertEqual(row, ("1234567", "32", "3201209", "32001"))
        engine.dispose()

    def test_reimports_csv_when_database_rows_differ(self) -> None:
        engine = create_engine("sqlite:///:memory:", future=True)
        etl.metadata.create_all(engine)
        with tempfile.TemporaryDirectory() as temp_dir:
            caminho_csv = Path(temp_dir) / "dengue_test.csv"
            pd.DataFrame(
                {
                    "TP_NOT": ["2"],
                    "DT_NOTIFIC": ["20190101"],
                    "SG_UF_NOT": ["32"],
                    "ID_MUNICIP": ["3201209"],
                    "ID_REGIONA": ["32001"],
                    "ID_UNIDADE": ["1234567"],
                    "ANO_NASC": ["1988"],
                    "CS_SEXO": ["M"],
                    "CS_RACA": ["1"],
                    "CS_ESCOL_N": ["6"],
                    "DIABETES": ["2"],
                    "HIPERTENSA": ["1"],
                    "HOSPITALIZ": ["2"],
                    "DT_INTERNA": ["20190103"],
                    "TPAUTOCTO": ["1"],
                    "CLASSI_FIN": ["10"],
                    "EVOLUCAO": ["1"],
                    "DT_OBITO": [None],
                }
            ).to_csv(caminho_csv, index=False)

            self.assertEqual(
                etl.carregar_csv_para_sql(caminho_csv, engine, chunksize=1),
                1,
            )
            self.assertTrue(etl.csv_confere_com_banco(caminho_csv, engine, chunksize=1))
            self.assertEqual(
                etl.carregar_csv_para_sql(
                    caminho_csv,
                    engine,
                    chunksize=1,
                    verificar_consistencia=True,
                ),
                0,
            )

            with engine.begin() as conn:
                conn.execute(
                    etl.notificacoes_dengue.update().values(
                        dt_notific=date(2019, 1, 2)
                    )
                )

            self.assertEqual(
                etl.carregar_csv_para_sql(
                    caminho_csv,
                    engine,
                    chunksize=1,
                    verificar_consistencia=True,
                ),
                1,
            )
            with engine.connect() as conn:
                rows = conn.execute(
                    select(etl.notificacoes_dengue.c.dt_notific)
                ).scalars().all()

            self.assertEqual(rows, [date(2019, 1, 1)])
        engine.dispose()


if __name__ == "__main__":
    unittest.main()
