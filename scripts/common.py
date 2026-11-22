"""Local paths and deterministic rendering for the independent reconstruction."""
from pathlib import Path
import hashlib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
AUD = ROOT / "research_audit_2026-10-27"
POL = AUD / "documentation/policy"
DATA = AUD / "data/benchmark"
TAB = AUD / "tables"
FIG = AUD / "figures"
IPEDS = AUD / "data/ipeds"
for folder in (POL, DATA, TAB, FIG):
    folder.mkdir(exist_ok=True, parents=True)

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def table(name, frame, note, digits=4):
    # Format integer counts separately from continuous estimates and retain leading zeros in labels.
    pretty=frame.copy()
    for c in pretty:
        if pd.api.types.is_integer_dtype(pretty[c]):
            pretty[c]=pretty[c].map(lambda x:f"{x:,}" if pd.notna(x) and c not in {"year","event","cohort","first","last","base","end"} else str(x))
        elif pd.api.types.is_float_dtype(pretty[c]):
            pretty[c]=pretty[c].map(lambda x:f"{x:.{digits}f}" if pd.notna(x) else "—")
    (TAB / (name + ".md")).write_text("# " + name.replace("_", " ").capitalize() +
        "\n\nIndependent reconstruction. " + note + "\n\n" +
        pretty.to_markdown(index=False,disable_numparse=True) + "\n")
