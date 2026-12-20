"""Read the Invoicing Tracker sheet and write tracker.json for the dashboard.

Usage, from the finance-review folder:
  python3 -I tools/tracker_import.py "<Invoicing Tracker.xlsx>" .

What it reads:
  - each job tab's invoice lines (the payment schedule: Amount and Status columns), added up
    by status; the Summary block below is only a fallback, because on several tabs its
    formulas don't match the lines (TVCs, Next Lifetime);
  - each job tab's Summary block, for costs (Paid / Awaiting Payment / Job Total, with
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


def schedule(rows):
    """Add up the payment-schedule lines themselves: every line under a header that has
    '%' and 'Status' columns, by its Status. Expense sections (no '%' column) are ignored.
    Returns (total, paid, n_lines) or None when the tab has no such lines."""
    amt = stc = inv = None
    tot = paid = 0.0
    n = 0
    lines = []
    for r in rows:
        r = list(r) + [None] * 20
        cells = [str(v).strip().lower() if isinstance(v, str) else None for v in r[:20]]
        if "status" in cells:
            if "%" in cells:
                a = [j for j, c in enumerate(cells) if c and c.startswith("amount incl")] or \
                    [j for j, c in enumerate(cells) if c and c.startswith("amount")]
                amt, stc = (a[0] if a else None), cells.index("status")
                inv = next((j for j, c in enumerate(cells) if c and c.startswith("invoice")), None)
            else:
                amt = stc = None
            continue
        if amt is None:
            continue
        v, st, first = num(r[amt]), r[stc], r[0]
        if v is None or not isinstance(st, str) or not st.strip():
            continue
        if isinstance(first, str) and first.strip().lower() == "total":
            continue
        tot += v
        n += 1
        if st.strip().lower().startswith("paid"):
            paid += v
        no = r[inv] if inv is not None and isinstance(r[inv], str) else ""
        lines.append([no.strip(), round(v, 2), st.strip()])
    return (tot, paid, n, lines) if n else None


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
        sc = schedule(list(ws.iter_rows(values_only=True)))
        src_ = "summary"
        if sc:
            if abs(sc[0] - tot) > 1 or abs(sc[1] - paid) > 1:
                print("  %s: Summary says %.0f total, %.0f paid; the invoice lines add up to %.0f total, %.0f paid"
                      % (t, tot, paid, sc[0], sc[1]))
            tot, paid = sc[0], sc[1]
            src_ = "lines"
        lines = sc[3] if sc else []
        if not tot and not cost:
            continue
        name = re.sub(r"[_|]+\s*JN\s*_?\d+$|[_ ]JN\d+$|_\d{3,4}$", "", t).replace("_", " ").strip(" |")
        jobs.append(dict(tab=t, job=name, jn=n, cur="ZAR" if rate == 1.0 else "foreign",
                         rate=round(rate, 4), tot=round(tot * rate, 2), paid=round(paid * rate, 2),
                         togo=round((tot - paid) * rate, 2), cost=round(cost * rate, 2), src=src_, lines=lines,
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
