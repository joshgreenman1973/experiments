# Transcribing Mayor Mamdani's FOIL'd daily calendars

City & State obtained four months (March–June 2026) of Mayor Zohran Mamdani's daily calendar
pages via FOIL and posted them to DocumentCloud. Each PDF page is one day: an Outlook
"daily style" printout. The built-in OCR is garbage, so we transcribe from the page images.
Accuracy is the whole point: the user said "make 100% sure you're not confusing any
dates/times and text." Never guess. If something is unreadable, write `[illegible]` and
say so in `notes`.

## Page anatomy (Outlook daily print)
- Header: big date ("March 31, 2026") and weekday. Two mini month calendars at right (ignore).
- Day header band: weekday, day number, then zero or more ALL-DAY / multi-day banners
  (e.g. "From Feb 27  [EXTERNAL] Zohran Kwame Mamdani - Washington, Antoine  To Mar 16",
  or a black redaction bar labelled "POL 87 (2)(b)" — that's a FOIL redaction citing
  Public Officers Law §87(2)(b)).
- Time grid: hour rows labelled 7 AM … 6 (PM). The grid covers 7:00 am to 7:00 pm.
- Event boxes inside the grid. Each box has a narrow coloured "free/busy strip" down its
  left edge. **The strip's vertical extent is the event's true time span** (boxes are
  sometimes taller/shifted to fit text). Bold first text = title; following text after
  ";" or on next lines = location / attendees.
- Below the grid: a list of events after 7 pm with **printed exact times**, e.g.
  "7:05pm - 7:35pm Transgender Day of Visibility at The LGBT Center(208 W 13th St, …)".
  Check also whether any similar list appears ABOVE the grid for events before 7 am.
- Footer: "Mayor Zohran Mamdani" and the page number.

## Tool: pixel-measured strip times
Open your own Chrome tab (tabs_create_mcp) and navigate it to
`https://s3.documentcloud.org/documents/28944972/pages/mamdani-schedule-march-2026-p1-xlarge.gif`
(any page image on that host works). Then run in that tab:

```js
eval(localStorage.getItem('DClib')); 'ok'
```

If that returns an error because DClib is missing, read the file
`tools/measure.js`
and paste its contents into javascript_tool instead.

Then for each page: `await DC.show('<mon>', <page>)` where mon is mar/apr/may/jun.
It replaces the tab content with the page image (1500px wide) with **red numbered labels**,
each placed immediately left of the TOP of a detected free/busy strip, and returns lines like
`7 10:30am-11:00am #968bbf [start?]` = label 7, strip runs 10:30–11:00 (rounded to 5 min),
strip colour. Flags: `start?`/`end?` = measured edge sits >1.6 min off a 5-minute mark
(still use the rounded value, but look); `TOP` = strip touches 7 am grid top (may have
started earlier); `BOTTOM` = strip runs into the 7 pm grid bottom (true end may be later —
check the after-7pm list). It also prints how many hour rules it found: expect 13.
If it is not 13, the times are unreliable for that page — estimate visually from the
grid and set time_source to "grid-estimate" for every event on that page, and say so.

Known detector quirks you must catch by looking:
- Two back-to-back events in the same column with the same strip colour can MERGE into one
  strip (one label spanning both). Then the first event's start comes from the strip, the
  boundary between them must be estimated from where the second box starts, and the
  estimated times get time_source "grid-estimate".
- Occasionally a label lands on something that isn't an event's strip (text, an icon).
  List those ids in `false_labels`.
- A box may have no label (missed strip). Add it with grid-estimated times.
- A label's number sits just LEFT of the strip; the event is the box that strip belongs to,
  i.e. the box immediately to the RIGHT of the label.

Screenshots: `window.scrollTo(0,0)` then screenshot; `window.scrollTo(0,10000)` then
screenshot (bottom incl. after-7pm list). Use the `zoom` action on regions to read small
or truncated text — zoom generously; do not transcribe from a blurry view.
Use browser_batch to combine show + scroll + screenshots in one call.

## Output: one JSON file per day
Write to `transcription/<mon>/<DD>.json`
(e.g. data/apr/01.json) as soon as each day is done, so nothing is lost:

```json
{
  "doc": "apr", "page": 1,
  "date": "2026-04-01",
  "header_as_printed": "April 1, 2026 / Wednesday",
  "hour_rules": 13,
  "all_day": [
    {"text": "POL 87 (2)(b)", "redacted": true, "range_as_printed": null}
  ],
  "events": [
    {"label": 1, "start": "08:00", "end": "08:30", "time_source": "strip",
     "title": "[TEAMS] Mayor Morning Briefing",
     "details": "Microsoft Teams Meeting; Mayor Zohran Mamdani",
     "truncated": false, "color": "#f9ac79", "notes": ""},
    {"label": null, "start": "19:15", "end": "19:30", "time_source": "printed",
     "title": "[TEAMS] Remarks Prep: Tomorrow's 100 Days Press Facing Event",
     "details": "Microsoft Teams Meeting", "truncated": false, "color": null, "notes": ""}
  ],
  "false_labels": [],
  "notes": ""
}
```

Rules:
- `date` must match the printed header; confirm the header day equals the page number and the
  weekday is right for 2026. If anything disagrees, say so loudly in notes.
- Times are 24-hour "HH:MM". time_source is one of: "strip" (label times as returned),
  "printed" (after-7pm list), "grid-estimate" (you estimated from box position).
  For BOTTOM-flagged events with no later info, set end to null and note "runs past 7pm grid".
- title = the bold text exactly as printed, including bracket tags like [TEAMS], [CALL],
  [HYBRID], [STOP-BY], [BIKE]. details = the remaining text exactly as printed (location,
  "Microsoft Teams Meeting", "Mayor Zohran Mamdani", etc.), joined with "; " if on separate lines.
- Copy text exactly: spelling, capitalisation, punctuation, abbreviations. Do not fix typos,
  do not expand names, do not infer cut-off words. If the box cuts the text off, transcribe
  what is visible and set truncated: true.
- Every box in the grid and every after-hours line must appear exactly once. Banners go in all_day.
- Redaction bars: transcribe their label text (e.g. "POL 87 (2)(b)") and mark redacted.
- Order events by start time.

When you finish, reply with: days written, total events, every page where hour_rules != 13,
every day with grid-estimate times, and anything odd (pre-7am list, unreadable text,
date mismatches). Close your tab when done.

## Resuming
Some days are already done. Before each page, check whether its JSON file already exists in
data/<mon>/; if it does, skip that page (do not redo or overwrite it). Only do the pages in
your assigned range. Write each file the moment a day is finished.
