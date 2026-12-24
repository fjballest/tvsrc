# EQH / EQL study: open EQs per side at 17:00 ET and their takes. usage: an3.py tf days
import sys, numpy as np, pandas as pd

tf = int(sys.argv[1])
LOOK = int(sys.argv[2]) if len(sys.argv) > 2 else 5
d = pd.read_pickle(f"d{tf}.pkl")
R = pd.read_pickle(f"r{tf}.pkl")
b = R["bars"]
bt = b.copy()
bt.index = bt.index.tz_localize("UTC").tz_convert("America/New_York")
bt["day"] = (bt.index + pd.Timedelta(hours=6)).date
D = bt.groupby("day").agg(
    high=("high", "max"),
    low=("low", "min"),
    close=("close", "last"),
    end=("close", lambda x: x.index[-1]),
)
D["tr"] = np.maximum(
    D.high - D.low, np.maximum(abs(D.high - D.close.shift()), abs(D.low - D.close.shift()))
)
D["adr"] = D.tr.ewm(alpha=1 / 14, adjust=False).mean().shift()
D["rng"] = (D.high - D.low) / D.adr
D = D[D.index >= pd.Timestamp("2022-03-01").date()]
days = list(D.index)
d["tl"] = d.t.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
d["tkl"] = pd.to_datetime(d.tk).dt.tz_localize("UTC").dt.tz_convert("America/New_York")
FAR = pd.Timestamp("2100-01-01", tz="America/New_York")
d["tkl"] = d.tkl.fillna(FAR)
rows = []
for k in range(LOOK, len(days) - 11):
    day = days[k]
    T = D.end.iloc[k]
    t0 = D.end.iloc[k - LOOK]
    c = D.close.iloc[k]
    adr = D.adr.iloc[k + 1]
    for kind in ("eq", "piv"):
        x = d[(d.kind == kind) & (d.tl > t0) & (d.tl <= T) & (d.tkl > T)]
        for side in (True, False):
            y = x[x.side == side]
            if not len(y):
                rows.append(dict(day=day, kind=kind, side=side, n=0))
                continue
            far = (y.p.max() - c if side else c - y.p.min()) / adr
            near = (y.p.min() - c if side else c - y.p.max()) / adr
            last = y.tkl.max()
            first = y.tkl.min()
            dd = [(last - T) <= pd.Timedelta(days=h) for h in (1, 3, 7)]
            rows.append(
                dict(
                    day=day,
                    kind=kind,
                    side=side,
                    n=len(y),
                    far=far,
                    near=near,
                    all1=dd[0],
                    all3=dd[1],
                    all7=dd[2],
                    span=(last - first).total_seconds() / 3600 if last < FAR else np.nan,
                    nxt=D.rng.iloc[k + 1],
                    mx3=D.rng.iloc[k + 1 : k + 4].max(),
                )
            )
S = pd.DataFrame(rows)
S.to_pickle(f"S{tf}_{LOOK}.pkl")
e = S[(S.kind == "eq")]
e["nb"] = pd.cut(e.n, [-1, 0, 1, 2, 3, 99], labels=["0", "1", "2", "3", "4+"])
g = e.groupby("nb", observed=True)
print(f"### {tf}m, EQs formed in last {LOOK} days still open at 17:00 ET, per side")
print(
    pd.DataFrame(
        {
            "cases": g.size(),
            "far_adr": g.far.median(),
            "all_1d%": g.all1.mean() * 100,
            "all_3d%": g.all3.mean() * 100,
            "all_7d%": g.all7.mean() * 100,
            "span_h_med": g.span.median(),
            "next_day_rng": g.nxt.mean(),
            "max3d_rng": g.mx3.mean(),
        }
    )
    .round(2)
    .to_string()
)
# baseline: plain-pivot sets with the same far distance: P(all taken) by far-distance bin
S["fb"] = pd.cut(S.far, [0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 99])
g = S[S.n > 0].groupby(["fb", "kind"], observed=True)
print("--- P(farthest open level, i.e. all of them, taken) by distance of the farthest, in ADR")
print((g[["all1", "all3", "all7"]].mean() * 100).round(1).unstack().to_string())
print(g.size().unstack().to_string())
e3 = S[(S.kind == "eq") & (S.n >= 3)]
print("--- 3+ stacked EQs: by far bin")
print(
    e3.groupby("fb", observed=True)[["all1", "all3", "all7"]]
    .agg(["mean", "size"])
    .round(2)
    .to_string()
)
print("next-day range/ADR overall", D.rng.mean().round(3))
