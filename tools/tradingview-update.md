# Updating the TradingView scripts from this repo

Claude in Chrome does this on the TradingView chart, with the user signed in.
The Pine Editor is a Monaco editor without a global `monaco`, so the source
goes in as a synthetic paste:

1. In the page, fetch the file from GitHub at the pushed commit:
   `https://raw.githubusercontent.com/fjballest/tvsrc/<commit>/<encodeURIComponent(file)>`,
   turn CRLF into LF.
2. Open the script (script-name menu, "Open script...", search the name, first row).
3. Click in the editor, cmd+a, then dispatch on the editor textarea a
   `ClipboardEvent("paste")` whose `clipboardData` holds the source.
4. If the status bar says "Unsaved version" the source changed: "Save script"
   from the same menu. Nothing to do otherwise.
5. Read the editor console: a save with an `Error at` line keeps the old
   compiled script on the chart, so fix it in the repo and repeat.

| TradingView script   | Repo file              |
|----------------------|------------------------|
| FVGs+IFVG+OTE5       | FVGS+IFVG+OTE.txt      |
| FVGs+IFVG+OTE5 PL    | FVGS+IFVG+OTE+PL.txt   |
| FVGs+IFVG+OTE4       | FVGS+IFVG+OTE4.txt     |
| ICTblocks            | ICTblocks.txt          |
| ICTcotas             | ICTcotas.txt           |
| OTEFibWick           | OTEFibWick.txt         |
| ICTlevels            | ICTlevels.txt          |
| ICTgaps              | ICTgaps.txt            |
| ICTday               | ICTday.txt             |
| NWOGs                | NWOGs.txt              |
| NDOGs                | NDOGs.txt              |
| RTHOGs               | RTHOGs.txt             |
| FlatHTF              | FlatHTF.txt            |
| ICTHTF               | ICTHTF.txt             |

## Templates and layouts

Francisco uses two indicator templates and three layouts:

| Layout    | Panes                  | Template on each pane                |
|-----------|------------------------|--------------------------------------|
| ICT6win   | 4h, 1h, 15m, 1m, 5m, 3m | 4h, 1h, 15m: ICTmany without ICTScalp; 1m, 3m, 5m: ICTmanyscalp |
| ICTreview | 15m, 1m, 3m            | ICTweek on 15m, ICTmany on 1m and 3m |
| ICTHTF    | 15m, 1W, 1D            | ICTmany                              |

ICTmany and ICTweek hold the same ten scripts (ICTScalp, RTHOGs, NDOGs,
NWOGs, ICTday, Wicks, ICTblocks, OTEFibWick, FVGs+IFVG+OTE4, ICTcotas) with
different inputs and visibility. They are made from the ICTlevels-derived
scripts (ICTday, ICTblocks, the gap scripts), not from ICTlevels itself;
ICTlevels and FVGs+IFVG+OTE5 (PL) are saved and published but are on none of
these layouts.

A copy on a chart is pinned to the script version it was added with, and a
template stores those pinned versions. So:

- Saving a script updates the copies on the layout that is open when you
  save it (ICT6win, usually), keeping their inputs. Copies on other layouts
  and in the templates stay on the old version.
- Loading a template brings back the versions stored in it, not the latest.
- "Update on chart" / "Add to chart" in the editor never replaces a pinned
  copy: it adds a new one with the default inputs.

To move a template to the new versions without losing its inputs:

1. Load the template on a pane (ICTHTF 15m for ICTmany, ICTreview 15m for
   ICTweek).
2. For each script whose version is behind (the browser console:
   `TradingViewApi.chart(i).getStudyById(id).getInputValues()` has
   `pineVersion`; the latest versions come from
   `https://pine-facade.tradingview.com/pine-facade/list/?filter=saved`):
   open it in the editor and press "Add to chart"; copy onto the new copy
   the inputs of the old one that differ, matching them by name and type in
   order (a new input shifts the `in_N` ids), with `setInputValues` and only
   the inputs that differ (passing the whole list, hidden ones included,
   breaks the script: "Can't parse pine"); hide it if the old one was
   hidden; remove the old copy (`removeEntity`) and restore the legend order
   (`bringToFront` on each study, bottom to top).
3. Save the pane's indicators as the template (templates menu, "Save
   indicator template...", same name, replace; Remember symbol / interval
   unticked).
4. Load the template on every other pane that uses it (the table above),
   select a pane first with `TradingViewApi.setActiveChart(i)` or by
   clicking its price scale, never the bottom date-range buttons (they
   change the view). Save each layout.

Do not click the template shortcuts in the top toolbar by mistake: they apply
a template to whichever pane is selected.

Publishing an update is public: the release notes are shown to the user and
published only with the user's OK, as an update of the existing publication
without a new chart image. With the script open in the editor: the publish
button, "Update existing script", pick the publication, tick "Don't update
the chart", write the notes, Continue, tick the House Rules box, "Publish new
version". TradingView only publishes a script that is on the selected chart:
if it says "Script is not on the chart", add it, publish, then remove that
copy ("Undo insert" in the top toolbar, or from the pane legend).

## ICTScalp

ICTScalp is in ICTmany and ICTweek (hidden there). In the ICT6win layout it
is on the m1, m3 and m5 panes, which use the "ICTmanyscalp" indicator
template. To update it:

1. Save the new source of ICTScalp in the Pine Editor (as above) and check
   the editor console: a save with errors still says "saved" but the copies
   on the charts stay on the old version.
2. On the m1 pane, update ICTScalp on the chart. Copies that came from a
   template are pinned to their version (the legend shows "ICTScalp · 44.0")
   and do not follow a save. Then: open its settings and record the inputs
   (the dialog's comboboxes and inputs, in order), remove it, select the m1
   pane, open ICTScalp in the editor (Recently used) and press "Add to chart".
   Compare the new copy's inputs with the recorded ones (a new input shifts
   the order) and set back any that differ.
3. With the m1 pane selected, save its indicators as the "ICTmanyscalp"
   template (templates menu, "Save indicator template...", replace).
4. Select the m5 pane and then the m3 pane and load the ICTmanyscalp template
   on each. Then save the layout.
5. Keep the strategy in sync: run `python3 tools/mkstrategy.py ICTScalp.txt
   ICTScalpStrategy.txt`, commit, and save ICTScalpStrategy.txt as the
   "ICTScalp strategy" script (Open script..., paste, save, check the console).

The "ICTScalp test" layout (one 1m chart) only needs the saved script; reset
its inputs to the defaults and turn on Show trades, Simulate trades, Results
table and Explore combinations when the defaults change.
