# =====================================================================
# ECO346 Lab - Part II   |   Registration No.: FA24-BED-094
# W2 (even N): Robinson projection beside Equal Earth  (Assignment 3 map)
# D1 (N mod 3 = 1): domestic remittances beside foreign remittances (Assignment 4 map)
# Works in Google Colab or Jupyter: run this ONE cell.
# Outputs: ECO346-LAB-FA24-BED-094/{code,figures}/  (+ results.txt)
# =====================================================================
import sys, subprocess, importlib

for _mod, _pip in [("geopandas", "geopandas"), ("pyogrio", "pyogrio"),
                   ("matplotlib", "matplotlib"), ("pandas", "pandas"),
                   ("numpy", "numpy"), ("pyproj", "pyproj"),
                   ("shapely", "shapely"), ("mapclassify", "mapclassify")]:
    try:
        importlib.import_module(_mod)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", _pip])

import os, io, re, tempfile, urllib.request, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import geopandas as gpd
import mapclassify as mc
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 50)
matplotlib.rcParams["svg.fonttype"] = "none"

# ---------------------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------------------
REG_NO = "FA24-BED-094"
N      = int(REG_NO[-3:])                       # 94
K_C    = ((N - 1) % 217) + 1                    # focus country row
K_D    = ((N - 1) % 126) + 1                    # focus district row
BASE   = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
U_WMAP = BASE + "geo/world_ne110.gpkg"
U_REM  = BASE + "external/wb_remittances_raw/API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
U_META = BASE + "external/wb_remittances_raw/Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
U_CTRY = BASE + "countries.csv"
U_DMAP = BASE + "geo/pak_districts_pslm2019.gpkg"
U_HH   = BASE + "pslm_hh_subset.csv"
U_COD  = BASE + "geo/pslm2019_district_codes.csv"

ROOT   = f"ECO346-LAB-{REG_NO}"
FIGDIR = os.path.join(ROOT, "figures")
CODDIR = os.path.join(ROOT, "code")
os.makedirs(FIGDIR, exist_ok=True)
os.makedirs(CODDIR, exist_ok=True)

LOG = []
def out(*a):
    s = " ".join(str(x) for x in a)
    print(s); LOG.append(s)
def hdr(t):
    out("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()
def read_csv_url(url, **kw):
    return pd.read_csv(io.StringIO(fetch(url).decode("utf-8-sig")), **kw)
def read_gpkg(url):
    raw = fetch(url)
    try:
        g = gpd.read_file(io.BytesIO(raw))
    except Exception:
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "f.gpkg")
            open(p, "wb").write(raw)
            g = gpd.read_file(p)
    if g.crs is None:
        g = g.set_crs(4326)
    return g.to_crs(4326)

try:                                            # save this cell's code into code/
    _src = get_ipython().user_ns["_ih"][-1]     # noqa: F821
    open(os.path.join(CODDIR, "lab_part2.py"), "w", encoding="utf-8").write(_src)
except Exception:
    pass

# =====================================================================
# PART A - W2: ROBINSON vs EQUAL EARTH  (Assignment 3 pipeline)
# =====================================================================
hdr("W2  Rebuild the Assignment 3 data (2023 remittances, % of GDP)")
world = read_gpkg(U_WMAP)
for c in ["ISO_A3", "ISO_A3_EH", "ADM0_A3", "CONTINENT"]:
    world[c] = world[c].astype(str).str.strip()
countries = read_csv_url(U_CTRY)
countries.columns = [c.strip() for c in countries.columns]
fc = countries.iloc[K_C - 1]
F_ISO, F_NAME = fc["iso3"].strip(), fc["country"].strip()
out(f"Focus country: row {K_C} of countries.csv = {F_NAME} ({F_ISO})")

rem = read_csv_url(U_REM, skiprows=4)
rem.columns = [str(c).strip() for c in rem.columns]
yrs = [c for c in rem.columns if re.fullmatch(r"\d{4}", c)]
long = rem.melt(id_vars=["Country Name", "Country Code"], value_vars=yrs,
                var_name="year", value_name="remit")
long["year"] = long["year"].astype(int)
long["remit"] = pd.to_numeric(long["remit"], errors="coerce")
meta = read_csv_url(U_META)
meta.columns = [c.strip() for c in meta.columns]
meta = meta[["Country Code", "Region"]]
meta["Region"] = meta["Region"].replace(r"^\s*$", np.nan, regex=True)
dat = long.merge(meta, on="Country Code", how="left")
dat = dat[dat["Region"].notna()]                         # aggregates removed
r23 = dat[(dat["year"] == 2023) & dat["remit"].notna()][["Country Code", "remit"]]
r23.columns = ["code", "remit23"]

KEY = "ISO_A3_EH"                                        # best key found in Assignment 3
world["key"] = np.where(world["ADMIN"] == "Kosovo", "XKX", world[KEY])   # Kosovo recode
world = world.merge(r23, left_on="key", right_on="code", how="left")
out(f"Map units with a 2023 value (best key {KEY}, Kosovo recoded): {int(world['remit23'].notna().sum())} of {len(world)}  "
    "(should be 144, as in Assignment 3)")

wn = world[world["CONTINENT"] != "Antarctica"].copy()
EE  = "EPSG:8857"
ROB = "ESRI:54030"                                       # Robinson
try:
    wn.to_crs(ROB)
except Exception:
    ROB = "+proj=robin +lon_0=0 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs"

hdr("W2  Continent share of area in Robinson (Antarctica excluded)")
ar = pd.DataFrame({"CONTINENT": wn["CONTINENT"].values,
                   "Robinson":     wn.to_crs(ROB).geometry.area.values,
                   "Equal Earth":  wn.to_crs(EE).geometry.area.values,
                   "Web Mercator": wn.to_crs("EPSG:3857").geometry.area.values})
tab = ar.groupby("CONTINENT").sum()
sh = (tab / tab.sum() * 100).round(1)[["Web Mercator", "Equal Earth", "Robinson"]]
sh = sh.sort_values("Equal Earth", ascending=False)
sh.loc["Total"] = sh.sum().round(1)
out(sh.to_string())
out(f"\nANSWER Q13 -> Africa's share in Robinson: {sh.loc['Africa', 'Robinson']}%  "
    f"(Equal Earth {sh.loc['Africa', 'Equal Earth']}%, Mercator {sh.loc['Africa', 'Web Mercator']}%)")
out(f"ANSWER Q13 -> Europe's share in Robinson: {sh.loc['Europe', 'Robinson']}%  "
    f"(Equal Earth {sh.loc['Europe', 'Equal Earth']}%, Mercator {sh.loc['Europe', 'Web Mercator']}%)")

fmask = world["key"] == F_ISO
if fmask.sum() == 0:
    F_USED, fmask = "PAK", world["key"] == "PAK"
    out(f"{F_NAME} has no map unit -> using Pakistan")
else:
    F_USED = F_NAME
a_rob = world[fmask].to_crs(ROB).geometry.area.sum()
a_ee  = world[fmask].to_crs(EE).geometry.area.sum()
out(f"ANSWER Q13 -> area of {F_USED} in Robinson / area in Equal Earth = {a_rob / a_ee:.2f}  "
    f"(Robinson {a_rob / 1e6:,.0f} km2 vs Equal Earth {a_ee / 1e6:,.0f} km2)")
out(f"Total mapped area, Robinson / Equal Earth: {tab['Robinson'].sum() / tab['Equal Earth'].sum():.3f}")

# --- the two maps (same palette and same classes as Assignment 3) -----------
BINS   = [0, 1, 2.5, 5, 10, 20, 100]
LABELS = ["< 1", "1 – 2.5", "2.5 – 5", "5 – 10", "10 – 20", "≥ 20"]
CMAP_S = ListedColormap(plt.get_cmap("YlGnBu")(np.linspace(0.12, 0.95, len(LABELS))))
NORM_S = BoundaryNorm(BINS, CMAP_S.N)
GRAY = "#c8c8c8"

def draw_w(ax, gdf, crs, title):
    g = gdf.to_crs(crs)
    g[g["remit23"].isna()].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.3)
    g[g["remit23"].notna()].plot(ax=ax, column="remit23", cmap=CMAP_S, norm=NORM_S,
                                 edgecolor="white", linewidth=0.3)
    ax.set_axis_off(); ax.set_title(title, fontsize=11, loc="left")

fig, axes = plt.subplots(1, 2, figsize=(16, 6.2))
draw_w(axes[0], wn, ROB, "A. Robinson (ESRI:54030)")
draw_w(axes[1], wn, EE,  "B. Equal Earth (EPSG:8857)")
hs = [Patch(facecolor=CMAP_S(i), edgecolor="none", label=LABELS[i]) for i in range(len(LABELS))]
hs.append(Patch(facecolor=GRAY, edgecolor="none", label="No data"))
axes[1].legend(handles=hs, title="Remittances received\n(% of GDP, 2023)", loc="lower left",
               frameon=False, fontsize=8, title_fontsize=8)
fig.suptitle("Personal remittances received (% of GDP), 2023: Robinson beside Equal Earth, same palette and classes\n"
             "Source: World Bank WDI (BX.TRF.PWKR.DT.GD.ZS); map: Natural Earth 1:110m", fontsize=11, x=0.01, ha="left")
fig.tight_layout(rect=[0, 0.04, 1, 0.92])
fig.text(0.01, 0.01, "Antarctica omitted. Gray = no data. Robinson is neither equal-area nor conformal; "
         "Equal Earth is equal-area.", fontsize=8)
p = os.path.join(FIGDIR, "fig_w2_robinson_vs_equal_earth.svg")
fig.savefig(p, format="svg"); plt.show(); out("saved ->", p)

# =====================================================================
# PART B - D1: DOMESTIC vs FOREIGN REMITTANCES (Assignment 4 pipeline)
# =====================================================================
hdr("D1  Rebuild the Assignment 4 data")
dmap = read_gpkg(U_DMAP)
dmap["dist_code"] = pd.to_numeric(dmap["dist_code"], errors="coerce").astype("Int64")
hh    = read_csv_url(U_HH)
codes = read_csv_url(U_COD)
codes.columns = [c.strip() for c in codes.columns]
fd = codes.iloc[K_D - 1]
D_CODE = int(fd["dist_code"])
out(f"Focus district: row {K_D} = {fd['pslm_name']} (dist_code {D_CODE})")

def district_share(df, col, weighted=True):
    """share of households with col > 0, missing values left out of the share."""
    v = df[df[col].notna()].copy()
    v["recv"] = (v[col] > 0).astype(float)
    w = v["hhweight"] if weighted else pd.Series(1.0, index=v.index)
    v["wr"] = v["recv"] * w; v["ww"] = w
    g = v.groupby("dist_code").agg(sw=("ww", "sum"), swr=("wr", "sum"), n_valid=("recv", "size")).reset_index()
    g["share"] = g["swr"] / g["sw"] * 100
    return g[["dist_code", "share", "n_valid"]]

n_hh = hh.groupby("dist_code").size().rename("n_hh").reset_index()
out(f"Missing hh_inc_remit_for: {int(hh['hh_inc_remit_for'].isna().sum())} | "
    f"missing hh_inc_remit_dom: {int(hh['hh_inc_remit_dom'].isna().sum())}")
fo = district_share(hh, "hh_inc_remit_for").rename(columns={"share": "foreign", "n_valid": "nv_for"})
do = district_share(hh, "hh_inc_remit_dom").rename(columns={"share": "domestic", "n_valid": "nv_dom"})
d = codes[["dist_code", "pslm_name"]].merge(n_hh, on="dist_code").merge(fo, on="dist_code").merge(do, on="dist_code")
out(f"Districts computed: {len(d)}")

def fj5(values):
    f = mc.FisherJenks(values, k=5)
    up = f.bins
    low = np.r_[values.min(), up[:-1]]
    lab = [f"{('%.1f' % low[0]) if i == 0 else ('> %.1f' % low[i])} to {up[i]:.1f}" for i in range(5)]
    return f.yb + 1, up, lab, f.counts

d["fcls"], f_up, f_lab, f_cnt = fj5(d["foreign"].values)
d["dcls"], d_up, d_lab, d_cnt = fj5(d["domestic"].values)

hdr("D1  Results")
out("FOREIGN (Assignment 4 check)  FJ upper breaks:", np.round(f_up, 3).tolist(), "| counts:", f_cnt.tolist())
out(f"   zero-share districts, foreign: {int((d['foreign'] == 0).sum())}   (should be 43)")
out("DOMESTIC  Fisher-Jenks (k = 5) lowest value:", round(float(d['domestic'].min()), 3))
out("DOMESTIC  Fisher-Jenks (k = 5) upper break values:", np.round(d_up, 3).tolist())
out("   class intervals:", d_lab)
out("   districts per class:", d_cnt.tolist())
n_zero_d = int((d["domestic"] == 0).sum())
out(f"ANSWER Q14 -> districts with a domestic share of exactly zero: {n_zero_d}")
fr = d[d["dist_code"] == D_CODE].iloc[0]
out(f"ANSWER Q14 -> focus district {fr['pslm_name']}: domestic share = {fr['domestic']:.2f}%  "
    f"(foreign share = {fr['foreign']:.2f}%), households = {int(fr['n_hh'])}")
out(f"ANSWER Q14 -> focus district's domestic Fisher-Jenks class: {int(fr['dcls'])}  "
    f"(foreign class was {int(fr['fcls'])})  interval: {d_lab[int(fr['dcls']) - 1]}")

out("\nExtra facts for the 100-word comparison:")
out(f"   median share, foreign {d['foreign'].median():.2f}% vs domestic {d['domestic'].median():.2f}%")
out(f"   mean of district shares, foreign {d['foreign'].mean():.2f}% vs domestic {d['domestic'].mean():.2f}%")
out(f"   max, foreign {d['foreign'].max():.1f}% vs domestic {d['domestic'].max():.1f}%")
out(f"   districts where domestic share > foreign share: {int((d['domestic'] > d['foreign']).sum())} of {len(d)}")
pm = dmap.dropna(subset=["dist_code"])[["dist_code", "pslm_prov"]].copy()
pm["dist_code"] = pm["dist_code"].astype(int)
d2 = d.merge(pm, on="dist_code")
pn = {1: "Khyber Pakhtunkhwa", 2: "Punjab", 3: "Sindh", 4: "Balochistan"}
zz = d2[d2["domestic"] == 0].groupby("pslm_prov").size()
out("   zero-domestic districts by province:", {pn[int(k)]: int(v) for k, v in zz.items()} if len(zz) else "none")
out("   median domestic share by province:",
    {pn[int(k)]: round(float(v), 1) for k, v in d2.groupby("pslm_prov")["domestic"].median().items()})
out("   median foreign share by province:",
    {pn[int(k)]: round(float(v), 1) for k, v in d2.groupby("pslm_prov")["foreign"].median().items()})
out("   correlation between the two district shares:", round(float(d["foreign"].corr(d["domestic"])), 2))

# --- maps ---------------------------------------------------------------------
PROJ = "+proj=aea +lat_1=24 +lat_2=36 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m +no_defs"
PAL  = ListedColormap(plt.get_cmap("YlOrRd")(np.linspace(0.12, 0.95, 5)))
mj = dmap.merge(d.drop(columns=["pslm_name"]), on="dist_code", how="left")
mj["small"] = mj["n_hh"] < 50
mj["f_c"] = (mj["fcls"] - 1).astype(float)
mj["d_c"] = (mj["dcls"] - 1).astype(float)
mj = mj.to_crs(PROJ)
out(f"\nMap units with a value: {int(mj['foreign'].notna().sum())} of {len(mj)}; "
    f"districts with fewer than 50 households: {int((mj['small'] == True).sum())}")

def draw_d(ax, gdf, col, labels, title):
    sv, ns = gdf[gdf[col].notna()], gdf[gdf[col].isna()]
    ns.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.4)
    sv.plot(ax=ax, column=col, cmap=PAL, vmin=-0.5, vmax=4.5, edgecolor="white", linewidth=0.3)
    pts = gdf[gdf["small"] == True].representative_point()
    ax.scatter(pts.x, pts.y, s=16, c="black", edgecolors="white", linewidths=0.6, zorder=5)
    for _, r in ns.iterrows():
        pt = r.geometry.representative_point()
        ax.annotate("not surveyed", (pt.x, pt.y), ha="center", va="center", fontsize=5.5,
                    color="#333333", zorder=6)
    ax.set_axis_off(); ax.set_title(title, fontsize=10.5, loc="left")
    hs = [Patch(facecolor=PAL(i / 4), edgecolor="none", label=labels[i]) for i in range(5)]
    hs.append(Patch(facecolor=GRAY, edgecolor="none", label="Not surveyed"))
    hs.append(Line2D([0], [0], marker="o", color="none", markerfacecolor="black",
                     markeredgecolor="white", markersize=6, label="Fewer than 50 households"))
    return hs

fig, axes = plt.subplots(1, 2, figsize=(16, 8))
h1 = draw_d(axes[0], mj, "f_c", f_lab, "A. Foreign remittances (Assignment 4 map), Fisher-Jenks, 5 classes")
axes[0].legend(handles=h1, title="Households receiving foreign\nremittances (%, survey-weighted)",
               loc="lower right", frameon=False, fontsize=8, title_fontsize=8)
h2 = draw_d(axes[1], mj, "d_c", d_lab, "B. Domestic remittances, Fisher-Jenks, 5 classes")
axes[1].legend(handles=h2, title="Households receiving domestic\nremittances (%, survey-weighted)",
               loc="lower right", frameon=False, fontsize=8, title_fontsize=8)
fig.suptitle("Share of households receiving foreign vs domestic remittances, Pakistan districts, 2019-20\n"
             "Source: PSLM 2019-20 household file (hhweight); district boundaries: course repository",
             fontsize=11.5, x=0.01, ha="left")
fig.tight_layout(rect=[0, 0.04, 1, 0.93])
fig.text(0.01, 0.01, "Projection: Albers Equal-Area Conic (24 N, 36 N; centre 70 E). Missing values left out of each share. "
         "Gray = not surveyed (Gilgit-Baltistan, Azad Jammu and Kashmir, five Balochistan districts).", fontsize=8)
p = os.path.join(FIGDIR, "fig_d1_domestic_vs_foreign.svg")
fig.savefig(p, format="svg"); plt.show(); out("saved ->", p)

open(os.path.join(ROOT, "results.txt"), "w", encoding="utf-8").write("\n".join(LOG))
hdr("DONE")
out("Folder:", os.path.abspath(ROOT)); out(sorted(os.listdir(FIGDIR)))

# Colab only: zip the folder so it can be uploaded to GitHub
try:
    import shutil
    from google.colab import files        # noqa
    shutil.make_archive(ROOT, "zip", ROOT)
    files.download(ROOT + ".zip")
except Exception:
    pass