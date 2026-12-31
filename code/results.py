"""All results of the project, calculated from data/regions.csv. The workbook, the map and the note use these numbers."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUPS = ("Both", "Climate risk only", "Transition only", "Neither")
NUMBERS = ("exposed_2c_pct", "heat_deaths_today", "heat_deaths_1_5c", "heat_deaths_2c", "heat_deaths_3c", "extra_cost_2c_pct_gdp")


def regions():
    rows = list(csv.DictReader((ROOT / "data/regions.csv").open(encoding="utf-8")))
    for r in rows:
        r["people"] = int(r["people_2021"])
        r["fund"] = r["fund_region"] == "1"
        r.update({k: float(r[k]) for k in NUMBERS})
    return rows


def average(rows, key):
    """EU average, weighted by people."""
    return sum(r[key] * r["people"] for r in rows) / sum(r["people"] for r in rows)


def high_risk(rows, heat="heat_deaths_2c", factor=1.0, exposure=True, deaths=True, cost=False, either=False):
    """Regions above the EU average in every measure that is switched on, or in at least one of them (either=True)."""
    tests = [(k, average(rows, k) * factor) for k, on in (("exposed_2c_pct", exposure), (heat, deaths), ("extra_cost_2c_pct_gdp", cost)) if on]
    enough = any if either else all
    return [r for r in rows if enough(r[k] > limit for k, limit in tests)]


def people(rows):
    return sum(r["people"] for r in rows)


def groups(rows):
    high = {r["code"] for r in high_risk(rows)}
    out = {g: [] for g in GROUPS}
    for r in rows:
        r["high"] = r["code"] in high
        out[GROUPS[0] if r["high"] and r["fund"] else GROUPS[1] if r["high"] else GROUPS[2] if r["fund"] else GROUPS[3]].append(r)
    return out


TESTS = [("Main result: heat at 2°C, limit = EU average", {}),
         ("Heat at 1.5°C", {"heat": "heat_deaths_1_5c"}), ("Heat at 3°C", {"heat": "heat_deaths_3c"}), ("Heat today", {"heat": "heat_deaths_today"}),
         ("Limits 25% higher", {"factor": 1.25}), ("Limits 25% lower", {"factor": 0.75}),
         ("Only the share of people exposed", {"deaths": False}), ("Only heat deaths", {"exposure": False}),
         ("One of the two measures is enough", {"either": True}),
         ("Extra cost above average as a third condition", {"cost": True})]


def money():
    """Planned EU money by country in EUR million, 2021 to 2027."""
    return {r["country"]: {k[:-4]: float(v) / 1e6 for k, v in r.items() if k != "country"} for r in csv.DictReader((ROOT / "data/money.csv").open(encoding="utf-8"))}


def countries():
    """The 11 countries with regions that face both."""
    return list(csv.DictReader((ROOT / "data/countries.csv").open(encoding="utf-8"), delimiter="|"))


def projects(service=None):
    """The projects of the Commission's two services for expert help, from their reports: JTP Groundwork 2023 to 2026, C4T Groundwork 2025 to 2026."""
    rows = list(csv.DictReader((ROOT / "data/platform_projects.csv").open(encoding="utf-8"), delimiter="|"))
    return [r for r in rows if service in (None, r["service"])]


def helped():
    """Codes of the regions with both that have already had help from JTP Groundwork, counted by the place named in the report."""
    return sorted({c for p in projects() for c in p["regions_with_both"].split()})


def example():
    return {r["key"]: float(r["value"]) for r in csv.DictReader((ROOT / "data/western_macedonia.csv").open(encoding="utf-8"))}


if __name__ == "__main__":
    R = regions(); G = groups(R); H = G["Both"] + G["Climate risk only"]; F = G["Both"] + G["Transition only"]
    print(f"EU: {len(R)} regions, {people(R)/1e6:.1f}m people | limits: exposed {average(R, 'exposed_2c_pct'):.1f}%, heat {average(R, 'heat_deaths_2c'):.1f}")
    for g in GROUPS: print(f"  {g:18s} {len(G[g]):4d} regions {people(G[g])/1e6:6.1f}m people")
    print(f"high climate risk {len(H)} regions, {people(H)/1e6:.1f}m = {people(H)/people(R):.1%} of people; on the fund's map {people(G['Both'])/people(H):.1%} of them; fund regions {len(F)}, {people(F)/1e6:.1f}m = {people(F)/people(R):.1%}")
    print(f"fund regions at high risk {len(G['Both'])/len(F):.0%}, other regions {len(G['Climate risk only'])/(len(R)-len(F)):.0%}; by people {people(G['Both'])/people(F):.1%} and {people(G['Climate risk only'])/(people(R)-people(F)):.1%}")
    for n, kw in TESTS: h = high_risk(R, **kw); b = [r for r in h if r["fund"]]; print(f"  {n:48s} {len(h):4d} {people(h)/1e6:6.1f}m | {len(b):3d} {people(b)/1e6:5.1f}m {people(b)/people(h):.1%}")
    for i in ("less developed", "transition", "more developed"):
        s = [r for r in R if r["income_group"] == i]; h = [r for r in s if r["high"]]; print(f"  {i:15s} {len(s)} regions {people(s)/1e6:.0f}m, high risk {len(h)} = {len(h)/len(s):.0%}, {people(h)/1e6:.0f}m = {people(h)/people(s):.0%}")
    M, C = money(), countries(); S11 = [c["code"] for c in C]; add = lambda k, cs=None: sum(M[c][k] for c in (cs or M))
    print(f"adaptation money: {add('erdf_cf_adaptation'):.0f}m of {add('erdf_cf'):.0f}m = {add('erdf_cf_adaptation')/add('erdf_cf'):.1%}; by country " + ", ".join(f"{c} {M[c]['erdf_cf_adaptation']/M[c]['erdf_cf']:.1%}" for c in S11))
    print(f"second count, purposes 058 to 060 in three funds: {add('three_funds_climate_risks'):.0f}m = {add('three_funds_climate_risks')/(add('erdf_cf')+add('jtf')):.1%}; the evaluation of 2025 says 14 billion = {14000/(add('erdf_cf')+add('jtf')):.1%}")
    print(f"the fund: {add('jtf'):.0f}m, climate risks {add('jtf_climate_risks'):.1f}m, land {add('jtf_land'):.0f}m; in the 11 countries {add('jtf', S11):.0f}m, climate risks {add('jtf_climate_risks', S11):.1f}m, land {add('jtf_land', S11):.0f}m")
    print("worked example:", example())
    for s in ("JTP Groundwork", "C4T Groundwork"): T = projects(s); print(f"{s}: {len(T)} projects, {sum(p['climate_adaptation'] == 'yes' for p in T)} on climate adaptation")
    print(f"regions with both that had help from JTP Groundwork: {helped()}, all in the group: {set(helped()) <= {r['code'] for r in G['Both']}}")
    for s in ("link", "assess"):
        k = {c["code"] for c in C if c["start_with"] == s}; b = [r for r in G["Both"] if r["country"] in k]; print(f"  {s}: {sorted(k)} {len(b)} regions {people(b)/1e6:.1f}m")
    S = [r for r in F if r["country"] in {c["code"] for c in C}]; print(f"fund regions in the 11 countries {len(S)}, of these both {len(G['Both'])}; in the other 16: {len(F)-len(S)}, of these both {sum(r['high'] for r in F if r not in S)}")
