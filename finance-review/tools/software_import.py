"""Read "The Refinery - Software Licences & Payment Schedule" sheet and write software.json.

Usage, from the finance-review folder:
  python3 -I tools/software_import.py "<the xlsx>" .

Reads the Payment Schedule tab (one row per payment: due date, vendor, product, amount,
currency, status) and the FX table on the Summary tab. Counts only rows marked Upcoming
(or Paid, for months already gone); On hold, Not renewing and No longer used are listed
separately and left out of the totals. Rows with "amount TBC" are kept as a list, not summed.
"""
import datetime as dt
import json
import os
import sys

import openpyxl


def main():
    src, dst = sys.argv[1], sys.argv[2]
    wb = openpyxl.load_workbook(src, data_only=True, read_only=True)
    fx = {"ZAR": 1.0}
    for r in wb["Summary"].iter_rows(values_only=True):
        if r and r[0] in ("USD", "EUR", "GBP") and isinstance(r[1], (int, float)):
            fx[r[0]] = float(r[1])
    rows = list(wb["Payment Schedule"].iter_rows(values_only=True))
    head = [str(h or "").strip().lower() for h in rows[0]]
    col = {k: head.index(k) for k in ("due date", "vendor", "product", "amount", "currency", "status")}
    pays, skip, tbc = [], [], []
    for r in rows[1:]:
        if not r or not r[col["due date"]]:
            continue
        d = r[col["due date"]]
        d = d.date().isoformat() if isinstance(d, dt.datetime) else str(d)[:10]
        cur = (r[col["currency"]] or "ZAR").strip()
        st = (r[col["status"]] or "").strip()
        amt = r[col["amount"]]
        try:
            amt = float(amt)
        except (TypeError, ValueError):
            amt = None
        item = dict(d=d, v=str(r[col["vendor"]] or "").strip(), p=str(r[col["product"]] or "").strip()[:80],
                    amt=amt, cur=cur, st=st, zar=round(amt * fx.get(cur, 1.0), 2) if amt is not None else None)
        if st in ("Upcoming", "Paid", "To confirm"):
            (pays if amt is not None else tbc).append(item)
        else:
            skip.append(item)
    months = {}
    for p in pays:
        m = months.setdefault(p["d"][:7], {"k": p["d"][:7], "zar": 0.0, "n": 0})
        m["zar"] += p["zar"]; m["n"] += 1
    for m in months.values():
        m["zar"] = round(m["zar"], 2)
    # one line per product for the "to confirm" list
    seen, tbc_u = set(), []
    for t in tbc:
        if (t["v"], t["p"]) not in seen:
            seen.add((t["v"], t["p"])); tbc_u.append(t)
    out = dict(pulled=dt.date.today().isoformat(), fx=fx, pays=pays,
               months=sorted(months.values(), key=lambda m: m["k"]), tbc=tbc_u, skip=skip)
    json.dump(out, open(os.path.join(dst, "software.json"), "w"), indent=1)
    for m in out["months"]:
        print(m["k"], round(m["zar"]), m["n"])
    print("big ones:", [(p["d"], p["v"], round(p["zar"])) for p in pays if p["zar"] >= 20000])
    print("amount TBC:", [(t["v"], t["p"][:30]) for t in tbc_u])
    print("left out:", sorted(set((s["v"], s["st"]) for s in skip)))


if __name__ == "__main__":
    main()
