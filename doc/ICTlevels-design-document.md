# ICTlevels design document

Oct 18, 2026 · @Francisco

## Overview

ICTlevels is a Pine Script v6 overlay that draws time-anchored ICT reference levels on NQ (New York time) and DAX (Madrid time) charts. It computes no signals, raises no alerts and runs no backtest: it plots levels and leaves their reading to the trader.

Every object is placed with `xloc.bar_time`, so lines and labels survive timeframe changes and are re-anchored to the right margin on each update. All logic is gated by `tfok` (chart timeframe of 1 hour or lower) and, per module, by narrower limits shown below.

| Module | What it draws | Chart timeframe |
| --- | --- | --- |
| Days and weeks | Day vertical lines, running day high and low, equilibrium (eq), midnight open (M.O.), day/week high-low labels, REHs/RELs | 1h or lower |
| Sessions | Asia, London, NY AM and NY PM high and low lines, optional rectangles, labels on unbroken levels | 1h or lower |
| Premarket range | Range high and low, start and end vertical lines, quadrants, stddevs | 5m or lower |
| NDOG / NWOG | New day and new week opening gap hi/lo lines and labels, optional combining of nearby gaps | 1h or lower |
| RTHOG | Regular trading hours gap: settlement, open, CE, quadrants, stddevs, with a hint from 15 minutes before the open | 15m or lower |
| EQH / EQL | Unswept equal highs and lows from the chart timeframe and from daily swings | 1h or lower |
| Months | High, low and close of the last three months | 1h or lower |
| Status table | Active session (and phase), macro and silver bullet names, object cap warning | 1h or lower |
| Important time lines | Vertical lines at a list of New York times (`dotimes`, off) | 15m or lower |
| Flat candles | Untaken flat tops and bottoms of m15, h1, h4 (and chart) candles | 4h or lower |

## Platform setup

The script has its own timezone, `tz`, and ignores the chart timezone setting. Set the platform timezone to New York for NQ and Madrid for DAX so the clock you read matches the times the script uses.

`useUS` picks the market: the Zone input forces US or EU, and Auto selects EU when the symbol description or ticker contains DAX, GERMANY or FDX. `tz` is then `America/New_York` or `Europe/Madrid`.

All time-of-day logic works on `tsec`, the open time of the bar in seconds since midnight in `tz`, computed with `hour(time, tz)`, `minute(time, tz)` and `second(time, tz)`. No `timestamp()` call is used, so daylight saving changes are handled by the timezone and there is no dependency on the exchange timezone. `dow` is the day of the week in `tz`, and `newDay` and `newWeek` come from its changes between bars.

| Window | US (New York) | EU (Madrid) |
| --- | --- | --- |
| Regular trading hours (market) | 0930-1615 | 0900-1730 |
| New day opening gap | 1700-1800 | 2300-0000 |
| Asia | 2000-0000 | 2300-0600 |
| London | 0200-0500 | 0800-1300 |
| NY AM | 0700-1130 | 1330-1800 |
| NY PM | 1330-1600 | 1900-2200 |
| Premarket (Auto) | 0700-0900 | 0630-0830 |
| Silver bullet | 0300-0400, 1000-1100, 1400-1500 | 1000-1100 |

Macros are ten fixed windows per market. The names and times sit in the arrays `mNames` and `mTimes`.

| # | US name and window | EU name and window |
| --- | --- | --- |
| 1 | NYpre 0740-0810 | Dax7 0700-0710 |
| 2 | NYAM.1 0850-0910 | Dax8 0750-0810 |
| 3 | NYAM.2 0950-1010 | DaxOpen 0850-0910 |
| 4 | NYAM.3 1050-1110 | Dax10 0955-1010 |
| 5 | NY.lunch 1150-1210 | Dax11 1050-1110 |
| 6 | NYPM 1310-1340 | DaxTapas 1245-1310 |
| 7 | NYLast 1515-1530 | Dax17 1650-1710 |
| 8 | MOC 1545-1600 | NYopen 1515-1540 |
| 9 | LDN.1 0230-0300 | Dax19 1850-1910 |
| 10 | LDN.2 0403-0430 | DaxLunch 1350-1410 |

The EU Asia window runs 2300-0600 Madrid time, and the EU "NY" windows are fixed Madrid clock times. US and EU switch daylight saving on different dates, so for about two weeks a year the New York open falls an hour away from those Madrid times.

## Inputs

Inputs are grouped by module, and related controls share a row with `inline`. Colors, line styles and widths are configurable for every level type. Style strings are turned into Pine line styles by `getstyle()` and label sizes by `getsize()`.

| Group | Inputs and effect |
| --- | --- |
| Enable / Filter | The feature switches, first in the dialog: months (`domonth`), TGIF (`dotgif`), sessions (`doses`) and EQH / EQL (`doeqhl`) on one row; NDOG / NWOG / RTHOG (`dondog` / `donwog` / `dorthog`) on another; premarket range (`dopremarket`) and flag macros (`domacrobg`, on, color `macrobgcolor` in Macros and Important Times) on another; attenuation (`attLvl`, 0 to 4, default 2, first). `dogaps` is no longer an input: it is `dondog or donwog or dorthog` (NinjaTrader `DoGaps` getter, Tradovate the same expression). Their groups below keep the other settings of each feature |
| Time & Settings | Zone (Auto, US, EU); offset for margin labels (`xoff`, bars between the last bar and the labels); show object cap warning (`showcap`) |
| Month Settings | Colors for max, min and close; line style and width |
| Day Settings | Number of days (`ndays`, capped by the object budget); day and week vertical lines; day max/min colors, style and width; label unbroken day max/min and its size; REH/REL labels with a tolerance in daily ATR; equilibrium line; day open (midnight open) line; yesterday (`doyday`, style `ylnsty`, width `ywid`, color `ycol`) |
| TGIF | The two retracement fractions (`tgp1` / `tgp2`, 0.2 / 0.3); how near price must be to the week high / low for a displacement (`tgnear`, 0.4 of the range); up / down colors, style and width; text size (`tglblsize`, normal) |
| Session Settings | How many sessions to keep (`nses`); session rectangles, their transparency and `rectbord` (outline only: `border_color` is the session color at `rtransp / 2`, `border_width` 2 and `bgcolor` transparent; NinjaTrader `RectBorderOnly`, the outline brush gets half the transparency and `OutlineStroke.Width` 2; Tradovate `rectbord`, four solid 2 px line segments, `Gfx.outline`, since a line color ignores alpha); no rectangles at or under a timeframe (default 5m), nor on 1H and above (`rectOn` needs `tfsecs < 3600`); session max/min colors, style and width; label unbroken session max/min and its size; Asia, London and NY colors on one row |
| Gaps and Ranges | How many gaps to keep (`ngaps`); NWOG quadrants (`wgapq`, off) with their minimum size of the whole gap (`wgapqmin`, 100; Ninja `DoNwogQ`, `NwogQMin`); NDOGs of Monday and Friday only (`ndogmf`, off: every NDOG is created with `mf` set when its close is on a Monday or a Thursday, and a new NDOG replaces the previous one in `dgaps` when that one is not `mf`, so the latest always stays; Ninja `NdogMonFri`); RTHOG quadrants and stddevs with their minimum sizes and count; RTHOG octants (`dorthogoct`, on); gap rectangles; combine gaps with a tolerance in daily ATR; line style, width and color for NDOG, NWOG, RTHOG (old and current), quadrant and stddev lines; extend old RTHOG lines |
| Premarket Range | Number of ranges that get quadrants and stddevs; Auto or Manual range with a session input (default 0700-0900 in `tz`); quadrants and stddevs with minimum sizes; stddev count; line color (red by default), width and the quadrant, CE and stddev styles; label size; tolerance for combining labels with RTHOG |
| Equal Highs / Lows | Also from the daily chart; pivot lengths for the chart and daily; tolerance in ATR; levels kept per side; colors (green EQH, red EQL), line style and width; label size |
| Macros and Important Times | Show the current session, macro and silver bullet names in the top-right table; optional background color during macros |

`ndays`, `nses` and `ngaps` are upper bounds: the object budget can reduce them, and the table says so.

## Data structures

Each concept is a user-defined type. An instance holds both the price and time data of the level and the handles of the chart objects drawn for it, so deleting the instance means deleting its objects first.

| Type | Role | Key fields |
| --- | --- | --- |
| `Sty` | Line style bundle | `sty` (style string), `wid`, `col` |
| `ZoneInfo` | A recurring time window | `name`, `ss` and `es` (start and end in seconds of day), `sty` |
| `Zone` | One instance of a day, a session or a premarket range | `tstart`, `tend`, `op`, `hi`, `lo`, `hit` and `lot` (times of the extremes), `hidonet` and `lodonet` (time each extreme was taken), `extendt`, flags `isday`, `isweek`, `dead`, `drawmaxmin`, `drawrect`, `drawvlines`, `drawlbl`, week extremes `pwhi` and `pwlo`, REH/REL modes `hmode` and `lmode`, line, label and box handles, and the arrays `qlines`, `qlabels`, `sdlines`, `sdlabels`, `sdnames` for premarket quadrants and stddevs, and `xhi` / `xlo` (auto stddevs) |
| `Gap` | A new day or new week opening gap | `name`, `tstart`, `hi`, `lo`, `isw`, line, label and box handles; combining state `n` (gaps grouped), `nd` (NDOGs merged into a NWOG), `show`, and the combined levels `uhi`, `ulo`, `ut` |
| `RTHOG` | One regular trading hours gap | `tstart` and `cl` (settlement), `tend` and `op` (open), handles for the settlement, mid, open and quadrant lines and labels, a box, the arrays `po3lines`, `po3labels` and `po3names`, the day extremes `xhi` / `xlo` (auto stddevs), the octant arrays `oclines` / `oclabels` with `noon`, and `isold` |
| `Piv` | A swing high or low | `p` (price), `t` (time), `eq` (it became an equal level), `ln`, `lb` |
| `MonLn` | A month line and its label | `ln`, `lbl` |

Global state is declared with `var` so it persists across bars.

| Variable | Type | Content |
| --- | --- | --- |
| `days` | `array<Zone>` | The last `ndaysEff` days, oldest first |
| `zones` | `array<Zone>` | Asia, London, NY AM and NY PM instances, up to `nsesEff` |
| `premarkets` | `array<Zone>` | Premarket range instances, up to `nsesEff` |
| `actz` | `array<Zone>` | Zones still growing: the only ones updated on every bar |
| `monz` | `array<Zone>` | Ended zones whose high or low has not been taken yet: only watched for sweeps |
| `dgaps`, `wgaps` | `array<Gap>` | Completed NDOGs and NWOGs, up to `ngapsEff` each |
| `ndog` | `Gap` | The gap under construction between the 17:00 close and the 18:00 open |
| `rthogs` | `array<RTHOG>` | Recent regular trading hours gaps; the last is current and the one before is drawn in the old color |
| `hpv`, `lpv`, `hpvD`, `lpvD` | `array<Piv>` | Candidate and equal highs and lows, for the chart timeframe and for daily swings |
| `mls` | `array<MonLn>` | Nine month lines (max, min, close for three months) |
| `zinfos`, `macros`, `sbs` | `array<ZoneInfo>` | Session, macro and silver bullet windows |
| `tbl` | `table` | Top-right status table |

## Execution pipeline

Pine runs the whole script once per historical bar and once per realtime tick, so the design keeps per-bar work small. Every bar inside the processing window only updates state. Objects are created and moved only when `finalBar` is true.

&#91;embedded content: execution pipeline · per bar versus last bar\]

**Processing window.** `winEnd` is `timenow`. (The former "compute for historic data use" option read the visible range, which makes TradingView rerun the script on every scroll or zoom; it was removed.) `spanMs` is 1.5 times the number of days covered by the larger of `ndaysEff` and `ngapsEff`, plus a margin. `inWin` is true for bars between the two, and `finalBar` is true on the last of them (`barstate.islast`). Bars outside the window cost almost nothing.

**Gates.** `tfok` (chart timeframe of 1h or lower) guards almost everything; the flat candles use `fcok` (4h or lower) instead, so a 4h chart shows its h4 flats. `preOn` also requires 5m or lower and `rthOk` 15m or lower, so a module silently stops at coarser timeframes.

**Initialisation.** The two `barstate.isfirst` blocks build the `ZoneInfo` windows, the macro and silver bullet arrays and the status table.

**Cost control.** Only `actz` zones are updated per bar. A zone moves to `monz` when it ends and is dropped when its high and low are both taken or it falls out of the day budget. Combining gaps, label merging, month lines and the table are derived from state on the last bar, so they never accumulate drift.

## Module logic

### Days and weeks

On `newDay` a `Zone` with `isday` set is created. The previous day is closed by `endZone`, which stamps `tend` and moves the zone to `monz` so it is watched until its high and low are taken. The day before that gets `extendt`, which stops its equilibrium line. If the new day is the first of a week (`newWeek`), the running week extremes `pwhi` and `pwlo` restart; otherwise they carry the maximum and minimum of the days of the week so far. A day's high label reads "week high" when it is at or above `pwhi`, and "day high" otherwise (same for lows). Beyond `ndaysEff` days the oldest zone is killed.

**Yesterday** (`doyday`, [YDAY]). On `newDay` the day that ended gets `yday` (and the previous yesterday loses it, with `yclear` deleting its objects), unless it is a Sunday zone: the Sunday evening belongs to Monday's trading day, so on Monday yesterday stays Friday. `live()` includes `yday`, so the zone is refreshed on the last bar. In `refresh`, `ycont` draws, for a taken high (low), a line from `hidonet` (`lodonet`) to the right edge in `ycol` at rank 2 with the label PDH (PDL), like a taken month max / min. Yesterday's open and close come from one `request.security` on `D` (`open[1]`, `close[1]`, `time[1]`, `time`, lookahead on, as the months): `drawY` draws them on the last bar from the start of yesterday's daily candle (PDO) and of today's (PDC) to the right edge, rank 1. The daily candle is the trading day, so PDC is the settlement and not today's midnight open. The budget reserves 4 lines and 4 labels (`lnYday`). NinjaTrader takes the open and close from the primary series sessions (`Bars.IsFirstBarOfSession`: `sesO` / `sesT0`, `ydO` / `ydC` / `ydT0` / `ydT1`), Tradovate from its day bars (`S.ydb`).

`markRel` implements REHs and RELs. It compares every pair of unbroken day highs (and lows) within a tolerance of `reltol` times the daily ATR. Within a cluster the highest high keeps its label and reads "day REHs" (mode 1), the others lose it (mode 2). Lows work the same way in reverse. The lines are never hidden.

### TGIF

ICT's TGIF ("thank God it's Friday"): when the week candle made a displacement and has not formed its final wick, a retracement of 20% - 30% of the week range is expected on Friday, or on Monday when it did not happen on Friday. The week candle is tracked from `newWeek` (`twO`, `twH`, `twL`). `tgEval` calls it a displacement up (down) when the close is within `tgnear` of the range from the week high (low), whatever the body, so a solid candle and one with a long wick on the other side both count. On the first bar of Friday the week so far is tested; if it qualifies, `TGIF20` and `TGIF30` are drawn from the start of Friday, measured down from the week high in red (bullish week) or up from the week low in green (bearish week). On Friday they follow new week extremes until price reaches the first level, then stay fixed. When the week closes displaced and the retracement did not happen on Friday (the Friday levels were not armed or not reached), the levels of the final week are drawn on Monday, from the start of the new week until Tuesday. Outside those days the levels are removed, so they show only while they apply. They use two lines and two labels of the object budget (`lnTg`).

### Sessions

For every `ZoneInfo` in `zinfos`, `starts()` fires on the bar that contains the start instant and creates a zone. `ends()` fires on the bar that contains the end instant, or when the session was left (data gaps), and works for overnight windows because it runs on `tsec` modulo a day. While a zone is in `actz`, `upd()` extends its high and low and records the bar times of the extremes. A session level is labelled only until it is taken.

### Premarket range

The range is a `Zone` from `premarket`, drawn with start and end vertical lines. Its window is `0700-0900` in `tz` by default, or the Auto times (07:00-09:00 for US, 06:30-08:30 for EU), or a manual session string. On the last bar the newest `pmkeep` ranges call `pmdraw`, which builds quadrants at 25%, 50% and 75% of the range when a quarter of it exceeds the minimum size, and stddev lines above and below the range. The stddev unit is the range divided by 8, 4, 2 or 1, taking the first that exceeds the minimum, and `pmpo3num` lines are drawn per side. With `pmauto`, the latest range (`pmdraw(z, auto)`) draws `sdCount` lines per side instead: at least `pmpo3num`, and every stddev reached by `xhi` / `xlo` (the extremes after the range end, updated per bar until `tclose`) plus the next one, capped at 40. The names ("+1", "-1"...) are kept in `sdnames`. `pmdraw` always draws the range high and low, even when the range is too small for quadrants or stddevs, as solid lines in the premarket color (red by default) and width, labelled "PMKT hi" and "PMKT lo"; they live in `qlines` and are cleared with the rest. Older ranges call `pmclear`.

### NDOG and NWOG

The gap is built in `ndog`. At the bar before the gap window opens (`gapCloseBar`) or on the opening bar, the settlement price becomes one edge. A Friday or Sunday gap is a NWOG, any other is a NDOG. A fallback creates the NWOG when Sunday follows Friday with no bar in the gap window. On `gapEndBar`, `gend` takes the open as the other edge, orders `hi` and `lo`, names the gap with its date, draws it and pushes it to `dgaps` or `wgaps`, dropping the oldest beyond `ngapsEff`. With `wgapq`, on the last bar `gright` / `gcomb` call `gquads` with the levels they draw (`hi` / `lo`, or the combined `uhi` / `ulo` from `ut`): a NWOG at least `wgapqmin` tall keeps three lines and labels in `qlines` / `qlabels` (attenuation rank 1, width 1, NWOG line style), created once and moved after; `lnGaps` reserves 3 more lines per NWOG kept. NinjaTrader: `GQuads` from `GDraw` (tags `q1`-`q3`); Tradovate: in `drawGap`.

### Combining gaps

When `combgaps` is on, the last bar runs `combineGaps` with a tolerance of `combtol` times the daily ATR. `gcluster` repeatedly merges gaps whose ranges overlap or are within the tolerance into groups, by relabelling a component id until nothing changes. The oldest gap of each group draws the outer levels (`uhi`, `ulo`, from `ut`) and counts the group in `n`, and the rest are hidden. Then every visible NWOG is compared with every visible NDOG: if both of its edges are within the tolerance of the NWOG's edges, the NDOG is hidden and counted in the NWOG's `nd`. `gname` builds the text from that state: NDOG, NWOG, NDOGx3, NWOGx2 or NWOG+NDOG, without the date. `glabels` adds the part and then the date of the gap that draws the level: one label in the middle ("NDOGx3 14O") when high and low are within the tolerance, otherwise "NDOGx3 hi 14O" and "NDOGx3 lo 14O".

### RTHOG

The gap runs from the settlement of the last regular session bar (`mktClose`) to the next open. At the close a new `RTHOG` is created with `rstarts`, which draws the settlement line. The settlement is `close[1]`, unless the close instant falls inside the bar (`rthMidClose`: `dClose`, seconds from the bar open to `market.es`, between 0 and `tfsecs`, as on 2m / 4m / 10m charts aligned to 18:00): then it is the close of the last 1m candle ending at that instant (`ltCloseBefore`), from one `request.security_lower_tf` of 1m `[time, open, close]` (the chart timeframe when off: RTHOGs off, 1m or less, or above 15m). Likewise the open on `rthOpenBar` is the open of the 1m candle starting at the open instant when that is inside the bar (`rthMidOpen`, `ltOpenAt`). NinjaTrader: a 1m series (`BarsArray[4]`, `On1mBar` keeps `m1Settle` / `m1Open` with their times), used when the close / open lies inside the primary bar. Tradovate has no lower timeframe data and keeps the chart bar prices. From 15 minutes before the open (`rthStarting`) `rends` is called on the final bar with the current close as a hint, and on the open bar (`rthOpenBar`) with the real open, which fixes it. Each call deletes and rebuilds the CE, open, rectangle, quadrant and stddev lines, so the hint follows the price. Quadrants are placed at 25% and 75% of the gap. With `dorthogoct`, `roct` adds octants at 1/8, 3/8, 5/8 and 7/8 of the gap when an eighth exceeds `rthogqmin`, from the open to `noon` (12:00 in `tz` on the RTHOG day, or the right edge before it); on the last bar `octRight` moves them to the right edge capped at noon, and they are deleted at the next close with the quadrants, so only the latest RTHOG has them (4 more lines in the budget). Stddev labels and names come from `sdName(i, u, r, sgn)`: the distance from the edge in whole ranges, `i * u / r` with up to three decimals, for example "RTHOG+0.25", "RTHOG-1.5", "PMKT+1". Stddevs use the same rule as the premarket range: the step is the first of the range / 8, / 4, / 2, the range or twice the range larger than the min size (`rthogpo3min` / `pmpo3min`; Ninja `StdUnit`, Tradovate `sdStep`), else none. With `rthogauto`, `rends` starts the day extremes `xhi` / `xlo` at the open (or hint) bar, they are updated per bar until `mktClose`, and the latest RTHOG calls `rpo3` again on the last bar, drawing `sdCount` lines per side (at least `rthogpo3num`, every stddev reached plus the next one, at most 40); names in `po3names`. The object budget reserves 12 more lines for each auto option. The current gap is drawn in the current color, the previous one in the old color, and older ones are reduced by `setOld` to short ticks around the close and open, optionally extended to the right. The gate `rthOk` requires 15m or lower, the last 5000 bars, and no Sunday bar.

### Stddev label merging

`combinePo3` runs on the last bar when the premarket range and the RTHOG both exist. It renames each stddev label from the names stored with the lines (`po3names`, `sdnames`; the counts above and below can differ with auto) and, if a pair of lines is within `pmctol` times the daily ATR, writes one label such as "RTHOG+0.5 PMKT+1" on the RTHOG line and empties the other.

### EQH and EQL

Pivots come from `ta.pivothigh` and `ta.pivotlow` on the chart timeframe and, with `doeqd`, from a daily `request.security` call that reads only the previous completed daily bar (`[1]` with `lookahead_on`), so nothing repaints. The tolerance is `eqtol` times the ATR of the same timeframe. `addPiv` merges a new pivot into an existing one within tolerance and marks it `eq`, keeping the more extreme price. `sweepPivs` removes a pivot when the price takes it: an unconfirmed candidate gets the tolerance as slack, a confirmed equal level none. `trimPivs` keeps `eqkeep` equal levels and at most 30 candidates per side. Only equal levels are drawn, by `drawEq`. A `Piv` also keeps `pl` / `pr`, the prices of the left (first) and right (latest) swing (for a 3-candle match, the swing and the new pivot); `drawEq(arr, isHigh, sfx, c)` labels it `eqH` when `pr > pl` (`eqL` when `pr < pl`, for lows), else `EQH` / `EQL`, plus `sfx` (" D" for daily). Ports: Ninja `IPiv.pl` / `pr`, `DrawEq`; Tradovate `pl` / `pr` on the pivot objects, `drawEq` in `render`.

With `doeq3`, 3-candle swings (`ta.pivothigh` / `ta.pivotlow` with one bar on each side) are also kept, at most 60 per side, and `sweep3` drops them once price trades beyond them. When a new chart pivot is added as a candidate, `eq3` looks for an earlier unswept 3-candle swing with exactly its price, or at most `eq3pts` points beyond it (above for highs, below for lows). On a match the pivot becomes an equal level at the swing price and time. This catches equal lows such as a small swing low followed later by a pivot low at the same price, which the ATR tolerance and the pivot length can miss.

### Flat candles

`[FC]`, switch `doflat`. A flat top (bottom) is a candle whose high (low) is within `fctol` points (NQ scaled, 0 by default) of its body. `fcHTF(tf, on)` calls `request.security` only when the time frame is on and not below the chart's, for the previous HTF bar with `lookahead_on` (`[1]`), so an m15 / h1 / h4 candle is seen on the first chart bar after it and nothing repaints; with `fcself` the chart candle is flagged at its own (confirmed) bar. The flat code is gated by `fcok` (chart of 4h or lower), not `tfok`, and `fcDraw` runs in its own last-bar block. `fcFlag` tests the candle and `fcAdd` adds a `FlatC` (price, candle open time `t0`, last chart bar time `t1`, time frame seconds and name, side): a flat within `fctol` of an untaken one on the same side replaces it when its time frame is higher, and is dropped otherwise; at most `fcmax` per side are kept (oldest dropped). The line on the candle (`cl`) is drawn when the flat is added. `fcTake` removes the flats the bar takes (`cH` above a top, `cL` below a bottom, by more than `fctol`); with `fckeep` the last N stay as their `cl` line, ended at the taking bar, one rank fainter. On the last bar `fcDraw` draws the margin line (`fcback` bars back to `tright(xoff)`) and the bold label "Flat ↓ h1" / "Flat ↑ m15". After the zone labels are drawn (after `xRank`), `fcMerge` / `fcMergeIn` move the label of a flat at the price of a shown day / session high / low or body label (within `max(fctol, 1 tick)`; sessions first, then days, the high / low label before the body one) into that label ("NY AM / week high + Flat ↓ m15") and empty the flat's own; one level, not a REH / REL. Ports: Ninja `FcMerge` (before the zone signatures: suffixes `hfl` / `lfl` / `bhfl` / `blfl`, part of `sig`, and `IFlat.merged`, which makes `FcDraw` remove the flat's label); Tradovate `fcDraw(G, i, merge)`, over the label texts that `drawZone` keeps in `z.fcT`. Flats are rank 0. Budget: `4 * fcmax + fckeep` lines, `2 * fcmax` labels. Ports: Ninja `IFlat`, `FcHtfBar` (extra 60 and 240 minute series, the 15 minute one shared; flats wait in `fcPend` for the next chart bar), `FcBar`, `FcDraw`; Tradovate `fcStep` (m15 / h1 / h4 candles built from the chart bars from the trading day start), `fcAdd`, drawing in `fcDraw` (from `render`, or `renderFc` on charts above 1h); above 1h the Ninja `OnBarUpdate` runs only `FcBar` / `FcDraw`.

### Months

One `request.security` call on `M` returns high, low and close of the previous three months, with the bar times. `drawMonth` creates each line once and then only updates it, extended to the right, with a label such as "max Sep".

Taken months (`[MON]`): a second `request.security` call on `D` runs `monTaken()` over the whole daily history, one day late (`[1]` values, `lookahead_on`, so nothing repaints). It builds month highs and lows from the daily bars (month key `monKey(time_close)`, year * 12 + month), keeps the last three completed months and flags a high (low) taken when a later completed day closes above it (below it) and the highest (lowest) open of its 15m candles is above it (below it); the 15m opens come from a `request.security_lower_tf` call nested in the daily request (`o15`, max / min per day). It returns the keys and flags newest first; `monTk(t, hi)` matches a month bar time (plus a week, safely inside the month) to them. `getm(..., tk)` draws a taken high / low in `monccol` at rank 2 (attenuation), recoloring on every last-bar update. Ports: Ninja adds a 15m series (`BarsArray[3]`); `On15mBar()` keeps the lowest / highest 15m open of the session (`dMo` / `dXo`) and on the first bar of the next session calls `MonTaken()` for the day that ended (`mTkH` / `mTkL` month keys, `GetM(..., tk)`). Tradovate keeps `mo` / `xo` (lowest / highest bucket open) on the chart-built day and sets `tkH` / `tkL` on the month bars when the day completes.

### Macros and table

Macro, session and silver bullet windows are tested with `inside(tsec)`. The session name is followed by the first phase of `phases` (Premarket, 1st hour, NY lunch, MOC, Final hour) that contains `tsecNY`, the bar time of day in New York, whatever the market ("NY PM · MOC"); with neither, the name of the last time of `tmList` ("NYMO"). With `dokzmac` the macros are named by their window ("macro 09:50-10:10", `kzHmc`). [TIM] Important times (switch `dotimes` in Enable / Filter; group Macros and Important Times: `timessty` / `timeswid` / `timescolor`, `timeslbl`, `timesdays`; the built-in list `tmList` "HHMM name", New York time, next to the session and macro times): parsed once into `tmSecs` / `tmNames`; on 15m and lower charts, a bar that contains one of the instants (in `tsecNY`) gets an `extend.both` line at the instant (`xloc.bar_time`) and a label at the previous bar's high (text above) or low (text below), the side the bar opened farther from; lines and labels older than `timesdays` days are deleted, and `lnTimes` reserves them in the object budget. Ports: Ninja `TimesBar` (drawn at the bar, `Time[0]`, as its session lines), Tradovate `S.tms` drawn on the last bar. During a macro the chart background can be tinted (`domacrobg`, only when the chart timeframe is below 15m), and the table shows the names of the active session, macro and silver bullet, plus a warning when the object cap forced limits.

## Function reference

Methods are called on their object (`z.refresh()`); plain functions are called by name. Every function that would otherwise return nothing ends in `true`, because Pine requires a return value for the script to compile.

### Drawing helpers

| Function | Behavior |
| --- | --- |
| `rmLine`, `rmLabel`, `rmBox` | Delete the object if it is not `na` |
| `tright(n)` | Time of `n` bars to the right of the current bar, used as the right edge |
| `sdate(t)` | Short date of time `t` in `tz`: day of the month plus F, S, O, N or D, or the three-letter month for the others (23O, 23Jul) |
| `timestr()` | `sdate(time)`, the current bar date |
| `mkLL(x1, x2, p, c, sty, w, txt, tc, sz)` | Creates a horizontal line and a left-aligned label at its right end, returns both |
| `setR(l, b, x, c)` | Moves the right end of a line and its label to `x` and recolors them |
| `tinyLbl(cur, show, x, y, txt, c, sz)` | Creates, moves or deletes a small label according to `show`, returns the label |
| `getstyle`, `getsize` | Convert input strings to `line.style_*` and `size.*` constants |

### Time windows

| Function | Behavior |
| --- | --- |
| `parseSecs(s)` | Converts "HHMM" to seconds of day |
| `mkZoneInfo(name, ival, sty)` | Builds a `ZoneInfo` from "HHMM-HHMM", or `na` if the name or interval is empty |
| `inside(z, t)` | Whether second `t` is inside the window, handling overnight windows |
| `starts(z)` | The current bar contains the window start |
| `ends(z)` | The current bar contains the window end, or the window was left between two bars |
| `mkZone(name, zi)` | New `Zone` seeded from the current bar |

### Zones

| Function | Behavior |
| --- | --- |
| `upd(z)` | Extends `hi`, `lo` and the times of the extremes with the current bar, no drawing |
| `refresh(z)` | Creates or updates every object of the zone from its state |
| `live(z)` | True when the zone still needs right-edge updates |
| `endZone(z)` | Stamps `tend` once, refreshes and moves the zone to `monz` if its levels are drawn |
| `kill(z)` | Marks the zone dead and deletes all of its objects |
| `runActive()` | Per-bar loop over `actz`: updates, ends or removes zones |
| `runMon()` | Per-bar loop over `monz`: records when each extreme is taken and removes finished zones |
| `markRel(arr, tol)` | Sets the REH/REL label mode of each day zone |
| `pmdraw(z)`, `pmclear(z)` | Build or delete the premarket quadrants and stddevs |

### Gaps

| Function | Behavior |
| --- | --- |
| `gmake(g)` | Draws the lines, labels and optional rectangle of a gap |
| `gend(g, xe)` | Closes the gap with the open price, orders the edges, names and draws it |
| `gname(g)` | Label text: plain, NDOGxN, NWOGxN or NWOG+NDOG, with the date |
| `glabels(g, h, l, tol, x)` | Two labels "name hi date" and "name lo date", or one centered "name date" when the levels are close |
| `gright(g, tol)` | Right-edge update when gaps are not combined |
| `gcomb(g, tol)` | Draws a gap with its combined levels, or deletes it when hidden |
| `gcluster(arr, tol)` | Groups gaps whose ranges overlap or lie within `tol` |
| `combineGaps(dg, wg, tol)` | Clusters both lists, hides NDOGs inside a NWOG, then draws all |
| `gquads(g, h, l, t, x)` | NWOG quadrants (25%, CE, 75%) of the levels drawn, when `wgapq` and `h - l >= wgapqmin`; else `killgq` deletes them |
| `kill(g)` | Deletes the objects of a gap |

### RTHOG

| Function | Behavior |
| --- | --- |
| `rstarts(g, c, t)` | Records the settlement and draws its line |
| `rends(g, opv)` | Sets the open (hint or final) and rebuilds the CE, open, box, quadrants and stddevs |
| `rquads(g)`, `roct(g)`, `octRight(g, c)`, `rpo3(g)` | Quadrant, octant and stddev lines |
| `killq`, `killoct`, `killpo3`, `kill` | Delete the quadrants, the octants, the stddevs or everything |
| `setOld(g)` | Replaces a gap by compact ticks |
| `right(g, c)` | Last-bar right-edge update with a color |
| `po3idx(k)`, `combinePo3(g, z, tol)` | Stddev label names and merging with the premarket range |

### Pivots and months

| Function | Behavior |
| --- | --- |
| `addPiv(arr, p, t, isHigh, tol)` | Adds a pivot or promotes an existing one to an equal level |
| `sweepPivs(arr, isHigh, tol)` | Removes pivots taken by the current bar |
| `trimPivs(arr)`, `dropFirst(arr, wantEq)` | Enforce the limits on equal levels and candidates |
| `drawEq(arr, isHigh, sfx, c)` | Draws or updates the equal levels, labeled EQH / eqH (EQL / eqL) plus `sfx` |
| `getm(m, t, p, c, txt)` | Creates or updates one month line and label |
| `drawMonth(idx, h, l, c, t, tc)` | Draws the three lines of one month |

## Object budget and performance

TradingView allows 500 lines, 500 labels and 500 boxes per script and silently deletes the oldest when they are exceeded. The script avoids that by computing, before anything is drawn, how many objects each enabled module can need.

| Step | Rule |
| --- | --- |
| Caps | `nsesEff` is `nses` capped at 40, `ngapsEff` is `ngaps` capped at 15 |
| Reserve | `lnReserve` and `lbReserve` add the worst case of months (9), gaps, RTHOG, sessions, premarket ranges and stddevs, EQH/EQL, plus 10 spare |
| Per day | `lnPerDay` and `lbPerDay` count the lines and labels one day needs given the enabled options |
| Days | `ndaysEff` is `ndays` limited by `(500 - reserve) / perDay` for lines and for labels, and at least 1 |
| Report | When anything was reduced `capped` is true, the table shows a warning, and the first bar logs the old and new values |

The design choices that keep it fast:

- Per bar, only `actz` is updated and `monz` is checked for sweeps. Both lists are short.
- No object is created or moved per bar except the RTHOG hint during the 15 minutes before the open.
- Right edges, combined gaps, premarket drawing, label merging, months and the table run only when `finalBar` is true.
- The processing window stops history work beyond roughly 1.5 times the number of days kept.
- Higher timeframe data comes from two `request.security` calls, daily for EQH/EQL and monthly for months, each with `lookahead_on` and a `[1]` or later offset so nothing repaints.
- RTHOG is limited to the last 5000 bars.

## Limitations and extension points

### Limitations

- The code has not been compiled or run in TradingView. Expect to fix small compile or runtime errors on first load.
- The platform timezone must match the market (New York for NQ, Madrid for DAX) for the clock to read as the script assumes. The DAX session windows are fixed Madrid clock times and drift against New York during the weeks when US and EU daylight saving differ.
- Modules stop at coarser timeframes: 1h for most, 15m for RTHOG, 5m for the premarket range.
- The budget is computed from the enabled options before drawing, so turning many options on reduces the number of days that can be kept.
- Combined gap levels are derived from the lists on each final bar. They are not stored, so scrolling in `visible` mode recomputes them.
- Equal highs and lows are detected only after the pivot is confirmed, so they appear `eqlen` bars late.
- An empty `for i = 0 to n - 1` loop runs backwards in Pine when `n` is 0, so every such loop needs an `n > 0` guard. This caused the blank chart when NDOGs or NWOGs were disabled.

### Extension points

- A new session: add a `ZoneInfo`, put it in `zinfos` and add its inputs. It is then created, updated, ended and drawn by the existing loops.
- A new macro or silver bullet window: add its name and time to `mNames`, `mTimes` or `sbTimes`.
- A new gap kind: create the `Gap` where `ndog` is built, push it to its own list, and add that list to `combineGaps`, the final-bar loop and the object budget.
- A new level family: add a type, a `var` array and a budget term, update its state on every bar, and draw it only in the `finalBar` block.

## Derived indicators

`tools/mklevelsderiv.py` generates `ICTgaps.txt` ("ICTgaps") and `ICTday.txt` ("ICTday") from `ICTlevels.txt`; rerun it after every change to ICTlevels and never edit the outputs. ICTday keeps the whole ICTlevels code: every feature is already gated by its switch, so a derivative turns the inputs it does not show into constants. ICTgaps, NWOGs, NDOGs and RTHOGs also drop the session, macro and silver bullet code, marked in `ICTlevels.txt` with `//#cut nses` ... `//#end` (session times and zone infos, macro and silver bullet tables, the session loop, the macro background and the session / macro / silver bullet name lookups of the table); the Zone code stays, since the premarket range uses it (shared helper `derive()` of `tools/mkfvgderiv.py`).

- NWOGs, NDOGs and RTHOGs (table `ONE` in the script): one kind of gap each, from the same source. Each keeps `COMMON`, the shared gap inputs (`ngaps`, `dogrect`, `grtransp`, `combgaps`, `combtol`) and its own (NWOGs: `wgap*`; NDOGs: `ndogmf`, `gaplnsty`, `gapwid`, `gapcolor`; RTHOGs: `dorthog*`, `rthog*`, `rgap*`, `lrgapcolor`, `extendgaps`, `dopremarket` and the `pm*` inputs), and turns off the ICTday switches and the other gap kinds (`dondog` / `donwog` / `dorthog` / `dopremarket` as needed).
- Both keep `attLvl`. ICTgaps shows Enable / Filter (gap and premarket switches only), Time & Settings, Gaps and Ranges and Premarket Range; the switches of the other features are constants off (`domonth`, `dolines`, `dodmaxmin`, `dodaylbl`, `doreh`, `doeq`, `doopen`, `dotgif`, `doses`, `dorect`, `doeqhl`, `doeqd`, `dozones`, `domacros`, `domacrobg`, `dosilver`). `dosmaxmin` / `doseslbl` keep their defaults (on) because the premarket zone uses them, with the session styles, `nses` and the day line style.
- ICTday shows everything but Gaps and Ranges and Premarket Range; `dondog`, `donwog`, `dorthog` and `dopremarket` are constants off.

## Bad data filter

Data errors can leave a candle with a huge wick (a bad print thousands of points away). `badatr` (Enable / Filter, 6 by default, 0 off; kept by ICTgaps and ICTday) treats a wick longer than `badatr` daily ATRs as one and takes the candle's high / low at its body. The daily request (`dSw`, moved before the zones) runs `clD` in the daily context: it cleans each daily candle against an RMA(14) of the cleaned daily true range (seeded with the first one) and returns the daily pivots of the cleaned highs / lows and that ATR as `datr`, so a bad print inflates neither. `clH` / `clL` clean other candles against `datr`: the chart candle as `cH` / `cL`, which replace `high` / `low` everywhere in the chart logic (zones, buckets, flat tops, week, TGIF, ranges, EQH / EQL pivots and sweeps), with `cAtr` (RMA(14) of the cleaned true range) in place of `ta.atr(14)`; and the three month candles of the M request, which now also returns their opens. `monTaken` aggregates the cleaned daily highs / lows. No request is added. NinjaTrader: `BadAtr`, `CH` / `CL` (series, index) and `Hc` / `Lc` (series in progress) for every high / low, `datr` and `cAtr` computed from cleaned candles instead of the ATR indicators. Tradovate: `badatr`, each chart bar cleaned at the start of `step`, so the day and month bars built from it and their ATR leave the bad print out.

**NQ reference sizes.** `nqscale` (on by default; kept by ICTgaps and ICTday) scales the inputs in points, which are set for NQ: `nqScale()` returns a hardwired factor for the chart instrument (its typical range relative to NQ: ES family 0.2, YM 1.3, RTY 0.1, DAX 0.7, NQ 1) and `var float sizeK` keeps it (1 when off or for an instrument not in the table). Futures match `syminfo.root` exactly; other symbols (CFDs, indices) match a `syminfo.ticker` prefix. The inputs are renamed `xxxIn` and the script uses `float xxx = xxxIn * sizeK`: `wgapqmin`, `rthogqmin`, `rthogpo3min`, `pmqmin`, `pmpo3min` and `eq3pts`. NinjaTrader: `NqScale`, `sizeK` from `Instrument.MasterInstrument.Name` (names of up to 3 letters exact, longer ones by prefix), applied where the sizes are used (`NwogQMin`, `RthogQMin`, `RthogPo3Min`, `PmQMin`, `PmPo3Min`, `Eq3Pts`). Tradovate: `nqscale`, `nqScaleOf(contractInfo)` (product name, or the contract without its month code) applied to the same six entries of `P` in `init`.

## Attenuation

`attLvl` (0 to 4) dims the drawings by rank, `[ATT]` in the code. `attE(rank)` gives the dimming steps of a rank (0 important, 1 normal, 2 minor): 0 at level 0; important 0, 1, 1, 2; normal 1 to 4; minor 2 to 5 for levels 1 to 4. `attL(c, rank)` takes `min(e * 0.18, 0.9)` of the remaining opacity from a color, `attW(w, rank)` lowers a width by 1 from 2 steps on (never below 1) and `attT(t, rank)` raises a fill transparency by `e * 20%` of what is left.

- Ranks are fixed per drawing (styles and call sites), except: `gsty()` restyles a gap on the last bar (NWOG and the gap flagged `imp` important, other NDOGs minor; `imp` is the newest NDOG, passed on to the gap that shows it when gaps are combined); `right(g, c, rk)` restyles the current and previous RTHOG (rank 0), with the quadrants and octants of the current one normal and its stddevs minor; old compact RTHOGs (`setOld`) are minor; on the last bar, with `attLvl > 0`, the last day's M.O. is important (older ones minor); day and session highs and lows take their rank from `lvlRank()` (see Level importance). NWOG lines keep rank 0 colors but take rank 1 widths and fill at levels 3 and 4 (`rkw` in `gsty()`). Months are normal.
- Session rectangles: `rtrF` (fill) is lighter at level 1; from level 2 on `rbord` forces the outline with `rtrB`, fainter each level, width 1 from level 3.
- Ports: Ninja `Attenuation` with `AttE` / `AttL` (brush opacity, cached) / `AttW` / `AttT`, `rtrF` / `rbord` / `rtrB` and `DRectB` for the outline; `IGap.imp` in `GDraw`, ranks in `RRight`, `SetOld`, `PmDraw`. Tradovate `attLvl` with the module functions `attE` / `attL` / `attW` / `attT`; Tradovate ignores line and text alpha, so `attL` blends the color into `attbg` (chart background, white by default) by the same fraction; `C.rtrF` / `C.rbord` / `C.rtrB`, `g.imp` in `drawGap`, ranks in `drawRthog`, `drawOldRthog`, `pmdraw`; the macro background transparency goes up by the `attL` fraction (`attTr`).

## Level importance and body levels

`[LVL]` in the code.

- Candles for the swing test are buckets of `max(15m, chart timeframe)`: `bkN` counts them and `bkH` / `bkL` keep the highs and lows of the last four. `upd()` stores the bucket of a new zone high (low) in `hbk` (`lbk`) and resets `hsw` (`lsw`) to 0 (unknown). When a bucket starts, `swTest()` decides the zones (days and sessions) whose extreme is two buckets back: swing (1) if the buckets before and after have a lower high (higher low), else -1.
- Flat tops / bottoms: the bucket arrays also keep open, close and start time (`bkO`, `bkC`, `bkT`) and `bkRng` is an EMA of the completed bucket ranges. `bkFlat(i, j, hi)` is true when two buckets have highs (lows) within one tick (consecutive candles with different highs are one high) and both upper (lower) wicks within that or 0.2 of their range. `swTest()` sets `hrel` (`lrel`) with the swing test, when the bucket of the extreme is flat with the one before or after; the label reads REH / REL and `lvlRank()` gives rank 0. The chart-candle version stays as well: globals `flatHi` / `flatLo` (this candle and the previous one, tolerance one tick, wicks within it or 0.2 of the range) set `hrelc` / `lrelc` in `upd()` when the candle of a new extreme, or the next one, is flat with its neighbor; label reh / rel (lowercase) when not REH / REL, rank 0. At rank 0 a REH / REL (either kind) gets width +2 and two `sizeUp()` steps, a plain swing +1 and one.
- Body taken: `bhtk` / `bltk`, set in `upd()` (active zones) and `runMon()` (ended ones) when price trades beyond the body level after it was decided (so not by the candles around the extreme). `bodyOk()` shows a body level (current zones included) while its extreme is untaken and beyond the body, and the body is not taken. A shown body level is solid, rank 0 (width 2, label `sizeUp()`), and its high (low) is dotted with rank at most 1; otherwise the high (low) has its own style and rank.
- REH / REL between levels: on the last bar `xMark()` collects the untaken highs (lows) of sessions and days and their shown body levels (`xCollect()`), and flags `hx` / `lx` / `bhx` / `blx` for any two of different zones within `max(2 ticks, 0.1 bkRng)`; levels within tol of each other are grouped (chains join) and a group with levels of two zones or more is a REH / REL: its outermost level carries one combined label (`hxt` / `lxt` / `bhxt` / `blxt`, e.g. "REH London + Asia body", names from `zName()`), the others get an empty label; all get the REH / REL emphasis. Labels put REH / REL (or reh / rel) first. Levels from the same candle at the same price (`ot`, the time of the extreme or of the body candle, and the price) have one origin (`org`): names of one origin are joined with " / ", origins with " + ". A group with one origin only (the Asia low that is the week low) is not a REH / REL: `hc` / `lc` / `bhc` / `blc` instead, the label "Asia / week low" (REH / REL or reh / rel first when one of them is flat), and `hcg` / `lcg` name the group; after `zLevels()`, `xRank()` restyles its members with the most important rank among them (`zSide(hi, frk)`, ranks stored in `hrk` / `lrk`). Ports: Tradovate computes the group ranks before drawing the zones (`frk` argument of `zSide`); Ninja stores them in `hfrk` / `lfrk` (part of `sig`).
- `swTest()` also sets the body level (`bhi` / `bht`, `blo` / `blt`): the highest (lowest) body of the bucket of the extreme and 2 buckets on each side, when the last of them completes (the arrays keep six buckets); `upd()` clears it when the extreme changes.
- On the last bar `zLevels()` walks sessions and then days, newest first: `zSide()` restyles each max / min line and label by `lvlRank()` (untaken swing 0: width +1, max 4, and `sizeUp()` of the label size; unknown 1; not a swing 1 for sessions, 2 for days; taken 1); `zBody()` draws or removes the body level when `bodyOk()`, at most `BODYMAX` (6) per side, reserved in the object budget (`lnBody`).
- Input `dobody` (Day Settings, on).
- Ports: the bucket arrays, `swTest`, `bkFlat`, the chart-candle flats, `xMark`, `bodyOk`, `zSide` and `zBody` keep the Pine names (Ninja `BkUpdate`, `ComputeFlats`, `SwTest`, `BkFlat`, `XMark`, `BodyOk`, `ZSide`, `ZBody`; buckets by bar open time, body lines start at the bar time of their bucket). Tradovate decides the shown body levels in `render` (a map, newest first, sessions then days) before drawing the zones. Ninja stores them in `bhOn` / `blOn` and redraws a zone when a signature of its level state (`sig`) changes, besides the live and dirty zones.

