"""Builds double-exposure.xlsx. Every result is a live formula. Run after build_data.py: python code/build_workbook.py"""
import csv

import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell as cell

from results import GROUPS, ROOT, TESTS, average, countries, groups, helped, high_risk, money, people, projects, regions

R = regions()
G = groups(R)
N = len(R) + 1  # last row of the sheet "Regions"
COL = {"people": "D", "income": "E", "fund": "F", "exposed_2c_pct": "G", "heat_deaths_today": "H", "heat_deaths_1_5c": "I",
       "heat_deaths_2c": "J", "heat_deaths_3c": "K", "extra_cost_2c_pct_gdp": "L", "above_e": "M", "above_h": "N", "high": "O", "group": "P", "country": "C"}
NAMES = dict(zip("AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split(),
                 "Austria,Belgium,Bulgaria,Cyprus,Czechia,Germany,Denmark,Estonia,Greece,Spain,Finland,France,Croatia,Hungary,Ireland,Italy,Lithuania,Luxembourg,Latvia,Malta,Netherlands,Poland,Portugal,Romania,Sweden,Slovenia,Slovakia".split(",")))


def rng(k):
    return f"Regions!${COL[k]}$2:${COL[k]}${N}"


book = xlsxwriter.Workbook(ROOT / "double-exposure.xlsx")
book.set_properties({"title": "Double Exposure", "subject": "Where climate risk meets the just transition in the EU's regions"})
base = {"font_name": "Arial", "font_size": 10, "valign": "top", "font_color": "#1b2a3d"}
F = lambda **k: book.add_format({**base, **k})
title, sub = F(bold=True, font_size=15, font_name="Georgia"), F(font_color="#5a6470", italic=True)
head = F(bold=True, bg_color="#24508a", font_color="#ffffff", text_wrap=True, valign="vcenter")
text, wrap, bold = F(), F(text_wrap=True), F(bold=True)
inp = F(font_color="#0000ff", bg_color="#ffff00", num_format="0.00", border=1, border_color="#c4c9cf")
raw_int, raw_1, raw_2 = F(font_color="#0000ff", num_format="#,##0"), F(font_color="#0000ff", num_format="0.0"), F(font_color="#0000ff", num_format="0.00")
i0, d1, pc, pc0 = F(num_format="#,##0"), F(num_format="#,##0.0"), F(num_format="0.0%"), F(num_format="0%")
hl_i, hl_d, hl_p, hl_t = (F(bold=True, bg_color="#e4ebf4", **k) for k in ({"num_format": "#,##0"}, {"num_format": "#,##0.0"}, {"num_format": "0.0%"}, {}))
link = F(font_color="#24508a", underline=1, text_wrap=True)

ws = {n: book.add_worksheet(n) for n in ("Read me", "Result", "Countries", "First steps", "Platform", "Example", "Regions", "Sources")}
for s in ws.values():
    s.hide_gridlines(2)

# ---------------------------------------------------------------- Regions
s = ws["Regions"]
s.write_row(0, 0, ["Code", "Region", "Country", "People, 2021", "EU income group", "Fund region (1 = yes)", "People exposed at 2°C, %", "Heat death rate today",
                   "Heat death rate at 1.5°C", "Heat death rate at 2°C", "Heat death rate at 3°C", "Extra cost at 2°C, % of GDP", "Above exposure limit", "Above heat limit", "High climate risk", "Group"], head)
le, lh = average(R, "exposed_2c_pct"), average(R, "heat_deaths_2c")
where = {r["code"]: g for g in GROUPS for r in G[g]}
for i, r in enumerate(R, 1):
    s.write_row(i, 0, [r["code"], r["region"], r["country"]], text)
    s.write(i, 3, r["people"], raw_int); s.write(i, 4, r["income_group"], text); s.write(i, 5, int(r["fund"]), raw_int)
    for j, k in enumerate(("exposed_2c_pct", "heat_deaths_today", "heat_deaths_1_5c", "heat_deaths_2c", "heat_deaths_3c"), 6):
        s.write(i, j, r[k], raw_1)
    s.write(i, 11, r["extra_cost_2c_pct_gdp"], raw_2)
    a, b = int(r["exposed_2c_pct"] > le), int(r["heat_deaths_2c"] > lh); n = i + 1
    s.write_formula(i, 12, f"=IF(G{n}>Result!$C$12,1,0)", i0, a); s.write_formula(i, 13, f"=IF(J{n}>Result!$C$13,1,0)", i0, b)
    s.write_formula(i, 14, f"=M{n}*N{n}", i0, a * b)
    s.write_formula(i, 15, f'=IF(O{n}=1,IF(F{n}=1,"Both","Climate risk only"),IF(F{n}=1,"Transition only","Neither"))', text, where[r["code"]])
s.freeze_panes(1, 2); s.autofilter(0, 0, N - 1, 15); s.set_row(0, 45); s.set_column(0, 0, 8); s.set_column(1, 1, 34); s.set_column(2, 2, 8); s.set_column(3, 3, 11); s.set_column(4, 4, 15); s.set_column(5, 14, 11); s.set_column(15, 15, 17)

# ---------------------------------------------------------------- Result
s = ws["Result"]
s.set_column(0, 0, 2); s.set_column(1, 1, 50); s.set_column(2, 9, 14)
s.write("B1", "Where the two maps meet", title); s.write("B2", "Change the two yellow cells. Everything below and in the other sheets follows.", sub)
s.write_row("B4", ["1. The limits", ""], head)
s.write("B6", "Exposure limit as a multiple of the EU average", text); s.write("C6", 1, inp)
s.write("B7", "Heat limit as a multiple of the EU average", text); s.write("C7", 1, inp)
P_ = rng("people")
s.write("B9", "EU average: people exposed at 2°C, %", text); s.write_formula("C9", f"=SUMPRODUCT({rng('exposed_2c_pct')},{P_})/SUM({P_})", d1, le)
s.write("B10", "EU average: heat death rate at 2°C, per 100,000", text); s.write_formula("C10", f"=SUMPRODUCT({rng('heat_deaths_2c')},{P_})/SUM({P_})", d1, lh)
s.write("B12", "Limit used for exposure, %", bold); s.write_formula("C12", "=C9*C6", d1, le)
s.write("B13", "Limit used for heat, per 100,000", bold); s.write_formula("C13", "=C10*C7", d1, lh)

s.write_row("B15", ["2. The four groups", "Small regions", "People, million", "Share of EU people"], head)
for i, g in enumerate(GROUPS, 16):
    f = (hl_t, hl_i, hl_d, hl_p) if g == "Both" else (text, i0, d1, pc)
    s.write(f"B{i}", {"Both": "Both: fund region with high climate risk"}.get(g, g), f[0])
    s.write_formula(f"C{i}", f'=COUNTIF({rng("group")},"{g}")', f[1], len(G[g])); s.write_formula(f"D{i}", f'=SUMIF({rng("group")},"{g}",{P_})/1000000', f[2], people(G[g]) / 1e6)
    s.write_formula(f"E{i}", f"=D{i}/D$20", f[3], people(G[g]) / people(R))
s.write("B20", "EU, regions with climate data", bold); s.write_formula("C20", "=SUM(C16:C19)", i0, len(R)); s.write_formula("D20", "=SUM(D16:D19)", d1, people(R) / 1e6); s.write_formula("E20", "=SUM(E16:E19)", pc, 1)

H, FU = G["Both"] + G["Climate risk only"], G["Both"] + G["Transition only"]
s.write_row("B22", ["3. The answer", ""], head)
rows = [("People in regions with high climate risk, million", "=D16+D17", d1, people(H) / 1e6),
        ("Of these, share living in a region on the fund's map", "=D16/(D16+D17)", hl_p, people(G["Both"]) / people(H)),
        ("For comparison: share of all EU people in a region on the fund's map", "=(D16+D18)/D20", pc, people(FU) / people(R)),
        ("Fund regions at high climate risk: share of regions, share of people", "=C16/(C16+C18)", pc0, len(G["Both"]) / len(FU)),
        ("Other regions at high climate risk: share of regions, share of people", "=C17/(C17+C19)", pc0, len(G["Climate risk only"]) / (len(R) - len(FU)))]
for i, (t, fo, fm, v) in enumerate(rows, 23):
    s.write(f"B{i}", t, text); s.write_formula(f"C{i}", fo, fm, v)
s.write_formula("D26", "=D16/(D16+D18)", pc0, people(G["Both"]) / people(FU)); s.write_formula("D27", "=D17/(D17+D19)", pc0, people(G["Climate risk only"]) / (people(R) - people(FU)))

s.write_row("B29", ["4. High climate risk by EU income group", "Small regions", "At high risk", "Share", "People, million", "In high-risk regions", "Share"], head)
for i, g in enumerate(("less developed", "transition", "more developed"), 30):
    a = [r for r in R if r["income_group"] == g]; h = [r for r in a if r["high"]]
    s.write(f"B{i}", g, text); s.write_formula(f"C{i}", f'=COUNTIF({rng("income")},B{i})', i0, len(a)); s.write_formula(f"D{i}", f'=COUNTIFS({rng("income")},B{i},{rng("high")},1)', i0, len(h)); s.write_formula(f"E{i}", f"=D{i}/C{i}", pc0, len(h) / len(a))
    s.write_formula(f"F{i}", f'=SUMIF({rng("income")},B{i},{P_})/1000000', d1, people(a) / 1e6); s.write_formula(f"G{i}", f'=SUMIFS({P_},{rng("income")},B{i},{rng("high")},1)/1000000', d1, people(h) / 1e6); s.write_formula(f"H{i}", f"=G{i}/F{i}", pc0, people(h) / people(a))

s.write_row("B34", ["5. Does the answer hold? Ten versions of the climate test", "Exposure limit", "Heat limit", "Regions at high risk", "People, million", "Of these fund regions", "People, million", "Share of people"], head); s.set_row(33, 32)
s.write("B45", "These ten rows do not depend on the yellow cells.", sub)
for i, (n, kw) in enumerate(TESTS, 35):
    hk, fa, cost = kw.get("heat", "heat_deaths_2c"), kw.get("factor", 1), kw.get("cost")
    ex, de = kw.get("exposure", True), kw.get("deaths", True); cond = []
    s.write(f"B{i}", n, text)
    if ex: s.write_formula(f"C{i}", f"=C$9*{fa}", d1, le * fa); cond.append(f"({rng('exposed_2c_pct')}>C{i})")
    else: s.write(f"C{i}", "not used", text)
    if de: s.write_formula(f"D{i}", f"=SUMPRODUCT({rng(hk)},{P_})/SUM({P_})*{fa}", d1, average(R, hk) * fa); cond.append(f"({rng(hk)}>D{i})")
    else: s.write(f"D{i}", "not used", text)
    if cost: cond.append(f"({rng('extra_cost_2c_pct_gdp')}>SUMPRODUCT({rng('extra_cost_2c_pct_gdp')},{P_})/SUM({P_}))")
    c = f"(({'+'.join(cond)})>0)" if kw.get("either") else "*".join(cond); h = high_risk(R, **kw); b = [r for r in h if r["fund"]]
    s.write_formula(f"E{i}", f"=SUMPRODUCT(1*{c})", i0, len(h)); s.write_formula(f"F{i}", f"=SUMPRODUCT({c}*{P_})/1000000", d1, people(h) / 1e6)
    s.write_formula(f"G{i}", f"=SUMPRODUCT({c}*{rng('fund')})", i0, len(b)); s.write_formula(f"H{i}", f"=SUMPRODUCT({c}*{rng('fund')}*{P_})/1000000", d1, people(b) / 1e6)
    s.write_formula(f"I{i}", f"=H{i}/F{i}", hl_p, people(b) / people(h))

# ---------------------------------------------------------------- Countries
s = ws["Countries"]; M = money()
s.write("A1", "All 27 Member States", title); s.write("A2", "Regions and people: live from the sheet Regions. Money: EU amounts planned for 2021 to 2027 in EUR million, Cohesion Open Data, read on 31 December 2026.", sub)
s.write_row(3, 0, ["Code", "Country", "Small regions", "Fund regions", "High climate risk", "People in high-risk regions, million", "Both", "People in both, million", "ERDF and Cohesion Fund", "Of this for climate adaptation (RSO2.4)", "Share",
                   "Just Transition Fund", "Of this for climate risks (codes 058 to 060)", "Of this for restoring industrial and polluted land (code 073)", "ERDF and Cohesion Fund for water (RSO2.5)", "Share for adaptation and water"], head); s.set_row(3, 72)
MONEY = {"I": "erdf_cf", "J": "erdf_cf_adaptation", "L": "jtf", "M": "jtf_climate_risks", "N": "jtf_land", "O": "erdf_cf_water"}
for i, c in enumerate(sorted(NAMES, key=NAMES.get), 5):
    a = [r for r in R if r["country"] == c]; h = [r for r in a if r["high"]]; b = [r for r in h if r["fund"]]; k = f"{rng('country')},A{i}"
    s.write(f"A{i}", c, text); s.write(f"B{i}", NAMES[c], text)
    s.write_formula(f"C{i}", f"=COUNTIF({k})", i0, len(a)); s.write_formula(f"D{i}", f"=COUNTIFS({k},{rng('fund')},1)", i0, sum(r["fund"] for r in a)); s.write_formula(f"E{i}", f"=COUNTIFS({k},{rng('high')},1)", i0, len(h))
    s.write_formula(f"F{i}", f"=SUMIFS({P_},{k},{rng('high')},1)/1000000", d1, people(h) / 1e6); s.write_formula(f"G{i}", f'=COUNTIFS({k},{rng("group")},"Both")', hl_i, len(b)); s.write_formula(f"H{i}", f'=SUMIFS({P_},{k},{rng("group")},"Both")/1000000', hl_d, people(b) / 1e6)
    for col, key in MONEY.items():
        s.write(f"{col}{i}", round(M[c][key], 3), raw_1)
    s.write_formula(f"K{i}", f"=J{i}/I{i}", pc, M[c]["erdf_cf_adaptation"] / M[c]["erdf_cf"])
    s.write_formula(f"P{i}", f"=(J{i}+O{i})/I{i}", pc, (M[c]["erdf_cf_adaptation"] + M[c]["erdf_cf_water"]) / M[c]["erdf_cf"])
S11 = [c["code"] for c in countries()]; tot = lambda key, cs: sum(round(M[c][key], 3) for c in cs)
s.write("B32", "EU", bold); s.write("B33", "The 11 countries with regions that face both", F(bold=True, text_wrap=True)); s.write("B34", "The other 16 countries", bold)
for c, v, f in (("C", len(R), i0), ("D", len(FU), i0), ("E", len(H), i0), ("F", people(H) / 1e6, d1), ("G", len(G["Both"]), hl_i), ("H", people(G["Both"]) / 1e6, hl_d)):
    s.write_formula(f"{c}32", f"=SUM({c}5:{c}31)", f, v)
    v11 = {"C": sum(r["country"] in S11 for r in R), "D": sum(r["country"] in S11 for r in FU), "E": sum(r["country"] in S11 for r in H), "F": people([r for r in H if r["country"] in S11]) / 1e6}.get(c, v)
    s.write_formula(f"{c}33", f"=SUMPRODUCT((G5:G31>0)*{c}5:{c}31)", f, v11); s.write_formula(f"{c}34", f"={c}32-{c}33", f, v - v11)
for col, key in MONEY.items():
    s.write_formula(f"{col}32", f"=SUM({col}5:{col}31)", d1, tot(key, M)); s.write_formula(f"{col}33", f"=SUMPRODUCT((G5:G31>0)*{col}5:{col}31)", d1, tot(key, S11)); s.write_formula(f"{col}34", f"={col}32-{col}33", d1, tot(key, [c for c in M if c not in S11]))
for i, cs in ((32, list(M)), (33, S11), (34, [c for c in M if c not in S11])):
    s.write_formula(f"K{i}", f"=J{i}/I{i}", pc, tot("erdf_cf_adaptation", cs) / tot("erdf_cf", cs))
    s.write_formula(f"P{i}", f"=(J{i}+O{i})/I{i}", pc, (tot("erdf_cf_adaptation", cs) + tot("erdf_cf_water", cs)) / tot("erdf_cf", cs))
s.freeze_panes(4, 2); s.set_column(0, 0, 7); s.set_column(1, 1, 22); s.set_column(2, 15, 13)

# ---------------------------------------------------------------- First steps
s = ws["First steps"]; C = countries()
s.write("A1", "Eleven countries where the two maps meet", title)
s.write("A2", "Hazards and adaptation plans: the Commission's 2025 Environmental Implementation Review. The last column is this project's own suggestion.", sub)
s.write_row(3, 0, ["Country", "Regions with both", "People, million", "Names of the regions", "Hazards the Commission names", "Regional adaptation plans", "Who manages the Just Transition Fund", "Who manages the adaptation money", "Same authority?", "First step", "Source", "Page of the PDF"], head); s.set_row(3, 32)
for i, c in enumerate(C, 5):
    b = [r for r in G["Both"] if r["country"] == c["code"]]; k = f"{rng('country')},\"{c['code']}\",{rng('group')},\"Both\""
    s.write(f"A{i}", c["country"], F(bold=True, text_wrap=True)); s.write_formula(f"B{i}", f"=COUNTIFS({k})", i0, len(b)); s.write_formula(f"C{i}", f"=SUMIFS({P_},{k})/1000000", d1, people(b) / 1e6)
    for j, v in enumerate(["; ".join(r["region"] for r in b), c["hazards_named"], c["regional_adaptation_plans"], c["fund_managed_by"], c["adaptation_money_managed_by"], c["same_authority"], c["first_step"]], 3):
        s.write(i - 1, j, v, wrap)
    s.write_url(i - 1, 10, f"https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52025SC0{c['report'].split()[-1]}", link, c["report"]); s.write(i - 1, 11, int(c["pdf_page"]), i0)
s.freeze_panes(4, 1); s.set_column(0, 0, 11); s.set_column(1, 2, 10); s.set_column(3, 3, 42); s.set_column(4, 7, 30); s.set_column(8, 8, 11); s.set_column(9, 9, 44); s.set_column(10, 10, 15); s.set_column(11, 11, 9)

# ---------------------------------------------------------------- Platform
s = ws["Platform"]; T = projects(); a, z = 13, 12 + len(T); K = helped(); NAME = {r["code"]: r for r in R}
s.write("A1", "Two kinds of expert help that the new platform joins", title)
s.write("A2", "From the reports of the two services. JTP Groundwork is only open to regions with an approved transition plan. C4T Groundwork helps public authorities that work with the regional funds.", sub)
s.write_row("A4", ["Service", "Reports", "Projects", "On climate adaptation"], head)
for i, n in enumerate(("JTP Groundwork", "C4T Groundwork"), 5):
    s.write(f"A{i}", n, text); s.write(f"B{i}", {"JTP Groundwork": "Four yearly reports, 2023 to 2026", "C4T Groundwork": "Latest report, 2025 to 2026"}[n], text)
    s.write_formula(f"C{i}", f"=COUNTIF(A{a}:A{z},A{i})", i0, len(projects(n))); s.write_formula(f"D{i}", f'=COUNTIFS(A{a}:A{z},A{i},G{a}:G{z},"yes")', hl_i, sum(p["climate_adaptation"] == "yes" for p in projects(n)))
s.write("A7", "Regions with both that have already had help from JTP Groundwork", text); s.write_formula("D7", f"=SUMPRODUCT((M{a}:M{a + len(K) - 1}>0)*(N{a}:N{a + len(K) - 1}>0))", hl_i, len(K))
s.write("A8", "JTP Groundwork: none of the four reports names a flood, drought, heatwave or wildfire. One project, on peatland in Latvia, mentions climate adaptation in its lessons.", sub)
s.write("A9", "C4T Groundwork: the theme is the one given in the report.", sub)
s.write("A10", "Regions are counted by the place named in the report. The help for Megalopolis went to the authority of the whole Peloponnese, so the region Lakonia, Messinia could be counted too.", sub)
s.write_row(a - 2, 0, ["Service", "Year", "Project or theme", "Place", "Country", "Regions with both", "On climate adaptation?", "Report"], head); s.write_row(a - 2, 9, ["Code", "Region with both", "Country", "Projects", "Faces both (live)"], head); s.set_row(a - 2, 32)
for i, p in enumerate(T, a):
    for c, v in zip("ABCDEFG", (p["service"], p["year"], p["project_or_theme"], p["place"], p["country"], p["regions_with_both"], p["climate_adaptation"])): s.write_string(f"{c}{i}", v, wrap)
    s.write_url(f"H{i}", p["report"], link, "Open the report")
for i, k in enumerate(K, a):
    s.write(f"J{i}", k, text); s.write(f"K{i}", NAME[k]["region"], text); s.write(f"L{i}", NAME[k]["country"], text)
    s.write_formula(f"M{i}", f'=COUNTIF(F${a}:F${z},"*{k}*")', i0, sum(k in p["regions_with_both"] for p in T)); s.write_formula(f"N{i}", f'=SUMIFS({rng("high")},Regions!$A$2:$A${N},J{i},{rng("fund")},1)', i0, int(NAME[k] in G["Both"]))
s.freeze_panes(a - 1, 0); s.set_column(0, 0, 17); s.set_column(1, 1, 13); s.set_column(2, 2, 58); s.set_column(3, 3, 30); s.set_column(4, 4, 9); s.set_column(5, 6, 14); s.set_column(7, 7, 16); s.set_column(8, 8, 3); s.set_column(9, 9, 9); s.set_column(10, 10, 24); s.set_column(11, 13, 10)

# ---------------------------------------------------------------- Example
s = ws["Example"]; s.write("A1", "Western Macedonia, Greece: the figures of the worked example", title); s.write("A2", "Regions and averages: live from the sheet Regions.", sub)
s.write_row(3, 0, ["Code", "Small region", "People", "People exposed at 2°C, %", "Heat death rate today", "Heat death rate at 2°C"], head); s.set_row(3, 45)
KEYS = (("C", "people", i0), ("D", "exposed_2c_pct", d1), ("E", "heat_deaths_today", d1), ("F", "heat_deaths_2c", d1))
for i, r in enumerate([r for r in R if r["code"].startswith("EL53")], 5):
    s.write(f"A{i}", r["code"], text); s.write(f"B{i}", r["region"], text)
    for c, k, f in KEYS: s.write_formula(f"{c}{i}", f'=SUMIF(Regions!$A$2:$A${N},A{i},{rng(k)})', f, r[k])
s.write("B8", "EU average, weighted by people", bold)
for c, k, f in KEYS[1:]: s.write_formula(f"{c}8", f"=SUMPRODUCT({rng(k)},{P_})/SUM({P_})", f, average(R, k))
s.write_row(9, 1, ["Figure", "Value", "Unit", "Source"], head)
for i, r in enumerate(csv.DictReader((ROOT / "data/western_macedonia.csv").open(encoding="utf-8")), 11):
    s.write(f"B{i}", r["figure"], wrap); s.write(f"C{i}", float(r["value"]), raw_1); s.write(f"D{i}", r["unit"], wrap); s.write(f"E{i}", r["source"], text)
s.set_column(0, 0, 8); s.set_column(1, 1, 48); s.set_column(2, 2, 12); s.set_column(3, 3, 22); s.set_column(4, 5, 16)

# ---------------------------------------------------------------- Sources
s = ws["Sources"]; s.write("A1", "Sources, terms and credit", title); s.write_row(2, 0, ["What", "Used for", "Terms", "Read on", "Link"], head)
for i, r in enumerate(csv.DictReader((ROOT / "data/sources.csv").open(encoding="utf-8"), delimiter="|"), 3):
    s.write_row(i, 0, [r["what"], r["used_for"], r["terms"], r["read_on"]], wrap); s.write_url(i, 4, r["link"], link)
s.set_column(0, 0, 46); s.set_column(1, 1, 38); s.set_column(2, 2, 52); s.set_column(3, 3, 13); s.set_column(4, 4, 60)

# ---------------------------------------------------------------- Read me
s = ws["Read me"]; s.set_column(0, 0, 2); s.set_column(1, 1, 108)
s.write("B1", "Double Exposure", title); s.write("B2", "Where climate risk meets the just transition in the EU's regions", sub)
s.write("B4", "The question", bold)
s.write("B5", "The EU plans to join its Just Transition Platform and Cohesion4Transitions into a Transition and Resilience Platform. How much of the EU's climate risk do the regions of the Just Transition Fund cover, and where could the new platform start?", wrap)
s.write("B7", "The answer (live)", bold)
s.write_formula("B8", '="Of "&TEXT(Result!C23,"0")&" million people in regions with high climate risk, "&TEXT(Result!C24,"0.0%")&" live in a region that the Just Transition Fund supports. "&Result!C16&" regions face both."', wrap,
                f"Of {people(H)/1e6:.0f} million people in regions with high climate risk, {people(G['Both'])/people(H):.1%} live in a region that the Just Transition Fund supports. {len(G['Both'])} regions face both.")
lines = [("The sheets", ["Result: the two limits (yellow cells), the four groups, the answer and ten versions of the climate test.", "Countries: all 27 Member States, with the EU money planned for climate adaptation.", "First steps: the 11 countries where the maps meet, with hazards, plans, authorities and one suggestion each.", "Platform: the projects of the two services for expert help, JTP Groundwork and C4T Groundwork.", "Example: the figures for Western Macedonia in Greece.", "Regions: 1,152 small regions (NUTS 3) with the data and the group they fall into.", "Sources: every source with its terms."]),
         ("Definitions", ["High climate risk: a larger share of people exposed and a higher heat death rate than the EU average, both at 2°C of global warming.", "Exposed: share of people exposed to river or coastal floods, storms, water shortage or wildfire danger (Joint Research Centre).", "Heat death rate: deaths caused by heat for every 100,000 people, standardised by age (Joint Research Centre). The rates for a warmer climate use the population expected for 2100, while the exposure is for about 2050.", "Fund region: a region with at least one territory in an approved territorial just transition plan."]),
         ("Limits", ["The fund often supports only part of a region. The number of people counted in its regions is therefore an upper limit.", "The measures lean towards the south. Water shortage, wildfire danger and heat cover wide areas, while river and coastal floods are often local. A region below the EU average can still flood badly.", "The exposure data are preliminary results, as the Commission says in its Ninth Cohesion Report.", "The fund was not made for climate risk. The comparison shows what a wider platform would have to add. It does not judge the fund.", "Colours: blue numbers are data from the sources, black numbers are formulas, yellow cells can be changed."])]
r_ = 9
for h, ls in lines:
    r_ += 1; s.write(r_ - 1, 1, h, bold)
    for l in ls: s.write(r_, 1, l, wrap); r_ += 1
    r_ += 0
ws["Read me"].activate(); book.close(); print("double-exposure.xlsx written")
