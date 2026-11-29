#!/usr/bin/env python3
# Charts of the trades of a Pine strategy (ICTScalpStrategy.txt by default) over some days, one PNG per
# trade, and an index.csv with an empty "why not" column to note why a trade would not have been taken.
# Runs the strategy with pyjou's Pine executor on the candles of a day journal.
# usage: python3 tools/scalpcaptures.py [-p pyjou] [-s strategy.txt] [-t 1,2,3,5] [-i name=value]
#	journal first-day last-day outdir
# Needs pyjou (default ~/u/trade/pyjou), numpy and matplotlib. Days are trading days (YYYY-MM-DD).
import csv, getopt, os, sys
from datetime import date, datetime
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
BEFORE, AFTER = 90, 20	# candles drawn before the entry and after the exit

def usage():
	print(__doc__ or "usage: scalpcaptures.py [-p pyjou] [-s strategy] [-t tfs] [-i name=value] journal first last outdir",
		file=sys.stderr)
	sys.exit(2)

def main(argv):
	opts, args = getopt.getopt(argv, "p:s:t:i:")
	pyjou = os.path.expanduser("~/u/trade/pyjou")
	strat = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ICTScalpStrategy.txt")
	tfs, sets = [1, 2, 3, 5], []
	for o, v in opts:
		if o == "-p": pyjou = v
		elif o == "-s": strat = v
		elif o == "-t": tfs = [int(x) for x in v.split(",")]
		elif o == "-i": sets.append(v.split("=", 1))
	if len(args) != 4:
		usage()
	jdir, first, last, out = args[0], date.fromisoformat(args[1]), date.fromisoformat(args[2]), args[3]
	sys.path.insert(0, pyjou)
	os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
	import numpy as np
	import matplotlib
	matplotlib.use("Agg")
	import matplotlib.pyplot as plt
	import m15, pine, backtest as bt
	data = m15.Data(jdir)
	lows = m15.lowtfs(jdir)
	low = m15.Data(jdir, lows[0]) if lows else None
	script = pine.Script(open(strat, encoding="utf-8").read(), os.path.splitext(os.path.basename(strat))[0])
	if script.error:
		sys.exit(f"{strat}: {script.error}")
	os.makedirs(out, exist_ok=True)
	rows = []
	for tf in tfs:
		specs = bt.inputspecs(script, data, low, tf)
		inputs = {}
		for name, v in sets:
			i = bt.findinput(specs, name)
			inputs[i.key] = bt.parsevalue(i, v)
		up = int(m15.daystart([data.dayn(last) + 1])[0])
		feed = bt.WholeFeed(data, low, up)
		since = int(m15.daystart([data.dayn(first)])[0])
		src = feed.source(tf)
		k = int(np.searchsorted(src.t, since, "left"))
		k0 = max(0, k - bt.WARM * max(1, tf // src.tf))
		chart = feed.minutes(tf, since=int(src.t[k0]))
		res = pine.run(script, chart, feed, symbol=data.symbol or "NQ", inputs=inputs, plots=True)
		if res.error:
			print(f"{tf}m: {res.error}", file=sys.stderr)
		eq = {}
		for site, (kind, vals, title) in res.plots.items():
			if title == "Equilibrium":
				eq = {b: v[0] for b, v in vals.items()}
		trades = [t for t in (res.strategy.trades if res.strategy else []) if t.time >= since * 1000]
		print(f"{tf}m: {len(trades)} trades")
		for n, t in enumerate(trades, 1):
			et = datetime.fromtimestamp(t.time / 1000, NY)
			xb = t.exitbar if t.exitbar is not None else chart.n - 1
			b0, b1 = max(0, t.bar - BEFORE), min(chart.n, xb + AFTER + 1)
			fig, ax = plt.subplots(figsize=(16, 8))
			for i in range(b0, b1):
				o, h, l, c = chart.o[i], chart.h[i], chart.l[i], chart.c[i]
				col = "#26a69a" if c >= o else "#ef5350"
				ax.plot([i, i], [l, h], color=col, lw=0.8)
				ax.plot([i, i], [min(o, c), max(o, c) + 1e-9], color=col, lw=3.5, solid_capstyle="butt")
			xs = [b for b in range(b0, b1) if b in eq and eq[b] == eq[b]]
			if xs:
				ax.step(xs, [eq[b] for b in xs], where="post", color="purple", lw=1.2, label="equilibrium")
			ax.hlines(t.price, t.bar, xb, color="gray", lw=2, label="entry")
			if t.sl is not None:
				ax.hlines(t.sl, t.bar, xb, color="red", lw=2, label="stop")
			if t.tp is not None:
				ax.hlines(t.tp, t.bar, xb, color="green", lw=2, label="target")
			ax.annotate("LONG" if t.dir > 0 else "SHORT", (t.bar, t.price), xytext=(t.bar, t.price),
				color="teal" if t.dir > 0 else "red", fontsize=12, fontweight="bold",
				va="top" if t.dir > 0 else "bottom", ha="center")
			if t.exitprice is not None:
				ax.plot([xb], [t.exitprice], marker="x", color="black", ms=10)
			ys = [chart.l[i] for i in range(b0, b1)] + [chart.h[i] for i in range(b0, b1)]
			lo, hi = min(ys), max(ys)
			for y in (t.sl, t.tp):	# a far stop or target is clipped, its price is in the title
				if y is not None:
					lo, hi = min(lo, max(y, lo - (hi - lo) * 0.5)), max(hi, min(y, hi + (hi - lo) * 0.5))
			ax.set_ylim(lo - (hi - lo) * 0.03, hi + (hi - lo) * 0.03)
			ticks = [i for i in range(b0, b1) if datetime.fromtimestamp(chart.t[i] / 1000, NY).minute % (15 if tf < 3 else 30) == 0]
			ax.set_xticks(ticks)
			ax.set_xticklabels([datetime.fromtimestamp(chart.t[i] / 1000, NY).strftime("%H:%M") for i in ticks])
			ax.grid(alpha=0.25)
			ax.yaxis.tick_right()
			ax.legend(loc="upper left", fontsize=9)
			pts = "open" if t.exitprice is None else f"{t.points:+.2f} pts ({t.exitid})"
			lv = "" if t.sl is None or t.tp is None else f"  stop {t.sl:.2f}  target {t.tp:.2f}"
			e = eq.get(t.bar)
			lv += "" if e is None or e != e else f"  eq {e:.2f}"
			ax.set_title(f"{tf}m  {et:%a %Y-%m-%d %H:%M} NY  {'long' if t.dir > 0 else 'short'} at {t.price:.2f}{lv}  {pts}")
			name = f"{et:%y%m%d-%H%M}-{tf}m-{'L' if t.dir > 0 else 'S'}.png"
			fig.tight_layout()
			fig.savefig(os.path.join(out, name), dpi=90)
			plt.close(fig)
			xt = datetime.fromtimestamp(t.exittime / 1000, NY).strftime("%Y-%m-%d %H:%M") if t.exittime else ""
			rows.append([name, f"{tf}m", et.strftime("%Y-%m-%d %H:%M"), "long" if t.dir > 0 else "short", t.price,
				"" if t.sl is None else t.sl, "" if t.tp is None else t.tp, xt,
				"" if t.exitprice is None else t.exitprice, "" if t.exitprice is None else round(t.points, 2),
				"" if eq.get(t.bar) is None or eq.get(t.bar) != eq.get(t.bar) else eq.get(t.bar), ""])
	rows.sort(key=lambda r: (r[2], r[1]))
	with open(os.path.join(out, "index.csv"), "w", newline="") as f:
		w = csv.writer(f)
		w.writerow(["capture", "tf", "entry (NY)", "dir", "entry", "stop", "target", "exit (NY)", "exit", "points", "equilibrium", "why not"])
		w.writerows(rows)
	print(f"{len(rows)} captures in {out}")

if __name__ == "__main__":
	main(sys.argv[1:])
