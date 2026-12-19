"""Turn the budget sheet's "Incoming Revenue" tab into jobs.json for the dashboard.

Usage: python3 -I tools/sheet_jobs.py "Budget FY27 & 28.xlsx" > jobs.json

Reads two blocks from the tab:
  * the job list (Studio, Job Name, Status, Total Remaining), split into
    won ("In") and still bidding ("Bidding")
  * "Cash Flow Estimates (R'000)": the month-by-month schedule of money expected
Rows that aren't client work (loans, bank moves, rows already invoiced in Xero)
are left out so nothing is counted twice.
"""
import datetime as dt
import json
import sys

import openpyxl

SKIP_SCHED = {"invoiced", "banked", "pull usd", "drawdown from bank", "monthly total"}
SKIP_LEADS = {"agame loan"}


def num(v):
    return float(v) if isinstance(v, (int, float)) else None


def month_key(v):
    if isinstance(v, (dt.datetime, dt.date)):
        return f"{v.year}-{v.month:02d}"
    if isinstance(v, str):
        try:
            d = dt.datetime.strptime(v.strip(), "%b %Y")
            return f"{d.year}-{d.month:02d}"
        except ValueError:
            return None
    return None


def key(name):
    """First word of a job name, lower case: 'Lukas Job' and 'Lukas' match."""
    return str(name).strip().split()[0].lower()


def main(path):
    ws = openpyxl.load_workbook(path, data_only=True)["Incoming Revenue"]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    won, bid, sched = [], [], []
    mode, months, tags = None, [], {}
    for r in rows:
        r = (r + [None] * 20)[:20]
        if r[1] == "Job Name":
            mode = "leads"
            continue
        if r[1] == "Job" and month_key(r[2]):
            mode, months = "sched", [month_key(v) for v in r[2:16]]
            continue
        if r[0] == "Cash position" or (isinstance(r[1], str) and r[1].startswith("Cash Flow")):
            if r[0] == "Cash position":
                mode = None
            continue
        if mode == "leads":
            name, status, rem = r[1], r[2], num(r[3])
            if not name or not isinstance(status, str):
                continue
            studio = {"CPT": "cpt", "JHB": "jhb"}.get(str(r[0] or "").strip().upper(), "")
            if studio:
                tags[key(name)] = studio
            if name.strip().lower() in SKIP_LEADS or not rem or rem <= 0:
                continue
            note = " ".join(str(x) for x in (r[4], r[5]) if isinstance(x, str))
            job = {"n": name.strip(), "v": rem, "note": note.strip(), "e": studio}
            (won if status.strip().lower() == "in" else bid).append(job)
        elif mode == "sched":
            name = r[1]
            if not isinstance(name, str) or name.strip().lower() in SKIP_SCHED:
                continue
            m = {}
            for k, v in zip(months, r[2:16]):
                if k and num(v) and num(v) > 0:
                    m[k] = round(num(v) * 1000)
            if m:
                sched.append({"n": name.strip(), "m": m})
    # a studio tag on the job list carries over to the schedule row of the same job
    for j in sched:
        j["e"] = tags.get(key(j["n"]), "")
    # won jobs that already have a schedule row would be counted twice: keep the schedule
    names = {key(j["n"]) for j in sched}
    dup = [j["n"] for j in won if key(j["n"]) in names]
    won = [j for j in won if key(j["n"]) not in names]
    json.dump({"source": "The Refinery Budget FY27 & 28, Incoming Revenue tab",
               "pulled": dt.date.today().isoformat(),
               "sched": sched, "won": won, "bid": bid, "dup": dup}, sys.stdout, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
