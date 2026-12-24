# EQH / EQL takes (MNQ 1m, Jan 2022 to Dec 2026)

When equal highs / lows (as ICTlevels builds them) get taken, against plain swing highs / lows
at the same distance; what changes the odds; whether stacks of open EQs precede a fast move
that takes them all. Report: doc/EQHL-study.md.

	python3 prep.py MNQ.m1.csv MNQ-261118.m1.csv.gz 273 all.pkl
	for tf in 5 15 60; do python3 eqstudy.py all.pkl $tf r$tf.pkl; done   # ~2 min each
	python3 an1.py          # take rates by distance, EQs vs pivots
	python3 an2.py 15       # factors (writes d15.pkl); also 5, 60
	python3 an3.py 15 5     # open EQs at 17:00 ET (needs d15.pkl)

MNQ.m1.csv is the untracked MNQ.m1.*.csv in tvsrc; the .gz is the DayJournalNQ m1 file for the
current contract, and 273 is the roll shift in its rolls.txt. Run in a scratch directory (the
an*.py scripts read and write r*.pkl, d*.pkl there). Needs numpy, pandas.

Result: EQs are taken as often as any swing at the same distance; 3+ touches and wide EQs are
taken later; stacks do not precede expansion.
