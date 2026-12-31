"""Makes data/region_points.csv: one point for each small region, the median place of its postal codes.
Only needed once. Needs raw/points/PCODE_PT_2020_4326.shp.zip (python3 code/download.py --points) and numpy."""
import csv
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "raw/points/PCODE_PT_2020_4326.shp.zip"
NAME = FILE.name.removesuffix(".shp.zip")
INSTEAD = {"DEB33": "DEB3H"}  # the city of Landau has no postal code in the file, so it takes the point of the district around it

with zipfile.ZipFile(FILE) as z:
    shape = z.read(f"{NAME}.shp")
    n = (len(shape) - 100) // 28  # a header of 100 bytes, then 28 bytes for each point
    record = np.frombuffer(shape, np.dtype([("number", ">i4"), ("length", ">i4"), ("type", "<i4"), ("x", "<f8"), ("y", "<f8")]), n, 100)
    codes = []
    with z.open(f"{NAME}.dbf") as f:  # 4.8 GB unpacked, so it is read in pieces
        head = f.read(32)
        rows, start, size = int.from_bytes(head[4:8], "little"), int.from_bytes(head[8:10], "little"), int.from_bytes(head[10:12], "little")
        fields, at = f.read(start - 32), 1
        for i in range(0, len(fields) - 1, 32):
            name, width = fields[i:i + 11].split(b"\0")[0].decode(), fields[i + 16]
            if name.startswith("NUTS3"):
                break
            at += width
        while piece := f.read(size * 20000):
            block = np.frombuffer(piece[:len(piece) // size * size], np.uint8).reshape(-1, size)
            codes.append(np.char.strip(block[:, at:at + width].copy().view(f"S{width}").ravel(), b" '\0"))
codes = np.concatenate(codes)[:rows]
assert len(codes) == rows == n and (record["type"] == 1).all(), (len(codes), rows, n)

wanted = [r["code"] for r in csv.DictReader((ROOT / "data/regions.csv").open(encoding="utf-8"))]
order = np.argsort(codes, kind="stable"); codes, x, y = codes[order], record["x"][order], record["y"][order]
with (ROOT / "data/region_points.csv").open("w", newline="", encoding="utf-8") as f:
    out = csv.writer(f); out.writerow(["code", "longitude", "latitude"]); missing = []
    for code in wanted:
        key = INSTEAD.get(code, code).encode()
        a, b = np.searchsorted(codes, key, "left"), np.searchsorted(codes, key, "right")
        if a == b:
            missing.append(code)
        else:
            out.writerow([code, f"{np.median(x[a:b]):.3f}", f"{np.median(y[a:b]):.3f}"])
print(f"{rows:,} postal codes, {len(wanted) - len(missing)} of {len(wanted)} regions have a point. Without a point: {' '.join(missing) or 'none'}")
