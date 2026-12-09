"""Tables (markdown) and a chart for the OTE probable paths report, from the legs of otepaths.py.

Usage: python3 analyze.py MNQ.m1.csv OUTDIR > tables.md      (writes OUTDIR/levelscan.png too)

Only fresh first touches count: a level touched after the swing is confirmed (its right pivot bars
closed) and not touched before that.  Timeouts are left out of every rate.
Baseline: what a driftless random walk would do, the gambler's-ruin chance of reaching the
extreme (depth 0) before depth y from depth x: (y - x) / y.
"""
import sys, os, pickle, collections
import numpy as np, pandas as pd

LV = [0.5, 0.62, 0.705, 0.79]
DEPTH = {1: 0.5, 2: 0.62, 3: 0.705, 4: 0.79, 5: 1.0}
NM = {0: 'ext', 1: '0.5', 2: '0.62', 3: '0.705', 4: '0.79', 'X': 'new ext', 'O': 'origin', 'T': 'timeout'}
CFG = [('1_3_3', '1m arms'), ('3_3_3', '3m arms'), ('5_3_3', '5m arms'),
       ('5_10_3', '5m swings'), ('15_10_3', '15m swings'), ('60_10_3', '1h swings'), ('240_10_3', '4h swings')]
MINATR = 1.5          # legs smaller than this many ATRs of their timeframe are left out


def pct(a, b):
    return f'{100.0 * a / b:.0f}' if b else '-'


def pn(a, b):
    return f'{pct(a, b)} ({b})'


def table(head, rows):
    sep = '|' + '|'.join('---' if i == 0 else '---:' for i in range(len(head))) + '|'
    out = ['| ' + ' | '.join(head) + ' |', sep]
    out += ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in rows]
    return '\n'.join(out) + '\n'


def deeper(e, k):
    return e == 'O' or (isinstance(e, int) and e > k)


def outcome(ev, j0, k):
    """first decisive event from ev[j0:]: 'D' deeper than level k, 'X' new extreme, 'T' timeout"""
    for e, _ in ev[j0:]:
        if deeper(e, k):
            return 'D'
        if e in ('X', 'T'):
            return e
    return 'T'


def fresh(L):
    """index in ev of the fresh first touch of each level (1..4): after confirmation, not touched before"""
    f, seen = {}, set()
    for j, (e, i) in enumerate(L['ev']):
        if isinstance(e, int):
            if i <= L['ic']:
                seen.add(e)
            elif e not in seen and e not in f:
                f[e] = j
    return f


def base(x, y):
    return (y - x) / y


def zigzag(ev):
    lv = [0] + [e for e, _ in ev[:-1]]
    tp = []
    for i in range(1, len(lv)):
        nxt = lv[i + 1] if i + 1 < len(lv) else None
        if nxt is None or (lv[i] - lv[i - 1]) * (nxt - lv[i]) < 0:
            tp.append(lv[i])
    return ' > '.join([NM[x] for x in tp] + [NM[ev[-1][0]]])


def candle(L, j, bars):
    """leg timeframe candle holding event j: (index, deepest depth, close depth, open depth, shallowest depth)"""
    sg, ext, R = L['sg'], L['ext'], L['R']
    tb = bars['m2tf'][L['ev'][j][1]]
    d = lambda p: sg * (ext - p) / R
    hh, ll = d(bars['h'][tb]), d(bars['l'][tb])
    return tb, max(hh, ll), d(bars['c'][tb]), d(bars['o'][tb]), min(hh, ll)


def after(L, tb, bars):
    ev, en = L['ev'], bars['en']
    j2 = 0
    while j2 < len(ev) and ev[j2][1] <= en[tb]:
        j2 += 1
    return j2


def levelscan(legs, m, grid, delta):
    """first touch of each grid depth (fresh, after confirmation): P(back to depth-delta before depth+delta)"""
    mo, mh, ml, mc = m
    up = np.zeros(len(grid))
    n = np.zeros(len(grid))
    for L in legs:
        e_end = L['ev'][-1][1]
        if L['ev'][-1][0] == 'T':
            e_end = L['ev'][-1][1]
        i0, ic = L['en_b'] + 1, L['ic']
        if e_end <= ic:
            continue
        sl = slice(i0, e_end + 1)
        sg, ext, R = L['sg'], L['ext'], L['R']
        do, dh, dl, dc = (sg * (ext - a[sl]) / R for a in (mo, mh, ml, mc))
        dd, ds = np.maximum(dh, dl), np.minimum(dh, dl)
        p1 = np.where(dc > do, dd, ds)
        p2 = np.where(dc > do, ds, dd)
        path = np.stack([do, p1, p2, dc], 1).ravel()
        k0 = (ic - i0 + 1) * 4
        pre = path[:k0].max() if k0 > 0 else -1
        post = path[k0:]
        if len(post) == 0:
            continue
        cmax = np.maximum.accumulate(post)
        for g, f in enumerate(grid):
            if pre >= f or cmax[-1] < f:
                continue
            t = int(np.searchsorted(cmax, f))
            rest = post[t:]
            a = rest <= f - delta
            b = rest >= f + delta
            ia = int(np.argmax(a)) if a.any() else None
            ib = int(np.argmax(b)) if b.any() else None
            if ia is None and ib is None:
                continue
            n[g] += 1
            if ib is None or (ia is not None and ia < ib):
                up[g] += 1
    return up, n


def main():
    src, od = sys.argv[1], sys.argv[2]
    df = pd.read_csv(src, sep=';')
    t = pd.to_datetime(df.time_utc_close, utc=True) - pd.Timedelta(minutes=1)
    ny = t.dt.tz_convert('America/New_York')
    hr = (ny.dt.hour + ny.dt.minute / 60).values
    yr = ny.dt.year.values
    ses = np.select([(hr >= 18) | (hr < 2), hr < 7, hr < 12, hr < 17], ['Asia', 'London', 'NY AM', 'NY PM'], 'close')
    m = (df.open.values, df.high.values, df.low.values, df.close.values)
    P = print
    data = {}
    for key, name in CFG:
        legs, bars = pickle.load(open(os.path.join(od, f'legs_{key}.pkl'), 'rb'))
        legs = [l for l in legs if l['R'] >= MINATR * l['atr']]
        for L in legs:
            L['en_b'] = int(bars['en'][L['b']])
            L['fr'] = fresh(L)
        data[key] = (legs, bars)

    # ---------------------------------------------------------------- 0. legs
    P('### Legs\n')
    rows = []
    for key, name in CFG:
        legs, _ = data[key]
        ra = np.array([l['R'] / l['atr'] for l in legs])
        pts = np.array([l['R'] for l in legs])
        dur = np.array([l['dur'] for l in legs])
        rows.append([name, len(legs), f'{np.median(pts):.0f}', f'{np.median(ra):.1f}', f'{np.median(dur):.0f}'])
    P(table(['legs', 'n', 'median size (pts)', 'median size (ATR)', 'median length (candles)'], rows))

    # ---------------------------------------------------------------- 1. ladder
    P('### Hold rate at each level\n')
    P('Hold = a new extreme before price reaches the next deeper level (for 0.79: before the origin breaks). '
      'Measured % (n), and the random-walk baseline (y - x) / y.\n')
    rows = []
    for key, name in CFG:
        legs, _ = data[key]
        r = [name]
        for k in range(1, 5):
            n = x = 0
            for L in legs:
                if k in L['fr']:
                    res = outcome(L['ev'], L['fr'][k], k)
                    if res != 'T':
                        n += 1
                        x += res == 'X'
            r.append(pn(x, n))
        rows.append(r)
    rows.append(['random walk'] + [f'{100 * base(DEPTH[k], DEPTH[k + 1]):.0f}' for k in range(1, 5)])
    P(table(['legs', '0.5 (before 0.62)', '0.62 (before 0.705)', '0.705 (before 0.79)', '0.79 (before origin)'],
            rows))

    P('Same question with one level of room: new extreme before price goes TWO levels deeper '
      '(0.5 before 0.705, 0.62 before 0.79, 0.705 before the origin).\n')
    rows = []
    for key, name in CFG:
        legs, _ = data[key]
        r = [name]
        for k in range(1, 4):
            n = x = 0
            for L in legs:
                if k in L['fr']:
                    res = outcome(L['ev'], L['fr'][k], k + 1)
                    if res != 'T':
                        n += 1
                        x += res == 'X'
            r.append(pn(x, n))
        rows.append(r)
    rows.append(['random walk'] + [f'{100 * base(DEPTH[k], DEPTH[k + 2]):.0f}' for k in range(1, 4)])
    P(table(['legs', '0.5 (before 0.705)', '0.62 (before 0.79)', '0.705 (before origin)'], rows))

    # ---------------------------------------------------------------- 2. what happens after the first touch
    P('### After the first touch of a level\n')
    P('Partition of what happens next (%): "deeper" = next deeper level (origin for 0.79) before any bounce to '
      '0.5; "0.5 then deeper" = price moved away back to 0.5, then came back and went deeper; "0.5 then ext" = '
      'moved away to 0.5 and went on to a new extreme; for 0.5 itself: deeper or new extreme.\n')
    for key, name in CFG:
        legs, _ = data[key]
        rows = []
        for k in range(1, 5):
            c = collections.Counter()
            for L in legs:
                if k not in L['fr']:
                    continue
                ev = L['ev']
                bounced = False
                res = 'T'
                for e, _ in ev[L['fr'][k] + 1:]:
                    if deeper(e, k):
                        res = 'D'
                        break
                    if e in ('X', 'T'):
                        res = e
                        break
                    if e == 1 and k > 1:
                        bounced = True
                if res == 'T':
                    continue
                c[(bounced, res)] += 1
            n = sum(c.values())
            if k == 1:
                rows.append([NM[k], n, pct(c[(False, 'D')], n), '-', '-', pct(c[(False, 'X')], n)])
            else:
                nb = c[(True, 'D')] + c[(True, 'X')]
                rows.append([NM[k], n, pct(c[(False, 'D')], n), pct(c[(True, 'D')], n), pct(c[(True, 'X')], n),
                             f'{pct(c[(True, "X")], nb)} ({nb})'])
        P(f'**{name}**\n')
        P(table(['first touch', 'n', '% deeper', '% 0.5 then deeper', '% 0.5 then ext',
                 'ext once back at 0.5'], rows))
    P('Random walk from 0.5, last column: new extreme before 0.705 = 29% (0.62 row), '
      'before 0.79 = 37% (0.705 row), before the origin = 50% (0.79 row).\n')

    # ---------------------------------------------------------------- 3. retest
    P('### Retests\n')
    P('Price touched level X, moved away to the previous level or beyond, and came back to X. Hold on the '
      'retest = new extreme before the next deeper level, % (n); "1st" = hold rate at the first touch.\n')
    rows = []
    for key, name in CFG:
        legs, _ = data[key]
        r = [name]
        for k in range(1, 5):
            n = h = n1 = h1 = 0
            for L in legs:
                if k not in L['fr']:
                    continue
                ev = L['ev']
                j0 = L['fr'][k]
                res = outcome(ev, j0, k)
                if res == 'T':
                    continue
                n1 += 1
                h1 += res == 'X'
                away = False
                for jj in range(j0 + 1, len(ev)):
                    e = ev[jj][0]
                    if not isinstance(e, int) or e > k:
                        break
                    if e < k:
                        away = True
                    elif e == k and away:
                        res = outcome(ev, jj, k)
                        if res != 'T':
                            n += 1
                            h += res == 'X'
                        break
            r += [pn(h, n), pct(h1, n1)]
        rows.append(r)
    P(table(['legs', '0.5 retest', '1st', '0.62 retest', '1st', '0.705 retest', '1st', '0.79 retest', '1st'],
            rows))

    # ---------------------------------------------------------------- 4. chains asked about
    P('### Chains\n')
    P('A: price touches X and the leg candle closes back (rejects). B: of those, price moves away to 0.5 '
      '(a level shallower for X = 0.62: 0.5). C: of those, price comes back to the next deeper level. D: of '
      'those, that deeper level holds (new extreme before the next one / the origin). n at each step.\n')
    rows = []
    for key, name in CFG:
        legs, bars = data[key]
        for k in (2, 3, 4):
            a = b = c = d = 0
            for L in legs:
                if k not in L['fr']:
                    continue
                ev = L['ev']
                j = L['fr'][k]
                tb, dd, dc, do, ds = candle(L, j, bars)
                if dd >= DEPTH[k + 1] or dc >= LV[k - 1]:
                    continue
                if outcome(ev, after(L, tb, bars), k) == 'T':
                    continue
                a += 1
                st = 0
                for e, _ in ev[after(L, tb, bars):]:
                    if st == 0:
                        if deeper(e, k) or e in ('X', 'T'):
                            break
                        if e == 1:
                            st, b = 1, b + 1
                    elif st == 1:
                        if e in ('X', 'T'):
                            break
                        if deeper(e, k):
                            st, c = 2, c + 1
                            if e == 'O':
                                break
                    elif st == 2:
                        if deeper(e, k + 1) or e == 'T':
                            break
                        if e == 'X':
                            d += 1
                            break
            nxt = NM[k + 1] if k < 4 else 'origin'
            rows.append([name, f'{NM[k]} > 0.5 > {nxt}', a, f'{b} ({pct(b, a)}%)', f'{c} ({pct(c, b)}%)',
                         f'{d} ({pct(d, c)}%)' if k < 4 else '-'])
    P(table(['legs', 'chain', 'A reject', 'B to 0.5', 'C back deeper', 'D holds'], rows))

    # ---------------------------------------------------------------- 5. paths
    P('### Most common paths\n')
    P('Turning points in levels from the swing extreme (a > b: price went from a to b), ending in a new '
      'extreme, an origin break or a timeout. "new ext" alone: a new extreme before 0.5. Whole path, from the '
      'candle after the extreme (descriptive, not tradable as is).\n')
    for key, name in [CFG[2], CFG[4], CFG[5]]:
        legs, _ = data[key]
        c = collections.Counter(zigzag(l['ev']) for l in legs)
        n = len(legs)
        rows = [[p, k, pct(k, n)] for p, k in c.most_common(12)]
        P(f'**{name}** ({n} legs)\n')
        P(table(['path', 'n', '%'], rows))

    # ---------------------------------------------------------------- 6. candle cues
    P('### Candle cues at the first touch\n')
    P('The leg timeframe candle that first touches X; candles that also reach the next deeper level are left '
      'out. Hold = new extreme before the next deeper level, from the candle close. Each cell: measured % / '
      'random-walk baseline from the close (n). "close back far": closes shallower than the previous level '
      '(0.382 for 0.5); "close back": shallower than X only; "through": closes beyond X. "with leg": the body '
      'points the leg way (green in an up leg). "wick": rejection wick (close to deepest point) / range.\n')
    tags = ['all', 'close back far', 'close back', 'through', 'close back far, with leg', 'close back far, against',
            'close back, with leg', 'close back, against', 'wick >2/3', 'wick 1/3-2/3', 'wick <1/3']
    edge = {}
    for key, name in CFG:
        legs, bars = data[key]
        cnt = collections.defaultdict(lambda: [0, 0, 0.0])
        for L in legs:
            for k, j in L['fr'].items():
                tb, dd, dc, do, ds = candle(L, j, bars)
                nxt = DEPTH[k + 1]
                if dd >= nxt:
                    continue
                res = outcome(L['ev'], after(L, tb, bars), k)
                if res == 'T':
                    continue
                prev = DEPTH[k - 1] if k > 1 else 0.382
                cls = ('close back far' if dc < prev else 'close back') if dc < LV[k - 1] else 'through'
                withleg = dc < do
                rng = dd - ds
                wk = (dd - dc) / rng if rng > 0 else 0
                wb = 'wick <1/3' if wk < 1 / 3 else 'wick 1/3-2/3' if wk < 2 / 3 else 'wick >2/3'
                bl = base(min(max(dc, 0.0), nxt), nxt)
                for tag in (cls, cls + (', with leg' if withleg else ', against'), wb, 'all'):
                    z = cnt[(k, tag)]
                    z[0] += 1
                    z[1] += res == 'X'
                    z[2] += bl
        rows = []
        for tg in tags:
            r = [tg]
            for k in range(1, 5):
                n, x, bsum = cnt[(k, tg)]
                r.append(f'{pct(x, n)} / {pct(bsum, n)} ({n})' if n >= 20 else f'- ({n})')
                edge[(key, k, tg)] = (x, bsum, n)
            rows.append(r)
        P(f'**{name}**: hold % / baseline % (n)\n')
        P(table(['cue', '0.5', '0.62', '0.705', '0.79'], rows))

    # ---------------------------------------------------------------- 7. sessions and years
    P('### Hold rate by session and by year\n')
    P('First touch time, New York: Asia 18-02, London 02-07, NY AM 07-12, NY PM 12-17. Hold % (n).\n')
    for key, name in [CFG[2], CFG[4]]:
        legs, _ = data[key]
        for lab, arr, vals in (('session', ses, ['Asia', 'London', 'NY AM', 'NY PM']),
                               ('year', yr, [2022, 2023, 2024, 2025, 2026])):
            cnt = collections.defaultdict(lambda: [0, 0])
            for L in legs:
                ev = L['ev']
                for k, j in L['fr'].items():
                    res = outcome(ev, j, k)
                    if res == 'T':
                        continue
                    g = arr[ev[j][1]]
                    cnt[(k, g)][0] += 1
                    cnt[(k, g)][1] += res == 'X'
            rows = [[str(v)] + [pn(cnt[(k, v)][1], cnt[(k, v)][0]) for k in range(1, 5)] for v in vals]
            P(f'**{name}, by {lab}**\n')
            P(table([lab, '0.5', '0.62', '0.705', '0.79'], rows))

    # ---------------------------------------------------------------- 8. level scan
    P('### Are the OTE levels special? Scan of every depth\n')
    grid = np.round(np.arange(0.30, 0.951, 0.025), 3)
    delta = 0.05
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.2))
    rows = []
    rng = np.random.default_rng(1)
    for key, name in [CFG[0], CFG[2], CFG[3], CFG[4], CFG[5]]:
        legs, _ = data[key]
        if len(legs) > 60000:
            legs = [legs[i] for i in sorted(rng.choice(len(legs), 60000, replace=False))]
        up, n = levelscan(legs, m, grid, delta)
        p = 100 * up / np.maximum(n, 1)
        ax.plot(grid, p, marker='o', ms=3, lw=1.2, label=name)
        rows.append([name] + [f'{v:.0f}' for v in p[::2]])
    for x in LV:
        ax.axvline(x, color='0.6', lw=0.8, ls='--')
    ax.axhline(50, color='0.3', lw=0.6)
    ax.set_xlabel('retracement depth (fraction of the leg)')
    ax.set_ylabel(f'% back {delta} shallower before {delta} deeper')
    ax.set_title('First touch of each depth: bounce vs push through (dashed: OTE levels)')
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(od, 'levelscan.png'), dpi=150)
    P(f'First fresh touch of each depth f: % of times price came back to f - {delta} before reaching '
      f'f + {delta} (a random walk: 50%). Every other grid point:\n')
    P(table(['legs'] + [f'{g:.3g}' for g in grid[::2]], rows))
    P('![bounce vs push through by depth](levelscan.png)\n')


if __name__ == '__main__':
    main()
