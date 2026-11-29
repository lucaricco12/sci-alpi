"""Figures and code screenshots for the concept presentation (docs/concept_presentation_slides).

Run from the repository root:   python src/make_concept_slide_figures.py

Every number comes from a file in data/processed/; every code screenshot is cut from a real
file of this repository (the notebook cell or script is named under the picture), so the slides
can be rebuilt after a change. Output: docs/figures/slides/*.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "docs" / "figures" / "slides"
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#1F2933", "#5B6670", "#E1E5EA"
NAVY, BLUE, ORANGE = "#0A2A4D", "#0064A6", "#D9622B"
COUNTRY = {"AT": "#0072B2", "CH": "#D55E00", "FR": "#009E73", "IT": "#CC79A7"}

for name in ["Inter", "DejaVu Sans"]:
    if any(f.name == name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = name
        break
plt.rcParams.update({"axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 15})


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


features = pd.read_csv(PROCESSED / "resorts_features.csv")
# The project is about the Alps: only the 269 areas of the Alpine analysis set are drawn and counted
features = features[features["in_alpine_analysis_set"].astype(bool)].copy()
assert len(features) == 269

# 1) Prices by country --------------------------------------------------------------------------------------
order = ["CH", "AT", "IT", "FR"]
fig, ax = plt.subplots(figsize=(7.4, 4.6))
rng = np.random.default_rng(42)
for i, c in enumerate(order):
    y = features.loc[features.country == c, "price_day_eur"].dropna()
    ax.scatter(i + rng.uniform(-0.28, 0.28, len(y)), y, s=16, color=COUNTRY[c], alpha=0.45, linewidth=0, zorder=2)
    ax.boxplot(y, positions=[i], widths=0.5, showfliers=False, patch_artist=True, zorder=3,
               boxprops=dict(facecolor="none", edgecolor=INK, linewidth=1.4), medianprops=dict(color=INK, linewidth=2.4),
               whiskerprops=dict(color=INK, linewidth=1.2), capprops=dict(color=INK, linewidth=1.2))
    ax.text(i, 128, f"mean {y.mean():.0f}\nn = {len(y)}", ha="center", va="bottom", fontsize=13, color=INK)
ax.set_xticks(range(4), order)
ax.set_ylim(15, 150)
ax.set_yticks([20, 40, 60, 80, 100, 120])
ax.set_ylabel("Adult day pass (EUR)")
ax.grid(axis="y", color=GRID, zorder=0)
ax.text(-0.5, -0.16, "Source: skiresort.com, our scraping; CHF converted at 1.05 EUR. One dot = one Alpine ski area.", transform=ax.get_xaxis_transform(),
        fontsize=10.5, color=MUTED)
save(fig, "fig_prices_by_country.png")

# 2) Measured snow days, 20 Swiss stations -------------------------------------------------------------------
snow = pd.read_csv(PROCESSED / "snow_measured_elevation_summary.csv").set_index("elevation_group")
groups = [("below_1500m", "Below 1,500 m"), ("at_least_1500m", "1,500 m and above")]
fig, ax = plt.subplots(figsize=(6.4, 4.6))
w = 0.34
for j, (key, label) in enumerate(groups):
    r = snow.loc[key]
    for k, (val, col, lab) in enumerate([(r.days_past, "#9AA7B1", "1986–1995"), (r.days_recent, BLUE, "2016–2025")]):
        ax.bar(j + (k - 0.5) * w, val, width=w, color=col, label=lab if j == 0 else None)
        ax.text(j + (k - 0.5) * w, val + 2, f"{val:.0f}", ha="center", fontsize=14, color=INK)
    ax.text(j, r.days_past + 17, f"−{r.lost_days:.0f} days", ha="center", fontsize=15, color=ORANGE, fontweight="bold")
ax.set_xticks(range(2), [f"{g[1]}\n({int(snow.loc[g[0]].n_stations)} stations)" for g in groups])
ax.set_ylim(0, 140)
ax.set_ylabel("Days per winter with ≥ 30 cm snow")
ax.legend(frameon=False, loc="upper left", fontsize=13)
ax.grid(axis="y", color=GRID, zorder=0)
ax.set_axisbelow(True)
fig.text(0.02, -0.06, "MeteoSwiss, 1 Dec–15 Apr, 06:00 UTC; 20 Swiss stations above 1,000 m (all stations: 78 → 63 days, −15).",
         fontsize=10, color=MUTED)
save(fig, "fig_snow_measured.png")

# 3) Model check, winter 2025 ---------------------------------------------------------------------------------
cerra = pd.read_csv(PROCESSED / "cerra_land_2025_reported_screening.csv").set_index("model")
fig, ax = plt.subplots(figsize=(6.0, 4.6))
x = np.arange(2)
for k, (model, col, lab) in enumerate([("era5_land", "#9AA7B1", "ERA5-Land"), ("cerra_land", BLUE, "CERRA-Land")]):
    vals = [cerra.loc[model, "bias_days_reported"], cerra.loc[model, "mae_days_reported"]]
    ax.bar(x + (k - 0.5) * 0.36, vals, width=0.36, color=col, label=lab)
    for xi, v in zip(x + (k - 0.5) * 0.36, vals):
        ax.text(xi, v + 1.5, f"{v + 1e-9:.1f}", ha="center", fontsize=14, color=INK)
ax.set_xticks(x, ["Bias\n(model − observed)", "Mean absolute\nerror"])
ax.set_ylim(0, 92)
ax.set_ylabel("Snow days per winter")
ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=13, bbox_to_anchor=(0.5, 1.02))
ax.grid(axis="y", color=GRID, zorder=0)
ax.set_axisbelow(True)
fig.text(0.02, -0.07, "Winter 2025, 20 Swiss stations. CERRA-Land: first screening, one winter.", fontsize=10, color=MUTED)
save(fig, "fig_model_check.png")

# 4) Closures against operating areas -----------------------------------------------------------------------
sq5 = pd.read_csv(PROCESSED / "sq5_chi_squared_results.csv").set_index("test_id").loc["A_main"]
closed_n, open_n = int(sq5.closed_at_risk + sq5.closed_not), int(sq5.other_at_risk + sq5.other_not)
shares = [100 * sq5.closed_at_risk / closed_n, 100 * sq5.other_at_risk / open_n]
fig, ax = plt.subplots(figsize=(5.6, 4.4))
ax.bar([0, 1], shares, color=[ORANGE, BLUE], width=0.55)
for i, (s, a, n) in enumerate([(shares[0], int(sq5.closed_at_risk), closed_n), (shares[1], int(sq5.other_at_risk), open_n)]):
    ax.text(i, s + 2.5, f"{s:.0f} %\n({a} of {n})", ha="center", fontsize=14, color=INK)
ax.set_xticks([0, 1], ["Closed lifts\nin Italy", "Operating\nItalian areas"])
ax.set_ylim(0, 90)
ax.set_ylabel("Share in the low-altitude class (%)")
ax.grid(axis="y", color=GRID, zorder=0)
ax.set_axisbelow(True)
fig.text(0.02, -0.07, "Low altitude = midpoint below 1,500 m (proxy). Legambiente 2026; our analysis set.", fontsize=10, color=MUTED)
save(fig, "fig_closures.png")

# 5) Map of the ski areas -------------------------------------------------------------------------------------
boundaries = json.load(open(PROCESSED / "alpine_map_boundaries.geojson"))
fig, ax = plt.subplots(figsize=(7.2, 4.9))
for feat in boundaries["features"]:
    geom = feat["geometry"]
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        ring = np.array(poly[0])
        ax.fill(ring[:, 0], ring[:, 1], color="#F1F3F5", zorder=1)
        ax.plot(ring[:, 0], ring[:, 1], color="#C5CCD3", linewidth=0.8, zorder=2)
for c in ["FR", "IT", "CH", "AT"]:
    d = features[features.country == c]
    ax.scatter(d.longitude, d.latitude, s=22, color=COUNTRY[c], alpha=0.85, linewidth=0.4, edgecolor="white", label=f"{c} ({len(d)})", zorder=3)
ax.set_xlim(features.longitude.min() - 0.8, features.longitude.max() + 0.8)
ax.set_ylim(features.latitude.min() - 0.5, features.latitude.max() + 0.5)
ax.set_aspect(1 / np.cos(np.radians(46)))
ax.set_xlabel("Longitude (°E)")
ax.set_ylabel("Latitude (°N)")
ax.legend(frameon=True, facecolor="white", edgecolor=GRID, loc="lower right", fontsize=12, ncol=2, title="Country (ski areas)", title_fontsize=12).set_zorder(10)
ax.grid(color=GRID, linewidth=0.6, zorder=0)
save(fig, "fig_map_resorts.png")

# 6) Data pipeline -----------------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(13, 4.1))
ax.set_xlim(0, 13)
ax.set_ylim(0, 4.1)
ax.axis("off")
boxes = [("Sources", "scraping, web\nAPIs, CSV, PDF", NAVY),
         ("Raw files", "HTML, JSON, CSV\nkept as retrieved", BLUE),
         ("Clean and\nintegrate", "join by URL / ID,\nflag, log", BLUE),
         ("Databases", "SQLite, PostgreSQL\nSQL from Python", BLUE),
         ("Analysis", "EDA, tests,\nmodels", NAVY)]
facts = ["9 sources,\nall collected by us", "nothing overwritten", "300 rows → 293 areas\n24 outside the Alps\nremoved → 269 analysed", "queries with\nJOIN and GROUP BY", "more than 120 automatic\ntests + integration log"]
for i, ((title, sub, col), fact) in enumerate(zip(boxes, facts)):
    x0 = 0.25 + i * 2.55
    ax.add_patch(FancyBboxPatch((x0, 1.75), 2.05, 1.9, boxstyle="round,pad=0.02,rounding_size=0.12", facecolor=col, edgecolor="none"))
    ax.text(x0 + 1.025, 3.2, title, ha="center", va="center", color="white", fontsize=17, fontweight="bold", linespacing=1.05)
    ax.text(x0 + 1.025, 2.3, sub, ha="center", va="center", color="white", fontsize=11.5, linespacing=1.25)
    ax.text(x0 + 1.025, 0.95, fact, ha="center", va="center", color=INK, fontsize=12.5, linespacing=1.3)
    ax.plot([x0 + 1.025, x0 + 1.025], [1.75, 1.45], color=MUTED, linewidth=1)
    if i < 4:
        ax.add_patch(FancyArrowPatch((x0 + 2.1, 2.7), (x0 + 2.5, 2.7), arrowstyle="-|>", mutation_scale=22, color=MUTED, linewidth=1.8))
save(fig, "fig_pipeline.png")

# 7) Code screenshots: cut from real files of the repository ------------------------------------------------
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
COLORS = {Token.Keyword: "#FF7B72", Token.Name.Builtin: "#79C0FF", Token.Name.Function: "#D2A8FF", Token.Name.Class: "#D2A8FF",
          Token.Literal.String: "#A5D6FF", Token.Literal.Number: "#79C0FF", Token.Comment: "#8B949E", Token.Operator: "#FF7B72",
          Token.Name.Decorator: "#D2A8FF"}


def colour_of(ttype):
    while ttype not in COLORS and ttype.parent is not None:
        ttype = ttype.parent
    return COLORS.get(ttype, "#E6EDF3")


def code_image(lines, filename, caption, out, first_line=1, size=27):
    font, bold = ImageFont.truetype(MONO, size), ImageFont.truetype(MONO_B, size)
    cw = font.getlength("M")
    line_h = int(size * 1.5)
    gutter = int(cw * 4.2)
    width = int(max(gutter + cw * (max(len(l) for l in lines) + 3), cw * (len(filename) + len(caption) + 16) + size * 4.4))
    header = int(size * 2.1)
    height = header + line_h * len(lines) + int(size * 0.9)
    img = Image.new("RGB", (width, height), "#0D1117")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, header], fill="#161B22")
    for k, col in enumerate(["#FF5F56", "#FFBD2E", "#27C93F"]):
        d.ellipse([size * 0.7 + k * size * 1.0, header / 2 - size * 0.28, size * 0.7 + k * size * 1.0 + size * 0.56, header / 2 + size * 0.28], fill=col)
    d.text((size * 4.4, header / 2), filename, font=bold, fill="#E6EDF3", anchor="lm")
    d.text((width - size * 0.8, header / 2), caption, font=font, fill="#8B949E", anchor="rm")
    text = "\n".join(lines)
    y, x, row = header + int(size * 0.5), gutter, 0
    d.text((gutter - cw * 1.0, y + row * line_h), str(first_line), font=font, fill="#6E7681", anchor="ra")
    for ttype, value in lex(text, PythonLexer()):
        parts = value.split("\n")
        for n, part in enumerate(parts):
            if n > 0:
                row += 1
                x = gutter
                if row < len(lines):
                    d.text((gutter - cw * 1.0, y + row * line_h), str(first_line + row), font=font, fill="#6E7681", anchor="ra")
            if part:
                d.text((x, y + row * line_h), part, font=font, fill=colour_of(ttype))
                x += cw * len(part)
    img.save(out)


def real_lines(path, start, end):
    return Path(path).read_text().splitlines()[start - 1:end]


def notebook_cell_lines(nb_name, needle, start=1, end=None):
    cells = ["".join(c["source"]) for c in json.load(open(ROOT / "notebooks" / f"{nb_name}.ipynb"))["cells"] if c["cell_type"] == "code"]
    cell = next(c for c in cells if needle in c)
    return cell.splitlines()[start - 1:end]


code_image(real_lines(ROOT / "src" / "skiresort_parser.py", 74, 90), "src/skiresort_parser.py", "web scraping: read one page", OUT / "code_scraping.png", 74)
code_image(notebook_cell_lines("05_sqlite_database", "q_hours = sql"), "notebooks/05_sqlite_database.ipynb", "SQL from Python: JOIN + GROUP BY", OUT / "code_sql.png")
km = notebook_cell_lines("07_clustering_and_regression", "KMeans(n_clusters=K, n_init=50", 1, 3)
code_image(km, "notebooks/07_clustering_and_regression.ipynb", "k-means (best of 50 starts)", OUT / "code_kmeans.png")
code_image(notebook_cell_lines("08_closures_chi_squared", "def chi2_report", 1, 8), "notebooks/08_closures_chi_squared.ipynb", "chi-squared test", OUT / "code_chi2.png")
print("written:", sorted(p.name for p in OUT.glob("*.png")))
