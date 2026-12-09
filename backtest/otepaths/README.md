# OTE probable paths (MNQ 1m, Jan 2022 to Nov 2026)

How price moves through the OTE levels 0.5, 0.62, 0.705, 0.79 of swing legs (pivots 10/3 on 5m, 15m,
1h, 4h) and of the OTEFibWick short-term arms (pivots 3/3 on 1m, 3m, 5m): hold rates, paths after a
rejection, retests, candle cues, against a random-walk baseline. Report: doc/OTE-paths-report.md (PDF).

	python3 otepaths.py MNQ.m1.csv out          # legs and their level events, out/legs_*.pkl (~1 min)
	python3 analyze.py MNQ.m1.csv out > tables.md   # tables, and out/levelscan.png (~1 min)
	python3 tree.py out ../../doc/OTE-paths-tree > trees.md   # path diagrams and their tables
	python3 htf.py out ../../doc/OTE-paths-htf > htf.md   # LTF paths by HTF state, graphs and trees
	python3 setup.py MNQ.m1.csv out > setups.md   # setups from the paths, backtested with costs
	python3 setup2.py MNQ.m1.csv out > setup2.md   # back-to-0.79 with FVG / IFVG and REL targets

The csv is the untracked MNQ.m1.*.csv in tvsrc (time_utc_close;open;high;low;close;volume). Needs
numpy, pandas, matplotlib. The report is doc/OTE-paths-report.md with tables.md pasted as its
appendix (trees.md, htf.md, setups.md, setup2.md too) and out/levelscan.png as doc/OTE-paths-levelscan.png; md2pdf makes the PDF.

Result: the levels hold exactly as often as a random walk from the same distance, (y - x) / y; no
candle cue beats that baseline, the HTF path does not change it, and no setup
from the paths has an edge.
