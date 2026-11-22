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
    (TAB / (name + ".md")).write_text("# " + name.replace("_", " ").capitalize() +
        "\n\nIndependent reconstruction. " + note + "\n\n" +
        frame.to_markdown(index=False, floatfmt=f".{digits}f") + "\n")
