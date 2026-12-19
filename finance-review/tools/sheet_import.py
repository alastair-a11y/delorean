"""Read the budget sheet and write the two sheet-based data files for the dashboard.

Usage:
  python3 -I tools/sheet_import.py "The Refinery Budget FY27 & 28.xlsx" .

Writes, into the folder given (the dashboard folder):
  jobs.json    Incoming revenue, from the top of the "Incoming Revenue" tab only:
               the Lead List Summary, the Invoiced block and the job list under them.
  budget.json  The FY27 and FY28 budget by category ("Budget" tab), the sheet's own
               actuals by category ("Rolled Up Overlay"), and salaries by team
               ("Salaries Budget" and "November Salaries"). Team totals and headcounts
               only: no names or individual pay leave the sheet.
"""
import datetime as dt
import json
import os
import sys

import openpyxl

CATS = ["Revenue", "Other Income", "Subscription & Softwares", "Payroll", "Project based Freelancers",
        "Facility Costs", "Other Staff Costs", "Equipment Rental", "Other Fixed Costs", "Currency Gains/Losses"]
MGMT_FEE = {"a/game"}  # a company on the salaries tab, not a person


def num(v):
    return float(v) if isinstance(v, (int, float)) else None


def mk(d):
    return f"{d.year}-{d.month:02d}" if isinstance(d, (dt.datetime, dt.date)) else None


def rows(wb, name):
    return [list(r) + [None] * 4 for r in wb[name].iter_rows(values_only=True)]


def incoming(wb):
    rs = rows(wb, "Incoming Revenue")
    summary, invoiced, jobs, block = [], [], [], None
    for r in rs:
        a, b, c, d = r[0], r[1], r[2], r[3]
        if b == "Lead List Summary":
            block = "sum"; continue
        if b == "Invoiced":
            block = "inv"; continue
        if b == "Job Name":
            block = "jobs"; continue
        if block == "sum" and isinstance(c, str) and num(d) is not None:
            summary.append({"n": c.strip(), "v": num(d)})
        elif block == "inv" and isinstance(b, str) and num(d) is not None:
            invoiced.append({"n": b.strip(), "st": (c or "").strip(), "v": num(d)})
        elif block == "inv" and isinstance(b, str) and b.strip().lower().endswith("bank"):
            invoiced.append({"n": b.strip(), "st": "", "v": num(d) or 0})
        elif block == "jobs":
            if not isinstance(b, str) or not isinstance(c, str):
                if isinstance(c, str) and c.strip().lower() == "not bid yet":
                    break
                continue
            v = num(d)
            if not v:
                continue  # blank or zero; negatives (credits) are kept, as the sheet counts them
            note = " ".join(str(x) for x in (r[4], r[5]) if isinstance(x, str)).strip()
            jobs.append({"n": b.strip(), "st": c.strip(), "v": v, "note": note,
                         "e": {"CPT": "cpt", "JHB": "jhb"}.get(str(a or "").strip().upper(), "")})
    return {"source": "The Refinery Budget FY27 & 28, Incoming Revenue tab (top block)",
            "pulled": dt.date.today().isoformat(), "summary": summary, "invoiced": invoiced, "jobs": jobs}


def budget(wb):
    rs = rows(wb, "Budget")
    hi = next(i for i, r in enumerate(rs) if sum(1 for v in r if mk(v)) >= 6)
    cols = {i: mk(h) for i, h in enumerate(rs[hi]) if mk(h)}
    bud, net = {}, {}
    for r in rs[hi + 1:]:
        if r[0] in CATS:  # one line item: add it to its category
            c = bud.setdefault(r[0], {})
            for i, m in cols.items():
                c[m] = c.get(m, 0) + (num(r[i]) or 0)
        elif r[1] == "Net Profit":
            net = {m: num(r[i]) or 0 for i, m in cols.items()}
        elif r[1] is None and r[2] in CATS:
            break  # the summary block at the bottom repeats the categories
    # the sheet's own actuals, by category
    ro = rows(wb, "Rolled Up Overlay")
    kind, hdr2 = ro[0], ro[1]
    act = {}
    for r in ro[3:]:
        if r[0] in CATS or r[0] == "Net Profit":
            act[r[0]] = {mk(hdr2[i]): num(r[i]) or 0 for i in range(1, len(hdr2))
                         if mk(hdr2[i]) and kind[i] == "Achieved" and mk(hdr2[i]) >= "2025-04"}
    # salaries by team
    rs = rows(wb, "Salaries Budget")
    hdr = rs[0]
    scol = {i: mk(h) for i, h in enumerate(hdr) if mk(h)}
    teams, heads, fee = {}, {}, {}
    for r in rs[1:]:
        if r[1] is None and isinstance(r[2], str) and r[2] != "Payroll" and num(r[3]) is not None:
            teams[r[2].strip().title()] = {scol[i]: num(r[i]) or 0 for i in scol}
        elif isinstance(r[1], str) and isinstance(r[2], str):
            t = r[1].strip().title()
            if r[2].strip().lower() in MGMT_FEE:
                fee = {scol[i]: num(r[i]) or 0 for i in scol}
                continue
            h = heads.setdefault(t, {})
            for i, m in scol.items():
                h[m] = h.get(m, 0) + (1 if (num(r[i]) or 0) > 0 else 0)
    nov = {}  # team totals only: stop at the first gap, before the per-person lists
    for r in rows(wb, "November Salaries"):
        if not isinstance(r[0], str) or num(r[1]) is None:
            if nov:
                break
            continue
        nov[r[0].strip().title()] = num(r[1])
    return {"source": "The Refinery Budget FY27 & 28", "pulled": dt.date.today().isoformat(),
            "bud": bud, "budNet": net, "act": act, "sal": {"teams": teams, "heads": heads, "fee": fee, "nov": nov}}


def main(path, out):
    wb = openpyxl.load_workbook(path, data_only=True)
    for name, data in (("jobs.json", incoming(wb)), ("budget.json", budget(wb))):
        with open(os.path.join(out, name), "w") as f:
            json.dump(data, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ".")
