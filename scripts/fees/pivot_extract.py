"""Extract the records behind the pivot cache of a Home Affairs BP00xx .xlsx report.
Usage: pivot_extract.py FILE.xlsx OUTDIR  ->  OUTDIR/<stem>.parquet (categoricals for coded fields).
Memory-light: codes are written into preallocated numpy arrays while streaming the XML."""
import sys, re, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np, pandas as pd

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
src, outdir = Path(sys.argv[1]), Path(sys.argv[2]); outdir.mkdir(parents=True, exist_ok=True)

def val(e):
    t = e.tag[len(NS):]
    if t == "m": return None
    v = e.get("v")
    return float(v) if t == "n" else v

with zipfile.ZipFile(src) as z:
    root = ET.fromstring(z.read("xl/pivotCache/pivotCacheDefinition1.xml"))
    n = int(root.get("recordCount"))
    names, shared = [], []
    for cf in root.iter(NS + "cacheField"):
        names.append(cf.get("name"))
        si = cf.find(NS + "sharedItems")
        shared.append([val(e) for e in si] if si is not None and len(si) else None)
    cols = [np.full(n, -1, np.int16) if s is not None else np.full(n, np.nan) for s in shared]
    i = 0
    with z.open("xl/pivotCache/pivotCacheRecords1.xml") as f:
        it = ET.iterparse(f, events=("start", "end"))
        _, top = next(it)
        for ev, el in it:
            if ev == "end" and el.tag == NS + "r":
                for j, c in enumerate(el):
                    t = c.tag[len(NS):]
                    if t == "x": cols[j][i] = int(c.get("v"))
                    elif t == "n": cols[j][i] = float(c.get("v"))
                i += 1; top.clear()
assert i == n, (i, n)
df = pd.DataFrame({nm: (pd.Categorical.from_codes(c, categories=pd.Index([("NA" if s is None else str(s)) for s in sh]))
                        if sh is not None else c) for nm, c, sh in zip(names, cols, shared)})
out = outdir / (src.stem[:40] + ".parquet")
df.to_parquet(out, index=False)
print(out.name, df.shape, "Total sum", df["Total"].sum())
