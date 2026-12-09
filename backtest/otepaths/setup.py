"""Setups taken from the OTE probable paths, backtested on the 1m candles.

Usage: python3 setup.py MNQ.m1.csv OUTDIR > setups.md

All on fresh first touches (after the swing is confirmed), one trade per leg and setup.
Depth d: 0 at the leg extreme, 1 at the origin; "deeper" trades go with the retracement
(short in an up leg), "with" trades go with the leg (long in an up leg).

  through: the leg candle that first touches 0.705 closes beyond it without reaching 0.79;
           enter deeper at its close; target 0.79 or the origin, stop 0.62 or 0.5.
  back79:  after a 0.705 rejection candle, price moved away to 0.5; enter deeper at 0.5
           (limit); target 0.79, stop at a new extreme (0) or 0.25.
  rej79:   the leg candle that first touches 0.79 closes back above 0.705 (rejects);
           enter with the leg at its close; target the extreme, stop beyond the origin.
HTF filter (htf=1): only when the live HTF leg's path backs the trade (htf.py "call").
Exits at the level price; a 1m candle that hits both: path order as in otepaths.py.
Cost: COST points per trade.  Trades still open after 2000 1m candles exit at the close.
"""
import sys, os, collections, math, bisect
import numpy as np, pandas as pd
import tree as T
import htf as H

COST = 1.0
SETUPS = [('through', 0.79, 0.62), ('through', 0.79, 0.5), ('through', 1.0, 0.5),
          ('back79', 0.79, 0.0), ('back79', 0.79, 0.25), ('rej79', 0.0, 1.0)]
CFG = [('1_3_3', '1m arms'), ('3_3_3', '3m arms'), ('5_3_3', '5m arms'), ('5_10_3', '5m swings'),
       ('15_10_3', '15m swings'), ('60_10_3', '1h swings')]
HTF = {'1_3_3': '15_10_3', '3_3_3': '60_10_3', '5_3_3': '60_10_3', '5_10_3': '60_10_3',
       '15_10_3': '60_10_3', '60_10_3': '240_10_3'}


def path_after(m, i0, sg, ext, R, n=2000):
    """depth path (4 points per 1m candle) from candle i0 on, and the candle index of each point"""
    mo, mh, ml, mc = m
    sl = slice(i0, min(i0 + n, len(mo)))
    do, dh, dl, dc = (sg * (ext - a[sl]) / R for a in (mo, mh, ml, mc))
    dd, ds = np.maximum(dh, dl), np.minimum(dh, dl)
    p1 = np.where(dc > do, dd, ds)
    p2 = np.where(dc > do, ds, dd)
    return np.stack([do, p1, p2, dc], 1).ravel(), dc


def trade(path, closes, d0, deeper, tgt, stp):
    """exit depth of a trade entered at depth d0: first of tgt / stp on the path, else last close"""
    if deeper:
        a = path >= tgt
        b = path <= stp
    else:
        a = path <= tgt
        b = path >= stp
    ia = int(np.argmax(a)) if a.any() else None
    ib = int(np.argmax(b)) if b.any() else None
    if ia is None and ib is None:
        return closes[-1], 'open'
    if ib is None or (ia is not None and ia < ib):
        return tgt, 'tp'
    return stp, 'sl'


def main():
    src, od = sys.argv[1], sys.argv[2]
    df = pd.read_csv(src, sep=';')
    t = pd.to_datetime(df.time_utc_close, utc=True) - pd.Timedelta(minutes=1)
    ny = t.dt.tz_convert('America/New_York')
    yr = ny.dt.year.values
    hr = (ny.dt.hour + ny.dt.minute / 60).values
    m = (df.open.values, df.high.values, df.low.values, df.close.values)
    P = print
    cache = {}
    allres = {}
    for key, name in CFG:
        for k in (key, HTF[key]):
            if k not in cache:
                cache[k] = H.load(od, k)
        legs, bars = cache[key]
        hl_, hb = cache[HTF[key]]
        hs = sorted(hl_, key=lambda L: L['ic'])
        hl = {'_legs': hs, '_ic': [L['ic'] for L in hs]}
        tr = collections.defaultdict(list)
        for L in legs:
            ev, sg, ext, R = L['ev'], L['sg'], L['ext'], L['R']
            fr = L['fr']
            d = lambda p: sg * (ext - p) / R
            for kind in ('through', 'back79', 'rej79'):
                k = 3 if kind != 'rej79' else 4
                if k not in fr:
                    continue
                j = fr[k]
                tb = bars['m2tf'][ev[j][1]]
                hh, ll = d(bars['h'][tb]), d(bars['l'][tb])
                dcl = d(bars['c'][tb])
                nxt = 0.79 if k == 3 else 1.0
                if max(hh, ll) >= nxt:
                    continue
                if kind == 'through':
                    if dcl < 0.705:
                        continue
                    i0, d0, deeper = int(bars['en'][tb]) + 1, dcl, True
                elif kind == 'rej79':
                    if dcl >= 0.705:
                        continue
                    i0, d0, deeper = int(bars['en'][tb]) + 1, dcl, False
                else:
                    if dcl >= 0.705:
                        continue
                    i5 = None
                    for e, i in ev[j + 1:]:
                        if T.deeper(e, 3) or e in ('X', 'T'):
                            break
                        if e == 1:
                            i5 = i
                            break
                    if i5 is None or i5 <= bars['en'][tb]:
                        continue
                    i0, d0, deeper = i5 + 1, 0.5, True
                c = H.context(hl, hb, i0 - 1)
                backs = None
                if c is not None:
                    hsg, zone, step, deep = c
                    rel_against = (sg != hsg)
                    # a 'deeper' trade wins when the LTF retracement goes on = the LTF leg's new
                    # extreme does NOT come; the HTF backs it when the HTF path calls for a move
                    # the trade's way
                    trade_dir = -sg if deeper else sg        # +1 long
                    htf_deeper_dir = -hsg                    # HTF retracement direction
                    if step == 'through':
                        backs = trade_dir == htf_deeper_dir
                    else:
                        backs = trade_dir == hsg
                path, closes = path_after(m, i0, sg, ext, R)
                for sk, tgt, stp in SETUPS:
                    if sk != kind:
                        continue
                    xd, why = trade(path, closes, d0, deeper, tgt, stp)
                    pts = (xd - d0) * R * (1 if deeper else -1) - COST
                    risk = abs(stp - d0) * R
                    tr[(sk, tgt, stp)].append(dict(pts=pts, r=pts / risk if risk > 0 else 0, why=why,
                                                   yr=yr[i0 - 1], hr=hr[i0 - 1], backs=backs, risk=risk))
        allres[key] = tr

    def stats(ts):
        if not ts:
            return ['0', '-', '-', '-', '-', '-']
        p = np.array([x['pts'] for x in ts])
        r = np.array([x['r'] for x in ts])
        win = (p > 0).mean() * 100
        gw, gl = p[p > 0].sum(), -p[p < 0].sum()
        pf = gw / gl if gl > 0 else float('inf')
        return [str(len(p)), f'{win:.0f}', f'{p.mean():+.2f}', f'{r.mean():+.3f}', f'{pf:.2f}',
                f'{np.median([x["risk"] for x in ts]):.1f}']

    head = ['legs', 'trades', 'win %', 'pts/trade', 'R/trade', 'PF', 'median risk pts']
    names = {('through', 0.79, 0.62): 'through 0.705: deeper to 0.79, stop 0.62',
             ('through', 0.79, 0.5): 'through 0.705: deeper to 0.79, stop 0.5',
             ('through', 1.0, 0.5): 'through 0.705: deeper to the origin, stop 0.5',
             ('back79', 0.79, 0.0): '0.705 rejected, back at 0.5: deeper to 0.79, stop at a new extreme',
             ('back79', 0.79, 0.25): '0.705 rejected, back at 0.5: deeper to 0.79, stop 0.25',
             ('rej79', 0.0, 1.0): '0.79 rejected: with the leg to the extreme, stop at the origin'}
    for s in SETUPS:
        P(f'**{names[s]}**\n')
        rows = []
        for key, name in CFG:
            ts = allres[key][s]
            rows.append([name] + stats(ts))
            rows.append([name + ', HTF backs'] + stats([x for x in ts if x['backs']]))
        P(H.table(head, rows))
    P('**Gross (no cost) R per trade, all setups**\n')
    rows = []
    for key, name in CFG:
        r = [name]
        for s in SETUPS:
            ts = allres[key][s]
            g = [(x['pts'] + COST) / x['risk'] for x in ts if x['risk'] > 0]
            r.append(f'{np.mean(g):+.3f}' if g else '-')
        rows.append(r)
    P(H.table(['legs', 'thr 79/62', 'thr 79/50', 'thr O/50', 'b79 /0', 'b79 /25', 'rej79'], rows))
    # best by year / session
    P('**By year and session, the best cell above (decided after looking: treat as a hypothesis)**\n')
    best = max(((key, s) for key, _ in CFG for s in SETUPS if len(allres[key][s]) >= 300),
               key=lambda q: np.mean([x['r'] for x in allres[q[0]][q[1]]]))
    ts = allres[best[0]][best[1]]
    P(f'{dict(CFG)[best[0]]}, {names[best[1]]}\n')
    rows = [[str(y)] + stats([x for x in ts if x['yr'] == y]) for y in range(2022, 2027)]
    for lab, f in (('Asia 18-02', lambda h: h >= 18 or h < 2), ('London 02-07', lambda h: 2 <= h < 7),
                   ('NY AM 07-12', lambda h: 7 <= h < 12), ('NY PM 12-17', lambda h: 12 <= h < 17)):
        rows.append([lab] + stats([x for x in ts if f(x['hr'])]))
    P(H.table(['subset'] + head[1:], rows))


if __name__ == '__main__':
    main()
