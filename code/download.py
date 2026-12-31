"""Downloads the source files into raw/ with curl, about 20 MB. Run: python3 code/download.py [folder]
With --points also the postal code points (136 MB). They are only needed to make data/region_points.csv again."""
import io
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

FOLDER = [a for a in sys.argv[1:] if not a.startswith("--")]
RAW = Path(FOLDER[0]) if FOLDER else Path(__file__).resolve().parent.parent / "raw"
REPORTS = "https://ec.europa.eu/regional_policy/sources/reports"
OPEN_DATA = "https://cohesiondata.ec.europa.eu/resource/hgyj-gyin.json?$query="
MONEY = "sum(eu_amount) as eu where dimension_type like '%ntervention%'"
BY_OBJECTIVE = f"select ms, cci, programme_title_short, fund, specific_objective_code, specific_objective_short_name, {MONEY} and fund in ('ERDF','CF','JTF') group by ms, cci, programme_title_short, fund, specific_objective_code, specific_objective_short_name limit 20000"
BY_CODE = f"select ms, fund, category_code, {MONEY} group by ms, fund, category_code limit 20000"

FILES = {
    "cohesion9_map_data.xlsx": f"{REPORTS}/cohesion9/9thCohesionReportMapData.zip",
    "cohesion10_map_data.xlsm": f"{REPORTS}/cohesion10/Tenth_Cohesion_Report_-_Online_annex_-_Maps.xlsm",
    "jrc_heat_cold_deaths.xlsx": "https://joint-research-centre.ec.europa.eu/document/download/2f7d966d-591d-44b9-aa61-6878dfa11919_en?filename=Peseta_v_Temperature_Related_Mortality_data_August_2024_en.xlsx",
    "population_2021.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/demo_r_pjanaggr3?format=JSON&time=2021&sex=T&age=TOTAL&unit=NR",
    "planned_money_by_objective.json": OPEN_DATA + quote(BY_OBJECTIVE),
    "planned_money_by_code.json": OPEN_DATA + quote(BY_CODE),
    "natural_earth/ne_50m_admin_0_countries.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_50m_admin_0_countries.geojson",
}
if "--points" in sys.argv:
    FILES["points/PCODE_PT_2020_4326.shp.zip"] = "https://gisco-services.ec.europa.eu/distribution/v2/pcode/shp/PCODE_PT_2020_4326.shp.zip"


def get(name):
    data = subprocess.run(["curl", "-fsSL", "-m", "300", "-A", "Mozilla/5.0 (compatible; research)", FILES[name]], check=True, capture_output=True).stdout
    if FILES[name].endswith("MapData.zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            data = z.read(next(n for n in z.namelist() if n.lower().endswith(".xlsx")))
    (RAW / name).parent.mkdir(parents=True, exist_ok=True); (RAW / name).write_bytes(data)
    return f"{name}: {len(data):,} bytes"


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        print(*pool.map(get, FILES), sep="\n")
