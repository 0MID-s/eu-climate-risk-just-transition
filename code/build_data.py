"""Builds the data files from the official files in raw/ (see SOURCES.md). Run: python code/build_data.py

data/regions.csv            one row for each small region (NUTS 3, 2021 codes) with climate data
data/money.csv              planned EU money by country, 2021 to 2027
data/western_macedonia.csv  the figures of the worked example
"""
import csv
import json
import re
import warnings
from collections import defaultdict
from pathlib import Path

import openpyxl

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / "raw", ROOT / "data"
EU = "AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split()

# Larger regions whose code changed after 2021: the income group is the one of the region they belong to.
INCOME_2021 = {"NL31": "MD", "NL33": "MD", "PT16": "LD", "PT17": "MD", "PT18": "LD"}
INCOME = {"LD": "less developed", "TR": "transition", "MD": "more developed"}


def map_sheet(book, sheet):
    """Reads one map of the Ninth Cohesion Report: {code: value}."""
    rows = book[sheet].iter_rows(min_row=8, values_only=True)
    return {str(r[0]).strip(): float(r[2]) for r in rows if r and r[0] and len(r) > 2 and isinstance(r[2], (int, float))}


def population():
    """People and names of the regions: two tables with the code as key."""
    d = json.loads((RAW / "population_2021.json").read_text(encoding="utf-8")); geo = d["dimension"]["geo"]["category"]
    return ({k: d["value"][str(i)] for k, i in geo["index"].items() if str(i) in d["value"]},
            {k: re.sub(r"\s+", " ", v).replace(" (NUTS 2021)", "").strip() for k, v in geo["label"].items()})


def money():
    """Planned EU money by country, EUR. Objective RSO2.4 is climate adaptation, RSO2.5 is water. The Just Transition Fund has no such objective, so its money is read by purpose code."""
    t = defaultdict(lambda: defaultdict(float))
    for x in json.loads((RAW / "planned_money_by_objective.json").read_text()):
        if x["fund"] in ("ERDF", "CF"):
            t[x["ms"]]["erdf_cf"] += float(x["eu"])
            t[x["ms"]]["erdf_cf_adaptation"] += float(x["eu"]) if x["specific_objective_code"] == "RSO2.4" else 0
            t[x["ms"]]["erdf_cf_water"] += float(x["eu"]) if x["specific_objective_code"] == "RSO2.5" else 0
    for x in json.loads((RAW / "planned_money_by_code.json").read_text()):
        code = str(x["category_code"]).zfill(3)
        if x["fund"] in ("ERDF", "CF", "JTF"):  # a second count of the money for adaptation, by purpose
            t[x["ms"]]["three_funds_climate_risks"] += float(x["eu"]) if code in ("058", "059", "060") else 0
        if x["fund"] == "JTF":
            t[x["ms"]]["jtf"] += float(x["eu"])
            t[x["ms"]]["jtf_climate_risks"] += float(x["eu"]) if code in ("058", "059", "060") else 0  # floods and landslides, fires, other climate risks
            t[x["ms"]]["jtf_land"] += float(x["eu"]) if code == "073" else 0  # restoring industrial sites and contaminated land
    keys = ("erdf_cf", "erdf_cf_adaptation", "erdf_cf_water", "jtf", "jtf_climate_risks", "jtf_land", "three_funds_climate_risks")
    with (DATA / "money.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["country", *(k + "_eur" for k in keys)])
        for c in EU:
            w.writerow([c, *(round(t[c][k]) for k in keys)])


def example(ninth, tenth):
    """Figures of the worked example, Western Macedonia (NUTS 2 region EL53)."""
    coal = {str(r[0]).strip(): r[2] for r in ninth["4.17"].iter_rows(values_only=True) if r and r[0] and len(r) > 2}
    gdp = [r for r in tenth["1.1.1"].iter_rows(min_row=7, values_only=True) if r]
    old, new = {str(r[0]).strip(): r[1] for r in gdp if r[0]}, {str(r[3]).strip(): r[4] for r in gdp if len(r) > 4 and r[3]}
    region = [x for x in json.loads((RAW / "planned_money_by_objective.json").read_text()) if x["cci"] == "2021EL16FFPR011" and x["fund"] == "ERDF"]
    total = lambda code=None: sum(float(x["eu"]) for x in region if code in (None, x["specific_objective_code"])) / 1e6
    ninth_, tenth_ = "Ninth Cohesion Report, data behind map 4.17", "Tenth Cohesion Report, data behind map 1.1.1"
    open_data = "Cohesion Open Data, planned finances 2021 to 2027, programme 2021EL16FFPR011"
    rows = [("coal_jobs_2018", "Direct and indirect jobs in coal mining and coal-fired power plants, 2018", coal["EL53"], "% of all jobs", ninth_),
            ("gdp_2004", "GDP per head, 2004, in purchasing power", old["EL53"], "% of the EU average", tenth_),
            ("gdp_2024", "GDP per head, 2024, in purchasing power", new["EL53"], "% of the EU average", tenth_),
            ("programme", "Regional programme, European Regional Development Fund", total(), "EUR million", open_data),
            ("programme_adaptation", "Of this for climate adaptation (RSO2.4)", total("RSO2.4"), "EUR million", open_data),
            ("programme_water", "Of this for water (RSO2.5)", total("RSO2.5"), "EUR million", open_data)]
    with (DATA / "western_macedonia.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "figure", "value", "unit", "source"])
        w.writerows([k, a, round(float(v), 2), u, q] for k, a, v, u, q in rows)


def main():
    ninth = openpyxl.load_workbook(RAW / "cohesion9_map_data.xlsx", read_only=True, data_only=True)
    exposed, cost = map_sheet(ninth, "4.1.b"), map_sheet(ninth, "4.1.a")
    tenth = openpyxl.load_workbook(RAW / "cohesion10_map_data.xlsm", read_only=True, data_only=True)
    income = {str(r[0]).strip(): r[1] for r in tenth["1"].iter_rows(values_only=True) if r and r[0] and len(r) > 1 and r[1] in INCOME}
    income = {**INCOME_2021, **income}
    jrc = openpyxl.load_workbook(RAW / "jrc_heat_cold_deaths.xlsx", read_only=True, data_only=True)["Heat Rate"]
    heat = {r[0]: [float(x) for x in r[1:5]] for r in jrc.iter_rows(min_row=2, values_only=True) if r[0]}
    people, names = population()
    fund = {r["code_2021"] for r in csv.DictReader((DATA / "fund_regions.csv").open(encoding="utf-8"))}

    codes = sorted(k for k in exposed if len(k) == 5 and k[:2] in EU)
    missing = [k for k in codes if k not in heat or not people.get(k) or k[:4] not in income or k not in cost]
    assert not missing, f"no complete data for {missing}"
    assert fund <= set(codes), f"fund regions without climate data: {sorted(fund - set(codes))}"

    with (DATA / "regions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["code", "region", "country", "people_2021", "income_group", "fund_region", "exposed_2c_pct",
                    "heat_deaths_today", "heat_deaths_1_5c", "heat_deaths_2c", "heat_deaths_3c", "extra_cost_2c_pct_gdp"])
        for k in codes:
            h = heat[k]
            w.writerow([k, names[k], k[:2], int(people[k]), INCOME[income[k[:4]]], int(k in fund), round(exposed[k], 4),
                        *(round(x, 4) for x in h), round(cost[k], 5)])
    money()
    example(ninth, tenth)
    print(f"{len(codes)} regions, {sum(people[k] for k in codes) / 1e6:.1f} million people, {len(fund)} fund regions")


if __name__ == "__main__":
    main()
