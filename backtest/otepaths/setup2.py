"""The back-to-0.79 setup with an FVG / IFVG at the entry and a liquidity target.

Usage: python3 setup2.py MNQ.m1.csv OUTDIR > setup2.md

Base (setup.py back79): the leg candle that first touches 0.705 closes back above it (up leg; mirrored
for down legs) without reaching 0.79; later price moves away to 0.5: sell there (limit at 0.5), i.e.
trade with the retracement.  Stop one tick past a new extreme (depth 0) unless said otherwise.
Additions, on the leg timeframe candles closed before the entry:
  FVG : a live bearish FVG, or a bullish FVG inverted by a close below it (IFVG-), overlapping the band
        0.38-0.62 of the leg (around the entry), at least 1 point tall (FVGS+IFVG+OTE style: a close
        through a FVG inverts it, a close back through an IFVG kills it).
  REL : the nearest relative equal lows below the entry (two 3/3 pivot lows within 0.10 x ATR(14),
        unswept, formed in the last 24 hours; the ICTlevels EQL rule): target the lower of the two,
        filled one tick through.  Mirrored REH for longs.
Variants: target 0.79 or the REL; stop at a new extreme or one tick past the FVG's far edge.
HTF: only when the live HTF leg's path backs the trade (htf.py).  Cost COST points per trade.
"""
import sys, collections, math
import numpy as np, pandas as pd
import tree as T
import htf as H
import setup as S

COST = 1.0
TICK = 0.25
CFG = [('1_3_3', '1m arms'), ('3_3_3', '3m arms'), ('5_3_3', '5m arms'), ('5_10_3', '5m swings'),
       ('15_10_3', '15m swings')]
VAR = [('base', 'base: target 0.79, stop new extreme'),
       ('fvg', '+FVG: target 0.79, stop new extreme'),
       ('fvg_rel', '+FVG +REL: target REL, stop new extreme'),
       ('fvg_rel_tight', '+FVG +REL: target REL, stop past the FVG'),
       ('rel', '+REL (no FVG): target REL, stop new extreme'),
       ('fvg_tight', '+FVG: target 0.79, stop past the FVG')]


def structures(bars):
    """per closed leg-timeframe candle i: live FVG zones and live REL / REH, swept bar by bar.
    Returns a function state(i) giving the lists after candle i closed (call with growing i)."""
    o, h, l, c, t = bars['o'], bars['h'], bars['l'], bars['c'], bars['t']
    n = len(o)
    at = S_atr(h, l, c)
    ph = T_piv(h, True)
    pl = T_piv(l, False)
    st = dict(i=-1, fv=[], pvH=[], pvL=[], eqH=[], eqL=[])

    def step(i):
        fv = st['fv']
        # FVGs: kill / invert on closes
        keep = []
        for f in fv:            # f = [lo, hi, side(+1 support below / -1 resistance above), inverted]
            lo, hi, side, inv = f
            if side < 0 and c[i] > hi:          # resistance closed through upward
                if inv:
                    continue
                f[2], f[3] = 1, True
            elif side > 0 and c[i] < lo:
                if inv:
                    continue
                f[2], f[3] = -1, True
            keep.append(f)
        if i >= 2:
            if l[i] > h[i - 2] and l[i] - h[i - 2] >= 1.0:
                keep.append([h[i - 2], l[i], 1, False])
            if h[i] < l[i - 2] and l[i - 2] - h[i] >= 1.0:
                keep.append([h[i], l[i - 2], -1, False])
        st['fv'] = keep[-60:]
        # pivots 3/3 confirmed at i (pivot bar i-3)
        j = i - 3
        tol = 0.10 * at[i]
        if j >= 3 and ph[j]:
            for p, tp in st['pvH']:
                if abs(p - h[j]) <= tol:
                    st['eqH'].append((max(p, h[j]), t[i]))
            st['pvH'] = (st['pvH'] + [(h[j], t[j])])[-30:]
        if j >= 3 and pl[j]:
            for p, tp in st['pvL']:
                if abs(p - l[j]) <= tol:
                    st['eqL'].append((min(p, l[j]), t[i]))
            st['pvL'] = (st['pvL'] + [(l[j], t[j])])[-30:]
        # sweeps (one tick through) and the 24 h age limit
        st['pvH'] = [x for x in st['pvH'] if h[i] < x[0]]
        st['pvL'] = [x for x in st['pvL'] if l[i] > x[0]]
        st['eqH'] = [x for x in st['eqH'] if h[i] < x[0] + TICK and t[i] - x[1] <= 1440][-40:]
        st['eqL'] = [x for x in st['eqL'] if l[i] > x[0] - TICK and t[i] - x[1] <= 1440][-40:]

    def state(i):
        while st['i'] < i:
            st['i'] += 1
            step(st['i'])
        return st
    return state


def S_atr(h, l, c, n=14):
    import otepaths
    return otepaths.atr(h, l, c, n)


def T_piv(x, high):
    import otepaths
    return otepaths.pivots(x, 3, 3, high)


def main():
    src, od = sys.argv[1], sys.argv[2]
    df = pd.read_csv(src, sep=';')
    tt = pd.to_datetime(df.time_utc_close, utc=True) - pd.Timedelta(minutes=1)
    ny = tt.dt.tz_convert('America/New_York')
    yr = ny.dt.year.values
    hr = (ny.dt.hour + ny.dt.minute / 60).values
    m = (df.open.values, df.high.values, df.low.values, df.close.values)
    P = print
    res = {}
    for key, name in CFG:
        legs, bars = H.load(od, key)
        hl_, hb = H.load(od, S.HTF[key])
        hs = sorted(hl_, key=lambda L: L['ic'])
        hl = {'_legs': hs, '_ic': [L['ic'] for L in hs]}
        # candidates
        cand = []
        for L in legs:
            ev, sg, ext, R = L['ev'], L['sg'], L['ext'], L['R']
            if 3 not in L['fr']:
                continue
            j = L['fr'][3]
            d = lambda p: sg * (ext - p) / R
            tb = bars['m2tf'][ev[j][1]]
            if max(d(bars['h'][tb]), d(bars['l'][tb])) >= 0.79 or d(bars['c'][tb]) >= 0.705:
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
            cand.append((int(bars['m2tf'][i5]), i5, L))
        cand.sort(key=lambda x: x[0])
        state = structures(bars)
        out = collections.defaultdict(list)
        for tb5, i5, L in cand:
            st = state(tb5 - 1)
            sg, ext, R = L['sg'], L['ext'], L['R']
            pe = ext - sg * 0.5 * R                   # entry price (depth 0.5)
            dep = lambda p: sg * (ext - p) / R
            # trade direction: -sg (short in an up leg)
            b1, b2 = sorted((ext - sg * 0.38 * R, ext - sg * 0.62 * R))
            fv = None
            for f in reversed(st['fv']):
                lo, hi, side, inv = f
                if side == -sg and hi >= b1 and lo <= b2:   # resists the move back to the extreme
                    fv = f
                    break
            if sg > 0:
                cands = [x[0] for x in st['eqL'] if x[0] < pe]
                rel = max(cands) if cands else None
                relp = rel - TICK if rel is not None else None
            else:
                cands = [x[0] for x in st['eqH'] if x[0] > pe]
                rel = min(cands) if cands else None
                relp = rel + TICK if rel is not None else None
            c = H.context(hl, hb, i5)
            backs = None
            if c is not None:
                hsg, zone, step, deep = c
                tdir = -sg
                backs = tdir == -hsg if step == 'through' else tdir == hsg
            path, closes = S.path_after(m, i5 + 1, sg, ext, R)
            for v, _ in VAR:
                if 'fvg' in v and fv is None:
                    continue
                if 'rel' in v and rel is None:
                    continue
                tgt = dep(relp) if 'rel' in v else 0.79
                if tgt <= 0.5:
                    continue
                if 'tight' in v:
                    far = fv[1] if sg > 0 else fv[0]
                    stp = dep(far + sg * TICK)
                    if stp >= 0.5:
                        continue
                else:
                    stp = -TICK / R
                xd, why = S.trade(path, closes, 0.5, True, tgt, stp)
                pts = (xd - 0.5) * R - COST
                risk = (0.5 - stp) * R
                out[v].append(dict(pts=pts, r=pts / risk, risk=risk, rr=(tgt - 0.5) / (0.5 - stp),
                                   yr=yr[i5], hr=hr[i5], backs=backs, ifvg=fv[3] if fv else None))
        res[key] = out

    def stats(ts):
        if not ts:
            return ['0', '-', '-', '-', '-', '-', '-']
        p = np.array([x['pts'] for x in ts])
        r = np.array([x['r'] for x in ts])
        gw, gl = p[p > 0].sum(), -p[p < 0].sum()
        pf = gw / gl if gl > 0 else float('inf')
        return [str(len(p)), f'{(p > 0).mean() * 100:.0f}', f'{p.mean():+.2f}', f'{r.mean():+.3f}',
                f'{pf:.2f}', f'{np.median([x["risk"] for x in ts]):.1f}',
                f'{np.median([x["rr"] for x in ts]):.1f}']

    head = ['legs', 'trades', 'win %', 'pts/trade', 'R/trade', 'PF', 'median risk', 'median RR']
    for v, lab in VAR:
        P(f'**{lab}**\n')
        rows = []
        for key, name in CFG:
            ts = res[key][v]
            rows.append([name] + stats(ts))
            rows.append([name + ', HTF backs'] + stats([x for x in ts if x['backs']]))
        P(H.table(head, rows))
    P('**By session and year: +FVG +REL, stop new extreme**\n')
    for key, name in CFG:
        ts = res[key]['fvg_rel']
        rows = []
        for lab, f in (('Asia 18-02', lambda h: h >= 18 or h < 2), ('London 02-07', lambda h: 2 <= h < 7),
                       ('NY AM 07-12', lambda h: 7 <= h < 12), ('NY PM 12-17', lambda h: 12 <= h < 17)):
            rows.append([lab] + stats([x for x in ts if f(x['hr'])]))
        for y in range(2022, 2027):
            rows.append([str(y)] + stats([x for x in ts if x['yr'] == y]))
        P(f'*{name}*\n')
        P(H.table(['subset'] + head[1:], rows))


if __name__ == '__main__':
    main()
