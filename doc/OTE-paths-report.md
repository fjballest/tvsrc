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
- **Rejected, moved away, came back:** of the 15m swings whose candle rejected 0.705, 45% moved away to
  0.5; 64% of those came back down to 0.79, and only 13% of those then held 0.79 to a new extreme (walk:
  21%). Of the rejections of 0.79, 54% went back to 0.5 and 54% of those then broke the origin.
- **Retests are no better than first touches**, and at 0.79 slightly worse (17-18% against 19-20%).
- **After a deep touch and a bounce to 0.5, small legs come back deep more often than chance**: on 1m
  to 5m arms, from 0.5 back after touching 0.79 the extreme comes first only 37-45% of the time (walk:
  50%). The leg has become a range.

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

A: the leg candle that first touches X closes back above X (rejects) without reaching the next level.
B: price then moves away to 0.5. C: it comes back to the next deeper level. D: that level holds (new
extreme before the next one).

| legs | chain | A reject | B to 0.5 | C back deeper | D holds |
|---|---|---:|---:|---:|---:|
| 5m arms | 0.62 > 0.5 > 0.705 | 4284 | 2008 (47%) | 1481 (74%) | 123 (8%) |
| 5m arms | 0.705 > 0.5 > 0.79 | 4839 | 2426 (50%) | 1597 (66%) | 256 (16%) |
| 5m arms | 0.79 > 0.5 > origin | 6205 | 3462 (56%) | 1768 (51%) | - |
| 15m swings | 0.62 > 0.5 > 0.705 | 1215 | 587 (48%) | 437 (74%) | 49 (11%) |
| 15m swings | 0.705 > 0.5 > 0.79 | 1192 | 531 (45%) | 342 (64%) | 45 (13%) |
| 15m swings | 0.79 > 0.5 > origin | 1375 | 745 (54%) | 399 (54%) | - |
| 1h swings | 0.62 > 0.5 > 0.705 | 258 | 115 (45%) | 77 (67%) | 12 (16%) |
| 1h swings | 0.705 > 0.5 > 0.79 | 261 | 114 (44%) | 76 (67%) | 8 (11%) |
| 1h swings | 0.79 > 0.5 > origin | 295 | 150 (51%) | 71 (47%) | - |

So: a rejection of 0.705 reaches 0.5 about half the time; then two times out of three price comes back
for 0.79, and 0.79 then holds only 11-16% of the time (walk 21%). A rejection of 0.79 gets back to 0.5
about half the time, and then half of those still break the origin.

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


