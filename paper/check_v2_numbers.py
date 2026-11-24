#!/usr/bin/env python3
"""Audit paper/v2_numbers.tex against the manuscript.

    python paper/check_v2_numbers.py          # summary; exit 1 if any key is undefined
    python paper/check_v2_numbers.py --list   # also list every provisional key

Reports (1) keys used in the .tex sources but never defined, (2) keys defined
but never used, and (3) keys still provisional (\\setvp / \\setvtp).
"""

import argparse
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
NUMBERS = HERE / "v2_numbers.tex"
SOURCES = [HERE / "main.tex", *sorted((HERE / "sections").glob("*.tex"))]
SKIP = {"model.tex", "calibration.tex", "proofs.tex"}  # superseded v1 sections

DEF = re.compile(r"\\setv(t?)(p?)\{([^}]*)\}")
USE_ONE = re.compile(r"\\(?:V|Vabs|Vraw)\{([^}]*)\}")
USE_TWO = re.compile(r"\\(?:Vratio|Vphistar)\{([^}]*)\}\{([^}]*)\}")
USE_SUM = re.compile(r"\\Vsum\{[^}]*\}\{([^}]*)\}")


def strip_comments(text):
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in text.splitlines())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    defined, provisional = {}, []
    for _, prov, key in DEF.findall(strip_comments(NUMBERS.read_text())):
        defined[key] = bool(prov)
        if prov:
            provisional.append(key)

    used = {}
    for path in SOURCES:
        if path.name in SKIP:
            continue
        text = strip_comments(path.read_text())
        keys = USE_ONE.findall(text)
        for a, b in USE_TWO.findall(text):
            keys += [a, b]
        for group in USE_SUM.findall(text):
            keys += [k.strip() for k in group.split(",")]
        for k in keys:
            used.setdefault(k, set()).add(path.name)

    undefined = sorted(k for k in used if k not in defined)
    unused = sorted(k for k in defined if k not in used)
    print(
        f"defined keys: {len(defined)}  used keys: {len(used)}  provisional: {len(provisional)}"
    )
    active = {"main.tex"}
    todo = [HERE / "main.tex"]
    while todo:
        parent = todo.pop()
        for name in re.findall(
            r"\\input\{([^}]+)\}", strip_comments(parent.read_text())
        ):
            child = (HERE / name).with_suffix(".tex")
            if child != NUMBERS and child.name not in active:
                active.add(child.name)
                todo.append(child)
    active_provisional = sorted(k for k in provisional if used.get(k, set()) & active)
    print(
        f"Provisional numerical inputs referenced by active manuscript: {len(active_provisional)}"
    )
    if active_provisional:
        print(", ".join(active_provisional))
    if undefined:
        print("\nUNDEFINED (used but not set in v2_numbers.tex):")
        for k in undefined:
            print(f"  {k}  <- {', '.join(sorted(used[k]))}")
    if unused:
        print("\nDefined but not used in the manuscript:")
        for k in unused:
            print(f"  {k}")
    if args.list and provisional:
        print("\nProvisional (replace \\setvp by \\setv once computed):")
        for k in provisional:
            print(f"  {k}")
    raise SystemExit(1 if undefined else 0)


if __name__ == "__main__":
    main()
