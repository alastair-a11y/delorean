"""Read the Invoicing Tracker sheet and write tracker.json for the dashboard.

Usage, from the finance-review folder:
  python3 -I tools/tracker_import.py "<Invoicing Tracker.xlsx>" .

What it reads:
  - each job tab's Summary block (Paid / Awaiting Payment / Job Total, with
    Receivables, Expenses and Balance), the same block on every job tab;
  - the "Invoicing Summary" tab, only to find which jobs are in another currency
    (where "Job Revenue" and "Job Revenue (R)" differ) and convert them to rand;
  - the "Ingrids Most Wanted" tab: the chase list of overdue invoices and notes.
Copies, templates and closed tabs (CLIENT COPY, Copy of, _DONE, OLD RECON, Template)
are skipped, as are tabs with no Summary block or a broken one (#REF!).
"""
import datetime as dt
import json
import os
import re
import sys

import openpyxl

SKIP = ("copy", "_done", "old recon", "template", "invoicing summary", "most wanted")


def num(v):
    return float(v) if isinstance(v, (int, float)) else None


def jn(s):
    m = re.search(r"(\d{3,4})", s or "")
    return m.group(1) if m else ""


def rates(ws):
    """Rand per unit of the job's own currency, by job number and by tab name."""
    by = {}
    for r in ws.iter_rows(values_only=True):
        r = list(r) + [None] * 8
        a, b = num(r[2]), num(r[3])
        if r[0] and a and b and abs(b / a - 1) > 0.01:
            by[str(r[0]).strip()] = b / a
            if r[1]:
                by[str(r[1]).strip()] = b / a
    return by


def summary(rows):
    """The Paid / Awaiting Payment / Job Total block, as (receivables, expenses)."""
    out = {}
    rows = [list(r) + [None] * 20 for r in rows[:12]]
    col = next((j for r in rows for j in range(8, 18) if r[j] == "Job Total"), None)
    if col is None:
        return None
    for r in rows:
        lab = r[col]
        if lab in ("Paid", "Awaiting Payment", "Job Total"):
            rec, exp = r[col + 1], r[col + 2]
            if isinstance(rec, str) or isinstance(exp, str):
                return None
            out[lab] = (num(rec) or 0.0, num(exp) or 0.0)
    return out if "Job Total" in out else None


def main():
    src, dst = sys.argv[1], sys.argv[2]
    wb = openpyxl.load_workbook(src, data_only=True, read_only=True)
    rt = rates(wb["Invoicing Summary"]) if "Invoicing Summary" in wb.sheetnames else {}
    jobs, skipped = [], []
    for ws in wb.worksheets:
        t = ws.title
        if any(s in t.lower() for s in SKIP):
            continue
        s = summary(list(ws.iter_rows(min_row=1, max_row=12, values_only=True)))
        if not s:
            skipped.append(t)
            continue
        n = jn(t)
        rate = rt.get(t) or (rt.get(n) if n else None) or 1.0
        tot, cost = s["Job Total"]
        paid = s.get("Paid", (0.0, 0.0))[0]
        if not tot and not cost:
            continue
        name = re.sub(r"[_|]+\s*JN\s*_?\d+$|[_ ]JN\d+$|_\d{3,4}$", "", t).replace("_", " ").strip(" |")
        jobs.append(dict(tab=t, job=name, jn=n, cur="ZAR" if rate == 1.0 else "foreign",
                         rate=round(rate, 4), tot=round(tot * rate, 2), paid=round(paid * rate, 2),
                         togo=round((tot - paid) * rate, 2), cost=round(cost * rate, 2),
                         margin=round((tot - cost) * rate, 2)))
    chase = []
    if "Ingrids Most Wanted" in wb.sheetnames:
        for r in list(wb["Ingrids Most Wanted"].iter_rows(values_only=True))[1:]:
            r = list(r) + [None] * 6
            if not r[2]:
                continue
            due = r[3].date().isoformat() if isinstance(r[3], dt.datetime) else (str(r[3]) if r[3] else "")
            chase.append(dict(job=str(r[0] or "").strip(), client=str(r[1] or "").strip(),
                              inv=str(r[2]).strip(), due=due, amt=num(r[4]) or 0.0,
                              note=str(r[5] or "").strip()))
    jobs.sort(key=lambda j: -j["togo"])
    out = dict(pulled=dt.date.today().isoformat(), jobs=jobs, chase=chase, skipped=skipped)
    json.dump(out, open(os.path.join(dst, "tracker.json"), "w"), indent=1)
    print(len(jobs), "jobs,", len(chase), "chase notes; skipped:", ", ".join(skipped))
    print("still to come in", round(sum(j["togo"] for j in jobs)))


if __name__ == "__main__":
    main()
