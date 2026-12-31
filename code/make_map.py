"""Draws docs/double-exposure-map.png: one circle for each region, sized by people.
Needs raw/natural_earth/ (code/download.py). Run after build_data.py: python3 code/make_map.py"""
import csv
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PathCollection
from matplotlib.patches import Rectangle
from matplotlib.path import Path as MPath
from matplotlib.patheffects import withStroke

from results import GROUPS, ROOT, groups, people, regions

INK, GREY = "#1b2a3d", "#5a6470"
COLOUR = {"Both": "#24508a", "Climate risk only": "#d9b36a", "Transition only": "#8a95a1", "Neither": "#d3d8dd"}
LABEL = {"Both": "Both", "Climate risk only": "High climate risk only", "Transition only": "Just Transition Fund only", "Neither": "Neither"}
SIZE = 92  # square points for each million people
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Arial"], "text.color": INK})


def place(longitude, latitude, centre=(10, 52)):
    """Kilometres from the centre of the map, in Lambert's equal-area projection."""
    a, b, a0, b0 = (np.radians(np.asarray(v, float)) for v in (longitude, latitude, *centre))
    k = 6371 * np.sqrt(2 / (1 + np.sin(b0) * np.sin(b) + np.cos(b0) * np.cos(b) * np.cos(a - a0)))
    return k * np.cos(b) * np.sin(a - a0), k * (np.cos(b0) * np.sin(b) - np.sin(b0) * np.cos(b) * np.cos(a - a0))


def outline(geometry):
    v, c = [], []
    for polygon in [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]:
        for ring in polygon:
            ring = np.array(ring)[:, :2]
            if (ring[:, 0] > -30).all() and (ring[:, 0] < 60).all() and (ring[:, 1] > 20).all():  # Europe and its neighbours
                v += list(zip(*place(ring[:, 0], ring[:, 1]))); c += [MPath.MOVETO] + [MPath.LINETO] * (len(ring) - 2) + [MPath.CLOSEPOLY]
    return MPath(v, c) if v else None


R = regions(); G = groups(R)
point = {r["code"]: place(float(r["longitude"]), float(r["latitude"])) for r in csv.DictReader((ROOT / "data/region_points.csv").open(encoding="utf-8"))}
missing = {r["code"] for r in R} - set(point); assert not missing, missing
EU = {{"EL": "GR"}.get(r["country"], r["country"]) for r in R} | {"AX"}  # Natural Earth lists the Finnish islands of Åland on their own
land = {True: [], False: [], "Cyprus": []}
for f in json.loads((ROOT / "raw/natural_earth/ne_50m_admin_0_countries.geojson").read_text(encoding="utf-8"))["features"]:
    shape = outline(f["geometry"])
    island = f["properties"]["ADM0_A3"] in ("CYP", "CYN")  # Cyprus is drawn as one island
    if shape: land["Cyprus" if island else f["properties"]["ISO_A2_EH"] in EU].append(shape)
assert len(land[True]) == 27 and len(land["Cyprus"]) == 2, (len(land[True]), len(land["Cyprus"]))

fig = plt.figure(figsize=(10, 8.6), dpi=200, facecolor="white")
ax = fig.add_axes([0.0, 0.075, 0.745, 0.755]); ax.set_xlim(-2070, 2230); ax.set_ylim(-1960, 1790); ax.set_aspect("equal", anchor="W"); ax.axis("off")
for part, face, edge in ((False, "#f6f7f8", "#f6f7f8"), ("Cyprus", "#eceef0", "#eceef0"), (True, "#eceef0", "#ffffff")):  # borders between EU countries only
    ax.add_collection(PathCollection(land[part], facecolor=face, edgecolor=edge, linewidth=0.7))
for g in reversed(GROUPS):
    rows = sorted(G[g], key=lambda r: -r["people"])  # small circles on top of large ones
    ax.scatter(*zip(*(point[r["code"]] for r in rows)), s=[r["people"] / 1e6 * SIZE for r in rows], color=COLOUR[g], edgecolor="white", linewidth=0.35)

for name, codes, dx, dy, ha in (("Western Macedonia", ("EL531", "EL532", "EL533"), -290, 175, "center"), ("Taranto", ("ITF43",), 70, -190, "left"), ("Sulcis", ("ITG2H",), -150, -90, "right"), ("Gorj", ("RO412",), -70, 165, "center"),
                                ("Heves", ("HU312",), 60, 170, "left"), ("Teruel", ("ES242",), 20, 195, "center"), ("León, Palencia", ("ES413",), 80, 290, "center"), ("Porto\narea", ("PT11A",), -105, 105, "right"), ("Istria", ("HR036",), -40, 210, "center"),
                                ("Crete", ("EL431", "EL432", "EL433", "EL434"), -210, -70, "right"), ("Cyprus", ("CY000",), -40, 150, "center"), ("Malta", ("MT001",), 120, -50, "left")):
    x, y = np.mean([point[c] for c in codes], axis=0)
    ax.annotate(name, (x, y), (x + dx, y + dy), ha=ha, va="center", fontsize=9.6, color=INK, path_effects=[withStroke(linewidth=2.4, foreground="white")],
                arrowprops={"arrowstyle": "-", "color": INK, "linewidth": 0.6, "shrinkA": 1, "shrinkB": 2})

fig.text(0.035, 0.936, "The map of the Just Transition Fund says little about climate risk", family="Georgia", weight="bold", fontsize=19, va="center", linespacing=1.15)
fig.text(0.035, 0.876, "Each circle is one of 1,152 small regions of the EU, sized by people. High climate risk: a larger share of people\nexposed and a higher heat death rate than the EU average, both at 2°C of global warming.", fontsize=11, color=GREY, va="center", linespacing=1.35)

bx = fig.add_axes([0.735, 0.46, 0.235, 0.35]); bx.set_xlim(0, 300); bx.set_ylim(-0.35, 4.05); bx.axis("off")
bx.text(0, 4.0, "Million people (regions)", fontsize=10.5, color=GREY, va="center")
for i, g in enumerate(GROUPS):
    y = 3.1 - i; v = people(G[g]) / 1e6; bold = "bold" if g == "Both" else "normal"
    bx.text(0, y + 0.27, LABEL[g], fontsize=11.5, weight=bold, va="center")
    bx.add_patch(Rectangle((0, y - 0.22), v, 0.3, facecolor=COLOUR[g], edgecolor="none"))
    bx.text(8 if v > 200 else v + 6, y - 0.07, f"{v:.0f}  ({len(G[g])})", fontsize=11.5, weight=bold, va="center")
sx = fig.add_axes([0.735, 0.34, 0.235, 0.09]); sx.set_xlim(0, 300); sx.set_ylim(0, 1); sx.axis("off")
sx.text(0, 0.95, "Size of a circle", fontsize=10.5, color=GREY, va="center")
for x, m in ((23, 5), (170, 1)):
    sx.scatter([x], [0.42], s=m * SIZE, color=COLOUR["Transition only"], edgecolor="white", linewidth=0.35); sx.text(x + (30 if m == 5 else 18), 0.42, f"{m} million", fontsize=10.5, va="center")
fig.text(0.035, 0.034, "Sources: Joint Research Centre and European Commission (climate), European Committee of the Regions (territories of the fund), Eurostat (people).\n"
         "Places: © European Union - GISCO, 2024, postal code point dataset, Licence CC-BY-SA 4.0. Borders: Natural Earth.\n"
         "The fund often supports only part of a region. No climate data for the outermost regions.", fontsize=8.4, color=GREY, va="center", linespacing=1.35)
(ROOT / "docs").mkdir(exist_ok=True); fig.savefig(ROOT / "docs/double-exposure-map.png"); print("docs/double-exposure-map.png written")
