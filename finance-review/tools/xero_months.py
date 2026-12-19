"""Recompute every figure in data.js that is built from monthly actuals.

data.js keeps Performance Factory's account-level monthly actuals in D.accm
(category -> [{ent, a, v[ordM]}]). Everything else (FY totals, trailing windows,
monthly and quarterly series, comparisons, growth rates, the year-end readings)
is derived from those. This script:

  1. rebuilds the derived figures from D.accm and checks they match what is there
     (so we know the formulas are right), then
  2. if given a Xero P&L file (see xero/), overwrites those months in D.accm with
     Xero's account figures and rebuilds everything again.

Usage:
  python3 -I tools/xero_months.py                       # check only
  python3 -I tools/xero_months.py xero/pl_2026-10_11.json 2026-10 2026-11
"""
import json
import sys

PRE = "const D="
ENTK = {"CPT": "SS", "JHB": "TFO"}
# Xero splits currency gains into three accounts; the report keeps them as one
CURRENCY = {"Bank Revaluations", "Realised Currency Gains", "Unrealised Currency Gains",
            "Foreign Exchange Difference", "Foreign exchange differences"}
CUR_ACC = "Foreign Currency Gains and Losses"


def load():
    s = open("data.js").read().strip()
    return json.loads(s[len(PRE):].rstrip(";"))


def derive(t, D):
    """Category totals -> the report's derived lines."""
    g = lambda k: t.get(k, 0.0)
    ti = g("Revenue"); cogs = sum(g(c) for c in D["cogsCats"]); gp = ti - cogs
    opex = sum(g(c) for c in D["opexCats"]); sal = sum(g(c) for c in D["salCats"])
    noi = gp - opex - sal; oi = g("Other Income"); fx = g("Currency Gains/Losses")
    np_ = noi + oi - fx
    return {"ti": ti, "cogs": cogs, "gp": gp, "opex": opex, "sal": sal, "noi": noi, "oi": oi, "fx": fx,
            "np": np_, "texp": cogs + opex + sal + fx}


class Model:
    def __init__(self, D):
        self.D = D
        self.om = D["ordM"]
        self.M = {}  # (ent, cat) -> [v per month]
        for c, rows in D["accm"].items():
            for r in rows:
                k = (r["ent"], c)
                cur = self.M.setdefault(k, [0.0] * len(self.om))
                for i, v in enumerate(r["v"]):
                    cur[i] += v or 0

    def tot(self, months, ent=None):
        idx = [self.om.index(m) for m in months]
        out = {}
        for c in self.D["cats"]:
            out[c] = sum(self.M.get((e, c), [0] * len(self.om))[i] for e in ("CPT", "JHB") if ent in (None, e)
                         for i in idx)
        out.update(derive(out, self.D))
        return out

    def full(self, months):
        """Group totals plus SS| and TFO| copies, as fy/tr12/tr3/cm hold them."""
        o = self.tot(months)
        for e, p in ENTK.items():
            for k, v in self.tot(months, e).items():
                o[p + "|" + k] = v
        return o


def months_between(om, a, b):
    return [m for m in om if a <= m <= b]


def rebuild(D, check):
    """Recompute derived figures. With check=True, compare instead of writing."""
    md = Model(D)
    om = md.om
    last = om[-1]
    l12 = om[-12:]; l3 = om[-3:]
    ytd = months_between(om, "2026-04", last)
    bad = []

    def put(obj, key, val, path):
        old = obj.get(key)
        if check:
            if isinstance(old, (int, float)) and abs(old - val) > 1:
                bad.append((path, old, round(val, 2)))
        else:
            obj[key] = round(val, 2)

    for name, ms in (("fy27", ytd), ("tr12", l12), ("tr3", l3), ("cm", [last])):
        tgt = D["fy"]["27"] if name == "fy27" else D[name]
        for k, v in md.full(ms).items():
            if k in tgt:
                put(tgt, k, v, name + "." + k)

    # monthly series (actual months only)
    ser = {r["k"]: r for r in D["ser2"]}
    for m in om:
        r = ser.get(m)
        if not r or r.get("f") != "a":
            continue
        t = md.tot([m])
        for k, v in t.items():
            if k in r:
                put(r, k, v, "ser2." + m + "." + k)
    # quarterly: actual months from accm, budget months as they are
    for q in D["ser2q"]:
        mm = months_between([r["k"] for r in D["ser2"]], q["m0"], q["m1"])
        act = [m for m in mm if m in om and ser[m].get("f") == "a"]
        if not act:
            continue
        t = md.tot(act)
        for k in t:
            if k in q:
                v = t[k] + sum(ser[m].get(k, 0) for m in mm if m not in act)
                put(q, k, v, "ser2q." + q["k"] + "." + k)
    # year-on-year on months and quarters
    if not check:
        def yoy(rows, prev):
            for r in rows:
                p = prev(r)
                if not p:
                    continue
                for k in list(r):
                    if k.endswith("_yoy"):
                        b = k[:-4]
                        r[k] = round(r[b] / p[b] - 1, 4) if p.get(b) else None
        yoy(D["ser2"], lambda r: ser.get(str(int(r["k"][:4]) - 1) + r["k"][4:]))
        qs = {q["k"]: q for q in D["ser2q"]}
        yoy(D["ser2q"], lambda q: qs.get(q["k"][:5] + str(int(q["k"][5:]) - 1)))

    # revenue by entity
    for r in D["entM"]:
        if r["k"] in om:
            c, j = md.tot([r["k"]], "CPT")["Revenue"], md.tot([r["k"]], "JHB")["Revenue"]
            put(r, "cpt", c, "entM.cpt"); put(r, "jhb", j, "entM.jhb"); put(r, "tot", c + j, "entM.tot")
    for q in D["entQ"]:
        sq = next(x for x in D["ser2q"] if x["k"] == q["k"])
        mm = [m for m in months_between(om, sq["m0"], sq["m1"])]
        c, j = md.tot(mm, "CPT")["Revenue"], md.tot(mm, "JHB")["Revenue"]
        put(q, "cpt", c, "entQ.cpt"); put(q, "jhb", j, "entQ.jhb"); put(q, "tot", c + j, "entQ.tot")

    # account comparisons: hist (all months), l12, cm, chg
    n = len(om)
    for c, rows in D["accm"].items():
        comp = D["comp"].get(c)
        if not comp:
            continue
        for a in comp["accs"]:
            r = next(x for x in rows if x["ent"] == a["ent"] and x["a"] == a["a"])
            v = r["v"]
            put(a, "hist", sum(v) / n, "comp.acc.hist"); put(a, "l12", sum(v[-12:]) / 12, "comp.acc.l12")
            put(a, "l12tot", sum(v[-12:]), "comp.acc.l12tot"); put(a, "cm", v[-1], "comp.acc.cm")
            put(a, "chg", v[-1] - sum(v[-12:]) / 12, "comp.acc.chg")
        tc = [sum(md.M.get((e, c), [0] * n)[i] for e in ("CPT", "JHB")) for i in range(n)]
        put(comp, "hist", sum(tc) / n, "comp.hist"); put(comp, "l12", sum(tc[-12:]) / 12, "comp.l12")
        put(comp, "l12tot", sum(tc[-12:]), "comp.l12tot"); put(comp, "cm", tc[-1], "comp.cm")
        put(comp, "chg", tc[-1] - sum(tc[-12:]) / 12, "comp.chg")
        for e, k in (("CPT", "cptl12"), ("JHB", "jhbl12")):
            if k in comp:
                put(comp, k, sum(md.M.get((e, c), [0] * n)[-12:]), "comp." + k)
    for key, field in (("revc", "ti"), ("texpc", "texp")):
        series = [md.tot([m])[field] for m in om]
        o = D[key]
        put(o, "hist", sum(series) / n, key + ".hist"); put(o, "l12", sum(series[-12:]) / 12, key + ".l12")
        put(o, "l12tot", sum(series[-12:]), key + ".l12tot"); put(o, "cm", series[-1], key + ".cm")
        put(o, "chg", series[-1] - sum(series[-12:]) / 12, key + ".chg")
    put(D["rr"], "t12_rev", D["tr12"]["ti"] / 12 if not check else md.tot(l12)["ti"] / 12, "rr.rev")
    put(D["rr"], "t12_texp", md.tot(l12)["texp"] / 12, "rr.texp")

    # growth rows: "now" side is the trailing 12 or the year to date
    for key, g in D["groww"].items():
        f = "texp" if key == "__texp" else key
        for row in g["rows"]:
            ms = l12 if row["lab"].startswith("Last 12") else ytd if row["lab"].startswith("Year to") else None
            if ms is None:
                continue
            now = md.tot(ms)[f]
            put(row, "now", now, "groww." + key + ".now")
            if not check:
                row["nowm"] = round(now / row["n"], 2)
                if row["then"]:
                    ratio = now / row["then"]
                    row["chg"] = round(ratio - 1, 4)
                    if ratio > 0:
                        row["cmgr"] = round(ratio ** (1 / row["gap"]) - 1, 5)
                        row["ann"] = round((1 + row["cmgr"]) ** 12 - 1, 4)

    # year end readings and the predicted year
    ye = D["ye"]; f27 = md.tot(ytd)
    put(ye, "ytdNp", f27["np"], "ye.ytdNp"); put(ye, "ytdTi", f27["ti"], "ye.ytdTi")
    put(ye, "ytdOi", f27["oi"], "ye.ytdOi"); put(ye, "ytdTexp", f27["texp"], "ye.ytdTexp")
    put(ye, "run3", md.tot(l3)["ti"] / 3, "ye.run3"); put(ye, "run12", md.tot(l12)["ti"] / 12, "ye.run12")
    if not check:
        rem = ye["sc"][0]["rem"]
        ye["needFY"] = round(-ye["ytdNp"] + rem["texp"] - rem["oi"], 2)
        ye["needFYm"] = round(ye["needFY"] / ye["nrem"], 2)
        for sc in ye["sc"]:
            if sc["k"] == "run12":
                sc["revm"] = ye["run12"]
            if sc["k"] == "run3":
                sc["revm"] = ye["run3"]
            if sc["k"] in ("run12", "run3", "budget"):
                sc["rem"]["ti"] = round(sc["revm"] * ye["nrem"], 2)
            r = sc["rem"]
            r["np"] = round(r["ti"] + r["oi"] - r["texp"], 2)
            sc["fy"] = {"ti": round(ye["ytdTi"] + r["ti"], 2), "oi": round(ye["ytdOi"] + r["oi"], 2),
                        "texp": round(ye["ytdTexp"] + r["texp"], 2), "np": round(ye["ytdNp"] + r["np"], 2)}
            for s2 in ("run12", "run3"):
                if sc["k"] == s2:
                    mth = "twelve months to November" if s2 == "run12" else "September to November"
                    sc["note"] = f"R{round(sc['revm']):,} a month, the average of the {mth}."
        pred = D["pred"]; br = D["budRem"]
        for k in pred:
            src = D["fy"]["27"].get(k)
            if src is not None and k in br:
                pred[k] = round(src + br[k], 2)
        pred.update({k: round(v, 2) for k, v in derive({c: pred[c] for c in D["cats"]}, D).items()})
    return bad


def apply_xero(D, path, months):
    X = json.load(open(path))
    om = D["ordM"]
    where = {}
    for c, rows in D["accm"].items():
        for r in rows:
            where[(r["ent"], r["a"])] = r
    changes = []
    for ent in ("CPT", "JHB"):
        acc = {}
        for sec in X[ent].values():
            for a, v in sec.items():
                k = CUR_ACC if a in CURRENCY else a
                acc[k] = [x + y for x, y in zip(acc.get(k, [0] * len(months)), v)]
        for (e, a), r in where.items():
            if e != ent:
                continue
            for j, m in enumerate(months):
                i = om.index(m)
                new = acc.get(a, [0] * len(months))[j]
                if a == CUR_ACC:
                    new = new  # the report holds currency as Xero shows it (gains negative)
                if abs((r["v"][i] or 0) - new) > 0.5:
                    changes.append((ent, a, m, r["v"][i], new))
                r["v"][i] = round(new, 2)
        missing = [a for a in acc if (ent, a) not in where and any(abs(x) > 0.5 for x in acc[a])]
        if missing:
            raise SystemExit(f"{ent}: Xero accounts with no category in the report: {missing}")
    return changes


def main():
    D = load()
    bad = rebuild(D, check=True)
    if bad:
        print("Formulas do not reproduce data.js:")
        for b in bad[:30]:
            print("  ", b)
        raise SystemExit(1)
    print("Check passed: formulas reproduce data.js.")
    if len(sys.argv) > 2:
        ch = apply_xero(D, sys.argv[1], sys.argv[2:])
        for c in ch:
            print("  changed", c[0], c[1], c[2], round(c[3] or 0), "->", round(c[4]))
        rebuild(D, check=False)
        D["meta"]["xeroFix"] = sys.argv[2:]
        open("data.js", "w").write(PRE + json.dumps(D, separators=(",", ":")) + ";\n")
        print("FY27 to date now:", round(D["ye"]["ytdNp"]), "budget-reading year end:",
              [round(s["fy"]["np"]) for s in D["ye"]["sc"]])


if __name__ == "__main__":
    main()
