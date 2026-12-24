# How the Mamdani calendar dataset was made

## Source

City & State obtained four months of Mayor Zohran Mamdani's daily calendar through a Freedom of Information Law request and [published the pages on Dec. 2, 2026](https://www.cityandstateny.com/politics/2026/12/look-what-mamdanis-been-doing-all-day/417502/) as four DocumentCloud files:

- [March 2026](https://www.documentcloud.org/documents/28944972-mamdani-schedule-march-2026/) (31 pages)
- [April 2026](https://www.documentcloud.org/documents/28944971-mamdani-schedule-april-2026/) (30 pages)
- [May 2026](https://www.documentcloud.org/documents/28944970-mamdani-schedule-may-2026/) (31 pages)
- [June 2026](https://www.documentcloud.org/documents/28944973-mamdani-schedule-june-2026/) (30 pages)

Each page is one day, printed from Outlook's daily view. The pages are scanned images. DocumentCloud's machine-read text for them is unusable, so every entry was transcribed from the 2,000-pixel-wide page images DocumentCloud serves.

## What a page looks like

- A header with the date and weekday.
- A band of all-day items. Some are black bars labeled "POL 87 (2)(b)," which cites the section of the state Public Officers Law that lets agencies withhold records whose release would be an unwarranted invasion of personal privacy.
- A time grid from 7 a.m. to 7 p.m. Entries in the grid are boxes with no times printed. Each box has a narrow colored bar down its left edge that covers the entry's scheduled span. The box itself is sometimes taller or shifted to make room for text, so the bar, not the box, gives the time.
- A list under the grid of entries after 7 p.m., and on a few days entries between midnight and 7 a.m., with start and end times printed. A gray triangle at the bottom of the grid on most pages is Outlook's pointer to these later entries.

## Transcription

Each day was written to one file in [`transcription/`](transcription/), named by month and day. The file records the header as printed, every all-day item, and every entry with its start, end, title, details, whether its text is cut off on the page, and where its time came from. Transcribers also noted anything unusual on the page.

Times come from one of three sources, recorded in the `time_source` field:

- **printed**: copied from the list under the grid.
- **strip**: measured. A script ([`tools/measure.js`](tools/measure.js)) finds the grid's 13 hour lines (7 a.m. through 7 p.m.) and each entry's colored bar, converts the bar's top and bottom pixel rows to clock times and rounds to the nearest five minutes. An hour is roughly 120 to 130 pixels tall on these pages, so five minutes is about 10 pixels. The script missed some bars (most often reddish bars and bars the same color as their box), and those were measured by hand with the same pixel-to-time conversion.
- **grid-estimate**: when two back-to-back entries in the same column share a bar color, their bars run together. The outer ends come from the bar; the boundary between the entries is taken from the edge of the second box and is less precise.

Text was copied as printed, including the calendar's own abbreviations, spacing and typos. Text cut off at the edge of a box was copied up to the cut and flagged. Where a word was unreadable it is marked `[illegible]`.

The written instructions given to the transcribers are in [`tools/transcription-instructions.md`](tools/transcription-instructions.md).

## Checks

- **Dates.** Every page's printed date and weekday were compared with its position in the file. The build script ([`build.py`](build.py)) refuses to run if any day's recorded date, page number or weekday disagree. All 122 match.
- **Second reading of every page.** A separate pass reread all 122 pages against the images without relying on the first transcription ([instructions](tools/verification-instructions.md)). For each page it counted every box, list line and all-day item and compared the count with the file; all 122 matched, with nothing missing and nothing extra. It remeasured every bar and reread every title and detail on enlarged images. It changed the times of seven entries:
  - Three early-March evening entries were set to the minute because they are off the five-minute grid (see below).
  - April 2: one entry's end moved from 9:00 a.m. to 9:05 a.m.
  - March 11: one entry's start moved from 6:45 p.m. to 6:55 p.m.
  - May 14: one entry's start moved from 4:05 p.m. to 4 p.m.
  - June 23: one entry's end moved from 11:10 a.m. to 11:15 a.m.

  It changed four bits of text: three letters half cut off at a box edge that had been read as whole letters, and one letter that had been guessed under an icon. It also corrected the time-source label on 281 entries; the times themselves did not change. Each file's `verified` field lists every change with the measurement behind it.
- **Spot check.** A third reader independently reread six days spread across the four months (March 9, April 24, May 20, May 28, June 5 and June 11; 197 entries) and compared them with the finished files. It found no errors in times or entry counts and two cut-off words on May 28 whose last letter had been misread.
- **Cut-off letters.** That finding led to a search of every cut-off title and detail for the same problem: a half-visible last letter read as a different letter, such as "Zohrar" for a clipped "Zohran." Where the cut-off text was the start of a phrase the calendar repeats constantly ("Mayor Zohran Mamdani," "Microsoft Teams Meeting," "United States"), the misread letter was dropped, leaving only letters that are certain. Eighteen entries were changed this way; each is logged in its day file.
- **Comparison with City & State's reporting.** The article's specific details all appear in the transcription: the Botte, Smyth and Tamarind meals with Speaker Julie Menin and her dinner at Gracie Mansion; the March 31 sewer investment press event and the stop at Istanbul Bay; the mid-June "NON-GOV" call time at Gracie Mansion; the June 22 "NON-GOV" neighborhood walk; the April 24 shoots for a legislative video and a Gotham FC video and the review of a script for a video with Council Member Chi Ossé, followed by the Ossé and door-knocking video shoots on April 25; and the late-March call with Morris Katz, which appears on March 23 as "[CALL] Morris x Mayor Mamdani." The article counts seven meetings or calls with Police Commissioner Jessica Tisch, and so does the transcription. Several of the article's other counts are lower than what the transcription shows, possibly because the reporters counted differently:

  | Item | City & State | Transcription |
  |---|---|---|
  | Year 1 delivery meetings | eight | 10 (titled "Year 1" or "Year One Delivery Meeting") |
  | Calls with Lina Khan | four | five |
  | Meals with Speaker Menin | at least four | five |
  | Other meetings with Speaker Menin | two | three |
  | Calls with Speaker Menin | 10 | 11 |

  Every entry in these counts was read twice, once in transcription and once in the second reading.

## Choices made in the build

- **Entries at the top of the grid.** An entry whose bar starts at the 7 a.m. line may have begun earlier; the page cannot say. All 15 such entries are shown as starting at "7 a.m. or earlier."
- **Entries at the bottom of the grid.** An entry whose bar runs into the 7 p.m. line has no end time unless the list under the grid gives one. There are 130 entries with no end time; they are left out of hour totals.
- **Times to the minute.** On March 5, 6 and 7, a withheld evening entry sits off the five-minute grid, apparently following sunset during Ramadan, as do printed entries at 7:01, 7:02 and 7:03 p.m. on March 14, 15 and 16. Those three grid entries were measured to the minute instead of rounded.
- **Entries past midnight.** An entry that runs past midnight can be printed on both days' pages. Both copies appear in the day views, but the second day's copy is excluded from counts and totals. Four entries are affected. Other entries between midnight and 6 a.m. appear only in the day views because the timeline on the page runs from 6 a.m. to midnight.
- **Quote marks.** Outlook prints some apostrophes straight and some curly, sometimes on the same page, and the scans do not always show which. All quote marks are set curly. Search treats straight and curly marks as the same.
- **Unexplained marks.** On April 15, April 29 and May 15 (twice), a small colored bar with no text sits inside the right edge of another entry. It may be an Outlook marker or an overlapping entry drawn too narrow to read. These were not counted as entries; the host entry's notes describe them.
- **Categories.** Each entry is assigned one category by matching words in its title, first matching rule wins. The rules are in `build.py` and listed on the page. They are blunt; search the text for anything that depends on reading the entry.

## Patterns

The page's pattern charts are computed in the browser from the same data.

- **Standing meetings** group entries by title. Bracketed tags such as "[TEAMS]" and "[HYBRID]" are ignored, and spelling variants count together (for example "Year 1 Delivery Meeting" and "Year One Delivery Meeting"). The matching rules are in `index.html`. A row's "mostly Fridays" appears only when at least half its entries fall on one weekday. "Typically around" gives the median start time, rounded to five minutes.
- **People** rows count entries whose title names the person. Prep sessions, debriefs, "Pre-Meet" entries and tentative "HOLD" entries are left out. An entry counts as a call if its category is Call.
- **Weeks** run Sunday to Saturday, starting March 1. The last week, June 28 to 30, is partial, so the four months span 18 weeks.
- **The weekday table** uses medians and leaves out entries between midnight and 5 a.m., which belong to the night before.

A gap in a row means no entry by that name was printed that day, not necessarily that a meeting was skipped.

## Places

The page's section on where the mayor spends his time reads each entry's place from its details line, the text under the title that Outlook fills from the meeting's location and attendee list. The rules are in [`tools/places.py`](tools/places.py).

- The mayor's name, attendee names and the words "Microsoft Teams Meeting" are not places and are dropped first, including versions cut off at the edge of the box.
- An entry naming any City Hall room, or City Hall itself, counts as City Hall. Rooms are grouped as the calendar names them ("COW," a City Hall room the calendar never spells out, is left as written).
- An entry naming Gracie Mansion or its address counts as Gracie Mansion.
- Any other place text counts as elsewhere.
- An entry with no place text counts as a Teams or Zoom meeting if its title or details say so, as a call if its title says call, and otherwise as having no place. Most entries with no place are travel or private appointments; many others are meetings that were probably at City Hall but don't say so. They are not assigned a place.

Every distinct place outside City Hall and Gracie Mansion (252 strings of text) was looked up with NYC City Planning's [GeoSearch](https://geosearch.planninglabs.nyc/) geocoder by [`tools/geocode.py`](tools/geocode.py), which saves the results in [`places.json`](places.json). Where the text included an address, the address was looked up; otherwise the venue name. Each result was then checked by hand against the calendar's text: the house number, the street and the borough implied by the ZIP code. Checking found the geocoder had put about 20 places in the wrong spot, often a venue with a similar name in another borough; those were looked up again by their street address, and the corrections are listed in the script. One address it does not know, 690 Brook Ave. in the Bronx, was placed where the city's 311 records put it. GeoSearch does not read street corners, so 19 intersections were placed where the two streets meet in the city's street centerline file (NYC Open Data, dataset inkn-q76z). Four places whose addresses are cut off or unreadable on the page are counted as elsewhere but left off the map. Seven entries were outside the city: one day in Albany and two soccer matches at stadiums in New Jersey.

Places within about 100 meters of each other are shown as one dot. Borough outlines are City Planning's borough boundaries with water excluded (NYC Open Data, dataset gthc-hcne), drawn by [`tools/boroughs.py`](tools/boroughs.py).

## Links to the transcripts archive

Calendar entries are linked to items in the [mayor's transcripts archive](https://joshgreenman1973.github.io/nyc-mamdani-transcripts/), which collects the city's official transcripts, the mayor's YouTube videos and other recordings. The archive had 210 transcripts, speeches, media appearances, videos and NYPD crime briefings dated March 1 to June 30, 2026. Each was compared with the calendar for the same date, using the item's title and, where the title was not enough, its opening lines (which often say where the event was and who spoke). An item was linked only when one calendar entry was clearly the event it records; prep sessions, travel and holds were never linked. The matching was done by Claude and every proposed link was then checked by hand; one was dropped.

127 items are linked. Fourteen rest on a single cue, mostly radio and TV interviews linked to a calendar block of interviews that day ("Press Interviews," "Call In Hits") and three videos posted the day the calendar shows them being filmed. Most of the 83 items without a link are social media clips, pre-recorded segments, or interviews taped or posted on a different day.

Eight items were dated in the archive by the day they were posted rather than the day of the event, a day or two later. For example, the City Winery Seder transcript was posted March 31 and the calendar shows the seder on March 30. The archive now dates those eight by the event, with the evidence for each in its `date_corrections.json`. Five of them are linked to their calendar entries; the other three (interviews with Telemundo, CNN and Hot 97) have no calendar entry that is clearly the interview. A ninth, a WNEW 102.7 interview, was taped on the afternoon of April 27 according to the calendar, but the host thanks the mayor "for talking to us this morning," so the archive's April 28 is probably the air date and was left alone.

The links are in [`transcript-matches-reviewed.json`](transcript-matches-reviewed.json), each with the reason for the match, and [`tools/match_transcripts.py`](tools/match_transcripts.py) writes the file both sites read.

## What the calendar is not

The calendar records scheduled time. Entries can be canceled, moved or run long without the page changing, and some entries are withheld or labeled only "Private Appointment."

## Rebuilding

```
python3 build.py transcription
```

This writes `data/schedules.json` (everything the page reads) and `data/entries.csv` (one row per entry). It reads `places.json`; run `python3 tools/geocode.py` first if the transcription names a new place, and check what it adds.
