"""OTE probable paths: how price travels through the OTE levels of a swing leg.

Usage: python3 otepaths.py MNQ.m1.csv OUTDIR [TF:LEFT:RIGHT ...]
   (leg timeframe in minutes and pivot bars; default 1:3:3 3:3:3 5:3:3 5:10:3 15:10:3 60:10:3 240:10:3)

Leg (as FVGS+IFVG+OTE / OTEFibWick): pivots 10 left / 3 right on the leg timeframe (swings), or
3 / 3 (the short-term arms of the OTEFibWick dynamic fibs).
For every pivot high H, the origin is the lowest low since the last pivot low before it; H must be
the highest high from there (a clean leg).  Pivot lows give the mirrored bearish legs.
Depth of a price: 0 at the leg extreme, 1 at the origin (retracement fraction).

Walk: the 1m candles after the extreme's candle, until a new extreme (depth < 0, 'X'), a break of
the origin (depth > 1, 'O') or a timeout (5 x leg duration, at least 20 leg candles, 'T').
Inside a 1m candle: open, then the deeper end first when the candle closes deeper than it opened
(away from the extreme), otherwise the shallower end first.

Events: touches of the levels 0.5 0.62 0.705 0.79, kept when they differ from the last level
touched (so a path is a chain of adjacent levels), plus the terminal X / O / T.
Writes OUTDIR/legs_TF.pkl: one dict per leg (dir, times, size, ATR, events, leg candle cues).
"""
import sys, os, pickle
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv

LV = [0.5, 0.62, 0.705, 0.79]
PL, PR = 10, 3


def pivots(x, L, R, high):
    out = np.zeros(len(x), bool)
    w = swv(x, L + R + 1)
    c = w[:, L]
    if high:
        ok = (c > w[:, :L].max(1)) & (c >= w[:, L + 1:].max(1))
    else:
        ok = (c < w[:, :L].min(1)) & (c <= w[:, L + 1:].min(1))
    out[np.arange(len(w))[ok] + L] = True      # flag at the pivot bar itself
    return out


def atr(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    out = np.empty(len(tr))
    a = tr[:n].mean()
    out[:n] = a
    for i in range(n, len(tr)):
        a += (tr[i] - a) / n
        out[i] = a
    return out


def load(path):
    df = pd.read_csv(path, sep=';')
    t = pd.to_datetime(df.time_utc_close, utc=True) - pd.Timedelta(minutes=1)
    wall = t.dt.tz_convert('America/New_York').dt.tz_localize(None)
    return df, wall


def aggregate(df, wall, tf):
    if tf == 240:          # TradingView NQ 4h candles start at 18:00 New York
        key = (wall - pd.Timedelta(hours=18)).dt.floor('240min') + pd.Timedelta(hours=18)
    else:
        key = wall.dt.floor(f'{tf}min')
    # key is monotonic: group boundaries in 1m row indexes
    k = key.values.astype('datetime64[m]').astype(np.int64)
    start = np.r_[0, np.nonzero(k[1:] != k[:-1])[0] + 1]
    end = np.r_[start[1:], len(k)] - 1
    o = df.open.values[start]
    h = np.maximum.reduceat(df.high.values, start)
    l = np.minimum.reduceat(df.low.values, start)
    c = df.close.values[end]
    return o, h, l, c, start, end, k[start]


def walk(sg, ext, R, i0, i1, m_o, m_h, m_l, m_c):
    """sg=+1 bullish leg (extreme = high), -1 bearish. Returns events [(level idx 1..4 | 'X' | 'O' | 'T', i1m)]"""
    ev = []
    last = 0
    dep = lambda p: sg * (ext - p) / R
    for i in range(i0, i1 + 1):
        do, dc = dep(m_o[i]), dep(m_c[i])
        dh, dl = dep(m_h[i]), dep(m_l[i])
        dd, ds = max(dh, dl), min(dh, dl)          # deepest, shallowest of the candle
        pts = (dd, ds) if dc > do else (ds, dd)
        a = do
        for b in pts + (dc,):
            if b > a:                               # going deeper
                for k in range(4):
                    if a < LV[k] <= b and last != k + 1:
                        last = k + 1
                        ev.append((last, i))
                if b > 1.0:
                    ev.append(('O', i))
                    return ev
            elif b < a:
                for k in range(3, -1, -1):
                    if b <= LV[k] < a and last != k + 1:
                        last = k + 1
                        ev.append((last, i))
                if b < 0.0:
                    ev.append(('X', i))
                    return ev
            a = b
    ev.append(('T', i1))
    return ev


def legs_for(tf, df, wall, m, PL=PL, PR=PR):
    o, h, l, c, st, en, ktime = aggregate(df, wall, tf)
    n = len(o)
    at = atr(h, l, c)
    ph, pl = pivots(h, PL, PR, True), pivots(l, PL, PR, False)
    m2tf = np.repeat(np.arange(n), en - st + 1)
    out = []
    lastH = lastL = -1
    for b in range(n):
        for sg, isp in ((1, ph[b]), (-1, pl[b])):
            if not isp:
                continue
            a = lastL if sg > 0 else lastH
            if a < 0:
                continue
            if sg > 0:
                ext = h[b]
                org = l[a:b + 1].min()
                if h[a:b + 1].max() > ext:
                    continue
                ia = a + int(np.argmin(l[a:b + 1]))
            else:
                ext = l[b]
                org = h[a:b + 1].max()
                if l[a:b + 1].min() < ext:
                    continue
                ia = a + int(np.argmax(h[a:b + 1]))
            R = abs(ext - org)
            if R <= 0 or ia >= b:
                continue
            dur = b - ia
            tb = min(n - 1, b + max(5 * dur, 20))
            if b + 1 >= n:
                continue
            ev = walk(sg, ext, R, en[b] + 1, en[tb], *m)
            out.append(dict(tf=tf, sg=sg, ia=ia, b=b, ext=ext, org=org, R=R, atr=at[b], dur=dur,
                            t=int(ktime[b]), ic=int(en[min(n - 1, b + PR)]), ev=ev))
        if ph[b]:
            lastH = b
        if pl[b]:
            lastL = b
    return out, dict(o=o, h=h, l=l, c=c, st=st, en=en, t=ktime, m2tf=m2tf)


def main():
    src, od = sys.argv[1], sys.argv[2]
    specs = sys.argv[3:] or ['1:3:3', '3:3:3', '5:3:3', '5:10:3', '15:10:3', '60:10:3', '240:10:3']
    os.makedirs(od, exist_ok=True)
    df, wall = load(src)
    m = (df.open.values.tolist(), df.high.values.tolist(), df.low.values.tolist(), df.close.values.tolist())
    for sp in specs:
        tf, pl_, pr_ = (int(x) for x in sp.split(':'))
        legs, bars = legs_for(tf, df, wall, m, pl_, pr_)
        with open(os.path.join(od, f'legs_{tf}_{pl_}_{pr_}.pkl'), 'wb') as f:
            pickle.dump((legs, bars), f)
        print(sp, len(legs), flush=True)


if __name__ == '__main__':
    main()
