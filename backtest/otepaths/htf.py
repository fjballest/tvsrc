"""LTF OTE paths in the light of the HTF OTE path: hold rates and path trees by HTF state.

Usage: python3 htf.py OUTDIR PREFIX > htf.md    (legs from otepaths.py; writes PREFIX-*.png)

For each fresh first touch of a level on the LTF legs, the HTF context at that minute is the live
HTF leg confirmed most recently (confirmed before the touch, its path not ended yet) and its last
CLOSED HTF candle:
  rel   : "with" when the LTF leg points the same way as the HTF leg (an LTF new extreme goes
          toward the HTF extreme), else "against" (an LTF new extreme takes the HTF retracement
          deeper).
  zone  : depth of that HTF close in the HTF leg: < 0.5, 0.5-0.62, OTE 0.62-0.79, > 0.79.
  step  : the HTF tree's first split at its deepest level touched so far: "through" (the close is
          beyond that level: the probable path is the next level, deeper) or "rejects" (the close
          is back above it), or "none" (no level touched yet).
  call  : what the HTF path says about the LTF move: an HTF "through" calls for the retracement
          to go deeper, so it backs the LTF legs "against" and opposes the LTF legs "with"; an HTF
          "rejects" or "none" backs the "with" legs.
Hold = LTF new extreme before the next deeper LTF level.  Expected = the LTF hold rate at that
level over all touches; diff = hold - expected in points, z = diff / standard error.
"""
import sys, os, pickle, bisect, collections, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import tree as T

PAIRS = [('1_3_3', '1m arms', '15_10_3', '15m swings'), ('5_3_3', '5m arms', '60_10_3', '1h swings'),
         ('15_10_3', '15m swings', '60_10_3', '1h swings'), ('15_10_3', '15m swings', '240_10_3', '4h swings'),
         ('60_10_3', '1h swings', '240_10_3', '4h swings')]
LVN = {1: '0.5', 2: '0.62', 3: '0.705', 4: '0.79'}
DEP = {1: 0.5, 2: 0.62, 3: 0.705, 4: 0.79}


def load(od, key):
    legs, bars = pickle.load(open(os.path.join(od, f'legs_{key}.pkl'), 'rb'))
    legs = [l for l in legs if l['R'] >= T.MINATR * l['atr']]
    for L in legs:
        L['fr'] = T.fresh(L)
    return legs, bars


def outcome(ev, j0, k):
    for e, _ in ev[j0:]:
        if T.deeper(e, k):
            return 'D'
        if e in ('X', 'T'):
            return e
    return 'T'


def context(hl, hb, t):
    """HTF state at 1m index t: (rel sign, zone, step) or None"""
    ics = hl['_ic']
    p = bisect.bisect_left(ics, t)
    for q in range(p - 1, max(-1, p - 80), -1):
        L = hl['_legs'][q]
        if L['ev'][-1][1] >= t:
            break
    else:
        return None
    hb_i = hb['m2tf'][t] - 1
    if hb_i <= L['b']:
        return None
    sg, ext, R = L['sg'], L['ext'], L['R']
    dc = sg * (ext - hb['c'][hb_i]) / R
    zone = '< 0.5' if dc < 0.5 else '0.5-0.62' if dc < 0.62 else 'OTE 0.62-0.79' if dc <= 0.79 else '> 0.79'
    deep = 0
    for e, i in L['ev']:
        if i >= t:
            break
        if isinstance(e, int):
            deep = max(deep, e)
    step = 'none' if deep == 0 else 'through' if dc >= DEP[deep] else 'rejects'
    return sg, zone, step, deep


def zrow(lab, a):
    n, x, ex = a
    if n == 0:
        return [lab, 0, '-', '-', '-', '-']
    h, e = 100.0 * x / n, 100.0 * ex / n
    se = 100.0 * math.sqrt(max(e / 100 * (1 - e / 100), 1e-9) / n)
    return [lab, n, f'{h:.0f}', f'{e:.0f}', f'{h - e:+.1f}', f'{(h - e) / se:+.1f}']


def main():
    od, pre = sys.argv[1], sys.argv[2]
    cache = {}
    P = print
    summ = []
    for lk, ln, hk, hn in PAIRS:
        for k in (lk, hk):
            if k not in cache:
                cache[k] = load(od, k)
        ll, lb = cache[lk]
        hl_, hb = cache[hk]
        hs = sorted(hl_, key=lambda L: L['ic'])
        hl = {'_legs': hs, '_ic': [L['ic'] for L in hs]}
        # expected hold rate per LTF level
        base = collections.Counter()
        tot = collections.Counter()
        recs = []
        for L in ll:
            for k, j in L['fr'].items():
                res = outcome(L['ev'], j, k)
                if res == 'T':
                    continue
                tot[k] += 1
                base[k] += res == 'X'
                c = context(hl, hb, L['ev'][j][1])
                if c is None:
                    continue
                hsg, zone, step, deep = c
                rel = 'with' if L['sg'] == hsg else 'against'
                backs = (step == 'through') == (rel == 'against')
                recs.append(dict(L=L, k=k, x=res == 'X', rel=rel, zone=zone, step=step, deep=deep,
                                 call='HTF path backs it' if backs else 'HTF path opposes it'))
        exp = {k: base[k] / tot[k] for k in tot}

        def agg(f):
            a = [0, 0, 0.0]
            for r in recs:
                if f(r):
                    a[0] += 1
                    a[1] += r['x']
                    a[2] += exp[r['k']]
            return a

        P(f'### LTF {ln}, HTF {hn}\n')
        P(f'{len(recs)} LTF touches with a live HTF leg. Hold %, expected %, diff (points), z.\n')
        head = ['HTF state', 'n', 'hold %', 'expected %', 'diff', 'z']
        rows = [zrow('all', agg(lambda r: True))]
        for rel in ('with', 'against'):
            rows.append(zrow(f'LTF leg {rel} HTF leg', agg(lambda r, rel=rel: r['rel'] == rel)))
        for call in ('HTF path backs it', 'HTF path opposes it'):
            rows.append(zrow(call, agg(lambda r, c=call: r['call'] == c)))
        P(table(head, rows))
        P('By where the HTF close is, and which way the LTF leg points:\n')
        rows = []
        for rel in ('with', 'against'):
            for zone in ('< 0.5', '0.5-0.62', 'OTE 0.62-0.79', '> 0.79'):
                rows.append(zrow(f'{rel}, HTF {zone}', agg(lambda r, a=rel, z=zone: r['rel'] == a and r['zone'] == z)))
        P(table(head, rows))
        P('By the HTF tree step (deepest HTF level so far, its candle through or rejecting):\n')
        rows = []
        for rel in ('with', 'against'):
            for d in range(0, 5):
                for st in (('none',) if d == 0 else ('through', 'rejects')):
                    lab = f'{rel}, HTF ' + ('no level yet' if d == 0 else f'{LVN[d]} {st}')
                    rows.append(zrow(lab, agg(lambda r, a=rel, d=d, s=st: r['rel'] == a and r['deep'] == d
                                              and r['step'] == s)))
        P(table(head, rows))
        P('By LTF level, HTF path backing or opposing the LTF move: hold % (n)\n')
        rows = []
        for call in ('HTF path backs it', 'HTF path opposes it'):
            r = [call]
            for k in range(1, 5):
                n, x, _ = agg(lambda q, c=call, k=k: q['call'] == c and q['k'] == k)
                r.append(f'{100.0 * x / n:.0f} ({n})' if n else '-')
            rows.append(r)
        rows.append(['all touches'] + [f'{100 * exp[k]:.0f}' for k in range(1, 5)])
        P(table(['', '0.5', '0.62', '0.705', '0.79'], rows))
        # chart: hold minus expected by HTF step, with / against
        labs, dw, da, ew, ea = [], [], [], [], []
        for d in range(0, 5):
            for st in (('none',) if d == 0 else ('through', 'rejects')):
                labs.append('none' if d == 0 else f'{LVN[d]}\n{st}')
                for rel, dl, el in (('with', dw, ew), ('against', da, ea)):
                    n, x, e = agg(lambda r, a=rel, d=d, s=st: r['rel'] == a and r['deep'] == d and r['step'] == s)
                    if n >= 30:
                        dl.append(100.0 * (x - e) / n)
                        p = e / n
                        el.append(200.0 * math.sqrt(p * (1 - p) / n))
                    else:
                        dl.append(np.nan)
                        el.append(0)
        fig, ax = plt.subplots(figsize=(9, 3.6))
        xs = np.arange(len(labs))
        ax.bar(xs - 0.2, dw, 0.4, yerr=ew, color='#2a7f62', label='LTF leg with the HTF leg', capsize=2)
        ax.bar(xs + 0.2, da, 0.4, yerr=ea, color='#b5523b', label='LTF leg against the HTF leg', capsize=2)
        ax.axhline(0, color='0.3', lw=0.8)
        ax.set_xticks(xs)
        ax.set_xticklabels(labs, fontsize=7.5)
        ax.set_ylabel('LTF hold minus expected (points)')
        ax.set_xlabel('HTF state: deepest HTF level touched so far, last HTF candle through it or rejecting it')
        ax.set_title(f'LTF {ln} level touches by {hn} state (bars: 2 standard errors)', fontsize=10)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fn = f'{pre}-{lk}-{hk}.png'
        fig.savefig(fn, dpi=140)
        plt.close(fig)
        P(f'![LTF {ln} by {hn} state]({os.path.basename(fn)})\n')
        # trees: LTF 0.705 touch, HTF backs vs opposes
        for call, tag in (('HTF path backs it', 'backs'), ('HTF path opposes it', 'opposes')):
            sub = collections.defaultdict(dict)
            for r in recs:
                if r['call'] == call and r['k'] == 3:
                    sub[id(r['L'])] = r['L']
            legs = []
            for L in sub.values():
                M = dict(L)
                M['fr'] = {3: L['fr'][3]}
                legs.append(M)
            root = T.build(legs, lb, 3)
            fn = f'{pre}-{lk}-{hk}-{tag}.png'
            T.render(root, f'LTF {ln}, first touch of 0.705, {hn}: {call.lower()}', fn)
            P(f'![LTF {ln} 0.705, {call}]({os.path.basename(fn)})\n')
        a1 = agg(lambda r: r['call'] == 'HTF path backs it')
        a2 = agg(lambda r: r['call'] == 'HTF path opposes it')
        summ.append([f'{ln} / {hn}'] + zrow('', a1)[1:] + zrow('', a2)[1:])
    P('### Summary\n')
    P(table(['LTF / HTF', 'n backs', 'hold', 'exp', 'diff', 'z', 'n opposes', 'hold', 'exp', 'diff', 'z'], summ))


def table(head, rows):
    sep = '|' + '|'.join('---' if i == 0 else '---:' for i in range(len(head))) + '|'
    out = ['| ' + ' | '.join(str(h) for h in head) + ' |', sep]
    out += ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in rows]
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    main()
