"""Writes docs/double-exposure-note.pdf. The numbers come from results.py, so the note and the workbook cannot differ.
Prints with the web engine of macOS (print_pdf.swift). Run after make_map.py: python code/build_note.py"""
import csv
import re
import subprocess
import tempfile
from pathlib import Path

from results import GROUPS, ROOT, TESTS, average, countries, example, groups, helped, high_risk, money, people, projects, regions

COLOUR = {"Both": "#24508a", "Climate risk only": "#d9b36a", "Transition only": "#8a95a1", "Neither": "#d3d8dd"}

R = regions(); G = groups(R); M = money(); C = countries(); X = example()
HIGH, FUND = G["Both"] + G["Climate risk only"], G["Both"] + G["Transition only"]
S11 = [c["code"] for c in C]
mio = lambda rows, d=1: f"{people(rows) / 1e6:.{d}f}"
total = lambda key, cs=None: sum(M[c][key] for c in (cs or M))
share = [people([r for r in high_risk(R, **kw) if r["fund"]]) / people(high_risk(R, **kw)) for _, kw in TESTS]
income = {g: [r for r in R if r["income_group"] == g] for g in ("less developed", "more developed")}
risk_in = lambda rows: sum(r["high"] for r in rows) / len(rows)
adapt = {c: M[c]["erdf_cf_adaptation"] / M[c]["erdf_cf"] for c in S11}
s16 = [c for c in M if c not in S11]
wide = lambda cs: (total("erdf_cf_adaptation", cs) + total("erdf_cf_water", cs)) / total("erdf_cf", cs)
at_risk = {c["country"]: people([r for r in HIGH if r["country"] == c["code"]]) for c in C}
top = sorted(C, key=lambda c: -at_risk[c["country"]])
link = [r for r in G["Both"] if r["country"] in {c["code"] for c in C if c["start_with"] == "link"}]
wm = {r["code"]: r for r in R if r["code"].startswith("EL53")}
erft = next(r for r in G["Transition only"] if r["code"] == "DEA27")
porto = next(r for r in G["Both"] if r["code"] == "PT11A")
assert len(HIGH) - sum(r["country"] in S11 for r in HIGH) == 2 == sum(r["country"] == "FR" for r in HIGH)
assert round(people(G["Both"]) / people(HIGH) * 8, 1) == 1.0 and total("jtf_climate_risks", S11) == 0
one_in = round(people(R) / people(FUND))  # the comparison for "1 in 8"
assert one_in == 6
JTP, C4T = projects("JTP Groundwork"), projects("C4T Groundwork"); adaptation = lambda ps: sum(p["climate_adaptation"] == "yes" for p in ps)
assert len(helped()) == 8 and adaptation(JTP) == 0 and set(helped()) <= {r["code"] for r in G["Both"]}
assert [c["code"] for c in top[:2]] == ["ES", "IT"] and 0.7 < sum(at_risk[c["country"]] for c in top[:2]) / people(HIGH) < 0.75
both_n = [sum(r["fund"] for r in high_risk(R, **kw)) for _, kw in TESTS]  # regions that face both, in each of the ten tests
assert (both_n[4], both_n[8]) == (min(both_n), max(both_n)) == (28, 58)
land_n = {7: "seven"}[sum(M[c]["jtf_land"] > 0 for c in S11)]
charter = [r["level"] for r in csv.DictReader((ROOT / "data/mission_charter.csv").open(encoding="utf-8")) if r["signed"] == "yes"]
assert (len(charter), charter.count("local")) == (20, 4)
assert {r["high"] for r in R if r["country"] == "EL"} == {True} and sum(r["country"] == "EL" for r in R) == 52
assert min(adapt.values()) == adapt["MT"] == 0 and max(adapt, key=adapt.get) == "CY" and len(TESTS) == 10

CSS = """
@page{size:A4;margin:0} *{box-sizing:border-box}
body{margin:0;font:9.5pt/1.45 "Helvetica Neue",Arial,sans-serif;color:#1b2a3d;-webkit-print-color-adjust:exact}
.page{width:210mm;height:297mm;padding:15mm 18mm 16mm;position:relative;break-after:page} .page:last-child{break-after:auto}
.foot{position:absolute;left:18mm;right:18mm;bottom:8mm;border-top:.5pt solid #c4c9cf;padding-top:4pt;font-size:7.5pt;color:#5a6470;display:flex;justify-content:space-between}
h1{font:bold 28pt/1.05 Georgia,serif;margin:0} .sub{font:14pt/1.25 Georgia,serif;color:#5a6470;margin:3pt 0 9pt} .kick{font-size:8pt;letter-spacing:.06em;color:#24508a;margin:0 0 5pt}
h2{font:bold 14.5pt/1.2 Georgia,serif;margin:15pt 0 5pt} .page>h2:first-child{margin-top:0} h3{font:bold 9.5pt/1.3 "Helvetica Neue",Arial;margin:9pt 0 2pt}
p{margin:0 0 6pt} ul,ol{margin:2pt 0 6pt;padding-left:13pt} li{margin:0 0 3pt}
.figs{display:flex;gap:14pt;margin:10pt 0 6pt} .figs div{flex:1;border-top:2pt solid #24508a;padding-top:5pt;font-size:9pt;line-height:1.35} .figs b{display:block;font:bold 22pt/1.1 Georgia,serif;color:#24508a;margin-bottom:2pt}
img{display:block;width:100%} .small{font-size:7.9pt;line-height:1.4;color:#5a6470}
table{border-collapse:collapse;width:100%;margin:5pt 0 7pt;font-size:8.3pt;line-height:1.35} th{text-align:left;font-weight:bold;border-bottom:1.1pt solid #1b2a3d;padding:0 7pt 3pt 0;vertical-align:bottom} td{border-bottom:.5pt solid #c4c9cf;padding:3.6pt 7pt 3.6pt 0;vertical-align:top}
.n{text-align:right;white-space:nowrap} .steps{margin-bottom:4pt} .steps td{padding-top:2pt;padding-bottom:2pt} .chip{display:inline-block;width:8pt;height:8pt;margin-right:5pt;vertical-align:-.5pt} .bars td{border:0;padding:1.7pt 6pt 1.7pt 0;vertical-align:middle;white-space:nowrap} .bars i{display:inline-block;height:7.5pt;background:#24508a;margin-right:4pt;vertical-align:-.5pt} .cols{display:flex;gap:18pt} .cols>div{flex:1} a{color:#24508a;text-decoration:none}
"""
ACTION = {
    "Both": ("High climate risk and JTF", "A transition plan and contacts exist. Compare it with the adaptation plan. If none is reported, ask what has been assessed, then assess the rest."),
    "Climate risk only": ("High climate risk, no JTF", "There is no transition plan. Start with the authorities that manage regional funds, through C4T. Agree with the EU Mission on Adaptation who helps which region. It aims to support at least 150 regions and communities."),
    "Transition only": ("JTF, lower climate risk", "Continue the transition work. Check each investment for local risk, because an average can hide it (see the limits on page 4)."),
    "Neither": ("Neither", "Answer requests and share what has worked elsewhere."),
}
four = "".join(f'<tr><td><span class="chip" style="background:{COLOUR[g]}"></span><b>{ACTION[g][0]}</b></td><td class="n">{len(G[g])}</td><td class="n">{mio(G[g])}m</td><td>{ACTION[g][1]}</td></tr>' for g in GROUPS)
eleven = "".join(
    f'<tr><td><b>{c["country"]}</b><br>{c["regions_short"]}</td><td class="n">{sum(r["country"] == c["code"] for r in G["Both"])}<br>{mio([r for r in G["Both"] if r["country"] == c["code"]])}m</td>'
    f'<td>{c["hazards_named"][0].upper() + c["hazards_named"][1:]}</td><td>{c["regional_adaptation_plans"]}</td><td>{c["same_authority"][0].upper() + c["same_authority"][1:]}</td><td>{c["first_step"]}</td></tr>' for c in C)
e2, h0, h2 = "exposed_2c_pct", "heat_deaths_today", "heat_deaths_2c"
span = lambda k: f"{min(r[k] for r in wm.values()):.0f} to {max(r[k] for r in wm.values()):.0f}"
first = [("Hazard", "The Commission names wildfires (highest risk), floods, droughts and heatwaves.", "Where have fires and floods come close to towns, power lines and mining land?"),
         ("Exposure", f"At 2°C, {wm['EL531'][e2]:.0f}% of people are exposed in Grevena and Kozani, {wm['EL532'][e2]:.0f}% in Kastoria and {wm['EL533'][e2]:.0f}% in Florina. The EU average is {average(R, e2):.0f}%.", "Which hazard drives this in each municipality?"),
         ("Vulnerability", f"Heat deaths are an impact and only hint at vulnerability: {span(h0)} a year per 100,000 people today, {span(h2)} at 2°C with the population expected for 2100 (EU average {average(R, h2):.0f}).", "Who is most at risk? Older people, outdoor workers and people in badly insulated homes are the first to ask about."),
         ("Capacity", "Greece has regional adaptation plans. The Commission says the new climate crisis ministry lacks resources.", "Who in the region has the time and skills to prepare projects?"),
         ("Money", f"The regional programme plans EUR {X['programme_adaptation']:.0f}m of its EUR {X['programme']:.0f}m from the European Regional Development Fund for climate adaptation. The national JTF programme has EUR {M['EL']['jtf'] / 1000:.1f}bn, of which EUR {M['EL']['jtf_land']:.0f}m is for restoring land.", "Which sites could use both, and how much is still free after 2026?")]
desk = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in first)
bars = "".join(f'<tr><td>{c["country"]}</td><td><i style="width:{at_risk[c["country"]] / 1e6 * 2.6:.1f}pt"></i>{at_risk[c["country"]] / 1e6:.1f}</td><td class="n">{adapt[c["code"]]:.1%}</td></tr>' for c in top)
who = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in [
    ("EU", "The platform and the Commission's regional policy department", "Experts, contacts with other regions, knowledge of the rules"),
    ("Country", "The ministry for climate crisis and civil protection, and the services that manage the JTF and the environment programmes", "The largest budgets and the national rules"),
    ("Region", "The authority of the regional programme", f"EUR {X['programme_adaptation']:.0f}m for adaptation and EUR {X['programme_water']:.0f}m for water"),
    ("Local", "Municipalities, fire and health services, farmers, former mine workers", "Knowledge of the places and people at risk")])
foot = lambda n: f'<div class="foot"><span>Double Exposure. Data as of 31 December 2026</span><span>{n} of 4</span></div>'
A = lambda url, t: f'<a href="{url}">{t}</a>'

HTML = f"""<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>Double Exposure: where climate risk meets the just transition in the EU's regions</title><style>{CSS}</style></head><body>
<section class="page"><p class="kick">BRIEFING NOTE, JANUARY 2027</p><h1>Double Exposure</h1><p class="sub">Where climate risk meets the just transition in the EU's regions</p>
<p>The European Commission plans to join its Just Transition Platform and its community Cohesion4Transitions (C4T) into a larger Transition and Resilience Platform. The Just Transition Platform helps regions that are moving away from fossil fuels and polluting industry. The new platform will also support climate resilience. This note compares two maps, one of high climate risk and one of the Just Transition Fund (JTF), and suggests where the new platform could start.</p>
<div class="figs"><div><b>{mio(HIGH, 0)} million</b>people live in regions with high climate risk. That is {people(HIGH) / people(R):.0%} of the EU's people.</div><div><b>1 in 8</b>of them lives in a region with a just transition plan. Among all people compared it is about 1 in {one_in}. The plan may cover only part of a region.</div><div><b>{len(G['Both'])} regions</b>face both. They lie in 11 countries in the south and south-east of the EU.</div></div>
<img src="{(ROOT / 'docs/double-exposure-map.png').as_uri()}" alt="Map of the four groups of regions, one circle for each region" style="width:163mm;margin:2pt auto 5pt">
<h2 style="margin-top:2pt">Where the platform could start</h2>
<ol><li>In the {len(G['Both'])} regions that face both, a transition plan already exists. The first job is to connect it with the adaptation plan. Where none is reported, first ask what has been assessed, then assess what is missing. Eight of these regions already know the platform's experts and could go first.</li><li>In the {len(G['Climate risk only'])} regions with high climate risk and no JTF, start with the authorities that manage regional funds. C4T is open to them.</li><li>In the other {len(G['Transition only'])} JTF regions the transition work continues, with a check of each investment for local climate risk.</li></ol>{foot(1)}</section>

<section class="page"><h2>The fund was made for another purpose</h2>
<p>The JTF supports the places that lose most from the move to a climate-neutral economy, above all through lost jobs in fossil fuels and heavy industry. Of the {len(R):,} small regions compared here, {len(FUND)} have a territory in the fund. {len(G['Both']) / len(FUND):.0%} of these are at high climate risk, against {len(G['Climate risk only']) / (len(R) - len(FUND)):.0%} of all other regions. Counted by people, it is {people(G['Both']) / people(FUND):.0%} against {people(G['Climate risk only']) / (people(R) - people(FUND)):.0%}. Being in the fund therefore says little about a region's climate risk.</p>
<p>On these two measures, which lean towards the south, location says much more. {sum(r['country'] in S11 for r in HIGH)} of the {len(HIGH)} regions with high climate risk lie in {len(C)} countries in the south and south-east of the EU. The other two are in France. In these {len(C)} countries, {len(G['Both'])} of the {sum(r['country'] in S11 for r in FUND)} JTF regions face both. This is no criticism of the fund.</p>
<table><tr><th style="width:27%">Group</th><th class="n">Regions</th><th class="n">People</th><th>What a platform could do first (suggestions of this note)</th></tr>{four}</table>
<div class="cols"><div style="flex:1.18"><h3 style="margin-top:7pt">The share is stable, the count is not</h3><p>Ten versions of the climate test change the level of warming, the limits and the measures. In all of them, between {min(share):.0%} and {max(share):.0%} of the people in high-risk regions live in a JTF region. The number of regions that face both varies from {min(both_n)} to {max(both_n)}.</p>
<h3>Poorer regions are at high risk more often</h3><p>The EU sorts its regions by GDP per head. {risk_in(income['less developed']):.0%} of the less developed regions are at high climate risk, against {risk_in(income['more developed']):.0%} of the more developed ones.</p>
<h3>Adaptation gets a small part of the regional money</h3><p>For 2021 to 2027 the Member States plan EUR {total('erdf_cf_adaptation') / 1000:.1f}bn under the EU objective for adaptation in the European Regional Development Fund and the Cohesion Fund. That is {total('erdf_cf_adaptation') / total('erdf_cf'):.1%} of the two. The {len(C)} countries plan {total('erdf_cf_adaptation', S11) / total('erdf_cf', S11):.1%} and the other {len(s16)} plan {total('erdf_cf_adaptation', s16) / total('erdf_cf', s16):.1%}. The label is narrow. With the money for water added, it is {wide(S11):.0%} against {wide(s16):.0%}.</p></div>
<div><h3 style="margin-top:7pt">Seven in ten people in high-risk regions live in Spain or Italy</h3><table class="bars" style="font-size:8pt;margin-top:3pt"><tr class="small"><td>Country</td><td>People in high-risk regions, million</td><td class="n">Adaptation,<br>share of funds</td></tr>{bars}</table></div></div>
<h2 style="margin-top:10pt">Restored land could be a place to start</h2>
<p>In these {len(C)} countries the JTF plans no money in the EU's spending categories for floods, fires and other climate risks. In {land_n} of them it plans EUR {total('jtf_land', S11):.0f}m for restoring industrial sites and polluted land. After clean-up, some sites could hold flood water, give shade or stop a fire, if pollution and groundwater allow it. This has to be in the design.</p>
<p>EU law gives a reason to ask. Infrastructure that is paid by the EU's regional funds and should last at least five years must be climate-proofed. It has to cope with the climate of the coming decades and fit the EU's climate goals. This rule also covers the JTF ({A('https://eur-lex.europa.eu/eli/reg/2021/1060/oj', 'Regulation 2021/1060')}, Article 73).</p>
<p style="margin-bottom:2pt">The Commission's {A('https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52021XC0916(03)', 'guidance on climate-proofing')} leads to four questions for each site:</p>
<ol><li><b>Type of project.</b> Which hazards could damage it, wherever it stands?</li><li><b>Location.</b> Which hazards reach this place, today and in the future?</li><li><b>Design.</b> Which change lowers the risk, for example room for water, shade or a firebreak?</li><li><b>Plans.</b> Does the project fit the adaptation plan of the region or the country?</li></ol><p>A working group of the new platform could turn these questions into a checklist for the authorities.</p>{foot(2)}</section>

<section class="page"><h2>Eleven countries need different first steps</h2>
<p>The table covers the {len(G['Both'])} regions that face both. In five countries, with {len(link)} of these regions, the Commission reports regional adaptation plans. There the first step is to connect them with the transition plans. For the other six it reports no regional plans, only some, or only a national strategy. There the first question is mostly what has been assessed so far. What is missing is assessed then. By May 2025, the Charter of the {A('https://mission-adaptation-portal.ec.europa.eu/about/eu-mission-adaptation-climate-change_en', 'EU Mission on Adaptation')} was signed for 20 of the {len(G['Both'])} regions. For 16 a regional authority or an association of municipalities signed, for four only local authorities. The Charter is a political promise to prepare for climate change. A good first step is to ask these signatories what has been done. Puglia, the region of Taranto, rated its climate risks by area in 2023. The proposed European Climate Resilience Law would require national climate risk assessments by June 2029.</p>
<table class="steps" style="font-size:7.75pt;line-height:1.3"><tr><th style="width:19%">Country and regions</th><th class="n" style="width:7%">Regions,<br>people</th><th style="width:16.5%">Climate hazards the Commission names</th><th style="width:18.5%">Regional adaptation plans</th><th style="width:8.8%">One authority for both?</th><th>First step (suggestion)</th></tr>{eleven}</table>
<p class="small">Sources: the Commission's 2025 Environmental Implementation Review (plans may have changed since July 2025) and its programme pages. Both: the JTF and the money for climate adaptation. In {sum(c['same_authority'] in ('yes', 'mostly') for c in C)} countries one authority manages all or most of it.</p>
<h2 style="margin-top:6pt">Two kinds of expert help to combine</h2><p>The new platform will join two services. {A('https://ec.europa.eu/regional_policy/funding/just-transition-fund/just-transition-platform/supportground_en', 'JTP Groundwork')} is only open to regions with an approved transition plan. Its four yearly reports describe {len(JTP)} projects, and none is about floods, droughts, heatwaves or wildfires. {A('https://ec.europa.eu/regional_policy/sources/policy/communities-and-networks/cohesion-4-transition/C4T-Groundwork-Lessons-Learned-Brochure-v4.pdf', 'C4T Groundwork')} helps public authorities in all Member States that work with the regional funds. Climate adaptation is the theme of {adaptation(C4T)} of the {len(C4T)} projects in its latest report. C4T Groundwork has already worked on floods in Cyprus and in Valongo, near Porto. The {len(G['Both'])} regions could use both.</p>
<ul><li><b>Technical assistance:</b> eight of the {len(G['Both'])} regions have already had help from JTP Groundwork: Taranto, Sulcis, Istria, Gorj, Baranya, Savinjska, Médio Tejo and the area of Megalopolis in the Peloponnese. A session in each could compare the two plans. Without an adaptation plan, ask what has been assessed, then assess the rest.</li><li><b>Exchanges:</b> with C4T experts, the Romanian county of Galați found 15 places where nature-based solutions could reduce floods. Gorj could use the same method. The Croatian agency REGEA has a climate-proofing tool that Istria could try.</li></ul>{foot(3)}</section>

<section class="page"><h2>A first look at one region: Western Macedonia in Greece</h2>
<p>Western Macedonia has lived from lignite, a type of coal. In 2018 coal mines and coal power plants still gave {X['coal_jobs_2018']:.1f}% of all jobs, directly or indirectly. GDP per head fell from {X['gdp_2004']:.1f}% of the EU average in 2004 to {X['gdp_2024']:.1f}% in 2024. All three of its small regions are at high climate risk, like all 52 in Greece. Two of the platform's working groups met in Florina in September 2025. The table follows the steps of a climate risk and vulnerability assessment, in the terms of the IPCC, the UN's climate panel. It uses published EU data only, as a start for a full local study.</p>
<table style="font-size:8.1pt"><tr><th style="width:12%">Step</th><th style="width:53%">What EU sources show</th><th>What to ask in the region</th></tr>{desk}</table>
<h3>Who has to be at the table</h3><table style="font-size:8.1pt"><tr><th style="width:12%">Level</th><th style="width:53%">Who</th><th>What they bring</th></tr>{who}</table>
<p><b>Possible first steps.</b> Put the transition plan and the adaptation plan side by side and mark the places named in both. Discuss them with everyone in the table above. Then choose one mining site that is due to be restored and check it with the four questions on page 2. Greece's recovery plan, funded until 2026, proposed to restore mining land here too. Ask what was done.</p>
<div class="cols"><div><h3 style="margin-top:6pt">Limits</h3><ul style="font-size:8.4pt;line-height:1.4"><li>The JTF often supports only part of a region. The plan for the Porto area is about Matosinhos, but all {porto['people'] / 1e6:.1f} million people of the area count here. So the true share is lower.</li><li>The measures lean towards the south. Water shortage, wildfire danger and heat cover wide areas, while river and coastal floods are often local. Erftstadt lies in a JTF region near Cologne with a low average. The EU's Copernicus service mapped it in the floods of July 2021.</li><li>The exposure data are preliminary results. The measures do not show how well a region is protected today. Alentejo Litoral, a JTF region in Portugal, just misses the heat limit.</li><li>The first steps are suggestions based on published documents. No authority was interviewed.</li></ul></div>
<div><h3 style="margin-top:6pt">Method</h3><p style="font-size:8.4pt;line-height:1.4">Small regions are the EU's NUTS 3 regions. The comparison covers {len(R):,} of them with {people(R) / 1e6:.0f} million people. The outermost regions have no climate data. High climate risk means above the EU average in two measures of the Joint Research Centre at 2°C of global warming. The first is the share of people exposed to floods, storms, water shortage or wildfire in about 2050 (limit {average(R, e2):.1f}%). The second is the rate of deaths caused by heat, standardised by age, with the population expected for 2100 (limit {average(R, h2):.1f} per 100,000). A JTF region has at least one territory in an approved plan.</p><p style="font-size:8.4pt;line-height:1.4">The workbook double-exposure.xlsx holds all data and formulas, and both limits can be changed there. Built with AI-assisted workflows for coding, analysis and drafting.</p></div></div>
<p class="small" style="font-size:7.1pt;line-height:1.38;margin-top:3pt"><b>Sources.</b> European Commission: {A('https://ec.europa.eu/regional_policy/information-sources/cohesion-report_en', 'Ninth (2024) and Tenth Cohesion Reports')}, map data; {A('https://cohesiondata.ec.europa.eu/d/hgyj-gyin', 'Cohesion Open Data')}; {A('https://environment.ec.europa.eu/law-and-governance/environmental-implementation-review_en', '2025 Environmental Implementation Review')}; {A('https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52025SC0299', 'mid-term evaluation SWD(2025) 299')}; {A('https://ec.europa.eu/regional_policy/whats-new/newsroom/17-12-2026-just-transition-platform-conference-explores-resilience-and-competitiveness-in-transition-regions_en', 'news on the platform, 17 December 2026')}; {A('https://ted.europa.eu/en/notice/-/detail/757807-2026', 'contract notices 757807-2026')} and {A('https://ted.europa.eu/en/notice/843798-2026/html', '843798-2026')}; {A('https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52026PC0730', 'proposal COM(2026) 730')}; reports of JTP Groundwork and C4T Groundwork; {A('https://regions-and-cities.ec.europa.eu/document/download/58aaf5e6-c4cd-409d-adad-2f1a5dd49927_en?filename=C4T_TA_Catalogue_2025.pdf', 'C4T catalogue, 2025')}. Regione Puglia, {A('https://politichecoesione.governo.it/media/uzshgtly/presentazione_regione-puglia_verifica-climatica_20_02_2024.pdf', 'adaptation slides, 2024')}. {A('https://joint-research-centre.ec.europa.eu/scientific-activities/peseta-climate-change-projects/jrc-peseta-v_en', 'Joint Research Centre, PESETA V')}, and García-León and others, Lancet Public Health 9(9), 2024. European Committee of the Regions, {A('https://doi.org/10.2863/8791286', 'Implementation of the Just Transition Mechanism')}, 2025. Eurostat, {A('https://ec.europa.eu/eurostat/databrowser/view/demo_r_pjanaggr3/default/table', 'population 2021')}. Map: sources on page 1. {A('https://mapping.emergency.copernicus.eu/activations/EMSR517/', 'Copernicus EMSR517')}. {A('https://mission-adaptation-portal.ec.europa.eu/about/eu-mission-adaptation-climate-change_en', 'EU Mission on Adaptation')}; {A('https://research-and-innovation.ec.europa.eu/document/download/8a222614-73e5-4253-a3de-d8712885d470_en?filename=ec_rtd_eu-mission-climate-adaptation-meet-the-regions.pdf', 'Charter signatories, May 2025')}. The term "double exposure" comes from O'Brien and Leichenko, Global Environmental Change 10(3), 2000.</p>{foot(4)}</section></body></html>"""

# typographic apostrophes and quotation marks, in the text only
head, body = HTML.split("<body>")
HTML = head + "<body>" + "".join(x if x.startswith("<") else re.sub(r"(?<=\w)'", "’", re.sub(r'"([^"]*)"', "“\\1”", x)) for x in re.split(r"(<[^>]*>)", body))

if __name__ == "__main__":
    out = ROOT / "docs/double-exposure-note.pdf"
    with tempfile.TemporaryDirectory() as t:
        page = Path(t) / "note.html"
        page.write_text(HTML, encoding="utf-8")
        subprocess.run(["swiftc", "-O", str(ROOT / "code/print_pdf.swift"), "-o", f"{t}/print_pdf"], check=True, timeout=60)
        subprocess.run([f"{t}/print_pdf", str(page), str(out), "Double Exposure: where climate risk meets the just transition in the EU's regions"], check=True, timeout=60)
    print(out.relative_to(ROOT), "written")
