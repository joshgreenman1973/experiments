# Verifying the transcribed Mamdani calendar pages

Read BRIEF.md (same folder) first: it explains the page anatomy, the file format and the
detector. Another agent already transcribed each day into `data/<mon>/<DD>.json`. Your job is
an independent second reading of each assigned day against the page image. The user asked for
"100% sure you're not confusing any dates/times and text." Assume the first transcription has
errors and look for them. Do not trust the first transcriber's notes or the detector's rounding.

Known weak spots from the first pass:
- The detector often returned END times one 5-minute step too early, sometimes starts too.
- It missed strips (especially red/salmon strips, strips in middle/right columns, strips the
  same colour as their box fill) and merged back-to-back same-colour strips.
- Merged strips were split by eye at box borders (time_source "grid-estimate").
- After-7pm lists are sometimes printed out of order; entries can cross midnight.

## Setup
Load Chrome tools in ONE ToolSearch call:
"select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp".
tabs_context_mcp once, create your OWN tab, act only on it (other agents share the window).
Navigate it to `https://s3.documentcloud.org/documents/28944972/pages/mamdani-schedule-march-2026-p1-xlarge.gif`,
then run `eval(localStorage.getItem('DClib'))` and then this helper:

```js
DC.at = (m, p, sx, sy) => {          // sx, sy = screenshot coordinates of a point INSIDE a strip
  const { c, grid } = DC.cache[m + p]; const v = document.querySelector('canvas');
  const r = v.getBoundingClientRect();
  const x = Math.round((sx - r.left) * c.width / r.width), y = Math.round((sy - r.top) * c.height / r.height);
  const D = c.getContext('2d').getImageData(x, 0, 1, c.height).data;
  const px = yy => [D[4*yy], D[4*yy+1], D[4*yy+2]];
  const ref = px(y), near = q => Math.max(...q.map((v, i) => Math.abs(v - ref[i]))) <= 14;
  let a = y, b = y; while (a > 0 && near(px(a - 1))) a--; while (b < c.height - 1 && near(px(b + 1))) b++;
  const toMin = yy => { let k = 0; while (k < grid.length - 2 && yy >= grid[k + 1]) k++; return 420 + k * 60 + (yy - grid[k]) / (grid[k + 1] - grid[k]) * 60; };
  const f = mm => { const h = Math.floor(mm / 60), n = mm - h * 60; return h + ':' + n.toFixed(1).padStart(4, '0'); };
  return { imgX: x, colour: ref, top: a, bottom: b, start: f(toMin(a)), end: f(toMin(b + 1)) };
};
'ok'
```

For each page: `await DC.show('<mon>', <p>)` (labels + detector times), then screenshots at
`scrollTo(0,0)` and `scrollTo(0,10000)`, and zoom on every region you need to read text.
For every strip, call `DC.at(mon, p, sx, sy)` with a point in the MIDDLE of the strip (take
sx, sy from the CURRENT screenshot, after scrolling; the helper accounts for scroll). It returns
the strip's exact measured start/end in minutes (e.g. "8:38.6"). Round each to the nearest
5 minutes. A measured value within ±1 minute of a 5-minute mark is solid; if it lands near
x:02.5 or x:07.5, say so in notes and give the measured value. If two events share a merged
strip, the outer ends come from the strip and the split from the box border (grid-estimate).

## For each assigned day, check and fix
1. date/header/weekday match the page (page N = day N).
2. Every box in the grid, every after-7pm (and pre-7am) list line, every all-day banner is in
   the file exactly once; nothing extra. Count boxes on the page vs events in the file.
3. Each event's start/end against your own DC.at measurement (grid) or the printed list.
4. title and details character by character against a zoomed view: spelling, punctuation,
   brackets, capitalisation, spacing quirks, truncation flag.
5. time_source is right ("strip" only if the times come from an unmerged strip).

Fix errors directly in the day's JSON (keep the format; keep events sorted by start). Then add
a top-level field to the file:

```json
"verified": {"by": "second-pass", "changes": [
  {"event": "<title> <old start>", "field": "end", "old": "08:35", "new": "08:40", "evidence": "DC.at 8:00.4-8:39.6"}
], "boxes_on_page": 27, "events_in_file": 27}
```

`changes` is [] if nothing needed fixing. Write the file as soon as each day is verified.
When done, report: days verified, total changes by type (time, text, missing, extra, other),
and anything you could not resolve. Close your tab.

## Pages where the detector's hour-rule count is not 13
On some pages (late June especially) the detector counts the after-7pm list's row lines as
hour rules, or finds too few. After `DC.show`, inspect `DC.cache['<mon><p>'].grid` (y positions
in image pixels). Confirm visually that grid[0] is the 7 AM line, then keep exactly the 13 rules
7 AM..7 PM: `DC.cache['jun23'].grid = DC.cache['jun23'].grid.slice(0,13)`. If fewer than 13
were found, rebuild the array yourself from the hour lines you can see (13 values, roughly evenly
spaced) before calling DC.at. Once DC.at is working from a correct 13-rule grid, an event whose
times come from its own unmerged strip may be upgraded from "grid-estimate" to "strip"; record
that upgrade in `changes`.
