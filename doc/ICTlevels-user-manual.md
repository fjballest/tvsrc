# ICTlevels user manual

ICTlevels is a TradingView overlay indicator (Pine Script v6) that draws ICT time-based reference levels on intraday charts of NQ (New York time) and DAX (Madrid time). It draws levels only: it gives no buy or sell signals, plots no series and has no alerts. Reading the levels and deciding what to do with them is up to you.

This manual describes what the indicator draws, how to read each element, and every setting in the settings dialog.

## 1. Overview

On a chart of 1 hour or lower, ICTlevels can draw:

| Feature | What it draws | Needs chart timeframe |
| --- | --- | --- |
| Day and week levels | Day and week vertical separators, day high and low, equilibrium (eq), midnight open (M.O.), "day high" / "week high" labels, REHs / RELs | 1h or lower |
| Month levels | High, low and close of the last three completed months | 1h or lower |
| TGIF | 20% and 30% retracement levels of a displaced week, on Friday (or Monday) | 1h or lower |
| Sessions (killzones) | Asia, London, NY AM and NY PM highs and lows, optional rectangles | 1h or lower |
| Premarket range | Premarket high and low with start and end lines, quadrants, CE and standard deviation projections | 5m or lower |
| NDOG / NWOG | New day and new week opening gaps, optionally combined when they sit at similar prices | 1h or lower |
| RTHOG | Regular trading hours opening gap: settlement, open, CE, quadrants and standard deviations | 15m or lower |
| EQH / EQL | Unswept equal highs and lows from chart swings and from daily swings | 1h or lower |
| Flat candles | Untaken flat tops and bottoms (no wick) of m15, h1 and h4 candles (optionally the chart's) | 4h or lower |
| Status table | Active session (with its phase), macro and silver bullet names, object cap note | 1h or lower |
| Important time lines | Optional vertical lines at a list of New York times (off by default) | 5m or lower (up to 15m) |

On 2h, 4h, daily or higher charts the indicator draws nothing.

ICTlevels is also available split in two, generated from it and always in sync with it:

- **ICTgaps** (`ICTgaps.txt`): only the gaps and ranges: NDOG / NWOG, RTHOG (with its settlement, quadrants, octants and standard deviations) and the premarket range. Its settings are **Time & Settings**, **Gaps and Ranges** and **Premarket Range**. The premarket high and low use the default session line style and labels (session max / min and labels on), as in ICTlevels.
- **ICTday** (`ICTday.txt`): everything else: month, day and week levels, REH / REL, TGIF, sessions, EQH / EQL, flat candles and the macros and events table. It has all the other settings groups.

Both together draw what ICTlevels draws (each with its own 500 object budget). Use one of the two pairs: ICTlevels alone, or ICTgaps with ICTday.

ICTgaps is also split in three, one kind of gap each, each with its own 500 object budget: **NWOGs** (`NWOGs.txt`, only the NWOGs), **NDOGs** (`NDOGs.txt`, only the NDOGs, with the Monday and Friday only option) and **RTHOGs** (`RTHOGs.txt`, the RTHOGs with their quadrants, octants and stddevs, and the premarket range, each with its switch). Each keeps the shared gap settings (gaps to keep, rectangles, combining) and Time & Settings. Use them instead of ICTgaps, next to ICTday.

## 2. Quick start

1. Add **ICTlevels** to the chart.
2. Set the TradingView platform time zone (chart settings, or the clock at the bottom right of the chart) to the market's time zone:
    - NQ: **(UTC-4/-5) New York**
    - DAX: **(UTC+1/+2) Madrid** (any Central European zone that follows the same daylight saving rules gives the same clock)

    The script always computes its times in New York or Madrid time, whatever the chart time zone is. Setting the platform to the same zone only makes the chart clock you read match the times the script uses.
3. Leave **Zone: US / EU / Auto** on **Auto**. Auto selects EU (Madrid times) when the symbol description or ticker contains "DAX", the description contains "GERMANY" or the ticker contains "FDX"; anything else is treated as US (New York times). If your DAX symbol is named differently, set the zone to **EU** by hand.
4. Choose a chart timeframe:

| Timeframe | What you get |
| --- | --- |
| 1m to 5m | Everything, including the premarket range. Session rectangles are hidden by default at 5m and below. |
| 6m to 15m | Everything except the premarket range. RTHOG is still drawn. |
| 16m to 1h | Day, week, month, TGIF, sessions, NDOG/NWOG, EQH/EQL and the table. No premarket range, no RTHOG. |
| 2h to 4h | Only the flat candles (h4 ones on a 4h chart). |
| Above 4h | Nothing. |

5. Leave the defaults on for a first look. On 5m or lower charts the default settings keep 46 days instead of 60 (see section 7); no cap warning is shown for that.

## 3. Market times used by the script

All times below are in the script's time zone: New York for US, Madrid for EU. Windows include their start and exclude their end.

| Window | US (New York) | EU (Madrid) |
| --- | --- | --- |
| Regular trading hours (RTH, used by RTHOG) | 09:30-16:15 | 09:00-17:30 |
| New day opening gap window (NDOG/NWOG) | 17:00-18:00 | 23:00-00:00 |
| Asia session | 20:00-00:00 | 23:00-06:00 |
| London session | 02:00-05:00 | 08:00-13:00 |
| NY AM session | 07:00-11:30 | 13:30-18:00 |
| NY PM session | 13:30-16:00 | 19:00-22:00 |
| Premarket range (Auto) | 07:00-09:00 | 06:30-08:30 |
| Silver bullet | 03:00-04:00, 10:00-11:00 and 14:00-15:00 | 10:00-11:00 |

By default ("Macros: hourly :50-:10 inside the killzones", on) the macros are :50 to :10 of every hour inside the London, NY AM and NY PM killzones, cut at their edges, and each one is named by its window, for example "MCR:0950-1010" or "MCR:1550-1600". With that switch off, the macros are ten fixed windows per market:

| # | US macro | US time | EU macro | EU time |
| --- | --- | --- | --- | --- |
| 1 | NYpre | 07:40-08:10 | Dax7 | 07:00-07:10 |
| 2 | NYAM.1 | 08:50-09:10 | Dax8 | 07:50-08:10 |
| 3 | NYAM.2 | 09:50-10:10 | DaxOpen | 08:50-09:10 |
| 4 | NYAM.3 | 10:50-11:10 | Dax10 | 09:55-10:10 |
| 5 | NY.lunch | 11:50-12:10 | Dax11 | 10:50-11:10 |
| 6 | NYPM | 13:10-13:40 | DaxTapas | 12:45-13:10 |
| 7 | NYLast | 15:15-15:30 | Dax17 | 16:50-17:10 |
| 8 | MOC | 15:50-16:00 | NYopen | 15:15-15:40 |
| 9 | LDN.1 | 02:30-03:00 | Dax19 | 18:50-19:10 |
| 10 | LDN.2 | 04:03-04:30 | DaxLunch | 13:50-14:10 |

The EU "NY" windows (NY AM, NY PM, the NYopen macro) are fixed Madrid clock times. The US and Europe change daylight saving time on different dates, so for about two weeks in spring and one week in autumn the real New York open falls one hour away from these Madrid times.

None of these windows can be changed in the settings, except the premarket range (Manual mode).

## 4. Features

### 4.1 Day and week levels

**What you see**

- **Day vertical lines**: a dotted blue vertical line at the first bar of each day. A day is a calendar day in the script's time zone, from midnight to midnight. On NQ the Sunday evening session (from 18:00) is a short day of its own.
- **Week vertical lines**: the first day of each week gets a dashed line instead of the dotted one, in the same color. The week starts with the first Sunday bar (NQ) or the first Monday bar after a Friday (DAX).
- **Day high and low** (green and red, solid): a line from the bar that made the day's extreme, extending right until price trades through it. Once taken, the line stops at the bar that took it and stays on the chart as history. The current day's lines grow with the day.
- **Day labels** on untaken highs and lows: "day high" / "day low", or "week high" / "week low" when the level is at or beyond the extremes of the earlier days of the same week. The label disappears when the level is taken.
- **Equilibrium** ("eq", dashed blue): the midpoint of the day's high and low. The current day's eq moves with the day. A completed day's eq extends through the following day and stops at its end.
- **Midnight open** ("M.O.", dashed black): the open of the first bar of the day, drawn across the day.
- **Yesterday** (black, solid, width 2, setting "Yesterday"): yesterday's levels work like the month levels. Once yesterday's high (low) is taken, its green (red) line still stops at the bar that took it, and from that bar a black line one rank fainter goes on to the right margin, labelled **PDH** (**PDL**). Yesterday's open and close are drawn as black lines labelled **PDO** and **PDC**: the open from the start of yesterday's daily candle and the close from the start of today's, both to the right margin. They are the open and close of the daily candle (the trading day, 18:00 to 17:00 New York on NQ), so PDC is the settlement and not the same price as today's midnight open. All four move to the new yesterday when a day starts. On Monday yesterday is Friday: the Sunday evening is part of Monday's trading day.
- **Swing highs and lows are emphasized**: an untaken day or session high (low) that is a swing high (low) is drawn 1 px wider with its label one size larger. It is a swing when the candle before and the candle after it have lower highs (higher lows), using 15m candles (or chart candles above 15m); this is decided when the candle after it completes. A day high or low that is not a swing (made at the edge of the day, or level with a neighbor candle) ranks as minor for attenuation.
- **Flat tops and bottoms** ("REL Asia", "REH day", "REL week", ...): when the 15m candle (chart candle above 15m) that makes a day or session high (low) and the one before or after it have the same high (low), within one tick (two consecutive candles with different highs are one high, not two), with almost no upper (lower) wick (within that tolerance or a fifth of the candle range), the label starts with REH (REL) instead of ending in hi (lo) and is emphasized like a swing: equal highs and lows like these are likely to be taken later. The same test on chart candles (on charts below 15m, also within one tick) labels it reh (rel), lowercase ("rel Asia"), when the 15m candles do not already make it a REH (REL); it is emphasized too, as it marks an important point of the lower timeframe. REH / REL levels (either kind) stand out one more step than a plain swing: 2 px wider and two label sizes up.
- **REH / REL between levels**: untaken day and session highs (lows), and their body levels, that are within the same tolerance of another one (2 ticks or a tenth of the average 15m range) are REHs (RELs) too, with the same emphasis. Their labels are combined into one at the outermost of them, naming every level of the group, e.g. "REH London + Asia body"; the other labels are hidden. Once a level is taken it is a plain taken level again. A level that is the high (low) of several zones at once, made by the same candle (the Asia low that is also the week low), is one level, not a REL: it gets one label naming them all, "Asia / week low" ("Asia / week body lo" for body levels), and the importance of the most important of them. Such a level can still be part of a REH / REL with other levels: "REL Asia / week + London".
- **Body levels** (same color, "day body hi", "Asia body lo", ...): while the high (low) of a day or session is untaken (the current one included, once the candles after it have closed), a line marks the highest (lowest) body around it: the 15m candle of the high (low) and two candles before and after it (chart candles above 15m), when that is below (above) the wick. Price often takes the body level and not the wick, so the body level is a reaction level of its own. The body level is the important one: a solid 2 px line with its label one size larger, while the high (low) itself is shown dotted, as a normal level. Price trading through it within the candles around the extreme only moves the body level; once price trades through it later, the body line is removed and the high (low) is solid and gets its importance back. It is removed once the high (low) is taken. The 6 most recent per side are drawn.

**How to use it**

Untaken day highs and lows are buy-side and sell-side liquidity: price tends to be drawn to them, and a sweep of a previous day's high or low is a common setup trigger. The "week high" / "week low" labels show which untaken levels are also the week's extremes so far. The midnight open is ICT's reference for the day's premium and discount: in a bullish day you look to buy below it, in a bearish day to sell above it. The previous day's equilibrium is a common reaction level the next day.

### 4.2 REH and REL labels

**What you see**

When two or more untaken day highs are within the tolerance of each other (default 0.05 x the daily ATR(14)), all their lines stay, but only the highest of them keeps a label, which then reads **day REHs** (relative equal highs). The others lose their label. Lows work the same way: the lowest keeps a **day RELs** label. When the prices are exactly equal, the most recent day keeps the label.

**How to use it**

Relative equal highs and lows are resting liquidity that price often runs before reversing. A "day REHs" label marks a cluster of stops above nearby highs; the label sits on the outermost one, which is the price that has to trade for the whole cluster to be taken.

REH/REL labels need "label unbroken day max/min" and the day max/min lines to be on.

### 4.3 Month levels

**What you see**

Three lines for each of the last three completed months: **max**, **min** and **close** (green, red, black, solid, width 3), labelled for example "max Sep", "min Sep", "close Sep". The high and low lines start at the start of their month, the close line at the start of the following month, and all extend to the right. The current month is not drawn. The lines roll over automatically when a new month starts.

A month max (min) is **taken** once a completed day after that month closes above it (below it) and at least one 15m candle of that same day opens above it (below it): price spent time beyond the level, it did not just poke through near the close. A taken max or min is then drawn in the close color (black) and dimmed one rank (minor instead of normal attenuation, so also 1 px thinner from attenuation 1 on). In TradingView the test uses the full daily history (with the 15m candles of each day); in NinjaTrader it uses the loaded 15m bars, and in Tradovate the loaded chart bars (chart candles instead of 15m ones on charts above 15m).

**How to use it**

Previous month highs and lows are higher timeframe liquidity and targets. The monthly close is a reference for whether price is trading above or below the last monthly settlement.

### 4.4 TGIF levels

ICT's TGIF ("thank God it's Friday") idea: when the week has made a strong one-directional move (a displacement) and has not yet formed its final wick, a retracement of 20% to 30% of the week's range is expected on Friday, or on Monday when it did not happen on Friday.

**What you see**

Two dashed lines labelled **TGIF20** and **TGIF30**:

- In a bullish week they are measured down from the week high and drawn in the "down" color (red by default).
- In a bearish week they are measured up from the week low and drawn in the "up" color (green by default).

**When they appear**

- **Friday.** On the first bar of Friday the week so far (from the start of the week to Thursday's last bar) is tested. It qualifies as a displacement up (down) when price is between the week high (low) and 40% of the week range below (above) it. The body does not matter: a solid candle and a candle with a long wick on the other side both count. If it qualifies, the levels are drawn from the start of Friday. While price has not reached the 20% level, they follow new week highs (lows), so they move up (down) with the week. Once price touches the 20% level they stay fixed.
- **Monday.** When the new week opens, the completed week is tested again. If it closed displaced and the Friday retracement did not happen (the Friday levels were not armed, or were armed in the same direction but the 20% level was never reached), the levels of the final week are drawn from the start of the new week until Tuesday starts. Monday levels are fixed.
- At any other time there are no TGIF lines. Friday's levels stay visible over the weekend until the new week opens, where they are either replaced by Monday levels or removed.

**How to use it**

The 20%-30% band is the zone where a Friday (or Monday) counter-move into the week's range is expected. Use it as a target for a retracement trade after a displaced week, or as a zone where the retracement may end and the weekly trend resume.

### 4.5 Sessions (killzones)

**What you see**

For each Asia, London, NY AM and NY PM session (times in section 3):

- **Session high and low lines** (green and red, solid, width 1) from the bar that made the extreme, extending right until price takes the level. Taken levels keep their line up to the bar that took them.
- **Labels** on untaken levels: "Asia hi", "Asia lo", "London hi", "London lo", "NY AM hi", "NY AM lo", "NY PM hi", "NY PM lo". The label disappears when the level is taken.
- **Session rectangles** (optional): a shaded box from the session start to its end, between its high and low, in the session color (Asia red, London green, NY blue) at 75% transparency. With **border only**, just its outline is drawn, 2 px wide and with half the transparency. By default rectangles are hidden on 5m and lower charts, and they are never drawn on 1H and higher charts.

The current session's lines and rectangle grow while it is in progress.

**How to use it**

ICT's killzones are the windows where the day's main moves tend to start. The Asia range high and low are often raided in London; the London high or low is often raided in the NY AM session. Untaken session highs and lows (the ones still labelled) are the liquidity pools to watch for a sweep and reversal, or as targets.

The "keep" count applies to all sessions together: the default of 20 is about five trading days of four sessions.

### 4.6 Premarket range

Needs a chart timeframe of 5 minutes or lower.

**What you see**

- **Start and end vertical lines** of the range, in the day line style (dotted blue).
- **Pre-mkt hi / Pre-mkt lo** lines and labels, in the session max/min style, from the extreme to the bar that takes it, stopping at the market close (16:15 New York, 17:30 Madrid).
- For the most recent range (or the last N ranges, setting "quadrants/stddevs for the last"):
  - **Quadrants**: lines at 25%, 50% and 75% of the range, labelled "PMKT dq", "PMKT ce" and "PMKT uq" with the date (for example "PMKT ce 20O"). Drawn only when a quarter of the range is larger than the minimum size (default 50 points, so the range must be over 200 points).
  - **Standard deviations**: lines above the high and below the low, 4 per side by default. The step is the range divided by 8, 4, 2 or 1: the first of these that is larger than the minimum size (default 50 points). Each label gives the distance from the range edge in whole ranges: "PMKT+1" is one full range above the high, "PMKT-0.5" half a range below the low, "PMKT+0.25" a quarter of a range above, and so on (with a step of 1/8: "PMKT+0.125", "PMKT+0.25", "PMKT+0.375"...). If even the whole range is not larger than the minimum, twice the range is used when that is larger (labels "PMKT+2", "PMKT+4"...); otherwise no deviations are drawn.
  - **PMKT hi / PMKT lo**: the range high and low are always drawn, even when the range is too small for quadrants or deviations, as solid lines in the premarket color (red by default), labelled for example "PMKT hi 20O".
  - These lines start a couple of bars before the end of the range (4 bars on 1m or lower, 2 bars otherwise) and extend to the right margin, but never past the market close of that day.

While the range is still forming, its lines, quadrants and deviations move with it.

**How to use it**

The premarket range (07:00-09:00 New York for NQ, 06:30-08:30 Madrid for DAX in Auto mode) is the dealing range before the open. Its CE (50%) splits it into premium and discount. Its standard deviation projections are common targets for the expansion after the open: the first and second deviations are frequent reaction and take-profit levels, and runs to the fourth deviation happen on trend days.

### 4.7 NDOG and NWOG

Opening gaps of the daily futures break. For NQ the market stops at 17:00 and reopens at 18:00 New York time. For EU the script uses the window 23:00-00:00 Madrid.

**What you see**

- **NDOG** (new day opening gap, magenta #C32E7D, width 1): two lines, at the last price before the break (settlement) and the first price after it (open), from the settlement bar to the right margin. Labels read for example "NDOG hi 20O" and "NDOG lo 20O"; the date is the date of the reopening.
- **NWOG** (new week opening gap, maroon, width 2): the same for the gap between Friday's close and the week's first open, for example "NWOG hi 18O".
- When the high and low of a gap are within the tolerance (0.05 x daily ATR by default), a single label is placed in the middle, without "hi" / "lo" ("NDOG 20O").
- **Gap rectangles** (optional, off by default): a shaded box between the two lines.
- **NWOG quadrants** (optional, off by default): thin lines at 25%, 50% (CE) and 75% of each NWOG whose whole size (hi - lo) is at least the min size (100 points by default), labeled "NWOG dq 18O", "NWOG CE 18O" and "NWOG uq 18O". A combined NWOG gets the quadrants of the outer levels it draws.

**Combined gaps** (on by default):

- Several NDOGs (or NWOGs) whose ranges overlap or lie within the tolerance of each other are drawn once, using the outer high and low of the whole group, starting at the oldest gap. The label shows how many: "NDOGx3 lo 14O", "NWOGx2 4O". The date is that of the oldest gap.
- A NWOG with an NDOG (or group of NDOGs) whose high and low are both within the tolerance of the NWOG's high and low is labelled "NWOG+NDOG", "NWOG+NDOGx2", "NWOGx2+NDOG" and so on, and those NDOG lines are not drawn.

The default keeps the last 10 NDOGs and the last 10 NWOGs.

**How to use it**

Opening gaps are price ranges the market jumped over. ICT treats their high, low and midpoint as support and resistance and as magnets for price, and the NWOG in particular as a level that can hold for weeks. Combined labels highlight gaps at the same price, which reinforce each other.

### 4.8 RTHOG

The regular trading hours opening gap is the range between the settlement of the regular session (the price at 16:15 New York / 17:30 Madrid: the close of the last bar before it) and the next regular open (09:30 New York / 09:00 Madrid). On charts whose bars do not end at the close or start at the open (2m, 4m, 10m...: their bars are aligned to the session start), the settlement and the open are taken from the 1m candles inside that bar, so they are the same as on 1m or 5m. Tradovate has no 1m data there and uses the chart bars. Needs a chart timeframe of 15 minutes or lower.

**What you see**

- **At the close**: a line at the settlement price labelled **new RTHOG settlement**, in the "this" color (purple #6B17E1).
- **From 15 minutes before the open**: in real time, the gap is drawn using the current price as a provisional open (a hint). The open, CE, quadrants and deviations follow the price until the open bar.
- **On the open bar**: the gap is fixed with the real open price:
  - The open line is labelled "RTHOG hi" (gap up) or "RTHOG lo" (gap down) with the date; the settlement line is relabelled with the other one.
  - **CE**: the midpoint of the gap, "RTHOG ce 20O".
  - A small gap, open and settlement within "combine RTHOG labels" daily ATRs of each other, gets one label at the CE, "RTHOG 20O", instead of the three that would overlap (old ticks: "rthog").
  - **Quadrants**: 25% and 75% of the gap, "RTHOG dq" and "RTHOG uq", only when a quarter of the gap is larger than the minimum size (default 50 points, so the gap must be over 200 points).
  - **Octants** (on by default): 1/8, 3/8, 5/8 and 7/8 of the gap, the midpoints between the quadrants, labelled "RTHOG 1/8 20O" and so on, thin lines in the quadrant style. Only on the latest RTHOG, only when an eighth of the gap is larger than the quadrant minimum size (so the gap must be over 400 points with the default 50), and they stop at noon: until noon they follow the right edge, after noon they end there.
  - **Standard deviations**: above the higher edge and below the lower edge, 4 per side by default, dotted. The step is the gap divided by 8, 4, 2 or 1, the first that is larger than the minimum size (default 50 points), or else twice the gap when that is larger; otherwise none are drawn. With auto (on by default) more deviations are added as price reaches them. As for the premarket range, the label is the distance from the gap edge in whole gaps: "RTHOG+1" one full gap above, "RTHOG-0.5" half a gap below, "RTHOG+1.25" and so on.
  - Optional rectangle between settlement and open.
- **After the next close**: the gap becomes the previous one. It is redrawn in the "old" color (cyan #17E1DA) and loses its quadrants, octants and deviations, keeping settlement, CE and open.
- **Older gaps** are reduced to short ticks around the settlement and the open, labelled "rthog.cl", "rthog.ce" and "rthog.op" in black text. With "extend old RTHOG lines" the ticks at the open are extended to the right.

The script keeps up to the "keep" count of RTHOGs (10 by default) and only computes them for the last 5000 bars. Sunday bars are ignored.

**How to use it**

The RTHOG is a key ICT reference for the cash session: its CE is a frequent reaction level after the open, and a gap is often filled (price trades back to the settlement) during the session. The deviation projections of the gap are used as targets for the expansion.

### 4.9 Combined deviation labels (RTHOG and premarket)

When both the current RTHOG and the latest premarket range have deviation lines (5m or lower charts), their labels are compared. When an RTHOG deviation and a premarket deviation are within the tolerance (default 0.05 x daily ATR), one label is shown for both, for example **RTHOG+0.5 PMKT+1**, placed on the RTHOG line; the premarket line's label is emptied. These confluences are stronger targets than either line alone.

### 4.10 EQH and EQL

**What you see**

Bold labels **EQH** (green) and **EQL** (red) on lines at equal highs and equal lows that price has not traded through yet, and **EQH D** / **EQL D** for equal levels found on daily swings. The line starts at the first swing of the pair and extends to the right margin. When the later (right) swing went beyond the earlier (left) one, higher for highs or lower for lows, the label is in lower case first: **eqH** / **eqL** (**eqH D** / **eqL D**); when it stopped at or short of it, **EQH** / **EQL**. With more than two swings, the latest is compared with the first.

How a level is found:

- **Chart swings**: a swing high (low) is a bar whose high (low) is the highest (lowest) of the 3 bars on each side (setting "pivot"). When a new swing is within 0.10 x ATR(14) of an earlier untaken swing (setting "tolerance x ATR"), the two form an equal level, at the more extreme of the two prices.
- **3-candle swings** (on by default): a new swing also forms an EQH (EQL) with an earlier, untaken 3-candle swing (one candle on each side) whose price is exactly the same, or at most 3 points beyond it (above for highs, below for lows). The level is then drawn at the 3-candle swing's price, from that swing. This catches equal levels that the ATR tolerance or the pivot length miss, such as a small swing low followed later by a pivot low at the same price.
- **Daily swings** ("also from the daily chart"): the same logic on daily bars, with its own pivot length (3) and the daily ATR. Only completed daily bars are used.

A level is **removed** as soon as price trades beyond it: equal levels are removed when any bar trades above (below) them, even by one tick. Unconfirmed single swings get the tolerance as slack. Unlike day and session levels, swept equal levels do not remain on the chart.

The 5 most recent equal levels per side are kept (setting "keep per side").

**How to use it**

Equal highs and lows are obvious stop clusters and ICT's classic liquidity targets. Look for price to run an EQH or EQL before a reversal, or use the untaken ones as targets in the direction of the bias. Daily EQH / EQL are higher timeframe liquidity.

Equal levels appear only after the second swing is confirmed, that is 3 bars (the pivot length) after it on the chart timeframe, or a few days later for daily swings.

### 4.11 Flat candles

**What you see**

A flat top is a candle with no upper wick: its high is at its body top (the higher of open and close), or at most "tolerance" points above it (0 by default). A flat bottom has no lower wick. Price usually comes back to take these levels, so each untaken one is drawn twice:

- a short line on the candle itself, at the flat price, from the candle's first to its last chart bar;
- a short line from a few bars before the last bar ("margin segment: bars back", 3) to the right margin, with a bold label: **Flat ↓ h1** for a flat top (green), **Flat ↑ m15** for a flat bottom (red). The arrow shows where the level sits, and the name is the candle's time frame.

They look at m15, h1 and h4 candles by default, and optionally at the chart's own candles ("chart"). Time frames below the chart's are skipped. Flats are also drawn on charts up to 4h (only the h4 ones on a 4h chart), where the other levels are off. A candle is used once it has closed: an m15, h1 or h4 candle on the first chart bar after it (nothing repaints), a chart candle at its close. When a higher time frame candle is flat at the price of an untaken flat on the same side (within the tolerance), as when the last m15 of a flat h1 candle is flat too, the level is shown once, as the higher time frame one.

When a flat is at the price of a day or session high / low label, or of a body level label (within one tick, or the tolerance when larger), it has no label of its own: the level's label names it too, as in **NY AM / week high + Flat ↓ m15**. It is still one level, not a REH / REL. Its lines are drawn as usual.

A flat is **taken** when price trades beyond it by more than the tolerance: a high above a flat top, or a low below a flat bottom, by more than "tolerance" points. A poke within the tolerance keeps it. Taken flats are removed, unless "keep taken" is above 0: then the last N taken ones stay as a line from their candle to the bar that took them, one rank fainter. The 5 most recent untaken flats per side are drawn ("untaken per side").

Flats are important levels: they are drawn in the important rank, so attenuation dims them the least.

**How to use it**

A flat top or bottom is a level nobody has traded beyond yet, with resting orders right above (below) it: liquidity that price tends to run. Use the untaken ones of the higher time frames as targets in the direction of the bias, or watch for a run on them before a reversal.

### 4.12 Status table and macros

**What you see**

A small table at the top right of the chart, updated on the last bar:

| Row | Content | Default color |
| --- | --- | --- |
| 1 | Name of the active session: Asia, London, NY AM or NY PM, followed by its phase when there is one (below), for example "NY AM · 1st hour" | blue |
| 2 | Name of the active macro (section 3), for example "MCR:0950-1010" | orange |
| 3 | "S.Bullet" during a silver bullet window | red |
| 4 | "object cap: N days" when the object budget reduced a count (small, orange) | orange |

Rows are empty when nothing is active, except the session row: outside the sessions and phases it shows the name of the last important time (below), for example "NYMO" from 00:00 to 02:00 or "London close" from 05:00 to 07:00.

The phases are New York times, on every market (the first one that applies is shown):

| Phase | New York time |
| --- | --- |
| Premarket | 07:00-09:00 (the premarket range window on US symbols) |
| 1st hour | 09:30-10:30 |
| NY lunch | 11:30-13:30 (no killzone then: shown alone) |
| MOC (murder on close) | 15:50-16:00 |
| Final hour | 15:00-15:50 |

**Important time lines** ("Important time lines (m15 or less)" in Enable / Filter, off by default; settings in Macros and Important Times, section 5.11) draw a vertical line, with its name, at each of these times, on 5m and lower charts ("time lines up to", 15m at most), for the last days ("days kept", 2 by default). The times are New York time, also on DAX charts; a time inside a bar (for example 15:50 on a 15m chart) is drawn at its instant. The name goes at the high of the bar before the line (text above), or at its low (text below) when the bar opened nearer its high, to keep it off the candles at the line. The times (built in, not a setting):

| Time | Name |
| --- | --- |
| 20:00 | Asia open |
| 00:00 | NYMO (New York midnight open) |
| 02:00 | London open |
| 05:00 | London close |
| 07:00, 09:00 | Premarket, Premarket end |
| 09:30 | NY open |
| 10:30 | 1st hour end |
| 11:30 | NY lunch |
| 13:30 | NYPM |
| 15:00 | Final hour |
| 15:50 | MOC |
| 16:00 | Close |

Optionally ("Flag macros" in Enable / Filter, on by default) the chart background is tinted during every macro window, on all bars, so you can see past macros on the chart. The tint is only drawn on charts below 15m; on 15m and above the macros are shorter than a bar.

**How to use it**

ICT macros are short windows in which the algorithm is expected to seek liquidity or rebalance an imbalance; silver bullet windows are one-hour windows for a fair value gap entry toward liquidity. The table tells you at a glance whether you are inside one.

### 4.13 Label reference

| Label | Meaning |
| --- | --- |
| day high, day low | Untaken high or low of a day |
| week high, week low | Untaken day extreme that is also the week's extreme so far |
| day REHs, day RELs | Outermost of a cluster of untaken relative equal day highs (lows) |
| eq | Day equilibrium (midpoint of high and low) |
| M.O. | Midnight open |
| PDH, PDL | Yesterday's high or low, after it was taken |
| PDO, PDC | Yesterday's open and close (daily candle) |
| max Sep, min Sep, close Sep | High, low and close of a past month |
| TGIF20, TGIF30 | TGIF retracement levels |
| Asia hi, London lo, NY AM hi, NY PM lo... | Untaken session high or low |
| Pre-mkt hi, Pre-mkt lo | Untaken premarket high or low |
| PMKT hi / lo / dq / ce / uq + date | Premarket range high, low, 25%, 50%, 75% |
| PMKT+0.5, PMKT-1... | Premarket standard deviation projections, in whole ranges from the range edge |
| NDOG hi 20O / NDOG lo 20O | New day opening gap edges (date of the reopening) |
| NWOG hi 18O / NWOG lo 18O | New week opening gap edges |

Dates in labels are the day of the month followed by the month: one letter when no other month starts with it (F, S, O, N, D), otherwise three letters. For example 23O is 23 October and 23Jul is 23 July.
| NDOGx3, NWOGx2 | Several gaps combined into one level |
| NWOG+NDOG | NWOG with NDOGs at the same levels |
| new RTHOG settlement | Settlement of the regular session, gap not yet open |
| RTHOG hi / lo / ce / dq / uq + date | Edges, midpoint and quadrants of the RTHOG |
| RTHOG 1/8, 3/8, 5/8, 7/8 + date | Octants of the latest RTHOG, until noon |
| RTHOG+0.25, RTHOG-1.5... | RTHOG standard deviation projections, in whole gaps from the gap edge |
| RTHOG+0.5 PMKT+1 | An RTHOG deviation and a premarket deviation at the same price |
| rthog.cl, rthog.ce, rthog.op | Ticks of older RTHOGs: settlement, midpoint, open |
| EQH, EQL | Untaken equal highs or lows on the chart timeframe |
| eqH, eqL | The same, when the later swing went beyond the earlier one (higher high, lower low) |
| EQH D, EQL D | Untaken equal highs or lows on daily swings |
| Flat ↓ h1, Flat ↑ m15 | Untaken flat top (down arrow) or flat bottom (up arrow) of a candle of that time frame |

## 5. Settings reference

Settings are listed in the order they appear in the settings dialog. Several settings share a row; a setting with no label of its own is shown as "(no label)" and sits on the same row as the setting above it. Line styles are solid, dashed or dotted; widths are 1, 2 or 3; text sizes are tiny, small, normal, large or huge.

### 5.1 Enable / Filter

The first group: one switch per feature, so you can turn features on and off without opening their own groups. TGIF levels, Sessions and EQH / EQL share a row, and so do NDOGs, NWOGs and RTHOGs; there is no master switch for the gaps, turn the three off to hide them all.

| Label in dialog | Default | What it does |
| --- | --- | --- |
| Attenuation | 2 (0 to 4) | Dims the drawings: 0 as configured, 4 the most dimmed. See below. |
| Ignore wicks longer than (daily ATRs) | 6 | Bad data filter. A wick longer than this many daily ATRs (chart, daily or monthly candle) is taken as a bad print: the candle's high or low is taken at its body, so day, session, week and month highs and lows, swings, EQH / EQL and ranges leave it out. 0 turns it off. Also in ICTgaps and ICTday |
| Scale sizes using NQ sizes as reference | on | Sizes in points are set for NQ. When on, they are multiplied by a fixed factor for the chart instrument, roughly its typical range relative to NQ: ES 0.2, YM 1.3, RTY 0.1, DAX 0.7 (with their micros and CFDs: MES, US500, SPX; MYM, US30; M2K, US2000; FDXM, GER40, DE40...); NQ, MNQ, NAS100 and US100 are 1, and any other instrument keeps the sizes as given. Scaled: the RTHOG and PMKT minimum sizes for quadrants and for stddevs, the EQH / EQL tolerance and the flat candle tolerance. Also in ICTgaps and ICTday. Off: the sizes are used as typed |
| Month max/min/close (last 3 months) | on | Draws the high, low and close of the last three completed months. |
| TGIF levels | on | Draws the TGIF levels on Friday, or on Monday, while they apply. |
| Sessions | on | Draws the Asia, London, NY AM and NY PM sessions and their high and low. |
| EQH / EQL | on | Draws untaken equal highs and lows of the chart timeframe. |
| Flat candles | on | Draws untaken flat tops and bottoms of m15, h1 and h4 candles (Flat Candles). On its own row. |
| NDOGs | on | Draws new day opening gaps. |
| NWOGs | on | Draws new week opening gaps. |
| RTHOGs (up to 15m) | on | Draws regular trading hours opening gaps (15m or lower charts). |
| PMKT range (m5 or less) | on | Draws the premarket range on 5m or lower charts. |
| Flag macros | on | Tints the chart background during every macro window (charts below 15m only). The color is in Macros and Important Times. |
| Important time lines (m15 or less) | off | Vertical lines at the important times (section 4.12); settings in Macros and Important Times. |
| Macros: hourly :50-:10 inside the killzones | on | The macros are :50 to :10 of every hour inside the London, NY AM and NY PM killzones, named by their window. Off: the classic list (section 3). |

Attenuation dims the drawings without changing their settings. Drawings have three ranks:

- Important: the last midnight open (M.O.), untaken day and session highs and lows that are swings or flat (REH / REL), the current and previous RTHOG, TGIF levels, NWOGs, the last NDOG and the untaken flat candles.
- Normal: month lines, yesterday's open and close (PDO / PDC), session highs and lows that are not swings (or not decided yet), taken highs and lows, body levels, week vertical lines, the quadrants and octants of the current RTHOG, the PMKT high and low, EQH / EQL and the macro background.
- Minor: day highs and lows that are not swings, yesterday's taken high and low (PDH / PDL), day vertical lines, eq, older M.O.s, older NDOGs, old RTHOGs (the short marks), the RTHOG deviations, and the PMKT quadrants and deviations.

| Level | Important | Normal | Minor | Session rectangles |
| --- | --- | --- | --- | --- |
| 0 | as configured | as configured | as configured | as configured |
| 1 | as configured | 18% fainter | 36% fainter, width -1 | filled, lighter |
| 2 | 18% fainter | 36% fainter, width -1 | 54% fainter, width -1 | outline only |
| 3 | 18% fainter | 54% fainter, width -1 | 72% fainter, width -1 | outline only, fainter, width 1 |
| 4 | 36% fainter, width -1 | 72% fainter, width -1 | 90% fainter, width -1 | outline only, fainter, width 1 |

"Fainter" is the share of the remaining opacity that is taken away, for lines and label text. Widths never go below 1. Gap rectangles fade with the rank of their gap (20% per step), so the rectangles of older NDOGs are gone at level 4. RTHOGs get no rectangle at all from level 2 on. NWOGs keep their line color as important but get the width and fill of a normal drawing at levels 3 and 4. NinjaTrader and Tradovate have the same attenuation, swing and REH / REL emphasis and body levels. Tradovate ignores the transparency of line and text colors, so there a fainter color is the color blended into the chart background: set "attbg" (white by default) to your chart background color.

### 5.2 Time & Settings

| Label in dialog | Default | What it does |
| --- | --- | --- |
| Zone: US / EU / Auto | Auto | US uses New York times (NQ), EU uses Madrid times (DAX). Auto picks EU when the symbol looks like DAX (see Quick start), otherwise US. Changes every time window in section 3. |
| offset for margin labels | 2 (min 1) | Number of bars to the right of the last bar where margin labels and line ends are placed: gaps, RTHOG, premarket quadrants and deviations, TGIF, EQH/EQL and month labels. Day, session and premarket high/low labels and the eq and M.O. labels are always 2 bars to the right. |
| show object cap warning | on | Shows "object cap: N days" in the table when the day, session or gap counts were reduced to fit the 500-object limits. The day cap on 5m and lower charts is not warned about. |

### 5.3 Month Settings

| Label in dialog | Default | What it does |
| --- | --- | --- |
| max | green | Color of the month high lines and labels. |
| min | red | Color of the month low lines and labels. |
| close | black | Color of the month close lines and labels. |
| line style | solid | Style of the month lines. |
| (no label, width) | 3 | Width of the month lines. |

### 5.4 Day Settings

| Label in dialog | Default | What it does |
| --- | --- | --- |
| Number of days (capped automatically by the object budget) | 60 (min 1) | How many days of day levels to keep. The script lowers it automatically when the enabled options would exceed the object limits (section 7); with the defaults, 5m and lower charts keep 46 days. The tooltip says so. |
| day vertical lines | on | Draws a vertical line at the start of each day. Also required for the week vertical lines. |
| (no label, style) | dotted | Style of the day vertical lines. |
| (no label, width) | 2 | Width of the day vertical lines. |
| (no label, color) | blue | Color of the day and week vertical lines and of the premarket start and end lines. |
| week vertical lines (style) | dashed | Style used for the vertical line of the first day of each week. |
| (no label, width) | 2 | Width of the week vertical lines. |
| day | on | Draws the day high and low lines. Also required for the day labels and REH/REL. |
| max | green | Color of the day high lines and labels. |
| min | red | Color of the day low lines and labels. |
| (no label, style) | solid | Style of the day high and low lines. |
| (no label, width) | 2 | Width of the day high and low lines. |
| label unbroken day max/min | on | Labels day highs and lows that have not been taken ("day high", "week high", ...). |
| size | tiny | Text size of those labels. |
| body high / low levels (days and sessions) | on | Lines at the highest (lowest) candle body around the extreme of days and sessions (current ones included) whose high (low) is untaken and above (below) that body; removed when the body is taken later or the high (low) is taken. The 6 most recent per side. |
| REH/REL labels | on | Groups untaken day highs (lows) that are close to each other and labels only the outermost as "day REHs" ("day RELs"). |
| tolerance x daily ATR | 0.05 | Maximum distance between two day highs (lows) to be relative equal, as a fraction of the daily ATR(14). Higher values group more levels. |
| equilibrium | on | Draws the day equilibrium (midpoint of high and low) with an "eq" label. |
| (no label, style) | dashed | Style of the eq line. |
| (no label, width) | 1 | Width of the eq line. |
| (no label, color) | blue | Color of the eq line and label. |
| Day Open | on | Draws the midnight open line with an "M.O." label. |
| (no label, style) | dashed | Style of the midnight open line. |
| (no label, width) | 1 | Width of the midnight open line. |
| (no label, color) | black | Color of the midnight open line and label. |
| Yesterday | on | Once yesterday's high (low) is taken, a PDH (PDL) line goes on from the bar that took it to the right margin, one rank fainter, as taken month levels do; also yesterday's open and close (PDO, PDC) to the right margin. |
| (no label, style) | solid | Style of the yesterday lines. |
| (no label, width) | 2 | Width of the yesterday lines. |
| (no label, color) | black | Color of the yesterday lines and labels. |

### 5.5 TGIF

| Label in dialog | Default | What it does |
| --- | --- | --- |
| TGIF levels % | 0.2 (0.01 to 1.0) | First retracement level as a fraction of the week range (20%). Also the "no final wick" test: the week close must be closer to the extreme than this fraction. The label shows the value in percent. |
| (no label, second level) | 0.3 (0.01 to 1.0) | Second retracement level (30%). |
| TGIF displacement: price within x range of the high / low | 0.4 (0.05 to 0.5) | The week counts as a displacement up (down) when price is within this fraction of the week range from the week high (low), whatever its body. Higher values give TGIF levels more often. |
| colors: up | green | Color of the levels after a bearish week (retracement up from the week low). |
| down | red | Color of the levels after a bullish week (retracement down from the week high). |
| (no label, style) | dashed | Style of the TGIF lines. |
| (no label, width) | 2 | Width of the TGIF lines. |
| text size | normal | Size of the TGIF labels. |

### 5.6 Session Settings

| Label in dialog | Default | What it does |
| --- | --- | --- |
| Sessions to keep | 20 (min 3) | How many sessions to keep, all four kinds together. Values above 40 are reduced to 40. Also the number of premarket ranges kept. |
| Draw session rectangles | on | Draws a shaded box for each session, below 1H only. |
| transparency | 75 | Transparency of the session boxes (0 opaque, 100 invisible). |
| Session rectangles: border only | off | Draws only the outline of each session box, 2 px wide, in the session color with half the transparency above (37 at the default 75), and no fill. On Tradovate the outline color is blended into the chart background (attbg) instead. |
| No session rectangles at or under | on | Hides the session boxes on low timeframes. |
| timeframe | 5 (5 minutes) | Boxes are hidden when the chart timeframe is at or below this value and below 15 minutes. Setting a timeframe of 15m or more hides them on every chart below 15m. |
| ses. | on | Draws the session high and low lines (also used for the premarket high and low). |
| max | green | Color of the session (and premarket) high lines and labels. |
| min | red | Color of the session (and premarket) low lines and labels. |
| (no label, style) | solid | Style of the session high and low lines. |
| (no label, width) | 1 | Width of the session high and low lines. |
| Label unbroken session max/min | on | Labels session and premarket highs and lows that have not been taken ("London hi", "Pre-mkt lo", ...). |
| size | tiny | Text size of those labels. |
| colors: asia | red | Box color of the Asia session. |
| london | green | Box color of the London session. |
| NY | blue | Box color of the NY AM and NY PM sessions. |

### 5.7 Gaps and Ranges

| Label in dialog | Default | What it does |
| --- | --- | --- |
| Gaps to keep | 10 (min 1) | Number of NDOGs, of NWOGs and of RTHOGs to keep (each). Values above 15 are reduced to 15. |
| NDOGs: Monday and Friday only | off | Only the first and the last NDOG of the week: the gap after Monday's session and the gap that opens Friday's session (after Thursday's). The Sunday open is the NWOG. The latest NDOG is always shown. |
| NWOG quadrants | off | Draws the 25%, 50% (CE) and 75% lines of each NWOG (of the outer levels when combined). |
| min size | 100.0 | Minimum size of the whole NWOG (hi - lo), in points, to draw its quadrants. |
| RTHOG quadrants | on | Draws the 25% and 75% lines of the current RTHOG. |
| min size | 50.0 | Minimum distance in points between quadrant lines; quadrants are drawn only when a quarter of the gap is larger. |
| RTHOG octants | on | Draws the 1/8, 3/8, 5/8 and 7/8 lines of the latest RTHOG until noon, when an eighth of the gap is larger than the quadrant min size. |
| RTHOG stddevs | on | Draws standard deviation projections of the current RTHOG. |
| min size | 50.0 | Minimum step in points; the step is the first of gap/8, gap/4, gap/2, the whole gap or twice the gap that is larger than this, otherwise none are drawn. |
| number of stddevs to draw above/below | 4 | Deviation lines per side. Keep it at 1 or more; to hide them, turn off "RTHOG stddevs". |
| auto | on | Latest RTHOG only, from the open until the market close: more deviations are drawn as price goes beyond them, so there are always at least the number above and also the next one to be hit on each side (at most 40 per side). |
| Draw gap rectangles | on | Draws shaded boxes for NDOG, NWOG and RTHOG gaps (RTHOGs only at attenuation 0 and 1). |
| transp | 90 | Transparency of the gap boxes. |
| Combine gaps at similar levels | on | Draws nearby NDOGs (NWOGs) once with their outer levels ("NDOGx3"), and merges NDOGs into a NWOG at the same levels ("NWOG+NDOG"). |
| tolerance x daily ATR | 0.05 | Maximum distance between levels to be combined, as a fraction of the daily ATR(14). Also decides when a gap is so small that it gets a single label in the middle. |
| NDOG (style) | solid | Style of the NDOG lines. |
| (no label, width) | 1 | Width of the NDOG lines. |
| (no label, color) | #C32E7D (magenta) | Color of the NDOG lines, labels and boxes. |
| NWOG (style) | solid | Style of the NWOG lines. |
| (no label, width) | 2 | Width of the NWOG lines. |
| (no label, color) | maroon | Color of the NWOG lines, labels and boxes. |
| RTHOG (style) | solid | Style of the RTHOG settlement, open, CE lines and old ticks. |
| (no label, width) | 2 | Width of all RTHOG lines. |
| old | #17E1DA (cyan) | Color of the previous RTHOG and of the older ticks. |
| this | #6B17E1 (purple) | Color of the current RTHOG and of the new settlement. |
| RTHOG quadrant line | solid | Style of the RTHOG quadrant lines. |
| PO3 line | dotted | Style of the RTHOG standard deviation lines. |
| extend old RTHOG lines | off | Extends to the right the open-side ticks (settlement, CE and open) of older RTHOGs. |

### 5.8 Premarket Range

| Label in dialog | Default | What it does |
| --- | --- | --- |
| quadrants/stddevs for the last | 1 (1 to 5) | How many of the most recent ranges get quadrant and deviation lines. Older ranges keep only their high and low. |
| range | Auto | Auto: 07:00-09:00 New York (US) or 06:30-08:30 Madrid (EU). Manual: uses the "manual range" setting. |
| manual range | 07:00-09:00 | The range window in Manual mode, in the script's time zone (New York for US, Madrid for EU). |
| PMKT quadrants | on | Draws the 25%, 50% (CE) and 75% lines. |
| min size | 50.0 | Minimum distance in points between quadrant lines; drawn only when a quarter of the range is larger. |
| PMKT stddevs | on | Draws standard deviation projections above and below the range. |
| min size | 50.0 | Minimum step in points; the step is the first of range/8, range/4, range/2, the whole range or twice the range that is larger than this, otherwise none are drawn. |
| number of stddevs to draw above/below | 4 (min 1) | Deviation lines per side. |
| line | red | Color of all PMKT lines and labels (hi, lo, quadrants, CE, deviations). |
| (no label, width) | 2 | Width of the PMKT lines. |
| quadrant | solid | Style of the 25% and 75% lines. |
| CE | solid | Style of the 50% line. |
| stddev | dotted | Style of the deviation lines. |
| label size | normal | Text size of the PMKT labels. |
| combine RTHOG labels, tolerance x daily ATR | 0.05 | When an RTHOG deviation and a premarket deviation are within this fraction of the daily ATR(14), one label is shown for both ("RTHOG+0.5 PMKT+1"). An RTHOG this small gets one "RTHOG <date>" label at its CE instead of hi / ce / lo. |

### 5.9 Equal Highs / Lows

| Label in dialog | Default | What it does |
| --- | --- | --- |
| also from the daily chart | on | Also finds equal highs and lows on daily swings ("EQH D", "EQL D"), completed daily bars only. |
| pivot | 3 (min 1) | Bars on each side of a swing on the chart timeframe. Larger values find fewer, more significant swings, and confirm them later. |
| daily pivot | 3 (min 1) | Bars on each side of a swing on the daily chart. |
| tolerance x ATR | 0.10 | Maximum distance between two swings to be equal, as a fraction of the ATR(14) of the same timeframe. |
| keep per side | 5 (1 to 20) | Number of equal highs and of equal lows kept (for the chart and the daily, each). |
| also with 3-candle swings, max points beyond | on | A new swing also forms an equal level with an earlier untaken 3-candle swing at the same price or at most the given points beyond it. |
| (no label, points) | 3.0 | Maximum distance in points for the 3-candle swing match. 0 means exactly equal only. |
| EQH | green | Color of EQH lines and labels. |
| EQL | red | Color of EQL lines and labels. |
| line | solid | Style of the EQH / EQL lines. |
| (no label, width) | 2 | Width of the EQH / EQL lines. |
| label size | normal | Text size of the EQH / EQL labels. |

### 5.10 Flat Candles

| Label in dialog | Default | What it does |
| --- | --- | --- |
| tolerance (points) | 0 | A top (bottom) is flat when the high is at most this above the body top (the low at most this below the body bottom). Also the distance within which a higher time frame flat replaces a lower one. |
| chart | off | Also look for flat candles on the chart time frame. |
| m15 | on | Look for flat m15 candles (skipped on charts above 15m, and on 15m when chart is on). |
| h1 | on | Look for flat h1 candles. |
| h4 | on | Look for flat h4 candles. |
| untaken per side | 5 (1 to 20) | Untaken flat tops (and bottoms) drawn, the most recent ones. |
| keep taken | 0 (0 to 20) | Taken flats are removed; with N above 0 the last N stay, as a line from their candle to the bar that took them. |
| top | green | Color of flat tops. |
| bottom | red | Color of flat bottoms. |
| (no label, style) | solid | Style of the flat lines. |
| (no label, width) | 2 | Width of the flat lines. |
| label size | normal | Text size of the Flat labels. |
| margin segment: bars back | 3 (0 to 50) | The margin line starts this many bars before the last bar. |

### 5.11 Macros and Important Times

| Label in dialog | Default | What it does |
| --- | --- | --- |
| Show current session name | on | Shows the active session name in the top-right table. |
| (no label, color) | blue | Text color of the session name. |
| (no label, size) | large | Text size of the session name. |
| Show current macro name | on | Shows the active macro name in the table. |
| (no label, color) | orange | Text color of the macro name. |
| (no label, size) | normal | Text size of the macro name. |
| Macro background | black, 90% transparent | Background tint color for "Flag macros". |
| Show active silver bullet | on | Shows "S.Bullet" in the table during a silver bullet window. |
| (no label, color) | red | Text color of the silver bullet note. |
| time lines (style, width, color) | dashed, 1, gray | Important time lines (switch in Enable / Filter, times built in, section 4.12): style, width and color of the lines and their labels. |
| time labels | on | The name of each time next to its line, at the high (or low) of the bar before it. |
| days kept | 2 | Days of important time lines kept (1 to 10). |
| time lines up to | 5m | The important time lines are drawn on this timeframe and lower ones (1m to 15m). |

## 6. Alerts

ICTlevels defines **no alerts**: it has no alert conditions and makes no alert calls, and it plots no series, so there is nothing to select in TradingView's "Create alert" dialog for this indicator. To be alerted at a level, draw a horizontal line or price alert on it by hand.

## 7. Limits, performance and repainting

### Object limits

TradingView allows a script at most 500 lines, 500 labels and 500 boxes. ICTlevels never lets the limit delete objects silently. Before drawing, it reserves room for every enabled module (months, gaps, RTHOG, sessions, premarket ranges and deviations, EQH/EQL, flat candles (2 lines and a label per untaken flat, one line per taken one kept), TGIF, plus 10 spare) and then fits as many days as possible into what is left:

- "Sessions to keep" is capped at 40 and "Gaps to keep" at 15.
- "Number of days" is lowered to what fits, never below 1.
- When anything was reduced (except the expected day cap on 5m and lower charts), the table shows "object cap: N days" and the Pine Logs show the old and new day, session and gap counts.

With the default settings, 5m and lower charts are capped at **46 days** (the premarket range needs room); 15m and 1h charts keep all 60 days. On 5m and lower charts the day cap is expected, so it does not show the cap warning; a session or gap cap still does. To keep more days, turn off modules you do not use or lower the session or gap counts.

### History window

To stay fast, the script processes only a window of recent history: about 1.5 times the number of days kept (the larger of days and gap "keep", plus 5), counted back from now. Bars before the window are ignored, so no levels are drawn there. RTHOG is also limited to the last 5000 bars. On 1m charts the history TradingView loads is usually shorter than the window anyway.

### Repainting and confirmation

- Levels of the current day, session, week and premarket range move while they form. This is by design: a completed day, session or range does not change.
- The RTHOG hint moves with price during the 15 minutes before the open and is fixed on the open bar. On historical bars only the final RTHOG is shown.
- Friday TGIF levels follow the week's extreme until the 20% level is reached; after that, and on Monday, they are fixed. Whether they appear at all is decided at the start of Friday (or of the week) and does not change.
- EQH / EQL appear only after the swing is confirmed ("pivot" bars later). Daily EQH / EQL and month levels use completed bars only and do not repaint.
- Swept equal levels are deleted; swept day and session levels keep their line up to the bar that took them, but lose their label.
- Most drawing happens on the last bar. Scrolling does not recompute the script.

## 8. Troubleshooting and FAQ

**Nothing is drawn.** The chart timeframe is above 1 hour: only the flat candles are drawn up to 4h, and nothing above. Use 1h or lower.

**The premarket range is missing.** It needs 5m or lower and "PMKT range" on in Enable / Filter. Quadrants and deviations are drawn only when the range is large enough (over 200 points for quadrants and over 50 points for deviations with the defaults); the red PMKT hi / lo lines are drawn in any case.

**There is no RTHOG.** It needs 15m or lower. Quadrants need a gap over 200 points with the defaults, and deviations a gap over 50 points. RTHOGs are computed only for the last 5000 bars.

**NDOGs or NWOGs do not appear.** The gap is completed only on a bar that opens exactly at 18:00 New York (US) or 00:00 Madrid (EU), and its first edge comes from the bar that ends at 17:00 / 23:00 or the bar that opens then. If your symbol's data has no bars at those times, no gaps are drawn.

**The session and macro times look one hour off.** Check the platform time zone (New York for NQ, Madrid for DAX) and the Zone setting: with Auto, a DAX symbol whose name does not contain DAX, GERMANY or FDX is treated as US. On DAX, the "NY" windows are fixed Madrid times and are one hour off during the weeks when US and European daylight saving dates differ.

**The table says "object cap: N days".** A day count was reduced on a chart above 5m, or the session or gap counts were reduced. Turn off unused modules, lower "keep" counts or the number of deviations, or turn off "show object cap warning" to hide the note.

**Levels disappear when I scroll back.** Old bars are outside the history window; levels are computed for the recent past only.

**Some labels are invisible on a dark chart.** The month close, the Day Open and their labels are black by default; change their colors. The text of the old RTHOG ticks ("rthog.cl", "rthog.ce", "rthog.op") is always black and cannot be changed.

**An EQH disappeared.** Price traded above it (even by one tick), so the liquidity was taken and the level is removed.

**Only one of several close day highs has a label.** That is the REH/REL logic: the highest high of the cluster is labelled "day REHs" and the others keep their lines without a label. Turn off "REH/REL labels" to label each one.

**Session boxes are missing on the 5m chart.** "No session rectangles at or under" is on with 5 minutes. Turn it off or set a lower timeframe.

**I set the RTHOG "number of stddevs" to 0 and still see deviations.** This input has no minimum and 0 does not disable the lines; use the "RTHOG stddevs" checkbox instead.

**Can I change the session, macro or silver bullet times?** No. Only the premarket range can be set by hand (Manual mode).

**Can I get alerts?** No; see section 6.

## 9. Glossary

| Term | Meaning |
| --- | --- |
| ATR(14) | Average true range over 14 bars, used to scale tolerances. "Daily ATR" is the ATR of the last completed daily bar. |
| CE | Consequent encroachment: the 50% level of a gap or range. |
| Displacement | A strong, one-directional move. For TGIF: a week whose price is still near one extreme of its range (within 40% of it by default). |
| EQH / EQL | Equal highs / equal lows: two or more swings at about the same price, where stops rest. |
| Equilibrium | The midpoint of a range; above it is premium, below it is discount. |
| Killzone | A session window in which ICT expects the main moves: Asia, London, NY AM, NY PM. |
| Liquidity | Resting orders (stops) above highs and below lows that price tends to seek. |
| Macro | A short ICT time window in which price is expected to seek liquidity or rebalance. |
| Midnight open | The open of the first bar after midnight New York (or Madrid) time. |
| NDOG | New day opening gap: between the close before the daily break and the open after it. |
| NWOG | New week opening gap: between Friday's close and the week's first open. |
| PO3 / stddev | Power of three; here the standard deviation projections, multiples of a range's size measured from its edges. |
| Premarket range | The range traded before the regular open (07:00-09:00 New York or 06:30-08:30 Madrid by default). |
| Quadrant | The 25% and 75% levels of a range or gap. |
| REH / REL | Relative equal highs / lows: highs (lows) close to each other within a tolerance. |
| RTHOG | Regular trading hours opening gap: between the regular session settlement and the next regular open. |
| Settlement | The last price of the regular session as used by the script (close of the last bar before 16:15 New York or 17:30 Madrid). |
| Silver bullet | A one-hour ICT window (US: 03:00-04:00, 10:00-11:00 and 14:00-15:00 New York; EU: 10:00-11:00) for a fair value gap entry. |
| Sweep / taken | Price trading through a level, taking the liquidity resting there. |
| TGIF | "Thank God it's Friday": the expected 20%-30% retracement of a displaced week on Friday or Monday. |
