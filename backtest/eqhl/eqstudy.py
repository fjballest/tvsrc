#!/usr/bin/env python3
# EQH / EQL study on MNQ m1 data: builds EQs like ICTlevels (pivot 3, tol 0.10 ATR14)
# on a resampled timeframe, records when each is taken, and the same for plain pivots.
# usage: eqstudy.py m1.pkl tf_minutes out.pkl
import sys
import numpy as np
import pandas as pd

LEN = 3
TOL = 0.10
NCAND = 30


def bars(m1, tf):
    r = m1.resample(f"{tf}min", label="left", closed="left")
    b = r.agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    return b


def atr(b, n=14):
    h, l, c = b.high.values, b.low.values, b.close.values
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    a = np.empty_like(tr)
    a[0] = tr[0]
    for i in range(1, len(tr)):
        a[i] = a[i - 1] + (tr[i] - a[i - 1]) / n
    return a


def pivots(x, hi):
    n = len(x)
    p = np.full(n, np.nan)
    for i in range(LEN, n - LEN):
        w = x[i - LEN : i + LEN + 1]
        v = x[i]
        if hi and v == w.max() and (w[:LEN] < v).all() and (w[LEN + 1 :] <= v).all():
            p[i] = v
        if not hi and v == w.min() and (w[:LEN] > v).all() and (w[LEN + 1 :] >= v).all():
            p[i] = v
    return p


def run(b):
    h, l, c = b.high.values, b.low.values, b.close.values
    a = atr(b)
    ph, pl = pivots(h, True), pivots(l, False)
    n = len(b)
    eqs = []  # dicts for each EQ formed
    piv = []  # every plain pivot, at confirmation
    cand = {True: [], False: []}  # unswept candidates [p, ipiv, eqidx]
    for i in range(n):
        tol = TOL * a[i]
        for side in (True, False):
            arr = cand[side]
            keep = []
            for v in arr:
                p, ip, ei = v
                slack = 0.0 if ei >= 0 else tol
                sw = h[i] > p + slack if side else l[i] < p - slack
                if not sw:
                    keep.append(v)
            cand[side] = keep
        j = i - LEN
        if j < 0:
            continue
        for side, pp in ((True, ph), (False, pl)):
            p = pp[j]
            if np.isnan(p):
                continue
            piv.append((i, j, side, p, a[i], c[i]))
            arr = cand[side]
            m = None
            for v in arr:
                if abs(v[0] - p) <= tol:
                    m = v
                    break
            if m is not None:
                if m[2] < 0:
                    eqs.append(
                        dict(
                            i=i,
                            side=side,
                            pl=m[0],
                            pr=p,
                            il=m[1],
                            ir=j,
                            atr=a[i],
                            c=c[i],
                            touches=2,
                        )
                    )
                    m[2] = len(eqs) - 1
                else:
                    e = eqs[m[2]]
                    e["touches"] += 1
                if (p > m[0]) if side else (p < m[0]):
                    m[0] = p
                eqs[m[2]]["p"] = m[0]
            else:
                arr.append([p, j, -1])
                nc = sum(1 for v in arr if v[2] < 0)
                if nc > NCAND:
                    for k, v in enumerate(arr):
                        if v[2] < 0:
                            arr.pop(k)
                            break
    return a, eqs, piv


def taken_at(h, l, i0, p, side):
    # first bar index > i0 where price trades through p (no slack)
    if side:
        idx = np.nonzero(h[i0 + 1 :] > p)[0]
    else:
        idx = np.nonzero(l[i0 + 1 :] < p)[0]
    return i0 + 1 + idx[0] if len(idx) else -1


def main():
    m1 = pd.read_pickle(sys.argv[1])
    tf = int(sys.argv[2])
    b = bars(m1, tf)
    a, eqs, piv = run(b)
    h, l = b.high.values, b.low.values
    t = b.index
    # final price of each EQ: price at the moment it is formed (pr may extend it)
    rows = []
    for e in eqs:
        p = max(e["pl"], e["pr"]) if e["side"] else min(e["pl"], e["pr"])
        k = taken_at(h, l, e["i"], p, e["side"])
        rows.append(
            dict(
                kind="eq",
                i=e["i"],
                side=e["side"],
                p=p,
                atr=e["atr"],
                c=e["c"],
                gap=e["ir"] - e["il"],
                touches=e["touches"],
                k=k,
            )
        )
    for i, j, side, p, av, cc in piv:
        k = taken_at(h, l, i, p, side)
        rows.append(dict(kind="piv", i=i, side=side, p=p, atr=av, c=cc, gap=0, touches=1, k=k))
    df = pd.DataFrame(rows)
    df["t"] = t[df.i.values]
    df["tk"] = pd.NaT
    ok = df.k >= 0
    df.loc[ok, "tk"] = t[df.k[ok].values]
    df["dist"] = np.where(df.side, df.p - df.c, df.c - df.p) / df.atr
    df["nb"] = np.where(ok, df.k - df.i, -1)
    pd.to_pickle(dict(bars=b, atr=a, ev=df), sys.argv[3])
    print(tf, len(b), "eqs", (df.kind == "eq").sum(), "pivs", (df.kind == "piv").sum())


main()
