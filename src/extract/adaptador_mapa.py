import argparse
from pathlib import Path
import pandas as pd
import requests
from sqlalchemy import create_engine, text


project_root = Path.cwd().resolve()

engine = create_engine(f"sqlite:///{project_root}/data/dengue.db")
output_dir = project_root / "data" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)
saida = project_root / "data" / "external" / "populacao_municipios.csv"


query = """
SELECT
    id_municip AS municipio,
    CAST(strftime('%Y', dt_notific) AS INTEGER) AS ano,
    COUNT(*) AS notificacoes,
    SUM(CASE WHEN TRIM(CAST(classi_fin AS TEXT)) IN ('10', '11', '12') THEN 1 ELSE 0 END) AS casos
FROM notificacoes_dengue
WHERE dt_notific IS NOT NULL
  AND id_municip IS NOT NULL
GROUP BY id_municip, ano
HAVING ano BETWEEN 2019 AND 2024
ORDER BY ano, casos DESC;
"""
df = pd.read_sql_query(text(query), engine, dtype={"municipio": str})

output_path = output_dir / "dengue_municipio_ano.csv"
df.to_csv(output_path, index=False)
print(f"Salvo em {output_path} ({len(df)} linhas | total de casos: {df['casos'].sum():,})")


parser = argparse.ArgumentParser()
parser.add_argument("--tabela", default="4714", help="ID da tabela do SIDRA (padrão: 4714)")
parser.add_argument("--variavel", default="93", help="ID da variável (93 = População residente)")
parser.add_argument("--periodo", default="2022", help="Período da consulta (padrão: 2022)")
args, _ = parser.parse_known_args()

url = f"https://apisidra.ibge.gov.br/values/t/{args.tabela}/n6/all/v/{args.variavel}/p/{args.periodo}"
print("Consultando:", url)

resp = requests.get(url, timeout=120)
resp.raise_for_status()
dados = resp.json()

cab = dados[0]
tab = pd.DataFrame(dados[1:])

def achar(rotulo_contem: str) -> str:
    for chave, rotulo in cab.items():
        if rotulo_contem.lower() in str(rotulo).lower():
            return chave
    raise SystemExit(f"Coluna com '{rotulo_contem}' não encontrada. Cabeçalho: {cab}")

c_valor = achar("Valor")
c_cod = achar("Município (Código)")
c_nome = achar("Município")

tab["populacao"] = pd.to_numeric(tab[c_valor], errors="coerce")
out = (
    pd.DataFrame({
        "cod_municipio": tab[c_cod].astype(str).str.strip().str.zfill(7),
        "municipio": tab[c_nome].astype(str).str.strip(),
        "populacao": tab["populacao"],
    })
    .dropna(subset=["populacao"])
    .drop_duplicates(subset=["cod_municipio"])
)
out["populacao"] = out["populacao"].astype(int)

if out.empty:
    raise RuntimeError(f"Nenhum registro de população retornado pela URL: {url}")

saida.parent.mkdir(parents=True, exist_ok=True)
out.sort_values("cod_municipio").to_csv(saida, index=False)
print(f"Salvo em {saida} ({len(out)} municípios)")