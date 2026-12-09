# OTE levels: probable paths (MNQ 1m, Jan 2022 to Nov 2026)

How price moves through the retracement levels 0.5, 0.62, 0.705 and 0.79 of a leg: how often a level
rejects and the leg makes a new extreme, how often price goes through it, what happens after a
rejection that moves away and comes back, and whether the candle that touches the level (close, wick,
colour) tells which one it will be.

Made with `backtest/otepaths` (otepaths.py, analyze.py) on the back-adjusted MNQ 1m series
(1.73 million candles). All the tables are in the appendix; the sections before it pick the numbers
that answer the questions.

## Short answer

- **The levels by themselves do not reject more than chance.** At every level, on every leg size from
  1m arms to 4h swings, in every session and every year, the chance that a level holds (a new extreme
  before the next level down) is what a coin-flip walk gives from that distance: hold at x before y =
  (y - x) / y, in fractions of the leg. 0.5 holds 19% (walk: 19%), 0.62 holds 11-12% (12%), 0.705 holds
  10% (11%), 0.79 holds 19-20% (21%).
- **Nothing special happens at 0.5, 0.62, 0.705 or 0.79.** A scan of every depth from 0.30 to 0.95 shows
  the bounce rate changing smoothly with depth, with no bump at the OTE levels.
- **Candle cues are geometry, not information.** A touch candle that closes back above the level (or
  above the previous level) does reach the extreme much more often (35-50% against 8-14% for a close
  through), but exactly as often as a random walk starting from that close. The close tells where price
  is, not where it is going.
- **Rejected, moved away, came back:** of the 15m swings whose candle rejected 0.705, 58% moved away to
  0.5; 59% of those came back down to 0.79, and only 17% of those then held 0.79 to a new extreme (walk:
  21%). Of the rejections of 0.79, 61% went back to 0.5 and 52% of those then broke the origin. The
  path diagrams show every branch, with the probable (over 60%) and unlikely (under 25%) steps marked.
- **Retests are no better than first touches**, and at 0.79 slightly worse (17-18% against 19-20%).
- **After a deep touch and a bounce to 0.5, small legs come back deep more often than chance**: on 1m
  to 5m arms, from 0.5 back after touching 0.79 the extreme comes first only 37-45% of the time (walk:
  50%). The leg has become a range.

- **The HTF path does not change it**: LTF touches behave the same whatever the HTF leg is doing
  (with or against it, HTF at or past any level, HTF candle through or rejecting).
- **No setup built from the paths has an edge** before costs; after costs they all lose on the small
  timeframes. Adding an FVG / IFVG at the entry and RELs / REHs as targets brings them to break
  even, not to a profit; only NY AM stays positive, as in `backtest/oterel`.

What this means for trading OTE: an entry at a level x with the stop at y and the target at the
extreme wins about (y - x) / y of the time, which is exactly break even before costs (e.g. 0.79 entry,
stop at the origin, target the extreme: wins 1 in 5 at about 1:4). The edge has to come from
something else: the FVG / IFVG at the level, the liquidity targeted, the higher timeframe bias, the
session (see `backtest/oterel`, where only the NY AM 3m pocket held up).

## Method

**Legs.** Two families, as the indicators draw them:

- *Swings*: pivots 10 left / 3 right on the leg timeframe (FVGS+IFVG+OTE "Swing pivot left / right",
  OTEFibWick "bars left / right for swing"), on 5m, 15m, 1h and 4h candles (4h from 18:00 New York, as
  TradingView).
- *Arms*: pivots 3 / 3, the short-term legs of the OTEFibWick dynamic fibs, on 1m, 3m and 5m candles.

For every pivot high the origin is the lowest low since the last pivot low before it, and the high
must be the highest high from that origin (a clean leg); pivot lows give the mirrored down legs. Legs
smaller than 1.5 ATR(14) of their timeframe are left out.

| legs | n | median size (pts) | median size (ATR) | median length (candles) |
|---|---:|---:|---:|---:|
| 1m arms | 281368 | 18 | 2.8 | 5 |
| 3m arms | 90161 | 33 | 2.8 | 5 |
| 5m arms | 53065 | 44 | 2.8 | 5 |
| 5m swings | 35667 | 68 | 4.3 | 12 |
| 15m swings | 11407 | 135 | 4.5 | 12 |
| 1h swings | 2916 | 302 | 4.6 | 11 |
| 4h swings | 846 | 654 | 4.8 | 12 |

**Depth** of a price: 0 at the leg extreme, 1 at the origin. A level is *touched* when a wick reaches
it (no tolerance). The path is followed on the 1m candles from the candle after the extreme until a
**new extreme** (beyond 0), an **origin break** (beyond 1, wick) or a timeout (five times the leg
length, at least 20 leg candles; timeouts are 2-6% of legs and are left out of every rate). Inside a
1m candle: open, then the deeper end first if the candle closes deeper than it opened, else the
shallower end first.

**Fresh first touches only.** A pivot is known only once its right bars have closed. Counting
touches before that inflates the depth (the pivot itself guarantees no new extreme for three
candles): hold rates drop to 8-11%. So every rate here counts a level only when it is first touched
after the swing is confirmed and was not touched before.

**Hold** at a level = a new extreme before the next deeper level (0.62 for 0.5, ..., the origin for
0.79). **Baseline** = a driftless random walk: from depth x, the chance of reaching 0 before y is
(y - x) / y.

## How often each level holds

Hold % (n), fresh first touches:

| legs | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| 1m arms | 19 (39144) | 11 (57136) | 10 (67355) | 20 (71548) |
| 3m arms | 19 (12685) | 11 (18016) | 10 (21018) | 20 (22172) |
| 5m arms | 19 (7621) | 11 (10587) | 10 (12235) | 19 (12764) |
| 5m swings | 19 (8634) | 12 (9803) | 10 (9978) | 19 (9385) |
| 15m swings | 19 (2513) | 12 (2870) | 10 (2948) | 19 (2784) |
| 1h swings | 17 (577) | 12 (663) | 9 (680) | 19 (640) |
| 4h swings | 19 (236) | 12 (254) | 12 (253) | 20 (231) |
| random walk | 19 | 12 | 11 | 21 |

With one level of room (new extreme before price goes two levels deeper) it is the same story: 0.5
before 0.705: 28-29% (walk 29%); 0.62 before 0.79: 20-23% (22%); 0.705 before the origin: 27-30%
(30%).

The rates are the same for up and down legs, for every year 2022-2026 and for every session (within
2-3 points), with one weak exception: 15m swings touched 0.705 / 0.79 in the NY PM session (12:00-17:00)
held 6% / 13% (n 430 / 371) against 10% / 20% in the other sessions.

## Are the OTE levels special?

For every depth f from 0.30 to 0.95 (step 0.025), at its fresh first touch: how often price came back
0.05 shallower before going 0.05 deeper. If the OTE levels attracted buyers (up legs) or sellers, the
curves would bump up at the dashed lines.

![bounce vs push through by depth](OTE-paths-levelscan.png)

They do not: the curves fall slowly and smoothly with depth. Their level depends on the leg size,
not on the fib: on 1m arms 0.05 of the leg is about one point, less than a 1m candle, so the touch
candle usually carries on through; on the bigger legs price tends to come back a little after any
first touch (55-65%), at the OTE levels just as anywhere else.

## After the first touch: probable paths

What happens after the first touch of each level, 15m swings (other leg types in the appendix,
similar):

| first touch | n | % deeper | % back to 0.5, then deeper | % back to 0.5, then new ext | new ext once back at 0.5 |
|---|---:|---:|---:|---:|---:|
| 0.5 | 2513 | 81 | - | - | 19 |
| 0.62 | 2870 | 54 | 34 | 12 | 25 (walk 29) |
| 0.705 | 2948 | 71 | 19 | 10 | 34 (walk 37) |
| 0.79 | 2784 | 59 | 23 | 19 | 45 (walk 50) |

"deeper" = the next deeper level (the origin for 0.79) before any bounce back to 0.5.

Reading it: touch 0.705 and 71% of the time 0.79 comes next without price getting back to 0.5. Touch
0.79 and 59% of the time the origin breaks straight away; 41% of the time price bounces back to 0.5,
and from there it is close to a coin toss (45% new extreme, 55% back down through the origin).

On 1m-5m arms the last column is lower than the walk (0.79 row: 37-45% against 50%): after a deep
retracement the small leg turns into a range and price comes back down more often than chance.

### The chains asked about

The path diagrams in the next section answer this for every leg type, 1h and 4h swings included.
In short (15m swings, 1h and 4h within a few points):

- Touch 0.705 and the candle rejects it (40%): price moves away to 0.5 58% of the time (the move
  back to 0.5 inside the touch candle counts here), then comes back for 0.79 59% of the time, and 0.79
  then breaks 83% of the time (holds 17%).
- Touch 0.705 and the candle closes through it (60%): 90% of the time 0.79 comes next without a bounce
  to 0.5, and it then breaks 82% of the time.
- Touch 0.79 and the candle rejects it (50%): price gets back to 0.5 61% of the time, and from there it
  is a coin toss (48% new extreme, 52% origin).

### Retests

Price touched X, moved away to the previous level or beyond, and came back to X. Hold on the retest
(n) against the first touch:

| legs | 0.62 retest | 1st | 0.705 retest | 1st | 0.79 retest | 1st |
|---|---:|---:|---:|---:|---:|---:|
| 5m arms | 12 (5017) | 11 | 9 (7389) | 10 | 18 (10382) | 19 |
| 15m swings | 11 (1090) | 12 | 11 (1612) | 10 | 19 (2101) | 19 |
| 1h swings | 11 (236) | 12 | 7 (344) | 9 | 20 (415) | 19 |

A second test is neither stronger nor weaker than the first.

### Most common paths

Turning points from the swing extreme, 15m swings (the whole path, from the candle after the extreme):

| path | % |
|---|---:|
| new extreme before 0.5 | 35 |
| 0.5 > new ext | 9 |
| 0.62 > 0.5 > new ext | 3 |
| 0.79 > origin | 2 |
| 0.79 > 0.705 > 0.79 > origin | 1 |
| 0.62 > 0.5 > 0.62 > 0.5 > new ext | 1 |
| 0.705 > 0.62 > 0.79 > origin | 1 |

Paths spread out fast: past the first few, each is 1% or less. About a third of the swings (and a
sixth of the 3/3 arms) never reach 0.5.

## Path diagrams

From the fresh first touch of 0.62, 0.705 and 0.79, every branch with the % of the step before it
(timeouts left out). First split: the leg timeframe candle that touches the level **rejects** it
(closes back above it, up legs, without reaching the next level) or goes **through** (closes beyond
it, or reaches the next level). Then: price **moves away to 0.5** or goes **to the next level** first;
from 0.5, a **new extreme** or back **to the next level**; at the next level, it **holds** (new extreme
before the level after it, the origin for 0.79) or **breaks**. Each end shows its share of all the
touches and its count.

Thick red: a step over 60% (a probable path). Dashed blue: a step under 25% (an unlikely one). Dark
grey: other steps on a path that has one of those; light grey: paths with none. The path tables of
every tree are in the appendix.

### 1m arms

![1m arms, 0.62](OTE-paths-tree-1_3_3-0.62.png)

![1m arms, 0.705](OTE-paths-tree-1_3_3-0.705.png)

![1m arms, 0.79](OTE-paths-tree-1_3_3-0.79.png)

### 5m arms

![5m arms, 0.62](OTE-paths-tree-5_3_3-0.62.png)

![5m arms, 0.705](OTE-paths-tree-5_3_3-0.705.png)

![5m arms, 0.79](OTE-paths-tree-5_3_3-0.79.png)

### 15m swings

![15m swings, 0.62](OTE-paths-tree-15_10_3-0.62.png)

![15m swings, 0.705](OTE-paths-tree-15_10_3-0.705.png)

![15m swings, 0.79](OTE-paths-tree-15_10_3-0.79.png)

### 1h swings

![1h swings, 0.62](OTE-paths-tree-60_10_3-0.62.png)

![1h swings, 0.705](OTE-paths-tree-60_10_3-0.705.png)

![1h swings, 0.79](OTE-paths-tree-60_10_3-0.79.png)

### 4h swings

![4h swings, 0.62](OTE-paths-tree-240_10_3-0.62.png)

![4h swings, 0.705](OTE-paths-tree-240_10_3-0.705.png)

![4h swings, 0.79](OTE-paths-tree-240_10_3-0.79.png)

## HTF context: does the HTF path change the LTF path?

Each fresh LTF level touch is tagged with the live HTF leg at that minute (the most recently confirmed
HTF swing whose path has not ended) and that leg's last closed HTF candle:

- **with / against**: the LTF leg points the same way as the HTF leg (an LTF new extreme heads for
  the HTF extreme) or the other way (an LTF new extreme takes the HTF retracement deeper).
- **HTF state**: the deepest HTF level touched so far and whether the last HTF candle closed through
  it (the HTF probable path: the next level, deeper) or back above it (rejecting it).
- **HTF path backs it / opposes it**: an HTF "through" backs the LTF legs against the HTF leg
  (their new extreme is the HTF going deeper) and opposes the ones with it; an HTF rejection, or no
  HTF level yet, backs the LTF legs with the HTF leg.

LTF hold rate (new LTF extreme before the next LTF level) against the LTF rate over all touches at the
same level (expected), with z = difference / standard error:

| LTF / HTF | n backs | hold | exp | diff | z | n opposes | hold | exp | diff | z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1m arms / 15m swings | 90778 | 15 | 15 | +0.1 | +0.8 | 89650 | 15 | 15 | -0.1 | -0.9 |
| 5m arms / 1h swings | 15875 | 15 | 15 | +0.5 | +1.9 | 16275 | 14 | 15 | -0.5 | -1.7 |
| 15m swings / 1h swings | 4074 | 15 | 15 | +0.7 | +1.4 | 5350 | 14 | 15 | -0.5 | -1.0 |
| 15m swings / 4h swings | 4066 | 14 | 15 | -0.2 | -0.4 | 4346 | 14 | 15 | -0.2 | -0.3 |
| 1h swings / 4h swings | 1005 | 14 | 14 | +0.2 | +0.2 | 1193 | 14 | 14 | +0.2 | +0.2 |


**The HTF path does not change the LTF odds**: the differences are under one point with |z| < 2 for
every pair, and no HTF state in the detailed tables (appendix) moves the LTF hold rate beyond its
noise. The graphs show LTF hold minus expected for each HTF state, with two standard errors; the
trees after them are the LTF 0.705 path trees split by whether the HTF path backs or opposes the LTF
move: they look the same.

![LTF 1m arms by 15m swings state](OTE-paths-htf-1_3_3-15_10_3.png)

![LTF 5m arms by 1h swings state](OTE-paths-htf-5_3_3-60_10_3.png)

![LTF 15m swings by 1h swings state](OTE-paths-htf-15_10_3-60_10_3.png)

![LTF 15m swings by 4h swings state](OTE-paths-htf-15_10_3-240_10_3.png)

![LTF 1h swings by 4h swings state](OTE-paths-htf-60_10_3-240_10_3.png)

### LTF 0.705 trees by HTF path (1m arms in 15m swings, 15m swings in 1h and 4h swings)

![LTF 1m arms 0.705, HTF path backs it](OTE-paths-htf-1_3_3-15_10_3-backs.png)

![LTF 1m arms 0.705, HTF path opposes it](OTE-paths-htf-1_3_3-15_10_3-opposes.png)

![LTF 15m swings 0.705, HTF path backs it](OTE-paths-htf-15_10_3-60_10_3-backs.png)

![LTF 15m swings 0.705, HTF path opposes it](OTE-paths-htf-15_10_3-60_10_3-opposes.png)

![LTF 15m swings 0.705, HTF path backs it](OTE-paths-htf-15_10_3-240_10_3-backs.png)

![LTF 15m swings 0.705, HTF path opposes it](OTE-paths-htf-15_10_3-240_10_3-opposes.png)

## A setup from the paths?

The probable paths suggest three trades. Each was backtested on the fresh first touches, one trade
per leg, exits at the level prices (a 1m candle that hits both: path order as in Method), 1 point
cost per trade, with and without the HTF filter (only when the HTF path backs the trade):

- **through**: the leg candle that first touches 0.705 closes beyond it without reaching 0.79: enter
  deeper (short in an up leg) at its close, target 0.79 (or the origin), stop 0.62 or 0.5. The tree's
  "through > to 0.79, 88-90%" path.
- **back79**: 0.705 rejected, price moved away to 0.5: enter deeper at 0.5, target 0.79, stop at a new
  extreme (or 0.25). The "rejects > to 0.5 > to 0.79" path (about 60%).
- **rej79**: the candle that first touches 0.79 closes back above 0.705: enter with the leg at its
  close, target the extreme, stop at the origin.

Gross R per trade (before costs) for each setup and leg type:

| legs | thr 79/62 | thr 79/50 | thr O/50 | b79 /0 | b79 /25 | rej79 |
|---|---:|---:|---:|---:|---:|---:|
| 1m arms | -0.165 | -0.087 | -0.046 | -0.009 | -0.023 | -0.023 |
| 3m arms | -0.049 | -0.010 | -0.039 | +0.036 | +0.036 | -0.012 |
| 5m arms | -0.083 | -0.011 | -0.029 | +0.007 | +0.008 | -0.013 |
| 5m swings | -0.058 | -0.006 | -0.028 | +0.018 | +0.041 | -0.053 |
| 15m swings | -0.021 | +0.015 | -0.016 | +0.004 | -0.025 | -0.073 |
| 1h swings | +0.057 | +0.026 | +0.089 | +0.065 | +0.008 | +0.029 |


**No setup has an edge.** Gross results are within a few hundredths of R of zero, as the walk
predicts: the probable paths are probable because their targets are close and their stops far
(e.g. "through > 0.79" wins 70-80% with a 0.5 stop but risks three times what it makes). After a 1
point cost every small-timeframe version loses, the 1m arms badly (the cost is a large part of a
3-6 point risk).

The closest to a candidate is **back79 with the HTF filter** on 3m-15m: positive in points (PF
1.13-1.23) but not in R (the points come from a few big legs), and the best cell by year and session
(15m swings) is up in 2022-2025 and down in 2026, positive only in NY PM, chosen after looking. Not
a setup to trade on the levels alone; at most a hypothesis to test together with an FVG / IFVG at
the level and a liquidity target (see `backtest/oterel`, whose NY AM 3m pocket is the only edge found
so far).

All the setup tables (every leg type, with and without the HTF filter, by year and session) are in
the appendix.

### With an FVG at the level and a liquidity target

The back-to-0.79 trade again (0.705 rejected, sell the move back to 0.5 in an up leg, mirrored for
down legs), now with the confluences of `backtest/oterel` (`backtest/otepaths/setup2.py`):

- **+FVG**: a live bearish FVG, or a bullish FVG inverted by a close below it (an IFVG-), on the leg
  timeframe, overlapping the 0.38-0.62 band around the entry, at least 1 point tall.
- **+REL**: target the nearest relative equal lows below the entry (two 3/3 pivot lows within
  0.10 ATR, unswept, formed in the last 24 hours: the ICTlevels rule) instead of 0.79.
- Stop one tick past a new extreme, or one tick past the FVG's far edge (tight).

**base: target 0.79, stop new extreme**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 5820 | 63 | -0.80 | -0.102 | 0.89 | 14.1 | 0.6 |
| 1m arms, HTF backs | 2316 | 64 | -0.70 | -0.106 | 0.89 | 13.0 | 0.6 |
| 3m arms | 2790 | 66 | +0.98 | -0.020 | 1.09 | 22.9 | 0.6 |
| 3m arms, HTF backs | 1028 | 66 | +1.67 | -0.023 | 1.18 | 21.2 | 0.6 |
| 5m arms | 1779 | 64 | +0.34 | -0.038 | 1.02 | 28.5 | 0.6 |
| 5m arms, HTF backs | 665 | 65 | +1.60 | -0.029 | 1.13 | 27.6 | 0.6 |
| 5m swings | 1696 | 65 | +0.60 | -0.018 | 1.03 | 35.9 | 0.6 |
| 5m swings, HTF backs | 668 | 66 | +3.07 | -0.004 | 1.20 | 34.7 | 0.6 |
| 15m swings | 474 | 64 | +1.40 | -0.016 | 1.04 | 71.1 | 0.6 |
| 15m swings, HTF backs | 204 | 64 | +6.01 | -0.008 | 1.23 | 60.9 | 0.6 |

**+FVG: target 0.79, stop new extreme**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 4591 | 64 | -0.68 | -0.083 | 0.91 | 15.5 | 0.6 |
| 1m arms, HTF backs | 1820 | 64 | -0.52 | -0.085 | 0.92 | 14.4 | 0.6 |
| 3m arms | 2158 | 67 | +1.42 | -0.005 | 1.13 | 25.1 | 0.6 |
| 3m arms, HTF backs | 804 | 67 | +2.14 | -0.002 | 1.21 | 23.0 | 0.6 |
| 5m arms | 1375 | 66 | +1.23 | -0.004 | 1.09 | 31.6 | 0.6 |
| 5m arms, HTF backs | 509 | 67 | +2.35 | +0.006 | 1.18 | 30.2 | 0.6 |
| 5m swings | 1415 | 65 | +0.50 | -0.007 | 1.03 | 38.4 | 0.6 |
| 5m swings, HTF backs | 556 | 66 | +2.86 | +0.001 | 1.18 | 36.4 | 0.6 |
| 15m swings | 419 | 63 | +0.52 | -0.016 | 1.02 | 74.0 | 0.6 |
| 15m swings, HTF backs | 174 | 64 | +5.33 | -0.005 | 1.19 | 63.9 | 0.6 |

**+FVG +REL: target REL, stop new extreme**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 1774 | 22 | -1.70 | -0.133 | 0.90 | 15.8 | 4.3 |
| 1m arms, HTF backs | 656 | 23 | -3.34 | -0.304 | 0.78 | 15.6 | 3.5 |
| 3m arms | 569 | 28 | +1.21 | -0.000 | 1.05 | 24.7 | 2.9 |
| 3m arms, HTF backs | 226 | 32 | +6.97 | +0.094 | 1.34 | 23.7 | 2.2 |
| 5m arms | 321 | 29 | -3.49 | -0.150 | 0.86 | 29.9 | 2.9 |
| 5m arms, HTF backs | 118 | 34 | -1.93 | -0.092 | 0.92 | 30.4 | 2.2 |
| 5m swings | 321 | 35 | -1.58 | -0.115 | 0.95 | 35.2 | 1.6 |
| 5m swings, HTF backs | 111 | 35 | -9.07 | -0.205 | 0.72 | 35.2 | 1.4 |
| 15m swings | 53 | 45 | -2.90 | -0.056 | 0.93 | 56.5 | 1.0 |
| 15m swings, HTF backs | 16 | 50 | -0.46 | -0.033 | 0.99 | 87.1 | 1.0 |

**The FVG helps a little, the liquidity target does not, and neither makes an edge.** With the FVG,
R per trade moves from about -0.03 to about 0 after costs on 3m-15m (PF 1.02-1.13, 1.18-1.21 with the
HTF filter), still break even in R. Targeting the RELs gives bigger RR (2-4) and lower win rates,
and is no better (-0.15 to 0 R). Stops past the FVG lose on every timeframe (8-34% wins at 2-20 RR
do not pay). By session, NY AM is the only one positive on most leg types (+FVG +REL: 3m arms 111
trades, +14 points a trade, PF 1.55), the same pocket `backtest/oterel` found; it was picked after
looking and is the hypothesis worth a forward test, not a result. All the variants and the session
and year tables are in the appendix.

## Candle cues

The leg timeframe candle that first touches the level, when it does not also reach the next level.
Hold % from its close, against the random-walk baseline from the same close (n), 15m swings:

| cue | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| all | 25 / 25 (1868) | 19 / 20 (1658) | 17 / 18 (1641) | 23 / 25 (2222) |
| closes back beyond the previous level | 52 / 51 (233) | 43 / 41 (282) | 31 / 34 (468) | 37 / 41 (587) |
| closes back beyond the level only | 26 / 26 (930) | 17 / 19 (933) | 14 / 15 (724) | 22 / 25 (788) |
| closes through the level | 14 / 14 (705) | 9 / 8 (443) | 7 / 7 (449) | 13 / 15 (847) |
| rejection wick > 2/3 of the range | 45 / 42 (352) | 36 / 35 (333) | 30 / 35 (325) | 39 / 42 (379) |
| rejection wick < 1/3 of the range | 16 / 17 (1043) | 12 / 12 (890) | 12 / 11 (885) | 16 / 19 (1260) |

Every cue lands on its baseline, on every leg type (appendix): long wicks and closes back up look
strong because they leave price closer to the extreme, and that is all they say. Candle colour adds
nothing either. If anything, deep cues (0.79) come out 2-4 points *below* the baseline.

## Caveats

- Back-adjusted continuous MNQ: prices differ from the charts of the time; distances and ratios are
  right.
- Touches are by wick with no tolerance, and the origin breaks on a wick; OTEFibWick fails a leg on a
  close beyond the origin. With a close rule 0.79 would "hold" a little more often, still at the walk's
  odds measured from the close.
- Inside a 1m candle the order of high and low is assumed from the candle's direction (see Method).
- This is the levels alone. FVGs / IFVGs at the level, liquidity, higher timeframe bias and session
  are not in it: that is where an edge has to come from.

## Appendix: all tables

The full output of analyze.py.

### Legs

| legs | n | median size (pts) | median size (ATR) | median length (candles) |
|---|---:|---:|---:|---:|
| 1m arms | 281368 | 18 | 2.8 | 5 |
| 3m arms | 90161 | 33 | 2.8 | 5 |
| 5m arms | 53065 | 44 | 2.8 | 5 |
| 5m swings | 35667 | 68 | 4.3 | 12 |
| 15m swings | 11407 | 135 | 4.5 | 12 |
| 1h swings | 2916 | 302 | 4.6 | 11 |
| 4h swings | 846 | 654 | 4.8 | 12 |

### Hold rate at each level

Hold = a new extreme before price reaches the next deeper level (for 0.79: before the origin breaks). Measured % (n), and the random-walk baseline (y - x) / y.

| legs | 0.5 (before 0.62) | 0.62 (before 0.705) | 0.705 (before 0.79) | 0.79 (before origin) |
|---|---:|---:|---:|---:|
| 1m arms | 19 (39144) | 11 (57136) | 10 (67355) | 20 (71548) |
| 3m arms | 19 (12685) | 11 (18016) | 10 (21018) | 20 (22172) |
| 5m arms | 19 (7621) | 11 (10587) | 10 (12235) | 19 (12764) |
| 5m swings | 19 (8634) | 12 (9803) | 10 (9978) | 19 (9385) |
| 15m swings | 19 (2513) | 12 (2870) | 10 (2948) | 19 (2784) |
| 1h swings | 17 (577) | 12 (663) | 9 (680) | 19 (640) |
| 4h swings | 19 (236) | 12 (254) | 12 (253) | 20 (231) |
| random walk | 19 | 12 | 11 | 21 |

Same question with one level of room: new extreme before price goes TWO levels deeper (0.5 before 0.705, 0.62 before 0.79, 0.705 before the origin).

| legs | 0.5 (before 0.705) | 0.62 (before 0.79) | 0.705 (before origin) |
|---|---:|---:|---:|
| 1m arms | 28 (38413) | 20 (55862) | 28 (62285) |
| 3m arms | 28 (12422) | 20 (17522) | 28 (19243) |
| 5m arms | 29 (7425) | 21 (10247) | 28 (11115) |
| 5m swings | 29 (8453) | 21 (9551) | 28 (9143) |
| 15m swings | 29 (2455) | 21 (2786) | 27 (2694) |
| 1h swings | 28 (567) | 21 (645) | 27 (621) |
| 4h swings | 29 (234) | 23 (253) | 30 (243) |
| random walk | 29 | 22 | 30 |

### After the first touch of a level

Partition of what happens next (%): "deeper" = next deeper level (origin for 0.79) before any bounce to 0.5; "0.5 then deeper" = price moved away back to 0.5, then came back and went deeper; "0.5 then ext" = moved away to 0.5 and went on to a new extreme; for 0.5 itself: deeper or new extreme.

**1m arms**

| first touch | n | % deeper | % 0.5 then deeper | % 0.5 then ext | ext once back at 0.5 |
|---|---:|---:|---:|---:|---:|
| 0.5 | 39144 | 81 | - | - | 19 |
| 0.62 | 57136 | 51 | 38 | 11 | 23 (28250) |
| 0.705 | 67355 | 61 | 29 | 10 | 26 (26039) |
| 0.79 | 71548 | 47 | 33 | 20 | 37 (37850) |

**3m arms**

| first touch | n | % deeper | % 0.5 then deeper | % 0.5 then ext | ext once back at 0.5 |
|---|---:|---:|---:|---:|---:|
| 0.5 | 12685 | 81 | - | - | 19 |
| 0.62 | 18016 | 44 | 44 | 11 | 20 (9998) |
| 0.705 | 21018 | 62 | 28 | 10 | 26 (7888) |
| 0.79 | 22172 | 54 | 26 | 20 | 43 (10131) |

**5m arms**

| first touch | n | % deeper | % 0.5 then deeper | % 0.5 then ext | ext once back at 0.5 |
|---|---:|---:|---:|---:|---:|
| 0.5 | 7621 | 81 | - | - | 19 |
| 0.62 | 10587 | 47 | 42 | 11 | 21 (5662) |
| 0.705 | 12235 | 66 | 24 | 10 | 29 (4207) |
| 0.79 | 12764 | 57 | 23 | 19 | 45 (5431) |

**5m swings**

| first touch | n | % deeper | % 0.5 then deeper | % 0.5 then ext | ext once back at 0.5 |
|---|---:|---:|---:|---:|---:|
| 0.5 | 8634 | 81 | - | - | 19 |
| 0.62 | 9803 | 48 | 41 | 12 | 23 (5139) |
| 0.705 | 9978 | 68 | 22 | 10 | 31 (3194) |
| 0.79 | 9385 | 58 | 22 | 19 | 46 (3896) |

**15m swings**

| first touch | n | % deeper | % 0.5 then deeper | % 0.5 then ext | ext once back at 0.5 |
|---|---:|---:|---:|---:|---:|
| 0.5 | 2513 | 81 | - | - | 19 |
| 0.62 | 2870 | 54 | 34 | 12 | 25 (1307) |
| 0.705 | 2948 | 71 | 19 | 10 | 34 (848) |
| 0.79 | 2784 | 59 | 23 | 19 | 45 (1143) |

**1h swings**

| first touch | n | % deeper | % 0.5 then deeper | % 0.5 then ext | ext once back at 0.5 |
|---|---:|---:|---:|---:|---:|
| 0.5 | 577 | 83 | - | - | 17 |
| 0.62 | 663 | 56 | 32 | 12 | 28 (291) |
| 0.705 | 680 | 71 | 20 | 9 | 30 (197) |
| 0.79 | 640 | 63 | 18 | 19 | 51 (236) |

**4h swings**

| first touch | n | % deeper | % 0.5 then deeper | % 0.5 then ext | ext once back at 0.5 |
|---|---:|---:|---:|---:|---:|
| 0.5 | 236 | 81 | - | - | 19 |
| 0.62 | 254 | 58 | 30 | 12 | 29 (107) |
| 0.705 | 253 | 70 | 18 | 12 | 40 (75) |
| 0.79 | 231 | 61 | 18 | 20 | 53 (89) |

Random walk from 0.5, last column: new extreme before 0.705 = 29% (0.62 row), before 0.79 = 37% (0.705 row), before the origin = 50% (0.79 row).

### Retests

Price touched level X, moved away to the previous level or beyond, and came back to X. Hold on the retest = new extreme before the next deeper level, % (n); "1st" = hold rate at the first touch.

| legs | 0.5 retest | 1st | 0.62 retest | 1st | 0.705 retest | 1st | 0.79 retest | 1st |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | - (0) | 19 | 11 (23985) | 11 | 9 (28364) | 10 | 17 (49676) | 20 |
| 3m arms | - (0) | 19 | 11 (8889) | 11 | 9 (12228) | 10 | 18 (17871) | 20 |
| 5m arms | - (0) | 19 | 12 (5017) | 11 | 9 (7389) | 10 | 18 (10382) | 19 |
| 5m swings | - (0) | 19 | 13 (4506) | 12 | 10 (6004) | 10 | 18 (7509) | 19 |
| 15m swings | - (0) | 19 | 11 (1090) | 12 | 11 (1612) | 10 | 19 (2101) | 19 |
| 1h swings | - (0) | 17 | 11 (236) | 12 | 7 (344) | 9 | 20 (415) | 19 |
| 4h swings | - (0) | 19 | 11 (84) | 12 | 13 (99) | 12 | 22 (143) | 20 |

### Chains

The first version of the chains: moves counted only after the touch candle closes (the path
diagrams also count a move back to 0.5 inside that candle, so their numbers are a little higher).

A: price touches X and the leg candle closes back (rejects). B: of those, price moves away to 0.5 (a level shallower for X = 0.62: 0.5). C: of those, price comes back to the next deeper level. D: of those, that deeper level holds (new extreme before the next one / the origin). n at each step.

| legs | chain | A reject | B to 0.5 | C back deeper | D holds |
|---|---:|---:|---:|---:|---:|
| 1m arms | 0.62 > 0.5 > 0.705 | 22560 | 8772 (39%) | 6518 (74%) | 591 (9%) |
| 1m arms | 0.705 > 0.5 > 0.79 | 25502 | 12329 (48%) | 8098 (66%) | 1444 (18%) |
| 1m arms | 0.79 > 0.5 > origin | 34383 | 19408 (56%) | 10051 (52%) | - |
| 3m arms | 0.62 > 0.5 > 0.705 | 7241 | 3449 (48%) | 2612 (76%) | 218 (8%) |
| 3m arms | 0.705 > 0.5 > 0.79 | 8396 | 4313 (51%) | 2897 (67%) | 448 (15%) |
| 3m arms | 0.79 > 0.5 > origin | 10983 | 6201 (56%) | 3239 (52%) | - |
| 5m arms | 0.62 > 0.5 > 0.705 | 4284 | 2008 (47%) | 1481 (74%) | 123 (8%) |
| 5m arms | 0.705 > 0.5 > 0.79 | 4839 | 2426 (50%) | 1597 (66%) | 256 (16%) |
| 5m arms | 0.79 > 0.5 > origin | 6205 | 3462 (56%) | 1768 (51%) | - |
| 5m swings | 0.62 > 0.5 > 0.705 | 4342 | 2163 (50%) | 1565 (72%) | 139 (9%) |
| 5m swings | 0.705 > 0.5 > 0.79 | 4278 | 2062 (48%) | 1361 (66%) | 225 (17%) |
| 5m swings | 0.79 > 0.5 > origin | 4768 | 2569 (54%) | 1317 (51%) | - |
| 15m swings | 0.62 > 0.5 > 0.705 | 1215 | 587 (48%) | 437 (74%) | 49 (11%) |
| 15m swings | 0.705 > 0.5 > 0.79 | 1192 | 531 (45%) | 342 (64%) | 45 (13%) |
| 15m swings | 0.79 > 0.5 > origin | 1375 | 745 (54%) | 399 (54%) | - |
| 1h swings | 0.62 > 0.5 > 0.705 | 258 | 115 (45%) | 77 (67%) | 12 (16%) |
| 1h swings | 0.705 > 0.5 > 0.79 | 261 | 114 (44%) | 76 (67%) | 8 (11%) |
| 1h swings | 0.79 > 0.5 > origin | 295 | 150 (51%) | 71 (47%) | - |
| 4h swings | 0.62 > 0.5 > 0.705 | 111 | 47 (42%) | 35 (74%) | 2 (6%) |
| 4h swings | 0.705 > 0.5 > 0.79 | 79 | 45 (57%) | 30 (67%) | 2 (7%) |
| 4h swings | 0.79 > 0.5 > origin | 100 | 47 (47%) | 18 (38%) | - |

### Most common paths

Turning points in levels from the swing extreme (a > b: price went from a to b), ending in a new extreme, an origin break or a timeout. "new ext" alone: a new extreme before 0.5. Whole path, from the candle after the extreme (descriptive, not tradable as is).

**5m arms** (53065 legs)

| path | n | % |
|---|---:|---:|
| new ext | 8981 | 17 |
| 0.5 > new ext | 4554 | 9 |
| 0.62 > 0.5 > new ext | 1300 | 2 |
| 0.79 > origin | 994 | 2 |
| 0.62 > 0.5 > 0.62 > 0.5 > new ext | 852 | 2 |
| 0.79 > 0.5 > 0.79 > origin | 573 | 1 |
| 0.79 > 0.62 > 0.79 > origin | 473 | 1 |
| 0.62 > 0.5 > 0.79 > 0.62 > 0.79 > origin | 462 | 1 |
| 0.62 > 0.5 > 0.62 > 0.5 > 0.62 > 0.5 > new ext | 461 | 1 |
| 0.62 > 0.5 > 0.79 > origin | 404 | 1 |
| 0.705 > 0.62 > 0.79 > 0.705 > 0.79 > origin | 395 | 1 |
| 0.79 > 0.705 > 0.79 > origin | 356 | 1 |

**15m swings** (11407 legs)

| path | n | % |
|---|---:|---:|
| new ext | 4018 | 35 |
| 0.5 > new ext | 990 | 9 |
| 0.62 > 0.5 > new ext | 327 | 3 |
| 0.79 > origin | 255 | 2 |
| 0.79 > 0.705 > 0.79 > origin | 154 | 1 |
| 0.62 > 0.5 > 0.62 > 0.5 > new ext | 145 | 1 |
| 0.705 > 0.62 > 0.79 > origin | 104 | 1 |
| 0.705 > 0.62 > 0.79 > 0.705 > 0.79 > origin | 96 | 1 |
| 0.5 > timeout | 96 | 1 |
| timeout | 84 | 1 |
| 0.62 > 0.5 > 0.79 > origin | 76 | 1 |
| 0.705 > 0.5 > new ext | 73 | 1 |

**1h swings** (2916 legs)

| path | n | % |
|---|---:|---:|
| new ext | 1059 | 36 |
| 0.5 > new ext | 209 | 7 |
| 0.79 > origin | 102 | 3 |
| 0.62 > 0.5 > new ext | 85 | 3 |
| 0.705 > 0.62 > 0.79 > origin | 54 | 2 |
| 0.79 > 0.705 > 0.79 > origin | 52 | 2 |
| 0.62 > 0.5 > 0.62 > 0.5 > new ext | 31 | 1 |
| 0.62 > 0.5 > 0.79 > origin | 26 | 1 |
| 0.705 > 0.5 > new ext | 20 | 1 |
| 0.705 > 0.62 > 0.79 > 0.705 > 0.79 > origin | 18 | 1 |
| 0.79 > 0.705 > 0.79 > 0.705 > 0.79 > origin | 16 | 1 |
| 0.62 > 0.5 > 0.79 > 0.705 > 0.79 > origin | 16 | 1 |

### Candle cues at the first touch

The leg timeframe candle that first touches X; candles that also reach the next deeper level are left out. Hold = new extreme before the next deeper level, from the candle close. Each cell: measured % / random-walk baseline from the close (n). "close back far": closes shallower than the previous level (0.382 for 0.5); "close back": shallower than X only; "through": closes beyond X. "with leg": the body points the leg way (green in an up leg). "wick": rejection wick (close to deepest point) / range.

**1m arms**: hold % / baseline % (n)

| cue | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| all | 26 / 27 (27568) | 21 / 22 (30246) | 20 / 20 (33599) | 25 / 26 (55118) |
| close back far | 50 / 51 (4733) | 41 / 43 (6609) | 34 / 35 (11832) | 39 / 41 (17056) |
| close back | 27 / 27 (13164) | 18 / 19 (15951) | 14 / 16 (13670) | 23 / 25 (17327) |
| through | 13 / 14 (9671) | 8 / 8 (7686) | 8 / 7 (8097) | 14 / 15 (20735) |
| close back far, with leg | 53 / 54 (3134) | 45 / 46 (4093) | 39 / 41 (5549) | 45 / 46 (7695) |
| close back far, against | 45 / 46 (1599) | 35 / 37 (2516) | 29 / 29 (6283) | 34 / 36 (9361) |
| close back, with leg | 33 / 32 (1427) | 23 / 24 (1469) | 20 / 18 (682) | 24 / 27 (689) |
| close back, against | 26 / 27 (11737) | 17 / 19 (14482) | 14 / 15 (12988) | 23 / 25 (16638) |
| wick >2/3 | 46 / 46 (5522) | 38 / 40 (6359) | 37 / 38 (6994) | 42 / 44 (10224) |
| wick 1/3-2/3 | 30 / 30 (7605) | 23 / 24 (8485) | 22 / 23 (9505) | 27 / 29 (14936) |
| wick <1/3 | 17 / 18 (14441) | 12 / 13 (15402) | 11 / 12 (17100) | 17 / 18 (29958) |

**3m arms**: hold % / baseline % (n)

| cue | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| all | 25 / 26 (9024) | 20 / 21 (9716) | 19 / 20 (10881) | 24 / 26 (17422) |
| close back far | 50 / 51 (1498) | 40 / 42 (2078) | 32 / 34 (3833) | 39 / 41 (5378) |
| close back | 26 / 27 (4420) | 17 / 19 (5163) | 14 / 16 (4563) | 22 / 25 (5605) |
| through | 12 / 14 (3106) | 8 / 8 (2475) | 7 / 7 (2485) | 14 / 15 (6439) |
| close back far, with leg | 53 / 54 (1007) | 42 / 45 (1277) | 38 / 40 (1792) | 45 / 46 (2451) |
| close back far, against | 45 / 46 (491) | 37 / 37 (801) | 27 / 29 (2041) | 35 / 36 (2927) |
| close back, with leg | 30 / 32 (495) | 20 / 24 (533) | 16 / 18 (239) | 24 / 27 (231) |
| close back, against | 26 / 26 (3925) | 17 / 19 (4630) | 13 / 15 (4324) | 22 / 25 (5374) |
| wick >2/3 | 44 / 46 (1759) | 37 / 39 (1995) | 34 / 38 (2178) | 42 / 44 (3096) |
| wick 1/3-2/3 | 30 / 30 (2506) | 23 / 24 (2698) | 21 / 23 (3157) | 27 / 30 (4717) |
| wick <1/3 | 16 / 18 (4759) | 11 / 13 (5023) | 11 / 12 (5546) | 17 / 19 (9609) |

**5m arms**: hold % / baseline % (n)

| cue | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| all | 26 / 26 (5448) | 20 / 21 (5764) | 19 / 20 (6332) | 24 / 26 (9994) |
| close back far | 49 / 51 (869) | 41 / 42 (1217) | 33 / 34 (2187) | 39 / 41 (3007) |
| close back | 27 / 27 (2701) | 18 / 19 (3067) | 14 / 16 (2652) | 23 / 25 (3198) |
| through | 14 / 14 (1878) | 8 / 8 (1480) | 5 / 7 (1493) | 13 / 15 (3789) |
| close back far, with leg | 51 / 53 (583) | 43 / 46 (761) | 42 / 40 (1025) | 42 / 46 (1349) |
| close back far, against | 45 / 46 (286) | 37 / 36 (456) | 26 / 29 (1162) | 37 / 36 (1658) |
| close back, with leg | 32 / 32 (320) | 24 / 24 (329) | 15 / 18 (124) | 22 / 27 (137) |
| close back, against | 26 / 26 (2381) | 17 / 19 (2738) | 14 / 15 (2528) | 23 / 25 (3061) |
| wick >2/3 | 42 / 45 (1009) | 36 / 40 (1169) | 35 / 38 (1210) | 40 / 44 (1714) |
| wick 1/3-2/3 | 30 / 30 (1495) | 23 / 24 (1566) | 23 / 23 (1795) | 28 / 30 (2662) |
| wick <1/3 | 19 / 18 (2944) | 12 / 13 (3029) | 10 / 12 (3327) | 18 / 19 (5618) |

**5m swings**: hold % / baseline % (n)

| cue | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| all | 24 / 25 (6674) | 19 / 19 (6104) | 16 / 18 (5869) | 22 / 25 (7866) |
| close back far | 49 / 50 (800) | 40 / 41 (922) | 31 / 32 (1570) | 35 / 39 (1963) |
| close back | 26 / 26 (3413) | 18 / 19 (3420) | 14 / 15 (2708) | 23 / 25 (2805) |
| through | 14 / 14 (2461) | 9 / 9 (1762) | 6 / 8 (1591) | 14 / 16 (3098) |
| close back far, with leg | 50 / 52 (561) | 42 / 43 (597) | 36 / 36 (796) | 37 / 42 (912) |
| close back far, against | 47 / 45 (239) | 38 / 36 (325) | 27 / 28 (774) | 34 / 35 (1051) |
| close back, with leg | 30 / 31 (455) | 22 / 23 (448) | 15 / 18 (200) | 25 / 27 (180) |
| close back, against | 25 / 26 (2958) | 17 / 18 (2972) | 14 / 15 (2508) | 23 / 25 (2625) |
| wick >2/3 | 40 / 42 (1179) | 34 / 35 (1139) | 29 / 32 (1115) | 34 / 39 (1291) |
| wick 1/3-2/3 | 26 / 28 (1819) | 21 / 22 (1610) | 20 / 21 (1559) | 26 / 28 (2066) |
| wick <1/3 | 18 / 17 (3676) | 13 / 12 (3355) | 10 / 11 (3195) | 17 / 19 (4509) |

**15m swings**: hold % / baseline % (n)

| cue | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| all | 25 / 25 (1868) | 19 / 20 (1658) | 17 / 18 (1641) | 23 / 25 (2222) |
| close back far | 52 / 51 (233) | 43 / 41 (282) | 31 / 34 (468) | 37 / 41 (587) |
| close back | 26 / 26 (930) | 17 / 19 (933) | 14 / 15 (724) | 22 / 25 (788) |
| through | 14 / 14 (705) | 9 / 8 (443) | 7 / 7 (449) | 13 / 15 (847) |
| close back far, with leg | 50 / 53 (161) | 45 / 44 (173) | 34 / 38 (255) | 42 / 46 (294) |
| close back far, against | 56 / 45 (72) | 40 / 37 (109) | 28 / 29 (213) | 32 / 36 (293) |
| close back, with leg | 37 / 31 (133) | 22 / 23 (127) | 11 / 18 (63) | 34 / 27 (41) |
| close back, against | 24 / 26 (797) | 16 / 18 (806) | 14 / 15 (661) | 21 / 25 (747) |
| wick >2/3 | 45 / 42 (352) | 36 / 35 (333) | 30 / 35 (325) | 39 / 42 (379) |
| wick 1/3-2/3 | 28 / 29 (473) | 21 / 23 (435) | 19 / 21 (431) | 25 / 29 (583) |
| wick <1/3 | 16 / 17 (1043) | 12 / 12 (890) | 12 / 11 (885) | 16 / 19 (1260) |

**1h swings**: hold % / baseline % (n)

| cue | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| all | 22 / 25 (409) | 21 / 20 (367) | 15 / 18 (381) | 23 / 25 (498) |
| close back far | 50 / 53 (48) | 46 / 40 (76) | 31 / 34 (105) | 40 / 42 (117) |
| close back | 22 / 27 (205) | 19 / 19 (182) | 12 / 15 (156) | 25 / 25 (178) |
| through | 13 / 14 (156) | 6 / 8 (109) | 3 / 8 (120) | 11 / 15 (203) |
| close back far, with leg | 50 / 55 (38) | 50 / 42 (38) | 33 / 38 (55) | 45 / 48 (51) |
| close back far, against | - (10) | 42 / 39 (38) | 30 / 30 (50) | 36 / 37 (66) |
| close back, with leg | 36 / 30 (42) | 21 / 22 (29) | - (17) | 33 / 27 (21) |
| close back, against | 19 / 26 (163) | 19 / 18 (153) | 11 / 15 (139) | 24 / 24 (157) |
| wick >2/3 | 41 / 44 (70) | 40 / 36 (78) | 33 / 35 (66) | 42 / 43 (69) |
| wick 1/3-2/3 | 25 / 28 (114) | 26 / 23 (112) | 21 / 21 (107) | 31 / 29 (129) |
| wick <1/3 | 15 / 18 (225) | 9 / 11 (177) | 5 / 11 (208) | 15 / 18 (300) |

**4h swings**: hold % / baseline % (n)

| cue | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| all | 25 / 26 (169) | 20 / 22 (146) | 20 / 17 (135) | 24 / 23 (194) |
| close back far | 44 / 50 (27) | 44 / 45 (36) | 31 / 33 (36) | 54 / 42 (37) |
| close back | 23 / 27 (84) | 15 / 17 (75) | 16 / 16 (43) | 22 / 25 (63) |
| through | 19 / 14 (58) | 6 / 8 (35) | 16 / 7 (56) | 13 / 15 (94) |
| close back far, with leg | - (18) | 41 / 46 (22) | - (16) | - (17) |
| close back far, against | - (9) | - (14) | 15 / 28 (20) | 50 / 38 (20) |
| close back, with leg | - (14) | - (9) | - (1) | - (3) |
| close back, against | 20 / 27 (70) | 14 / 16 (66) | 17 / 16 (42) | 22 / 25 (60) |
| wick >2/3 | 41 / 44 (32) | 31 / 41 (39) | - (18) | 61 / 42 (23) |
| wick 1/3-2/3 | 23 / 30 (48) | 17 / 21 (35) | 11 / 22 (38) | 35 / 28 (46) |
| wick <1/3 | 20 / 18 (89) | 15 / 12 (72) | 20 / 10 (79) | 13 / 18 (125) |

### Hold rate by session and by year

First touch time, New York: Asia 18-02, London 02-07, NY AM 07-12, NY PM 12-17. Hold % (n).

**5m arms, by session**

| session | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| Asia | 20 (2943) | 11 (3975) | 9 (4417) | 19 (4418) |
| London | 19 (1735) | 11 (2381) | 11 (2828) | 19 (2979) |
| NY AM | 18 (1459) | 12 (2199) | 10 (2601) | 22 (2900) |
| NY PM | 19 (1484) | 12 (2032) | 11 (2389) | 18 (2467) |

**5m arms, by year**

| year | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| 2022 | 18 (1703) | 11 (2264) | 10 (2583) | 20 (2659) |
| 2023 | 19 (1554) | 12 (2185) | 10 (2484) | 20 (2567) |
| 2024 | 21 (1550) | 11 (2133) | 10 (2507) | 19 (2622) |
| 2025 | 19 (1460) | 12 (2102) | 10 (2491) | 19 (2623) |
| 2026 | 19 (1354) | 12 (1903) | 10 (2170) | 20 (2293) |

**15m swings, by session**

| session | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| Asia | 21 (744) | 9 (704) | 10 (647) | 17 (538) |
| London | 18 (678) | 12 (812) | 12 (856) | 20 (830) |
| NY AM | 20 (658) | 12 (901) | 10 (1015) | 20 (1045) |
| NY PM | 19 (433) | 14 (453) | 6 (430) | 13 (371) |

**15m swings, by year**

| year | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| 2022 | 21 (541) | 12 (599) | 10 (616) | 21 (575) |
| 2023 | 20 (500) | 13 (581) | 10 (606) | 19 (566) |
| 2024 | 18 (486) | 12 (570) | 8 (575) | 18 (552) |
| 2025 | 20 (504) | 12 (566) | 11 (586) | 18 (568) |
| 2026 | 17 (482) | 10 (554) | 12 (565) | 17 (523) |

### Are the OTE levels special? Scan of every depth

First fresh touch of each depth f: % of times price came back to f - 0.05 before reaching f + 0.05 (a random walk: 50%). Every other grid point:

| legs | 0.3 | 0.35 | 0.4 | 0.45 | 0.5 | 0.55 | 0.6 | 0.65 | 0.7 | 0.75 | 0.8 | 0.85 | 0.9 | 0.95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 52 | 48 | 47 | 41 | 41 | 39 | 38 | 36 | 34 | 33 | 34 | 32 | 32 | 25 |
| 5m arms | 65 | 65 | 65 | 63 | 62 | 61 | 58 | 58 | 57 | 56 | 56 | 54 | 54 | 47 |
| 5m swings | 67 | 65 | 66 | 65 | 63 | 64 | 62 | 62 | 61 | 60 | 61 | 58 | 58 | 52 |
| 15m swings | 61 | 62 | 61 | 63 | 62 | 64 | 62 | 64 | 64 | 64 | 65 | 62 | 63 | 60 |
| 1h swings | 52 | 56 | 58 | 59 | 54 | 59 | 59 | 58 | 59 | 59 | 58 | 54 | 58 | 60 |

### Path trees

Each step: % of the step before (bold: over 60% or under 25%); then the share of all the touches.

#### 1m arms

**First touch of 0.62** (55832 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 39% > **to 0.5 95%** > new ext 27% | 10 | 5672 |
| rejects 39% > **to 0.5 95%** > **to 0.705 73%** > **0.705 breaks 90%** | 24 | 13803 |
| rejects 39% > **to 0.5 95%** > **to 0.705 73%** > **0.705 holds 10%** | 3 | 1454 |
| rejects 39% > **to 0.705 5%** > **0.705 breaks 93%** | 2 | 1012 |
| rejects 39% > **to 0.705 5%** > **0.705 holds 7%** | 0 | 79 |
| **through 61%** > **to 0.5 19%** > **new ext 10%** | 1 | 687 |
| **through 61%** > **to 0.5 19%** > **to 0.705 90%** > **0.705 breaks 90%** | 9 | 5320 |
| **through 61%** > **to 0.5 19%** > **to 0.705 90%** > **0.705 holds 10%** | 1 | 570 |
| **through 61%** > **to 0.705 81%** > **0.705 breaks 89%** | 44 | 24350 |
| **through 61%** > **to 0.705 81%** > **0.705 holds 11%** | 5 | 2885 |

**First touch of 0.705** (62199 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 37% > **to 0.5 83%** > new ext 32% | 10 | 6059 |
| rejects 37% > **to 0.5 83%** > **to 0.79 68%** > **0.79 breaks 80%** | 17 | 10576 |
| rejects 37% > **to 0.5 83%** > **to 0.79 68%** > **0.79 holds 20%** | 4 | 2584 |
| rejects 37% > **to 0.79 17%** > **0.79 breaks 83%** | 5 | 3362 |
| rejects 37% > **to 0.79 17%** > **0.79 holds 17%** | 1 | 676 |
| **through 63%** > **to 0.5 12%** > **new ext 13%** | 1 | 646 |
| **through 63%** > **to 0.5 12%** > **to 0.79 87%** > **0.79 breaks 80%** | 5 | 3345 |
| **through 63%** > **to 0.5 12%** > **to 0.79 87%** > **0.79 holds 20%** | 1 | 817 |
| **through 63%** > **to 0.79 88%** > **0.79 breaks 80%** | 44 | 27433 |
| **through 63%** > **to 0.79 88%** > **0.79 holds 20%** | 11 | 6701 |

**First touch of 0.79** (71501 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 48% > **to 0.5 75%** > new ext 41% | 15 | 10746 |
| rejects 48% > **to 0.5 75%** > to origin 59% | 21 | 15171 |
| rejects 48% > to origin 25% | 12 | 8561 |
| through 52% > to 0.5 32% > new ext 27% | 4 | 3233 |
| through 52% > to 0.5 32% > **to origin 73%** | 12 | 8700 |
| through 52% > **to origin 68%** | 35 | 25090 |

#### 5m arms

**First touch of 0.62** (10237 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 41% > **to 0.5 84%** > new ext 30% | 10 | 1067 |
| rejects 41% > **to 0.5 84%** > **to 0.705 70%** > **0.705 breaks 91%** | 22 | 2227 |
| rejects 41% > **to 0.5 84%** > **to 0.705 70%** > **0.705 holds 9%** | 2 | 224 |
| rejects 41% > **to 0.705 16%** > **0.705 breaks 91%** | 6 | 589 |
| rejects 41% > **to 0.705 16%** > **0.705 holds 9%** | 1 | 57 |
| through 59% > to 0.5 33% > **new ext 7%** | 1 | 131 |
| through 59% > to 0.5 33% > **to 0.705 93%** > **0.705 breaks 89%** | 16 | 1647 |
| through 59% > to 0.5 33% > **to 0.705 93%** > **0.705 holds 11%** | 2 | 210 |
| through 59% > **to 0.705 67%** > **0.705 breaks 90%** | 36 | 3659 |
| through 59% > **to 0.705 67%** > **0.705 holds 10%** | 4 | 426 |

**First touch of 0.705** (11097 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 39% > **to 0.5 67%** > new ext 39% | 10 | 1137 |
| rejects 39% > **to 0.5 67%** > **to 0.79 61%** > **0.79 breaks 81%** | 13 | 1425 |
| rejects 39% > **to 0.5 67%** > **to 0.79 61%** > **0.79 holds 19%** | 3 | 341 |
| rejects 39% > to 0.79 33% > **0.79 breaks 82%** | 11 | 1162 |
| rejects 39% > to 0.79 33% > **0.79 holds 18%** | 2 | 263 |
| **through 61%** > **to 0.5 14%** > **new ext 9%** | 1 | 86 |
| **through 61%** > **to 0.5 14%** > **to 0.79 91%** > **0.79 breaks 83%** | 6 | 747 |
| **through 61%** > **to 0.5 14%** > **to 0.79 91%** > **0.79 holds 17%** | 1 | 148 |
| **through 61%** > **to 0.79 86%** > **0.79 breaks 81%** | 42 | 4669 |
| **through 61%** > **to 0.79 86%** > **0.79 holds 19%** | 10 | 1119 |

**First touch of 0.79** (12755 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 49% > **to 0.5 64%** > new ext 49% | 15 | 1943 |
| rejects 49% > **to 0.5 64%** > to origin 51% | 16 | 2032 |
| rejects 49% > to origin 36% | 18 | 2268 |
| through 51% > **to 0.5 22%** > new ext 36% | 4 | 528 |
| through 51% > **to 0.5 22%** > **to origin 64%** | 7 | 928 |
| through 51% > **to origin 78%** | 40 | 5056 |

#### 15m swings

**First touch of 0.62** (2783 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 43% > **to 0.5 77%** > new ext 32% | 11 | 291 |
| rejects 43% > **to 0.5 77%** > **to 0.705 68%** > **0.705 breaks 90%** | 20 | 562 |
| rejects 43% > **to 0.5 77%** > **to 0.705 68%** > **0.705 holds 10%** | 2 | 63 |
| rejects 43% > **to 0.705 23%** > **0.705 breaks 91%** | 9 | 254 |
| rejects 43% > **to 0.705 23%** > **0.705 holds 9%** | 1 | 24 |
| through 57% > **to 0.5 23%** > **new ext 12%** | 2 | 42 |
| through 57% > **to 0.5 23%** > **to 0.705 88%** > **0.705 breaks 91%** | 10 | 290 |
| through 57% > **to 0.5 23%** > **to 0.705 88%** > **0.705 holds 9%** | 1 | 30 |
| through 57% > **to 0.705 77%** > **0.705 breaks 90%** | 40 | 1101 |
| through 57% > **to 0.705 77%** > **0.705 holds 10%** | 4 | 126 |

**First touch of 0.705** (2690 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 40% > to 0.5 58% > new ext 41% | 10 | 259 |
| rejects 40% > to 0.5 58% > to 0.79 59% > **0.79 breaks 83%** | 11 | 305 |
| rejects 40% > to 0.5 58% > to 0.79 59% > **0.79 holds 17%** | 2 | 62 |
| rejects 40% > to 0.79 42% > **0.79 breaks 80%** | 13 | 363 |
| rejects 40% > to 0.79 42% > **0.79 holds 20%** | 3 | 91 |
| through 60% > **to 0.5 10%** > **new ext 20%** | 1 | 33 |
| through 60% > **to 0.5 10%** > **to 0.79 80%** > **0.79 breaks 85%** | 4 | 112 |
| through 60% > **to 0.5 10%** > **to 0.79 80%** > **0.79 holds 15%** | 1 | 20 |
| through 60% > **to 0.79 90%** > **0.79 breaks 82%** | 44 | 1180 |
| through 60% > **to 0.79 90%** > **0.79 holds 18%** | 10 | 265 |

**First touch of 0.79** (2782 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 50% > **to 0.5 61%** > new ext 48% | 15 | 404 |
| rejects 50% > **to 0.5 61%** > to origin 52% | 16 | 441 |
| rejects 50% > to origin 39% | 20 | 545 |
| through 50% > **to 0.5 21%** > new ext 38% | 4 | 112 |
| through 50% > **to 0.5 21%** > **to origin 62%** | 7 | 186 |
| through 50% > **to origin 79%** | 40 | 1094 |

#### 1h swings

**First touch of 0.62** (645 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 40% > **to 0.5 77%** > new ext 37% | 11 | 74 |
| rejects 40% > **to 0.5 77%** > **to 0.705 63%** > **0.705 breaks 89%** | 17 | 110 |
| rejects 40% > **to 0.5 77%** > **to 0.705 63%** > **0.705 holds 11%** | 2 | 14 |
| rejects 40% > **to 0.705 23%** > **0.705 breaks 93%** | 9 | 54 |
| rejects 40% > **to 0.705 23%** > **0.705 holds 7%** | 1 | 4 |
| through 60% > **to 0.5 22%** > **new ext 8%** | 1 | 7 |
| through 60% > **to 0.5 22%** > **to 0.705 92%** > **0.705 breaks 86%** | 10 | 67 |
| through 60% > **to 0.5 22%** > **to 0.705 92%** > **0.705 holds 14%** | 2 | 11 |
| through 60% > **to 0.705 78%** > **0.705 breaks 92%** | 43 | 279 |
| through 60% > **to 0.705 78%** > **0.705 holds 8%** | 4 | 25 |

**First touch of 0.705** (620 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 38% > to 0.5 60% > new ext 39% | 9 | 56 |
| rejects 38% > to 0.5 60% > **to 0.79 61%** > **0.79 breaks 85%** | 12 | 74 |
| rejects 38% > to 0.5 60% > **to 0.79 61%** > **0.79 holds 15%** | 2 | 13 |
| rejects 38% > to 0.79 40% > **0.79 breaks 81%** | 12 | 76 |
| rejects 38% > to 0.79 40% > **0.79 holds 19%** | 3 | 18 |
| **through 62%** > **to 0.5 10%** > **new ext 10%** | 1 | 4 |
| **through 62%** > **to 0.5 10%** > **to 0.79 90%** > **0.79 breaks 72%** | 4 | 26 |
| **through 62%** > **to 0.5 10%** > **to 0.79 90%** > 0.79 holds 28% | 2 | 10 |
| **through 62%** > **to 0.79 90%** > **0.79 breaks 81%** | 45 | 277 |
| **through 62%** > **to 0.79 90%** > **0.79 holds 19%** | 11 | 66 |

**First touch of 0.79** (639 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 47% > to 0.5 60% > new ext 53% | 15 | 96 |
| rejects 47% > to 0.5 60% > to origin 47% | 13 | 85 |
| rejects 47% > to origin 40% | 19 | 119 |
| through 53% > **to 0.5 16%** > new ext 44% | 4 | 24 |
| through 53% > **to 0.5 16%** > to origin 56% | 5 | 31 |
| through 53% > **to origin 84%** | 45 | 284 |

#### 4h swings

**First touch of 0.62** (253 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 45% > **to 0.5 73%** > new ext 35% | 11 | 29 |
| rejects 45% > **to 0.5 73%** > **to 0.705 65%** > **0.705 breaks 89%** | 19 | 48 |
| rejects 45% > **to 0.5 73%** > **to 0.705 65%** > **0.705 holds 11%** | 2 | 6 |
| rejects 45% > to 0.705 27% > **0.705 breaks 90%** | 11 | 27 |
| rejects 45% > to 0.705 27% > **0.705 holds 10%** | 1 | 3 |
| through 55% > **to 0.5 17%** > **new ext 8%** | 1 | 2 |
| through 55% > **to 0.5 17%** > **to 0.705 92%** > **0.705 breaks 77%** | 7 | 17 |
| through 55% > **to 0.5 17%** > **to 0.705 92%** > **0.705 holds 23%** | 2 | 5 |
| through 55% > **to 0.705 83%** > **0.705 breaks 89%** | 41 | 103 |
| through 55% > **to 0.705 83%** > **0.705 holds 11%** | 5 | 13 |

**First touch of 0.705** (242 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 31% > **to 0.5 68%** > new ext 40% | 8 | 20 |
| rejects 31% > **to 0.5 68%** > to 0.79 60% > **0.79 breaks 93%** | 12 | 28 |
| rejects 31% > **to 0.5 68%** > to 0.79 60% > **0.79 holds 7%** | 1 | 2 |
| rejects 31% > to 0.79 32% > **0.79 breaks 79%** | 8 | 19 |
| rejects 31% > to 0.79 32% > **0.79 holds 21%** | 2 | 5 |
| **through 69%** > **to 0.5 12%** > new ext 50% | 4 | 10 |
| **through 69%** > **to 0.5 12%** > to 0.79 50% > **0.79 breaks 70%** | 3 | 7 |
| **through 69%** > **to 0.5 12%** > to 0.79 50% > 0.79 holds 30% | 1 | 3 |
| **through 69%** > **to 0.79 88%** > **0.79 breaks 78%** | 47 | 116 |
| **through 69%** > **to 0.79 88%** > **0.79 holds 22%** | 13 | 32 |

**First touch of 0.79** (231 touches)

| path (each step: % of the step before) | % of touches | n |
|---|---:|---:|
| rejects 43% > to 0.5 56% > **new ext 61%** | 15 | 34 |
| rejects 43% > to 0.5 56% > to origin 39% | 9 | 22 |
| rejects 43% > to origin 44% | 19 | 44 |
| through 57% > to 0.5 25% > new ext 39% | 6 | 13 |
| through 57% > to 0.5 25% > **to origin 61%** | 9 | 20 |
| through 57% > **to origin 75%** | 43 | 98 |

### HTF context tables

#### LTF 1m arms, HTF 15m swings

180428 LTF touches with a live HTF leg. Hold %, expected %, diff (points), z.

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| all | 180428 | 15 | 15 | -0.0 | -0.1 |
| LTF leg with HTF leg | 87888 | 15 | 15 | +0.2 | +1.9 |
| LTF leg against HTF leg | 92540 | 14 | 15 | -0.2 | -2.0 |
| HTF path backs it | 90778 | 15 | 15 | +0.1 | +0.8 |
| HTF path opposes it | 89650 | 15 | 15 | -0.1 | -0.9 |

By where the HTF close is, and which way the LTF leg points:

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF < 0.5 | 64972 | 15 | 15 | +0.0 | +0.2 |
| with, HTF 0.5-0.62 | 10109 | 15 | 15 | +0.7 | +2.0 |
| with, HTF OTE 0.62-0.79 | 9131 | 15 | 15 | +0.7 | +1.9 |
| with, HTF > 0.79 | 3676 | 16 | 15 | +1.2 | +2.1 |
| against, HTF < 0.5 | 64713 | 15 | 15 | -0.1 | -1.1 |
| against, HTF 0.5-0.62 | 11903 | 14 | 15 | -0.4 | -1.1 |
| against, HTF OTE 0.62-0.79 | 11198 | 14 | 15 | -0.7 | -2.1 |
| against, HTF > 0.79 | 4726 | 15 | 15 | +0.0 | +0.1 |

By the HTF tree step (deepest HTF level so far, its candle through or rejecting):

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF no level yet | 42407 | 15 | 15 | +0.2 | +1.1 |
| with, HTF 0.5 through | 2198 | 16 | 15 | +1.0 | +1.4 |
| with, HTF 0.5 rejects | 11451 | 15 | 15 | +0.3 | +0.9 |
| with, HTF 0.62 through | 661 | 16 | 15 | +1.4 | +1.0 |
| with, HTF 0.62 rejects | 7599 | 15 | 15 | +0.0 | +0.0 |
| with, HTF 0.705 through | 597 | 16 | 15 | +0.9 | +0.6 |
| with, HTF 0.705 rejects | 7124 | 14 | 15 | -0.4 | -1.0 |
| with, HTF 0.79 through | 3676 | 16 | 15 | +1.2 | +2.1 |
| with, HTF 0.79 rejects | 12175 | 15 | 15 | +0.3 | +0.9 |
| against, HTF no level yet | 44104 | 14 | 15 | -0.3 | -1.6 |
| against, HTF 0.5 through | 3239 | 14 | 15 | -0.5 | -0.8 |
| against, HTF 0.5 rejects | 11332 | 15 | 15 | -0.0 | -0.0 |
| against, HTF 0.62 through | 1062 | 15 | 15 | +0.5 | +0.4 |
| against, HTF 0.62 rejects | 7862 | 14 | 15 | -0.4 | -1.0 |
| against, HTF 0.705 through | 992 | 12 | 15 | -2.6 | -2.3 |
| against, HTF 0.705 rejects | 7156 | 15 | 15 | +0.1 | +0.1 |
| against, HTF 0.79 through | 4729 | 15 | 15 | +0.0 | +0.0 |
| against, HTF 0.79 rejects | 12064 | 14 | 15 | -0.3 | -1.0 |

By LTF level, HTF path backing or opposing the LTF move: hold % (n)

|  | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| HTF path backs it | 19 (15088) | 11 (22078) | 10 (25976) | 20 (27636) |
| HTF path opposes it | 19 (14500) | 11 (21652) | 10 (25851) | 19 (27647) |
| all touches | 19 | 11 | 10 | 20 |

#### LTF 5m arms, HTF 1h swings

32150 LTF touches with a live HTF leg. Hold %, expected %, diff (points), z.

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| all | 32150 | 15 | 15 | +0.0 | +0.1 |
| LTF leg with HTF leg | 15101 | 15 | 15 | +0.4 | +1.2 |
| LTF leg against HTF leg | 17049 | 14 | 15 | -0.3 | -1.0 |
| HTF path backs it | 15875 | 15 | 15 | +0.5 | +1.9 |
| HTF path opposes it | 16275 | 14 | 15 | -0.5 | -1.7 |

By where the HTF close is, and which way the LTF leg points:

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF < 0.5 | 11132 | 15 | 15 | +0.6 | +1.8 |
| with, HTF 0.5-0.62 | 1716 | 14 | 15 | -0.9 | -1.1 |
| with, HTF OTE 0.62-0.79 | 1561 | 15 | 15 | +0.4 | +0.4 |
| with, HTF > 0.79 | 692 | 15 | 15 | -0.2 | -0.2 |
| against, HTF < 0.5 | 11744 | 14 | 15 | -0.5 | -1.6 |
| against, HTF 0.5-0.62 | 2124 | 15 | 15 | +0.3 | +0.5 |
| against, HTF OTE 0.62-0.79 | 2147 | 14 | 15 | -0.6 | -0.8 |
| against, HTF > 0.79 | 1034 | 17 | 15 | +1.9 | +1.8 |

By the HTF tree step (deepest HTF level so far, its candle through or rejecting):

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF no level yet | 6950 | 16 | 15 | +1.0 | +2.3 |
| with, HTF 0.5 through | 329 | 16 | 15 | +0.6 | +0.3 |
| with, HTF 0.5 rejects | 2008 | 14 | 15 | -0.6 | -0.7 |
| with, HTF 0.62 through | 93 | 19 | 15 | +4.4 | +1.2 |
| with, HTF 0.62 rejects | 1314 | 14 | 15 | -0.5 | -0.5 |
| with, HTF 0.705 through | 155 | 10 | 15 | -4.4 | -1.5 |
| with, HTF 0.705 rejects | 1366 | 15 | 15 | +0.3 | +0.3 |
| with, HTF 0.79 through | 692 | 15 | 15 | -0.2 | -0.2 |
| with, HTF 0.79 rejects | 2194 | 15 | 15 | +0.1 | +0.2 |
| against, HTF no level yet | 7933 | 14 | 15 | -0.5 | -1.3 |
| against, HTF 0.5 through | 638 | 16 | 15 | +0.9 | +0.6 |
| against, HTF 0.5 rejects | 2032 | 15 | 15 | +0.4 | +0.6 |
| against, HTF 0.62 through | 200 | 13 | 15 | -2.4 | -1.0 |
| against, HTF 0.62 rejects | 1269 | 14 | 15 | -0.4 | -0.4 |
| against, HTF 0.705 through | 171 | 21 | 15 | +5.9 | +2.2 |
| against, HTF 0.705 rejects | 1424 | 14 | 15 | -1.2 | -1.3 |
| against, HTF 0.79 through | 1034 | 17 | 15 | +1.9 | +1.8 |
| against, HTF 0.79 rejects | 2348 | 14 | 15 | -0.9 | -1.3 |

By LTF level, HTF path backing or opposing the LTF move: hold % (n)

|  | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| HTF path backs it | 20 (2754) | 11 (3869) | 11 (4509) | 20 (4743) |
| HTF path opposes it | 19 (2740) | 11 (3957) | 9 (4639) | 19 (4939) |
| all touches | 19 | 11 | 10 | 19 |

#### LTF 15m swings, HTF 1h swings

9424 LTF touches with a live HTF leg. Hold %, expected %, diff (points), z.

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| all | 9424 | 15 | 15 | +0.1 | +0.2 |
| LTF leg with HTF leg | 4127 | 15 | 15 | +0.3 | +0.5 |
| LTF leg against HTF leg | 5297 | 15 | 15 | -0.1 | -0.3 |
| HTF path backs it | 4074 | 15 | 15 | +0.7 | +1.4 |
| HTF path opposes it | 5350 | 14 | 15 | -0.5 | -1.0 |

By where the HTF close is, and which way the LTF leg points:

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF < 0.5 | 3239 | 16 | 15 | +0.9 | +1.4 |
| with, HTF 0.5-0.62 | 498 | 12 | 14 | -1.6 | -1.0 |
| with, HTF OTE 0.62-0.79 | 353 | 13 | 15 | -1.9 | -1.0 |
| with, HTF > 0.79 | 37 | 11 | 15 | -3.9 | -0.7 |
| against, HTF < 0.5 | 4185 | 14 | 15 | -0.3 | -0.6 |
| against, HTF 0.5-0.62 | 566 | 14 | 15 | -0.7 | -0.5 |
| against, HTF OTE 0.62-0.79 | 410 | 17 | 15 | +1.5 | +0.9 |
| against, HTF > 0.79 | 136 | 18 | 15 | +3.4 | +1.1 |

By the HTF tree step (deepest HTF level so far, its candle through or rejecting):

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF no level yet | 2010 | 16 | 15 | +0.9 | +1.2 |
| with, HTF 0.5 through | 134 | 10 | 13 | -2.6 | -0.9 |
| with, HTF 0.5 rejects | 637 | 15 | 14 | +1.0 | +0.8 |
| with, HTF 0.62 through | 60 | 10 | 11 | -0.8 | -0.2 |
| with, HTF 0.62 rejects | 438 | 11 | 13 | -1.6 | -1.0 |
| with, HTF 0.705 through | 55 | 9 | 18 | -9.3 | -1.8 |
| with, HTF 0.705 rejects | 347 | 16 | 16 | +0.2 | +0.1 |
| with, HTF 0.79 through | 37 | 11 | 15 | -3.9 | -0.7 |
| with, HTF 0.79 rejects | 409 | 15 | 15 | +0.8 | +0.5 |
| against, HTF no level yet | 2818 | 15 | 15 | -0.1 | -0.1 |
| against, HTF 0.5 through | 65 | 15 | 15 | +0.3 | +0.1 |
| against, HTF 0.5 rejects | 653 | 14 | 15 | -1.0 | -0.8 |
| against, HTF 0.62 through | 18 | 39 | 17 | +22.1 | +2.5 |
| against, HTF 0.62 rejects | 501 | 13 | 15 | -1.3 | -0.8 |
| against, HTF 0.705 through | 14 | 7 | 16 | -8.4 | -0.9 |
| against, HTF 0.705 rejects | 378 | 15 | 15 | +0.4 | +0.2 |
| against, HTF 0.79 through | 136 | 18 | 15 | +3.4 | +1.1 |
| against, HTF 0.79 rejects | 714 | 15 | 15 | +0.0 | +0.0 |

By LTF level, HTF path backing or opposing the LTF move: hold % (n)

|  | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| HTF path backs it | 21 (911) | 11 (1006) | 10 (1109) | 21 (1048) |
| HTF path opposes it | 19 (1138) | 12 (1399) | 9 (1415) | 17 (1398) |
| all touches | 19 | 12 | 10 | 19 |

#### LTF 15m swings, HTF 4h swings

8412 LTF touches with a live HTF leg. Hold %, expected %, diff (points), z.

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| all | 8412 | 14 | 15 | -0.2 | -0.5 |
| LTF leg with HTF leg | 3981 | 15 | 15 | -0.1 | -0.2 |
| LTF leg against HTF leg | 4431 | 14 | 15 | -0.3 | -0.6 |
| HTF path backs it | 4066 | 14 | 15 | -0.2 | -0.4 |
| HTF path opposes it | 4346 | 14 | 15 | -0.2 | -0.3 |

By where the HTF close is, and which way the LTF leg points:

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF < 0.5 | 2707 | 15 | 15 | +0.4 | +0.5 |
| with, HTF 0.5-0.62 | 526 | 13 | 15 | -2.0 | -1.3 |
| with, HTF OTE 0.62-0.79 | 508 | 14 | 15 | -1.0 | -0.6 |
| with, HTF > 0.79 | 240 | 15 | 14 | +0.6 | +0.3 |
| against, HTF < 0.5 | 3037 | 14 | 15 | -0.7 | -1.1 |
| against, HTF 0.5-0.62 | 571 | 17 | 15 | +2.0 | +1.4 |
| against, HTF OTE 0.62-0.79 | 542 | 14 | 15 | -0.7 | -0.4 |
| against, HTF > 0.79 | 281 | 15 | 15 | -0.2 | -0.1 |

By the HTF tree step (deepest HTF level so far, its candle through or rejecting):

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF no level yet | 1729 | 15 | 15 | +0.4 | +0.5 |
| with, HTF 0.5 through | 152 | 14 | 15 | -0.2 | -0.1 |
| with, HTF 0.5 rejects | 586 | 14 | 15 | -0.8 | -0.5 |
| with, HTF 0.62 through | 37 | 16 | 15 | +1.1 | +0.2 |
| with, HTF 0.62 rejects | 410 | 13 | 15 | -1.9 | -1.1 |
| with, HTF 0.705 through | 46 | 13 | 15 | -2.0 | -0.4 |
| with, HTF 0.705 rejects | 326 | 15 | 15 | +0.6 | +0.3 |
| with, HTF 0.79 through | 236 | 15 | 14 | +0.9 | +0.4 |
| with, HTF 0.79 rejects | 459 | 14 | 15 | -0.5 | -0.3 |
| against, HTF no level yet | 2059 | 14 | 15 | -0.4 | -0.5 |
| against, HTF 0.5 through | 174 | 14 | 15 | -0.5 | -0.2 |
| against, HTF 0.5 rejects | 618 | 13 | 15 | -1.4 | -1.0 |
| against, HTF 0.62 through | 63 | 11 | 15 | -3.6 | -0.8 |
| against, HTF 0.62 rejects | 420 | 14 | 15 | -0.9 | -0.5 |
| against, HTF 0.705 through | 38 | 13 | 15 | -1.6 | -0.3 |
| against, HTF 0.705 rejects | 314 | 14 | 15 | -0.3 | -0.2 |
| against, HTF 0.79 through | 281 | 15 | 15 | -0.2 | -0.1 |
| against, HTF 0.79 rejects | 464 | 17 | 15 | +2.5 | +1.5 |

By LTF level, HTF path backing or opposing the LTF move: hold % (n)

|  | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| HTF path backs it | 22 (899) | 10 (1022) | 9 (1088) | 18 (1057) |
| HTF path opposes it | 18 (949) | 12 (1133) | 10 (1160) | 19 (1104) |
| all touches | 19 | 12 | 10 | 19 |

#### LTF 1h swings, HTF 4h swings

2198 LTF touches with a live HTF leg. Hold %, expected %, diff (points), z.

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| all | 2198 | 14 | 14 | +0.2 | +0.3 |
| LTF leg with HTF leg | 1032 | 14 | 14 | -0.2 | -0.2 |
| LTF leg against HTF leg | 1166 | 15 | 14 | +0.7 | +0.7 |
| HTF path backs it | 1005 | 14 | 14 | +0.2 | +0.2 |
| HTF path opposes it | 1193 | 14 | 14 | +0.2 | +0.2 |

By where the HTF close is, and which way the LTF leg points:

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF < 0.5 | 795 | 13 | 14 | -0.6 | -0.5 |
| with, HTF 0.5-0.62 | 140 | 14 | 13 | +0.5 | +0.2 |
| with, HTF OTE 0.62-0.79 | 79 | 18 | 15 | +3.0 | +0.8 |
| with, HTF > 0.79 | 18 | 11 | 14 | -3.3 | -0.4 |
| against, HTF < 0.5 | 924 | 14 | 14 | +0.3 | +0.2 |
| against, HTF 0.5-0.62 | 108 | 19 | 14 | +5.0 | +1.5 |
| against, HTF OTE 0.62-0.79 | 100 | 14 | 14 | -0.4 | -0.1 |
| against, HTF > 0.79 | 34 | 15 | 14 | +0.7 | +0.1 |

By the HTF tree step (deepest HTF level so far, its candle through or rejecting):

| HTF state | n | hold % | expected % | diff | z |
|---|---:|---:|---:|---:|---:|
| with, HTF no level yet | 517 | 13 | 14 | -1.9 | -1.2 |
| with, HTF 0.5 through | 34 | 3 | 12 | -8.8 | -1.6 |
| with, HTF 0.5 rejects | 165 | 13 | 13 | -0.4 | -0.2 |
| with, HTF 0.62 through | 21 | 5 | 10 | -5.5 | -0.8 |
| with, HTF 0.62 rejects | 128 | 16 | 12 | +4.2 | +1.4 |
| with, HTF 0.705 through | 16 | 19 | 18 | +0.5 | +0.0 |
| with, HTF 0.705 rejects | 78 | 24 | 17 | +7.2 | +1.7 |
| with, HTF 0.79 through | 18 | 11 | 14 | -3.3 | -0.4 |
| with, HTF 0.79 rejects | 55 | 16 | 14 | +2.6 | +0.6 |
| against, HTF no level yet | 582 | 14 | 14 | +0.1 | +0.1 |
| against, HTF 0.5 through | 19 | 16 | 15 | +1.0 | +0.1 |
| against, HTF 0.5 rejects | 186 | 17 | 14 | +2.9 | +1.2 |
| against, HTF 0.62 through | 3 | 0 | 13 | -12.7 | -0.7 |
| against, HTF 0.62 rejects | 121 | 11 | 14 | -3.0 | -1.0 |
| against, HTF 0.705 through | 6 | 17 | 13 | +4.0 | +0.3 |
| against, HTF 0.705 rejects | 90 | 10 | 14 | -4.4 | -1.2 |
| against, HTF 0.79 through | 34 | 15 | 14 | +0.7 | +0.1 |
| against, HTF 0.79 rejects | 125 | 22 | 14 | +7.3 | +2.3 |

By LTF level, HTF path backing or opposing the LTF move: hold % (n)

|  | 0.5 | 0.62 | 0.705 | 0.79 |
|---|---:|---:|---:|---:|
| HTF path backs it | 21 (222) | 12 (244) | 9 (276) | 16 (263) |
| HTF path opposes it | 15 (248) | 13 (320) | 8 (320) | 21 (305) |
| all touches | 17 | 12 | 9 | 19 |


### Setup tables

**through 0.705: deeper to 0.79, stop 0.62**

| legs | trades | win % | pts/trade | R/trade | PF | median risk pts |
|---|---:|---:|---:|---:|---:|---:|
| 1m arms | 8365 | 35 | -1.47 | -0.655 | 0.33 | 2.8 |
| 1m arms, HTF backs | 3302 | 33 | -1.39 | -0.698 | 0.32 | 2.5 |
| 3m arms | 2574 | 53 | -1.21 | -0.305 | 0.60 | 5.3 |
| 3m arms, HTF backs | 944 | 54 | -1.10 | -0.287 | 0.60 | 5.2 |
| 5m arms | 1560 | 55 | -1.68 | -0.271 | 0.60 | 7.1 |
| 5m arms, HTF backs | 593 | 52 | -1.59 | -0.309 | 0.62 | 7.1 |
| 5m swings | 1660 | 58 | -1.69 | -0.208 | 0.67 | 9.2 |
| 5m swings, HTF backs | 674 | 58 | -1.32 | -0.204 | 0.72 | 9.0 |
| 15m swings | 470 | 62 | -2.00 | -0.092 | 0.78 | 18.6 |
| 15m swings, HTF backs | 200 | 64 | -0.01 | -0.081 | 1.00 | 16.3 |
| 1h swings | 122 | 68 | +3.26 | +0.026 | 1.22 | 40.4 |
| 1h swings, HTF backs | 47 | 70 | -1.24 | +0.014 | 0.89 | 31.7 |

**through 0.705: deeper to 0.79, stop 0.5**

| legs | trades | win % | pts/trade | R/trade | PF | median risk pts |
|---|---:|---:|---:|---:|---:|---:|
| 1m arms | 8365 | 47 | -1.42 | -0.320 | 0.41 | 5.9 |
| 1m arms, HTF backs | 3302 | 44 | -1.32 | -0.345 | 0.40 | 5.4 |
| 3m arms | 2574 | 67 | -1.03 | -0.131 | 0.69 | 11.1 |
| 3m arms, HTF backs | 944 | 69 | -0.79 | -0.109 | 0.73 | 10.6 |
| 5m arms | 1560 | 72 | -1.57 | -0.100 | 0.68 | 15.1 |
| 5m arms, HTF backs | 593 | 73 | -1.24 | -0.082 | 0.74 | 15.4 |
| 5m swings | 1660 | 75 | -1.72 | -0.077 | 0.73 | 19.1 |
| 5m swings, HTF backs | 674 | 77 | -0.92 | -0.053 | 0.83 | 19.1 |
| 15m swings | 470 | 79 | -1.00 | -0.018 | 0.90 | 39.2 |
| 15m swings, HTF backs | 200 | 81 | +0.26 | -0.004 | 1.04 | 34.1 |
| 1h swings | 122 | 81 | +0.60 | +0.011 | 1.03 | 87.2 |
| 1h swings, HTF backs | 47 | 87 | +2.63 | +0.067 | 1.25 | 63.0 |

**through 0.705: deeper to the origin, stop 0.5**

| legs | trades | win % | pts/trade | R/trade | PF | median risk pts |
|---|---:|---:|---:|---:|---:|---:|
| 1m arms | 8365 | 44 | -1.44 | -0.279 | 0.73 | 5.9 |
| 1m arms, HTF backs | 3302 | 44 | -1.20 | -0.303 | 0.75 | 5.4 |
| 3m arms | 2574 | 44 | -1.58 | -0.160 | 0.83 | 11.1 |
| 3m arms, HTF backs | 944 | 46 | -1.43 | -0.136 | 0.83 | 10.6 |
| 5m arms | 1560 | 45 | -1.60 | -0.117 | 0.87 | 15.1 |
| 5m arms, HTF backs | 593 | 48 | -0.43 | -0.053 | 0.96 | 15.4 |
| 5m swings | 1660 | 45 | -2.36 | -0.099 | 0.85 | 19.1 |
| 5m swings, HTF backs | 674 | 46 | -1.47 | -0.072 | 0.90 | 19.1 |
| 15m swings | 470 | 46 | -0.91 | -0.050 | 0.97 | 39.2 |
| 15m swings, HTF backs | 200 | 46 | -2.42 | -0.043 | 0.89 | 34.1 |
| 1h swings | 122 | 51 | +4.30 | +0.075 | 1.09 | 87.2 |
| 1h swings, HTF backs | 47 | 55 | +14.42 | +0.163 | 1.47 | 63.0 |

**0.705 rejected, back at 0.5: deeper to 0.79, stop at a new extreme**

| legs | trades | win % | pts/trade | R/trade | PF | median risk pts |
|---|---:|---:|---:|---:|---:|---:|
| 1m arms | 5820 | 63 | -0.78 | -0.107 | 0.89 | 13.9 |
| 1m arms, HTF backs | 2316 | 63 | -0.69 | -0.110 | 0.89 | 12.8 |
| 3m arms | 2790 | 66 | +0.97 | -0.021 | 1.09 | 22.6 |
| 3m arms, HTF backs | 1028 | 66 | +1.67 | -0.023 | 1.18 | 21.0 |
| 5m arms | 1779 | 64 | +0.36 | -0.039 | 1.03 | 28.2 |
| 5m arms, HTF backs | 665 | 64 | +1.59 | -0.031 | 1.13 | 27.4 |
| 5m swings | 1696 | 64 | +0.59 | -0.020 | 1.03 | 35.6 |
| 5m swings, HTF backs | 668 | 65 | +2.97 | -0.008 | 1.20 | 34.4 |
| 15m swings | 474 | 64 | +1.49 | -0.015 | 1.05 | 70.9 |
| 15m swings, HTF backs | 204 | 64 | +6.10 | -0.007 | 1.23 | 60.7 |
| 1h swings | 103 | 65 | +10.59 | +0.058 | 1.17 | 179.8 |
| 1h swings, HTF backs | 35 | 63 | +1.00 | -0.027 | 1.02 | 129.6 |

**0.705 rejected, back at 0.5: deeper to 0.79, stop 0.25**

| legs | trades | win % | pts/trade | R/trade | PF | median risk pts |
|---|---:|---:|---:|---:|---:|---:|
| 1m arms | 5820 | 45 | -0.98 | -0.219 | 0.82 | 6.9 |
| 1m arms, HTF backs | 2316 | 45 | -0.97 | -0.232 | 0.81 | 6.4 |
| 3m arms | 2790 | 48 | -0.27 | -0.080 | 0.97 | 11.3 |
| 3m arms, HTF backs | 1028 | 48 | -0.51 | -0.078 | 0.94 | 10.5 |
| 5m arms | 1779 | 47 | -1.12 | -0.084 | 0.90 | 14.1 |
| 5m arms, HTF backs | 665 | 48 | -0.93 | -0.058 | 0.91 | 13.7 |
| 5m swings | 1696 | 48 | -0.42 | -0.034 | 0.97 | 17.8 |
| 5m swings, HTF backs | 668 | 49 | +0.04 | -0.018 | 1.00 | 17.2 |
| 15m swings | 474 | 45 | -3.05 | -0.062 | 0.89 | 35.4 |
| 15m swings, HTF backs | 204 | 47 | -0.57 | -0.026 | 0.97 | 30.3 |
| 1h swings | 103 | 47 | -10.78 | -0.005 | 0.82 | 89.9 |
| 1h swings, HTF backs | 35 | 40 | -26.95 | -0.152 | 0.55 | 64.8 |

**0.79 rejected: with the leg to the extreme, stop at the origin**

| legs | trades | win % | pts/trade | R/trade | PF | median risk pts |
|---|---:|---:|---:|---:|---:|---:|
| 1m arms | 18708 | 40 | -1.21 | -0.208 | 0.81 | 7.0 |
| 1m arms, HTF backs | 7442 | 40 | -1.32 | -0.223 | 0.78 | 6.5 |
| 3m arms | 6027 | 40 | -0.83 | -0.114 | 0.92 | 13.0 |
| 3m arms, HTF backs | 2304 | 41 | -0.52 | -0.109 | 0.95 | 12.2 |
| 5m arms | 3400 | 40 | -1.24 | -0.089 | 0.91 | 17.2 |
| 5m arms, HTF backs | 1293 | 41 | -0.39 | -0.075 | 0.97 | 16.3 |
| 5m swings | 2192 | 36 | -2.36 | -0.116 | 0.87 | 20.8 |
| 5m swings, HTF backs | 873 | 35 | -3.01 | -0.162 | 0.82 | 20.2 |
| 15m swings | 664 | 38 | -2.89 | -0.106 | 0.91 | 40.6 |
| 15m swings, HTF backs | 257 | 40 | -4.55 | -0.035 | 0.85 | 36.8 |
| 1h swings | 140 | 43 | -6.57 | +0.018 | 0.91 | 114.6 |
| 1h swings, HTF backs | 55 | 33 | -48.30 | -0.256 | 0.52 | 124.8 |

**Gross (no cost) R per trade, all setups**

| legs | thr 79/62 | thr 79/50 | thr O/50 | b79 /0 | b79 /25 | rej79 |
|---|---:|---:|---:|---:|---:|---:|
| 1m arms | -0.165 | -0.087 | -0.046 | -0.009 | -0.023 | -0.023 |
| 3m arms | -0.049 | -0.010 | -0.039 | +0.036 | +0.036 | -0.012 |
| 5m arms | -0.083 | -0.011 | -0.029 | +0.007 | +0.008 | -0.013 |
| 5m swings | -0.058 | -0.006 | -0.028 | +0.018 | +0.041 | -0.053 |
| 15m swings | -0.021 | +0.015 | -0.016 | +0.004 | -0.025 | -0.073 |
| 1h swings | +0.057 | +0.026 | +0.089 | +0.065 | +0.008 | +0.029 |

**By year and session, the best cell above (decided after looking: treat as a hypothesis)**

15m swings, 0.705 rejected, back at 0.5: deeper to 0.79, stop at a new extreme

| subset | trades | win % | pts/trade | R/trade | PF | median risk pts |
|---|---:|---:|---:|---:|---:|---:|
| 2022 | 84 | 64 | +3.08 | -0.003 | 1.11 | 70.5 |
| 2023 | 92 | 68 | +6.26 | +0.053 | 1.42 | 44.2 |
| 2024 | 95 | 68 | +7.40 | +0.064 | 1.32 | 61.2 |
| 2025 | 104 | 58 | +1.58 | -0.106 | 1.04 | 72.3 |
| 2026 | 99 | 60 | -10.06 | -0.068 | 0.82 | 123.2 |
| Asia 18-02 | 106 | 59 | -0.13 | -0.082 | 1.00 | 58.5 |
| London 02-07 | 136 | 57 | -2.71 | -0.118 | 0.90 | 47.9 |
| NY AM 07-12 | 151 | 67 | -2.11 | +0.045 | 0.95 | 84.5 |
| NY PM 12-17 | 81 | 73 | +17.37 | +0.135 | 1.50 | 107.0 |

### FVG and liquidity setup tables

**base: target 0.79, stop new extreme**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 5820 | 63 | -0.80 | -0.102 | 0.89 | 14.1 | 0.6 |
| 1m arms, HTF backs | 2316 | 64 | -0.70 | -0.106 | 0.89 | 13.0 | 0.6 |
| 3m arms | 2790 | 66 | +0.98 | -0.020 | 1.09 | 22.9 | 0.6 |
| 3m arms, HTF backs | 1028 | 66 | +1.67 | -0.023 | 1.18 | 21.2 | 0.6 |
| 5m arms | 1779 | 64 | +0.34 | -0.038 | 1.02 | 28.5 | 0.6 |
| 5m arms, HTF backs | 665 | 65 | +1.60 | -0.029 | 1.13 | 27.6 | 0.6 |
| 5m swings | 1696 | 65 | +0.60 | -0.018 | 1.03 | 35.9 | 0.6 |
| 5m swings, HTF backs | 668 | 66 | +3.07 | -0.004 | 1.20 | 34.7 | 0.6 |
| 15m swings | 474 | 64 | +1.40 | -0.016 | 1.04 | 71.1 | 0.6 |
| 15m swings, HTF backs | 204 | 64 | +6.01 | -0.008 | 1.23 | 60.9 | 0.6 |

**+FVG: target 0.79, stop new extreme**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 4591 | 64 | -0.68 | -0.083 | 0.91 | 15.5 | 0.6 |
| 1m arms, HTF backs | 1820 | 64 | -0.52 | -0.085 | 0.92 | 14.4 | 0.6 |
| 3m arms | 2158 | 67 | +1.42 | -0.005 | 1.13 | 25.1 | 0.6 |
| 3m arms, HTF backs | 804 | 67 | +2.14 | -0.002 | 1.21 | 23.0 | 0.6 |
| 5m arms | 1375 | 66 | +1.23 | -0.004 | 1.09 | 31.6 | 0.6 |
| 5m arms, HTF backs | 509 | 67 | +2.35 | +0.006 | 1.18 | 30.2 | 0.6 |
| 5m swings | 1415 | 65 | +0.50 | -0.007 | 1.03 | 38.4 | 0.6 |
| 5m swings, HTF backs | 556 | 66 | +2.86 | +0.001 | 1.18 | 36.4 | 0.6 |
| 15m swings | 419 | 63 | +0.52 | -0.016 | 1.02 | 74.0 | 0.6 |
| 15m swings, HTF backs | 174 | 64 | +5.33 | -0.005 | 1.19 | 63.9 | 0.6 |

**+FVG +REL: target REL, stop new extreme**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 1774 | 22 | -1.70 | -0.133 | 0.90 | 15.8 | 4.3 |
| 1m arms, HTF backs | 656 | 23 | -3.34 | -0.304 | 0.78 | 15.6 | 3.5 |
| 3m arms | 569 | 28 | +1.21 | -0.000 | 1.05 | 24.7 | 2.9 |
| 3m arms, HTF backs | 226 | 32 | +6.97 | +0.094 | 1.34 | 23.7 | 2.2 |
| 5m arms | 321 | 29 | -3.49 | -0.150 | 0.86 | 29.9 | 2.9 |
| 5m arms, HTF backs | 118 | 34 | -1.93 | -0.092 | 0.92 | 30.4 | 2.2 |
| 5m swings | 321 | 35 | -1.58 | -0.115 | 0.95 | 35.2 | 1.6 |
| 5m swings, HTF backs | 111 | 35 | -9.07 | -0.205 | 0.72 | 35.2 | 1.4 |
| 15m swings | 53 | 45 | -2.90 | -0.056 | 0.93 | 56.5 | 1.0 |
| 15m swings, HTF backs | 16 | 50 | -0.46 | -0.033 | 0.99 | 87.1 | 1.0 |

**+FVG +REL: target REL, stop past the FVG**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 1548 | 9 | -0.06 | +1.317 | 0.99 | 3.2 | 19.8 |
| 1m arms, HTF backs | 569 | 8 | -2.01 | -0.847 | 0.61 | 3.1 | 16.8 |
| 3m arms | 467 | 8 | -4.26 | -0.449 | 0.49 | 4.9 | 16.2 |
| 3m arms, HTF backs | 187 | 10 | -4.60 | -0.784 | 0.45 | 4.5 | 11.7 |
| 5m arms | 274 | 14 | +0.29 | -0.423 | 1.04 | 5.7 | 14.2 |
| 5m arms, HTF backs | 101 | 15 | -0.96 | -0.252 | 0.88 | 5.4 | 10.8 |
| 5m swings | 271 | 14 | +0.32 | +0.006 | 1.04 | 6.4 | 10.7 |
| 5m swings, HTF backs | 90 | 13 | -1.35 | +0.208 | 0.86 | 5.8 | 8.3 |
| 15m swings | 41 | 17 | -4.57 | -0.401 | 0.71 | 12.0 | 5.7 |
| 15m swings, HTF backs | 11 | 18 | -3.90 | -0.504 | 0.76 | 16.5 | 4.4 |

**+REL (no FVG): target REL, stop new extreme**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 2242 | 21 | -2.09 | -0.187 | 0.86 | 14.1 | 4.5 |
| 1m arms, HTF backs | 827 | 23 | -2.95 | -0.289 | 0.79 | 13.9 | 3.7 |
| 3m arms | 765 | 28 | +1.20 | +0.019 | 1.06 | 22.3 | 2.9 |
| 3m arms, HTF backs | 295 | 31 | +4.98 | +0.126 | 1.26 | 21.4 | 2.4 |
| 5m arms | 409 | 29 | -1.47 | -0.099 | 0.94 | 27.0 | 2.9 |
| 5m arms, HTF backs | 149 | 33 | +0.52 | -0.109 | 1.02 | 28.2 | 2.2 |
| 5m swings | 374 | 34 | -0.89 | -0.057 | 0.97 | 33.8 | 1.6 |
| 5m swings, HTF backs | 126 | 35 | -8.43 | -0.219 | 0.73 | 34.9 | 1.3 |
| 15m swings | 57 | 46 | -2.23 | -0.034 | 0.94 | 56.5 | 1.0 |
| 15m swings, HTF backs | 19 | 53 | +2.65 | +0.080 | 1.06 | 96.8 | 1.0 |

**+FVG: target 0.79, stop past the FVG**

| legs | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1m arms | 3947 | 34 | -0.37 | -0.159 | 0.90 | 3.2 | 2.3 |
| 1m arms, HTF backs | 1579 | 34 | -0.58 | -0.265 | 0.83 | 3.1 | 2.2 |
| 3m arms | 1812 | 31 | -1.47 | -0.246 | 0.75 | 5.2 | 2.4 |
| 3m arms, HTF backs | 673 | 34 | -1.94 | -0.266 | 0.70 | 5.0 | 2.3 |
| 5m arms | 1168 | 33 | -0.78 | +0.135 | 0.89 | 6.3 | 2.4 |
| 5m arms, HTF backs | 426 | 34 | -0.91 | -0.072 | 0.87 | 5.7 | 2.4 |
| 5m swings | 1145 | 29 | -0.47 | -0.088 | 0.94 | 6.6 | 2.7 |
| 5m swings, HTF backs | 441 | 31 | -0.19 | -0.006 | 0.98 | 6.1 | 2.7 |
| 15m swings | 319 | 26 | -3.30 | -0.346 | 0.77 | 13.2 | 2.6 |
| 15m swings, HTF backs | 136 | 30 | -1.47 | -0.092 | 0.88 | 12.4 | 2.4 |

**By session and year: +FVG +REL, stop new extreme**

*1m arms*

| subset | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Asia 18-02 | 606 | 21 | -0.20 | -0.069 | 0.98 | 10.8 | 5.4 |
| London 02-07 | 437 | 19 | -4.03 | -0.240 | 0.71 | 13.2 | 4.4 |
| NY AM 07-12 | 393 | 27 | +2.36 | -0.002 | 1.11 | 22.4 | 3.5 |
| NY PM 12-17 | 338 | 22 | -6.08 | -0.264 | 0.71 | 21.4 | 3.8 |
| 2022 | 394 | 20 | -3.89 | -0.287 | 0.75 | 14.8 | 4.2 |
| 2023 | 318 | 19 | -1.42 | -0.238 | 0.87 | 10.5 | 5.2 |
| 2024 | 352 | 25 | +1.35 | -0.069 | 1.10 | 12.5 | 4.5 |
| 2025 | 356 | 27 | +0.85 | +0.181 | 1.05 | 16.9 | 3.7 |
| 2026 | 354 | 21 | -5.11 | -0.250 | 0.79 | 25.3 | 4.1 |

*3m arms*

| subset | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Asia 18-02 | 215 | 24 | -3.23 | -0.112 | 0.81 | 16.2 | 3.7 |
| London 02-07 | 134 | 31 | +5.01 | +0.267 | 1.25 | 21.9 | 2.9 |
| NY AM 07-12 | 111 | 37 | +14.44 | +0.118 | 1.55 | 37.4 | 2.4 |
| NY PM 12-17 | 109 | 27 | -8.22 | -0.229 | 0.76 | 39.1 | 2.4 |
| 2022 | 121 | 33 | +5.60 | +0.487 | 1.23 | 25.0 | 3.0 |
| 2023 | 112 | 28 | -2.98 | -0.198 | 0.80 | 16.4 | 2.2 |
| 2024 | 109 | 27 | -3.09 | -0.146 | 0.82 | 20.0 | 3.4 |
| 2025 | 107 | 24 | +1.95 | -0.117 | 1.08 | 27.1 | 3.0 |
| 2026 | 120 | 30 | +3.92 | -0.070 | 1.12 | 40.0 | 2.8 |

*5m arms*

| subset | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Asia 18-02 | 126 | 21 | -11.27 | -0.381 | 0.45 | 20.8 | 4.0 |
| London 02-07 | 81 | 28 | +1.02 | -0.088 | 1.05 | 26.9 | 2.8 |
| NY AM 07-12 | 49 | 45 | +3.77 | +0.141 | 1.13 | 42.1 | 1.7 |
| NY PM 12-17 | 65 | 34 | +0.50 | +0.001 | 1.01 | 49.2 | 2.7 |
| 2022 | 63 | 30 | -0.63 | -0.219 | 0.97 | 29.9 | 3.2 |
| 2023 | 68 | 31 | -4.22 | +0.029 | 0.75 | 16.3 | 3.3 |
| 2024 | 66 | 29 | -2.06 | -0.238 | 0.90 | 25.4 | 2.7 |
| 2025 | 56 | 23 | -8.75 | -0.193 | 0.70 | 32.6 | 2.8 |
| 2026 | 68 | 32 | -2.46 | -0.145 | 0.93 | 47.4 | 2.4 |

*5m swings*

| subset | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Asia 18-02 | 100 | 31 | -3.24 | -0.137 | 0.86 | 23.1 | 2.6 |
| London 02-07 | 84 | 29 | -8.38 | -0.304 | 0.71 | 31.0 | 1.6 |
| NY AM 07-12 | 72 | 43 | +1.94 | -0.032 | 1.06 | 44.9 | 1.4 |
| NY PM 12-17 | 65 | 42 | +5.83 | +0.072 | 1.15 | 68.5 | 1.5 |
| 2022 | 70 | 40 | +9.01 | -0.030 | 1.35 | 37.9 | 2.0 |
| 2023 | 71 | 32 | -8.46 | -0.277 | 0.57 | 19.9 | 1.7 |
| 2024 | 54 | 30 | -12.68 | -0.387 | 0.53 | 29.2 | 1.4 |
| 2025 | 65 | 35 | +1.71 | +0.118 | 1.05 | 35.6 | 1.5 |
| 2026 | 61 | 38 | +0.57 | -0.031 | 1.01 | 74.5 | 1.9 |

*15m swings*

| subset | trades | win % | pts/trade | R/trade | PF | median risk | median RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Asia 18-02 | 11 | 73 | +7.76 | +0.408 | 1.23 | 56.5 | 1.0 |
| London 02-07 | 18 | 17 | -42.97 | -0.732 | 0.17 | 41.3 | 1.0 |
| NY AM 07-12 | 18 | 50 | +5.57 | +0.075 | 1.17 | 51.8 | 1.0 |
| NY PM 12-17 | 6 | 67 | +72.35 | +0.723 | 2.85 | 113.4 | 1.2 |
| 2022 | 9 | 67 | +17.06 | +0.319 | 2.05 | 35.8 | 1.0 |
| 2023 | 10 | 50 | +12.38 | +0.101 | 1.45 | 53.5 | 1.0 |
| 2024 | 15 | 53 | +25.73 | +0.186 | 1.95 | 56.7 | 1.0 |
| 2025 | 10 | 20 | -37.17 | -0.659 | 0.25 | 37.0 | 1.1 |
| 2026 | 9 | 33 | -49.44 | -0.341 | 0.45 | 116.9 | 1.0 |

