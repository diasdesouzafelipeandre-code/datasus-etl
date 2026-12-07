import sys
import unittest
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text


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


if __name__ == "__main__":
    unittest.main()
