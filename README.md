# Double Exposure

**Where climate risk meets the just transition in the EU's regions**

The European Commission plans to join its Just Transition Platform and its community Cohesion4Transitions (C4T) into a larger Transition and Resilience Platform. This project compares two maps, one of high climate risk and one of the Just Transition Fund, and suggests where the new platform could start.

**[Read the note (PDF, 4 pages)](docs/double-exposure-note.pdf)**

![Map of 1,152 small regions of the EU in four groups, one circle for each region, sized by people. 35 regions with 12 million people have high climate risk and areas supported by the Just Transition Fund. 192 regions with 86 million people have high climate risk only. 127 regions with 57 million people have the fund only. 798 regions with 286 million people have neither.](docs/double-exposure-map.png)

## Findings

**Most people in high-risk regions live outside the regions of the fund.** High climate risk here means above the EU average in two measures, at 2°C of global warming. The first is the share of people exposed to floods, storms, water shortage or wildfire danger in 2050. The second is the rate of deaths caused by heat, with the population expected for 2100. 98 million people live in the 227 small regions that are above in both. One in eight of them lives in a region of the fund. Among all 441 million people compared, it is about one in six, so the map of the fund says little about climate risk. Ten versions of the climate test put the first share between 11% and 14%.

**35 regions face both.** They lie in 11 countries in the south and south-east of the EU, for example Western Macedonia in Greece, Teruel in Spain, Taranto in Italy and Gorj in Romania. This number depends on the limits. With both limits 25% higher it is 28 regions in seven countries, and with both 25% lower it is 46 in 13.

**The first step differs by country.** In five of the 11 countries the Commission reports regional adaptation plans, which can be connected with the transition plans. For the other six it reports no regional plans, only some, or only a national strategy. There the first question is mostly what has been assessed so far, and what is missing is assessed then. By May 2025, the Charter of the [EU Mission on Adaptation](https://mission-adaptation-portal.ec.europa.eu/about/eu-mission-adaptation-climate-change_en) was signed for 20 of the 35 regions. For 16 of them a regional authority or an association of municipalities signed, for the other four only local authorities. The Charter is a political promise to prepare for climate change. A good first step is to ask these signatories what has been done. Puglia, the region of Taranto, rated its climate risks by area in 2023.

**The new platform will join two kinds of expert help, and the 35 regions could use both.** JTP Groundwork is open to regions with a transition plan. None of the 31 projects in its reports is about floods, droughts, heatwaves or wildfires. C4T Groundwork helps public authorities that work with the regional funds, and climate adaptation is the theme of 4 of the 12 projects in its latest report. Eight of the 35 regions have already had help from JTP Groundwork and could go first. C4T Groundwork has already worked on floods in Cyprus and in Valongo, near Porto.

**Restored land could be a place to start.** In these 11 countries the fund plans no money in the spending categories for floods, fires and other climate risks. In seven of them it plans EUR 586 million for restoring industrial sites and polluted land. This money is planned for whole countries, so part of it can go to regions with lower climate risk. Sites that are not yet designed can still be planned for the future climate.

The fund was made for the social, economic and environmental effects of the transition, so this is no criticism of it.

## What is in this folder

| File | What it is |
|---|---|
| [docs/double-exposure-note.pdf](docs/double-exposure-note.pdf) | The note: result, 11 countries, a first look at Western Macedonia, limits and method |
| [double-exposure.xlsx](double-exposure.xlsx) | The workbook with live formulas. Change the two yellow limits and every result follows |
| [data/regions.csv](data/regions.csv) | 1,152 small regions with people, income group, fund and climate data |
| [data/countries.csv](data/countries.csv) | The evidence for the 11 countries, with report and page |
| [data/fund_regions.csv](data/fund_regions.csv) | The regions of the fund, with a note where a code was changed |
| [data/money.csv](data/money.csv) | Planned EU money by country, 2021 to 2027 |
| [data/western_macedonia.csv](data/western_macedonia.csv) | The figures for Western Macedonia |
| [data/region_points.csv](data/region_points.csv) | One point for each region, for the map |
| [data/platform_projects.csv](data/platform_projects.csv) | 43 projects of the two services for expert help |
| [data/mission_charter.csv](data/mission_charter.csv) | The 35 regions, and who signed the Charter of the EU Mission on Adaptation (list of May 2025) |
| [SOURCES.md](SOURCES.md) | Sources, terms of use, and how the data were put together. A short list for the workbook is in [data/sources.csv](data/sources.csv) |
| [code](code) | The scripts that fetch the data files and build the workbook, the map and the note. They also build the tables of regions, money, map points and Western Macedonia. The other tables were compiled from the reports in SOURCES.md |

## Limits

- The fund often supports only part of a region, so the true share is lower.
- The two climate measures lean towards the south. Water shortage, wildfire danger and heat cover wide areas, while river and coastal floods are often local. A region below the EU average can still flood badly.
- The exposure data are preliminary results of the Joint Research Centre. The measures do not show how well a region is protected today.
- The first steps are suggestions based on published documents. No authority was interviewed.

## How the numbers were checked

A second script works out all 5,037 formulas of the workbook on its own and finds no difference. It also changes the two limits and compares the result with the table of tests. For ten countries, the regions of the fund were also compared with the Commission's open data. Separate AI checks compared the numbers and the sentences with the sources, and their corrections are included. No person has compared every row by hand.

```
python3 code/download.py          # fetch the source files
python3 code/build_data.py        # regions.csv, money.csv and western_macedonia.csv in data
python3 code/results.py           # print all results
python3 code/build_workbook.py    # double-exposure.xlsx
python3 code/check_workbook.py    # check all formulas
python3 code/make_map.py          # docs/double-exposure-map.png
python3 code/build_note.py        # docs/double-exposure-note.pdf, on a Mac
```

## Credits

Data: European Commission, Joint Research Centre, European Committee of the Regions and Eurostat, © European Union. Places on the map: © European Union - GISCO, 2024, postal code point dataset, Licence CC-BY-SA 4.0. Borders: Natural Earth.

**Use of AI:** Claude, an AI model, helped with the analysis, the code and the texts. The author set the scope and the rules for data and sources.

## Licence

Code and compiled tables: [MIT](LICENSE). The map, also inside the note, and `data/region_points.csv` are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), like the postal code points they come from. The sources keep their own terms, listed in [SOURCES.md](SOURCES.md).
