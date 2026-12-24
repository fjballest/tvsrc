# EQH / EQL study: when do EQHs / EQLs get taken? (MNQ, 2022-01 to 2026-12-24)

## Data and definitions

- MNQ 1m: tvsrc MNQ.m1 csv (to 2026-11-24, +273 to match the Mar contract) plus DayJournalNQ
  MNQ-261118.m1 (to 2026-12-24 16:50 UTC). Resampled to 5m, 15m and 1h.
- EQH / EQL as in ICTlevels: pivots 3/3, two pivots within 0.10 x ATR14 of the timeframe form an equal
  level, 30 candidates per side (no 3-candle-swing matching, no daily EQs). Taken = price trades through
  the level by at least one tick.
- Baseline: every plain pivot high / low, measured from its confirmation. Both are compared at the same
  distance from price (in ATR), since distance decides most of it.
- Scripts (backtest/eqhl): eqstudy.py (build levels), an1.py (take rate by distance), an2.py (factors, excess over the
  distance-matched pivot baseline), an3.py (stacks of open EQs at 17:00 ET). Events after 2026-12-10 are
  left out of the statistics (not enough time to be taken).

## 1. Are EQs a magnet?

No more than any swing. Share taken within 24 hours / 5 days:

| TF | EQs | taken 24h | pivots at same distance | taken 5d | pivots |
|---|---|---|---|---|---|
| 5m | 5813 | 87.0% | 87.8% | 94.2% | 94.4% |
| 15m | 1932 | 77.2% | 79.1% | 89.3% | 90.0% |
| 1h | 450 | 62.0% | 59.8% | 78.7% | 78.0% |

In every distance bin the two agree within a few points. Most levels get taken simply because they
are close; that is true of any high or low, equal or not (same result as the OTE study: levels behave
like a random walk unless the context adds something).

## 2. What changes the odds (15m, take within 24h, minus the expected rate for that distance)

| Factor | EQs | Plain pivots | Note |
|---|---|---|---|
| 3+ touches | -15.5 (n 83) | n/a | 5m: -14.1 (n 326, se 1.8). Triple tops / bottoms hold longer |
| Swings >100 bars apart | -9.0 | n/a | 5m: -4.0. Old, wide EQs hold longer |
| Formed in NY PM (13-18 ET) | -21.4 | -14.1 | night / weekend gap in the 24h |
| Formed on Friday | -20.2 | -15.3 | weekend; at 5 days it is normal |
| Formed in Asia / London | +5 | +4 to +7 | taken in the next NY session |
| Christmas / Thanksgiving weeks | -3.6 / -9.6 (n ~48) | -4.1 / -3.4 | slightly fewer takes, small samples |
| With or against the 24h trend | -4 / +3 | 0 | not significant |
| Volatility regime (ADR vs 100d) | ~-2 | 0 | nothing |

The only EQ-specific effect is negative: the more touches (and the wider apart), the less likely
the level is run soon. Session and weekday matter equally for any swing.

## 3. Stacks left behind, and "take them all at once"

Snapshot at 17:00 ET each day: EQs (15m) formed in the last 5 days and still open, per side.

| Open on a side | Cases | Farthest (ADR) | All taken 1d | 3d | 7d | Next-day range / ADR |
|---|---|---|---|---|---|---|
| 1 | 750 | 0.64 | 26% | 42% | 59% | 1.01 |
| 2 | 265 | 1.36 | 9% | 20% | 36% | 1.04 |
| 3 | 66 | 1.60 | 12% | 21% | 41% | 0.96 |
| 4+ | 11 | 2.09 | 9% | 18% | 18% | 0.80 |

- A stack does not precede an expansion: the next day's range is the normal 1.0 ADR, and the best 3
  days 1.3-1.4 ADR, whatever the count. 5m gives the same.
- Whether all get taken depends only on how far the farthest is: at the same distance, plain-pivot
  stacks are cleared at the same rate (0.75-1 ADR: 16% in 1 day, 32% in 3, 50-53% in 7).
- When a stack is cleared within a week, EQ stacks 0.75-1.5 ADR away went in one move a bit more often
  than pivot stacks: 43% within 8h of the first take (n 54) vs 17%. Suggestive only; it says how they
  go once they go, not when.

## 4. Christmas weeks before

EQs (15m) formed in the week before Christmas and still open on the last day before it:

- 2022: none.
- 2023: two EQLs (12-20, 12-22), both taken on 2 Jan, the first session of the year.
- 2024: EQL 12-24 taken 12-27; an EQH from 12-18 stayed until June.
- 2025: EQL 12-24 taken 12-29; EQLs from 12-17/18 taken 20 Jan and 4 Feb.

## 5. This week (price 28327.5 at 16:50 UTC, ADR ~750)

Open EQLs below: 28182.75 (0.18 ADR), 28115 (0.27), 28057.25 (5m, 0.34), 27577.75 (1h, 0.95),
27370.75 (Fri 18, 1.22). Nothing open above. Historical odds for a stack whose farthest is ~1.2 ADR
away: about 5% all in 1 day, 20% in 3 days, 45-48% in 7. The near ones (under 0.35 ADR) usually go
within a few sessions (35-55% in 1 day, 60-80% in 3 at that distance), holidays a little slower.
