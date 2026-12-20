"""Refresh data.js (the numbers behind index.html) from the other data files.

Usage, from the finance-review folder:
  python3 -I tools/refresh_data.py

Reads:
  data.js      the report's numbers (Performance Factory's layout), updated in place
  jobs.json    incoming revenue, from tools/sheet_import.py
  budget.json  budget and salaries, from tools/sheet_import.py
  cash.json    today's bank balances from Xero
  tracker.json the Invoicing Tracker, from tools/tracker_import.py (optional)
  manual_jobs.json jobs added by hand, on top of the sheet's list (optional)
  software.json the software payment schedule, from tools/software_import.py (optional)
"""
import datetime as dt
import json
import os

PRE = "const D="


def load():
    s = open("data.js").read().strip()
    return json.loads(s[len(PRE):].rstrip(";"))


def nice(d):
    return f"{d.day} {d.strftime('%b %Y')}"


def trk_vs_xero(trk, ar):
    """Still to come in per job, from its invoice lines, checked against Xero.
    A line that's paid counts nothing. A line that's been invoiced (awaiting payment,
    overdue) counts what Xero says is still owed on that invoice, and nothing if Xero no
    longer shows it as unpaid. A line not invoiced yet counts in full."""
    owed = {}
    for x in ar:
        owed.setdefault(x["inv"].upper(), []).append(x["tot"])
    for j in trk["jobs"]:
        if not j.get("lines"):
            continue
        r = j.get("rate") or 1.0
        inv = notinv = 0.0
        for no, amt, st in j["lines"]:
            st = st.lower()
            if st.startswith("paid"):
                continue
            z = amt * r
            issued = any(w in st for w in ("awaiting payment", "overdue", "sent", "outstanding"))
            if issued and no and no.upper().startswith("INV"):
                cands = [o for o in owed.get(no.upper(), []) if o <= z * 1.1 + 1]
                inv += cands[0] if cands else 0.0
            elif issued:
                inv += z
            else:
                notinv += z
        j["owed"] = round(inv, 2)
        j["notinv"] = round(notinv, 2)
        j["togo"] = round(inv + notinv, 2)
        j["paid"] = round(j["tot"] - j["togo"], 2)
    trk["jobs"].sort(key=lambda j: -j["togo"])
    return trk


def main():
    D = load()
    jobs = json.load(open("jobs.json"))
    bud = json.load(open("budget.json"))
    cash = json.load(open("cash.json"))
    ye = D["ye"]

    # incoming revenue: the top block of the Incoming Revenue tab, nothing else
    # jobs added by hand (manual_jobs.json) go on top of the sheet's list
    if os.path.exists("manual_jobs.json"):
        man = json.load(open("manual_jobs.json"))
        # sheet rows to leave out, by exact name (e.g. the old "Lukas Job" tally)
        drop = {d.strip().lower() for d in man.get("drop", [])}
        jobs["jobs"] = [j for j in jobs["jobs"] if j["n"].strip().lower() not in drop]
        names = [j["n"].lower() for j in jobs["jobs"]]
        extra = [m for m in man["jobs"] if not any(m.get("match", "\0") in n for n in names)]
        jobs["jobs"] = jobs["jobs"] + extra
    by = {}
    for j in jobs["jobs"]:
        by[j["st"]] = by.get(j["st"], 0) + j["v"]
    # what lands by end March: In jobs, less any marked as coming after March
    commit = sum(j["v"] for j in jobs["jobs"] if j["st"] == "In" and j.get("w") != "later")
    pipe = ye["pipe"]
    pipe.update({"jobs": [{"job": j["n"], "st": j["st"], "v": j["v"], "e": j["e"], **({"w": j["w"]} if j.get("w") else {}), **({"note": j["note"], "manual": True} if j.get("month") else {})} for j in jobs["jobs"]],
                 "byStatus": by, "commit": commit, "bidHead": by.get("Bidding", 0),
                 "summary": jobs["summary"], "invoiced": jobs["invoiced"], "pulled": jobs["pulled"]})
    D["pipe"] = pipe
    n = ye["nrem"]
    for sc in ye["sc"]:
        if sc["k"] == "commit":
            rem = sc["rem"]
            rem["ti"] = commit
            rem["np"] = commit + rem["oi"] - rem["texp"]
            sc["fy"]["ti"] = ye["ytdTi"] + commit
            sc["fy"]["np"] = ye["ytdNp"] + rem["np"]
            sc["revm"] = commit / n
            sc["note"] = (f"R{round(commit / n):,} a month: the jobs marked In on the incoming revenue tab, "
                          f"R{round(commit):,}, spread over December to March.")

    # bank today, from Xero
    d = dt.date.fromisoformat(cash["date"])
    tot = cash["cpt"] + cash["jhb"]
    wf = [w for w in D["wf"] if not w.get("live")]
    wf.append({"d": nice(d), "ss": cash["cpt"], "tfo": cash["jhb"], "live": True, "tot": tot,
               "mv": tot - wf[-1]["tot"], "apportioned": False})
    D["wf"] = wf
    c = D["cash"]
    c.update({"close": tot, "closeD": nice(d), "move": tot - c["open"], "cpt": cash["cpt"], "jhb": cash["jhb"],
              "n": len(wf) - 1})

    # salaries by team (no names), from the budget sheet
    D["sal"] = bud["sal"]
    D["budNet"] = bud["budNet"]
    D["refreshed"] = dt.date.today().isoformat()

    if os.path.exists("software.json"):
        D["sw"] = json.load(open("software.json"))
    if os.path.exists("tracker.json"):
        trk = json.load(open("tracker.json"))
        # tracker tabs to leave out (out of date), listed in manual_jobs.json under "tracker_drop"
        if os.path.exists("manual_jobs.json"):
            tdrop = {d.strip().lower() for d in json.load(open("manual_jobs.json")).get("tracker_drop", [])}
            trk["jobs"] = [j for j in trk["jobs"] if j["job"].strip().lower() not in tdrop]
        D["trk"] = trk_vs_xero(trk, D.get("ar", {}).get("inv", []))
    open("data.js", "w").write(PRE + json.dumps(D, separators=(",", ":")) + ";\n")
    print("In", commit, "Bidding", by.get("Bidding"), "cash", tot, "commit FY np",
          [s["fy"]["np"] for s in ye["sc"] if s["k"] == "commit"])


if __name__ == "__main__":
    main()
