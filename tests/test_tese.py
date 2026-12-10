from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
arquivos = sorted((root / "data" / "raw").glob("dengue_*.csv"))
NECESSARIAS = {"ID_MUNICIP", "ID_MN_RESI", "COMUNINF", "COUFINF", "TPAUTOCTO", "CLASSI_FIN"}

def cod6(s):
    """Normaliza código de município para 6 dígitos; vazio/inválido vira NA."""
    s = s.astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
    s = s.where(s.str.fullmatch(r"\d{6,7}"), pd.NA)
    return s.str[:6]

linhas = []
for arq in arquivos:
    cab = pd.read_csv(arq, nrows=0).columns
    faltam = NECESSARIAS - set(cab)
    if faltam:
        raise SystemExit(f"{arq.name}: faltam colunas {sorted(faltam)}")
    for lote in pd.read_csv(arq, usecols=list(NECESSARIAS), dtype=str, chunksize=500_000):
        d = pd.DataFrame({
            "notif": cod6(lote["ID_MUNICIP"]),
            "resid": cod6(lote["ID_MN_RESI"]),
            "infec": cod6(lote["COMUNINF"]),
            "autoc": lote["TPAUTOCTO"].fillna("vazio").str.strip(),
            "classi": pd.to_numeric(lote["CLASSI_FIN"], errors="coerce"),
        })
        d["arquivo"] = arq.stem
        d["caso"] = d["classi"].isin([10, 11, 12])
        d["notif_eq_resid"] = (d["notif"] == d["resid"]).where(d["notif"].notna() & d["resid"].notna())
        d["notif_eq_infec"] = (d["notif"] == d["infec"]).where(d["notif"].notna() & d["infec"].notna())
        d["resid_eq_infec"] = (d["resid"] == d["infec"]).where(d["resid"].notna() & d["infec"].notna())
        d["infec_preenchido"] = d["infec"].notna()
        linhas.append(d.groupby(["arquivo", "caso", "autoc"], dropna=False).agg(
            n=("notif", "size"),
            n_ne_r=("notif_eq_resid", "count"), ok_ne_r=("notif_eq_resid", "sum"),
            n_ne_i=("notif_eq_infec", "count"), ok_ne_i=("notif_eq_infec", "sum"),
            n_re_i=("resid_eq_infec", "count"), ok_re_i=("resid_eq_infec", "sum"),
            infec_preench=("infec_preenchido", "sum"),
        ).reset_index())

r = pd.concat(linhas).groupby(["arquivo", "caso", "autoc"]).sum().reset_index()

def pct(a, b): return (100 * a / b).round(1)

tot = r.groupby("caso")[["n", "n_ne_r", "ok_ne_r", "n_ne_i", "ok_ne_i",
                         "n_re_i", "ok_re_i", "infec_preench"]].sum()
resumo = pd.DataFrame({
    "registros": tot["n"],
    "% notif = residência": pct(tot["ok_ne_r"], tot["n_ne_r"]),
    "% local infecção preenchido": pct(tot["infec_preench"], tot["n"]),
    "% notif = infecção (entre preenchidos)": pct(tot["ok_ne_i"], tot["n_ne_i"]),
    "% residência = infecção (entre preenchidos)": pct(tot["ok_re_i"], tot["n_re_i"]),
})
print(resumo.to_string())

print("\nTPAUTOCTO (todas as notificações):")
aut = r.groupby("autoc")["n"].sum()
print(pd.DataFrame({"n": aut, "%": pct(aut, aut.sum())}).to_string())