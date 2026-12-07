from pathlib import Path

import pysus
import pandas as pd


project_root = Path(__file__).resolve().parents[2]
output_dir = project_root / "data" / "raw"
output_dir.mkdir(parents=True, exist_ok=True)

for year in range(2019, 2024):
    df = pysus.ftp.sinan(disease="DENG", year=year, as_dataframe=True)
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"PySUS não retornou um DataFrame para {year}.")

    output_path = output_dir / f"dengue_{year}.csv"
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"Arquivo salvo: {output_path}")

