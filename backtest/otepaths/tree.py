"""Path trees from the first touch of 0.62, 0.705 and 0.79, drawn with the % of each step.

Usage: python3 tree.py OUTDIR [PREFIX]   (legs from otepaths.py; writes PREFIX-<legs>.png, prints
markdown tables of the trees)

Tree from a fresh first touch of X (Y = next deeper level, Z = the one after; for 0.79, Y = origin):
  candle (leg timeframe) closes back above X without reaching Y: "rejects", else "through"
    -> next: back to 0.5 ("moves away") or Y first
       back to 0.5 -> new extreme or back to Y
       at Y -> Y holds (new extreme before Z) or Y breaks (Z)
Timeouts are left out.  Steps over 60% are drawn thick red, under 25% dashed blue.
"""
import sys, os, pickle, collections
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DEPTH = [None, 0.5, 0.62, 0.705, 0.79]
NM = {1: '0.5', 2: '0.62', 3: '0.705', 4: '0.79', 5: 'origin'}
CFG = [('1_3_3', '1m arms'), ('5_3_3', '5m arms'), ('15_10_3', '15m swings'),
       ('60_10_3', '1h swings'), ('240_10_3', '4h swings')]
MINATR = 1.5
HI, LO = 60, 25


def deeper(e, k):
    return e == 'O' or (isinstance(e, int) and e > k)


def fresh(L):
    f, seen = {}, set()
    for j, (e, i) in enumerate(L['ev']):
        if isinstance(e, int):
            if i <= L['ic']:
                seen.add(e)
            elif e not in seen and e not in f:
                f[e] = j
    return f


def first(ev, j0, stop):
    """index and event of the first event from j0 with stop(e) true, or of a T"""
    for j in range(j0, len(ev)):
        e = ev[j][0]
        if e == 'T' or stop(e):
            return j, e
    return None, 'T'


def path(L, k, bars):
    """list of step labels from the first touch of level k, or None (timeout)"""
    ev, sg, ext, R = L['ev'], L['sg'], L['ext'], L['R']
    j = L['fr'][k]
    tb = bars['m2tf'][ev[j][1]]
    d = lambda p: sg * (ext - p) / R
    hh, ll = d(bars['h'][tb]), d(bars['l'][tb])
    ydep = DEPTH[k + 1] if k < 4 else 1.0
    rej = max(hh, ll) < ydep and d(bars['c'][tb]) < DEPTH[k]
    p = ['rejects' if rej else 'through']
    Y = NM[k + 1]
    j1, e = first(ev, j + 1, lambda e: e == 1 or deeper(e, k))
    if e == 'T':
        return None
    if e == 1:
        p.append('to 0.5')
        j1, e = first(ev, j1 + 1, lambda e: e == 'X' or deeper(e, k))
        if e == 'T':
            return None
        if e == 'X':
            return p + ['new ext']
    p.append('to ' + Y)
    if k == 4:
        return p
    j2, e = first(ev, j1 + 1, lambda e: e == 'X' or deeper(e, k + 1))
    if e == 'T':
        return None
    return p + [Y + ' holds' if e == 'X' else Y + ' breaks']


class Node:
    def __init__(self, name):
        self.name, self.n, self.kids = name, 0, collections.OrderedDict()


def build(legs, bars, k):
    root = Node('touch ' + NM[k])
    for L in legs:
        if k not in L['fr']:
            continue
        p = path(L, k, bars)
        if p is None:
            continue
        nd = root
        nd.n += 1
        for s in p:
            nd = nd.kids.setdefault(s, Node(s))
            nd.n += 1
    return root


ORDER = ['rejects', 'through', 'to 0.5', 'new ext']


def kids(nd):
    return sorted(nd.kids.values(), key=lambda c: (ORDER.index(c.name) if c.name in ORDER else 9, c.name))


def leaves(nd):
    return 1 if not nd.kids else sum(leaves(c) for c in kids(nd))


def flags(nd):
    """does the subtree path through nd contain a step >HI or <LO (per child)"""
    out = {}
    for c in kids(nd):
        pc = round(100.0 * c.n / nd.n)
        own = pc > HI or pc < LO
        sub = flags(c)
        out[id(c)] = own or any(sub.values()) if sub else own
        out.update(sub)
    return out


def render(root, title, fn):
    nl = leaves(root)
    fig, ax = plt.subplots(figsize=(9, 0.42 * nl + 0.8))
    total = root.n
    fl = flags(root)
    segs = []


    def place(nd, x, y0):
        if not nd.kids:
            return y0 - 0.5
        yy, ys = y0, []
        for c in kids(nd):
            ys.append((c, place(c, x + 1, yy)))
            yy -= leaves(c)
        y = (ys[0][1] + ys[-1][1]) / 2
        for c, yc in ys:
            segs.append((nd, c, x, y, x + 1, yc))
        nd.y = y
        return y

    def setleaf(nd, x, y0):
        if not nd.kids:
            nd.y = y0 - 0.5
            nd.x = x
            return
        nd.x = x
        yy = y0
        for c in kids(nd):
            setleaf(c, x + 1, yy)
            yy -= leaves(c)

    setleaf(root, 0, 0)
    place(root, 0, 0)
    for nd, c, x0, y0, x1, y1 in segs:
        pc = round(100.0 * c.n / nd.n)
        hot = pc > HI or pc < LO
        col = '#c0392b' if pc > HI else '#2266aa' if pc < LO else ('0.35' if fl[id(c)] else '0.75')
        ax.plot([x0 + 0.04, x0 + 0.3, x1 - 0.06], [y0, y1, y1], color=col, lw=2.4 if hot else 1.1,
                ls='--' if pc < LO else '-', solid_capstyle='round')
        ax.text(x0 + 0.33, y1 + 0.12, f'{pc:.0f}%', fontsize=7.5, color=col if hot else '0.2',
                fontweight='bold' if hot else 'normal')
    def label(nd):
        if nd is root:
            ax.text(nd.x, nd.y, f'{nd.name}\nn={nd.n}', ha='right', va='center', fontsize=8.5,
                    fontweight='bold')
        elif nd.kids:
            ax.text(nd.x, nd.y, nd.name, ha='center', va='center', fontsize=7.5,
                    bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='0.7'))
        else:
            ax.text(nd.x - 0.04, nd.y, f'{nd.name}  ({100.0 * nd.n / total:.0f}% of all, n={nd.n})',
                    va='center', fontsize=7.5,
                    color='0.1' if fl[id(nd)] else '0.55')
        for c in kids(nd):
            label(c)
    label(root)
    depth = max_depth(root)
    ax.set_xlim(-0.55, depth + 1.3)
    ax.set_ylim(-nl - 0.2, 0.3)
    ax.axis('off')
    ax.set_title(title, fontsize=10, loc='left')
    fig.tight_layout()
    fig.savefig(fn, dpi=140)
    plt.close(fig)


def max_depth(nd):
    return 0 if not nd.kids else 1 + max(max_depth(c) for c in nd.kids.values())


def md(root):
    rows = []

    def walk(nd, pre, prob):
        for c in kids(nd):
            pc = round(100.0 * c.n / nd.n)
            s = f'{c.name} {pc:.0f}%'
            if pc > HI or pc < LO:
                s = f'**{s}**'
            if c.kids:
                walk(c, pre + [s], prob * pc / 100)
            else:
                rows.append((" > ".join(pre + [s]), prob * pc / 100, c.n))
    walk(root, [], 100.0)
    out = ['| path (each step: % of the step before) | % of touches | n |', '|---|---:|---:|']
    out += [f'| {p} | {q:.0f} | {n} |' for p, q, n in rows]
    return '\n'.join(out) + '\n'


def main():
    od = sys.argv[1]
    pre = sys.argv[2] if len(sys.argv) > 2 else os.path.join(od, 'tree')
    for key, name in CFG:
        legs, bars = pickle.load(open(os.path.join(od, f'legs_{key}.pkl'), 'rb'))
        legs = [l for l in legs if l['R'] >= MINATR * l['atr']]
        for L in legs:
            L['fr'] = fresh(L)
        print(f'### {name}\n')
        for k in (2, 3, 4):
            root = build(legs, bars, k)
            fn = f'{pre}-{key}-{NM[k]}.png'
            render(root, f'{name}: from the first touch of {NM[k]}', fn)
            print(f'**First touch of {NM[k]}** ({root.n} touches)\n')
            print(f'![{name}, {NM[k]}]({os.path.basename(fn)})\n')
            print(md(root))


if __name__ == '__main__':
    main()
