#!/usr/bin/env python3
"""FY2025 OPT approval shares from the four official USCIS I-765 quarterly workbooks (audit).
Files (byte-identical to uscis.gov on Nov 25, 2026): calibration_v2/raw/i765_application_for_employment_
fy2025_q1.xlsx, _q2.xlsx, _q3.xlsx, _q4_v1.xlsx; one sheet each. Columns are located by their header
row (filing type x Receipt/Approval/Denial/Pending). Rate = approvals / (approvals + denials) of
decisions made in FY2025 (Oct 1, 2024 - Sep 30, 2025); receipts and pending cases are not used."""
from openpyxl import load_workbook
files = ["i765_application_for_employment_fy2025_q%d.xlsx" % q for q in (1, 2, 3)] + ["i765_application_for_employment_fy2025_q4_v1.xlsx"]
tot = {}
for f in files:
    rows = list(load_workbook("calibration_v2/raw/" + f, read_only=True, data_only=True).worksheets[-1].values)
    types = [v for v in next(r for r in rows if r and any(isinstance(v, str) and v.startswith("Application for EAD") for v in r if v)) if v]
    head = next(r for r in rows if r and r[0] == "EAD Eligibility Category")
    for r in rows:
        if r and r[0] in ("C03B", "C03C"):
            for j, h in enumerate(head):
                if isinstance(h, str) and h[:-1] in ("Approval", "Denial"):
                    ftype = types[(j - 2) // 4].replace("Application for EAD-", "")
                    key = (r[0], ftype, h[:-1]); tot[key] = tot.get(key, 0) + int(r[j] or 0)
for cat in ("C03B", "C03C"):
    for ftype in ("Initial", "Renewal", "TOTAL"):
        a, d = tot[(cat, ftype, "Approval")], tot[(cat, ftype, "Denial")]
        print(f"{cat} {ftype:8s} approvals {a:7d} denials {d:5d} rate {100*a/(a+d):.4f}%")
