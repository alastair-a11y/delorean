"""Fold one day's Xero pull into data.js: receivables, bills we owe and the month so far.

Usage, from the finance-review folder:
  python3 -I tools/xero_daily.py xero/daily_2026-12-19.json

The input file holds, for both companies (CPT and JHB), copied from the Xero tools:
  ar   aged receivables, one row per unpaid invoice (get_aged_receivables)
  ap   aged payables, one row per unpaid bill (get_aged_payables)
  month_invoices  every invoice issued this month: [amount_total, currency_rate] (get_invoices)
  mtd  this month's P&L so far and the same days last year (get_profit_and_loss)
See xero/daily_2026-12-19.json for the layout.
"""
import datetime as dt
import json
import sys

PRE = "const D="
KEYS = ["cur", "u1", "b1", "b2", "b3", "b4", "b5", "b6", "b7", "old"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def load():
    s = open("data.js").read().strip()
    return json.loads(s[len(PRE):].rstrip(";"))


def save(D):
    open("data.js", "w").write(PRE + json.dumps(D, separators=(",", ":")) + ";\n")


def nice(d):
    return f"{d.day} {dt.date(2000, d.month, 1).strftime('%B')} {d.year}"


def blank():
    return {k: 0.0 for k in KEYS}


def finish(t):
    """Add the derived columns the page reads (same rules as Performance Factory's)."""
    t["tot"] = round(sum(t[k] for k in KEYS), 2)
    t["b4p"] = round(t["b4"] + t["b5"] + t["b6"] + t["b7"] + t["old"], 2)
    t["p1"], t["p2"], t["p3"] = t["u1"], t["b1"], t["b2"]
    t["p4p"] = round(t["b3"] + t["b4p"], 2)
    t["past"] = round(t["tot"] - t["cur"], 2)
    t["notdue"] = t["cur"]
    t["share"] = round(t["past"] / t["tot"], 4) if t["tot"] else 0
    return t


def build_ar(D, X):
    cols = X["ar_cols"]
    today = dt.date.fromisoformat(X["date"])
    inv, rows, ents, tot = [], {}, {}, blank()
    for ent, lst in X["ar"].items():
        ents[ent] = blank()
        for r in lst:
            r = dict(zip(cols, r))
            b = {"cur": r["current"], "u1": r["lt1"], "b1": r["m1"], "b2": r["m2"],
                 "b3": r["m3"], "b4": 0.0, "b5": 0.0, "b6": 0.0, "b7": 0.0, "old": r["older"]}
            inv.append(dict(ent=ent, cust=r["cust"], d=r["date"], inv=r["inv"], tot=r["total"],
                            due=r["due"], **b))
            key = (ent, r["cust"])
            row = rows.setdefault(key, dict(ent=ent, cust=r["cust"], ms=set(), **blank()))
            row["ms"].add(r["date"][:7])
            for k in KEYS:
                row[k] += b[k]; ents[ent][k] += b[k]; tot[k] += b[k]
    out_rows = []
    for row in rows.values():
        ms = sorted(row["ms"])
        row["ms"] = ms
        row["msLab"] = ", ".join(f"{MON[int(m[5:]) - 1]} {m[2:4]}" for m in ms)
        out_rows.append(finish(row))
    A = D["ar"]
    A["asAt"] = nice(today)
    A["rows"] = sorted(out_rows, key=lambda r: -r["tot"])
    A["inv"] = inv
    A["tot"] = finish(tot)
    A["ent"] = {k: finish(v) for k, v in ents.items()}
    A["resid"] = []
    # invoiced against still outstanding, by invoice month
    cur_m = X["date"][:7]
    first = A["m"][0]["k"]
    issued = {e: sum(a / r for a, r in v) for e, v in X["month_invoices"].items()}
    if A["m"][-1]["k"] != cur_m:
        y, m = int(cur_m[:4]), int(cur_m[5:])
        lab = f"{MON[m - 1]} '{cur_m[2:4]}"
        A["m"] = A["m"][1:] + [dict(k=cur_m, lab=lab, labX=lab.replace("'", ""), inv=0, out=0,
                                    paid=0, pct=0, cpt=0, jhb=0, part=True)]
        first = A["m"][0]["k"]
    early = 0.0
    outm = {}
    for i in inv:
        mk = i["d"][:7]
        if mk < first:
            early += i["tot"]
        else:
            outm[mk] = outm.get(mk, 0) + i["tot"]
    for x in A["m"]:
        if x["k"] == cur_m:
            x["cpt"] = round(issued.get("CPT", 0), 2)
            x["jhb"] = round(issued.get("JHB", 0), 2)
            x["inv"] = round(x["cpt"] + x["jhb"], 2)
            x["part"] = True
        x["out"] = round(outm.get(x["k"], 0), 2)
        x["out"] = min(x["out"], x["inv"]) if x["inv"] else x["out"]
        x["paid"] = round(x["inv"] - x["out"], 2)
        x["pct"] = round(x["out"] / x["inv"], 4) if x["inv"] else 0
    A["early"] = round(early, 2)
    A["nInv"] = len(inv)


def build_ap(D, X):
    cols = X["ap_cols"]
    bills = []
    for ent, lst in X["ap"].items():
        for r in lst:
            r = dict(zip(cols, r))
            bills.append(dict(ent=ent, sup=r["supplier"], d=r["date"], due=r["due"],
                              ref=r["ref"], tot=r["total"], over=r["overdue"]))
    D["ap"] = {"asAt": nice(dt.date.fromisoformat(X["date"])), "bills": bills,
               "tot": round(sum(b["tot"] for b in bills), 2),
               "over": round(sum(b["over"] for b in bills), 2),
               "ent": {e: round(sum(b["tot"] for b in bills if b["ent"] == e), 2) for e in X["ap"]}}


def build_mtd(D, X):
    M = X["mtd"]
    k = M["from"][:7]
    bud = next((r for r in D["ser2"] if r["k"] == k), None)
    cats = ["Subscription & Softwares", "Equipment Rental", "Facility Costs", "Other Fixed Costs",
            "Other Staff Costs", "Payroll", "Currency Gains/Losses"]
    out = {"from": M["from"], "to": M["to"], "lyFrom": M["ly_from"], "lyTo": M["ly_to"],
           "month": k, "ent": {}}
    if bud:
        out["bud"] = {"inc": bud["Revenue"] + bud.get("Other Income", 0),
                      "cost": sum(bud.get(c, 0) for c in cats)}
    for e in ("CPT", "JHB"):
        m = M[e]
        out["ent"][e] = {
            "inc": m["inc"] + m["oi"], "cost": m["cos"] + m["exp"], "np": m["np"],
            "ly": {"inc": m["ly"]["inc"] + m["ly"]["oi"], "cost": m["ly"]["cos"] + m["ly"]["exp"],
                   "np": m["ly"]["np"]},
            "income": m["income"], "costs": m["costs"]}
    D["mtd"] = out
    # share of this month's invoicing that carries VAT (rand invoices); foreign ones are zero-rated
    loc = sum(a / r for v in X["month_invoices"].values() for a, r in v if r == 1)
    tot = sum(a / r for v in X["month_invoices"].values() for a, r in v)
    D["vatShare"] = round(loc / tot, 3) if tot else 0.5


def main():
    X = json.load(open(sys.argv[1]))
    D = load()
    build_ar(D, X)
    build_ap(D, X)
    build_mtd(D, X)
    save(D)
    A = D["ar"]
    print("owed to us", round(A["tot"]["tot"]), "past due", round(A["tot"]["past"]),
          "| bills", D["ap"]["tot"], "| month so far",
          {e: round(v["np"]) for e, v in D["mtd"]["ent"].items()})
    print([(x["k"], round(x["inv"]), round(x["out"])) for x in A["m"][-4:]])


if __name__ == "__main__":
    main()
