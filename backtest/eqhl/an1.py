# EQH / EQL study: take rates by distance, EQs vs plain pivots. usage: an1.py (in the r*.pkl dir)
import sys, numpy as np, pandas as pd

for tf in (5, 15, 60):
    d = pd.read_pickle(f"r{tf}.pkl")["ev"]
    d = d[d.t < "2026-11-10"]
    dt = (d.tk - d.t).dt.total_seconds() / 3600
    d["bins"] = pd.cut(d.dist, [0, 0.5, 1, 2, 3, 5, 10, 1e9])
    print(f'== {tf}m  n eq={sum(d.kind=="eq")} piv={sum(d.kind=="piv")}')
    for H in (4, 24, 120):
        d[f"h{H}"] = dt <= H
    g = d.groupby(["bins", "kind"], observed=True)[["h4", "h24", "h120"]].mean().unstack()
    n = d.groupby(["bins", "kind"], observed=True).size().unstack()
    print((g * 100).round(0).to_string())
    print(n.to_string())
    print("overall", (d.groupby("kind")[["h4", "h24", "h120"]].mean() * 100).round(1).to_string())
    print(
        "median hours to take",
        d.groupby("kind")
        .apply(lambda x: ((x.tk - x.t).dt.total_seconds() / 3600).median())
        .round(1)
        .to_dict(),
    )
