# EQH / EQL study: factors, excess over distance-matched pivots. usage: an2.py tf
import sys, numpy as np, pandas as pd

tf = int(sys.argv[1])
R = pd.read_pickle(f"r{tf}.pkl")
d = R["ev"]
b = R["bars"]
d = d[d.t < "2026-12-10"].copy()
dt = (d.tk - d.t).dt.total_seconds() / 3600
for H in (4, 24, 120):
    d[f"h{H}"] = (dt <= H).astype(float)
# daily atr from m1-based daily bars (ET 18:00 session)
bt = b.copy()
bt.index = bt.index.tz_localize("UTC").tz_convert("America/New_York")
day = (bt.index + pd.Timedelta(hours=6)).date
D = bt.groupby(day).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
D["tr"] = np.maximum(
    D.high - D.low, np.maximum(abs(D.high - D.close.shift()), abs(D.low - D.close.shift()))
)
D["adr"] = D.tr.ewm(alpha=1 / 14, adjust=False).mean().shift()
D["vol"] = D.adr / D.adr.rolling(100, min_periods=20).median()
et = d.t.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
d["day"] = (et + pd.Timedelta(hours=6)).dt.date
d = d.join(D[["adr", "vol"]], on="day")
# momentum over the last 24h of bars, in daily ATR
c = b.close
n24 = int(24 * 60 / tf)
mom = (c - c.shift(n24)).values / 1
d["mom"] = mom[d.i.values] / d.adr
d["behind"] = np.where(d.side, d.mom < -0.5, d.mom > 0.5)  # EQH in a fall / EQL in a rise
d["ahead"] = np.where(d.side, d.mom > 0.5, d.mom < -0.5)
d["trend"] = np.select([d.behind, d.ahead], ["behind", "ahead"], "flat")
d["hr"] = et.dt.hour
d["sess"] = pd.cut(
    (d.hr + 6) % 24,
    [-1, 8, 14, 19, 24],
    labels=["Asia 18-02", "London 02-08", "NY 08-13", "PM 13-18"],
)
md = et.dt.strftime("%m%d")
d["holiday"] = np.select(
    [(md >= "1220") | (md <= "0102"), (et.dt.month == 11) & (et.dt.day >= 22) & (et.dt.day <= 30)],
    ["xmas", "thanksg"],
    "normal",
)
d["volr"] = pd.cut(d.vol, [0, 0.8, 1.2, 9], labels=["low", "mid", "high"])
d["gapb"] = pd.cut(d.gap, [0, 10, 30, 100, 1e6], labels=["<10b", "10-30", "30-100", ">100"])
d["tch"] = np.where(d.touches > 2, "3+", "2")
d["dow"] = et.dt.day_name().str[:3]
# baseline: take prob of plain pivots in fine distance bins
d["db"] = pd.cut(d.dist, np.r_[0, np.arange(0.25, 5.01, 0.25), 1e9])
for H in (24, 120):
    pv = d[d.kind == "piv"]
    base = pv.groupby(["db"], observed=True)[f"h{H}"].mean()
    d[f"e{H}"] = d.db.map(base).astype(float)


def tab(x, col):
    g = x.groupby(col, observed=True)
    r = pd.DataFrame(
        {
            "n": g.size(),
            "take24": g.h24.mean() * 100,
            "exp24": g.e24.mean() * 100,
            "take5d": g.h120.mean() * 100,
            "exp5d": g.e120.mean() * 100,
        }
    )
    r["x24"] = r.take24 - r.exp24
    r["x5d"] = r.take5d - r.exp5d
    r["se"] = np.sqrt(r.exp24 * (100 - r.exp24) / r.n)
    return r.round(1)


eq = d[d.kind == "eq"]
pv = d[d.kind == "piv"]
print(f"### {tf}m EQs (kind) all")
print(tab(d, "kind").to_string())
for col in ("trend", "sess", "holiday", "volr", "gapb", "tch", "dow", "side"):
    print(f"--- EQ by {col}")
    print(tab(eq, col).to_string())
    print(f"    pivots by {col}")
    print(tab(pv, col).to_string())
d.to_pickle(f"d{tf}.pkl")
