
import json
import pandas as pd
import plotly.express as px
from geobr import read_municipality
from pathlib import Path


project_root = Path(__file__).resolve().parents[2]
csv_dengue = project_root / "data" / "processed" / "dengue_municipio_ano.csv"
csv_pop = project_root / "data" / "external" / "populacao_municipios.csv"
saida = project_root / "docs" / "mapa.html"
saida.parent.mkdir(parents=True, exist_ok=True)


df = pd.read_csv(csv_dengue, dtype={"municipio": str})
df["id6"] = df["municipio"].str[:6]
pop = pd.read_csv(csv_pop, dtype={"cod_municipio": str})
pop["id6"] = pop["cod_municipio"].str[:6]
df = df.merge(pop[["id6", "populacao"]], on="id6", how="left")
print("Municípios sem população:", df["populacao"].isna().sum())
df["valor"] = df["casos"] / df["populacao"] * 100_000
rotulo = "Incidência por 100 mil hab."

mun = read_municipality(code_muni="all", year=2022)

mun["id6"] = mun["code_muni"].astype(int).astype(str).str[:6]
mun = mun.to_crs(epsg=4326)

mun["geometry"] = mun.geometry.simplify(0.01, preserve_topology=True)
geojson = json.loads(mun[["id6", "geometry"]].to_json())

fora = set(df["id6"]) - set(mun["id6"])
print("Códigos do SINAN sem polígono:", len(fora), sorted(fora)[:10])


fig = px.choropleth_map(
    df.dropna(subset=["valor"]),
    geojson=geojson,
    featureidkey="properties.id6",
    locations="id6",
    color="valor",                                   
    animation_frame="ano",
    color_continuous_scale="YlOrRd",
    range_color=(0, df["valor"].quantile(0.95)),     
    labels={"valor": rotulo},
    hover_data={"casos": True, "notificacoes": True, "valor": ":.1f", "id6": False},
    center={"lat": -14.2, "lon": -51.9},
    zoom=3.2,
    map_style="carto-positron",
    opacity=0.8,
    title=f"Dengue por município de notificação — {rotulo}",
)
fig.write_html("docs/mapa.html", include_plotlyjs="cdn")

fig.write_html(saida, include_plotlyjs="cdn")
fig.show()

print(saida)