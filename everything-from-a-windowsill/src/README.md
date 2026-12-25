# How Big Is Space?

First titled “Everything, from a windowsill,” which is still the folder’s name.

A 2:43 narrated film: one continuous zoom across 43 powers of ten, rendered entirely from code (WebGL2, headless Chromium).

Rebuild: set `WS_WORK` to a working folder with the source data in `dl/`, then run
`sky.py hb.py web.py cat.py extras.py cities.js geo.py narrate.py timeline.py score.py`, then `all.sh` (frames), then `encode.sh` (a 1080p master, and the 720p file the page uses), then `page_build.py`.
`stills.js` renders single frames at any scale.

- `glsl.js` shaders; `engine.js` scenes and camera; `overlay.js` scale bar, place names, title
- `timeline.py` camera schedule and narration cues; `score.py` music and sound
- Sources: PDB 4HHB, HYG v4.1 stars, Natural Earth, NYC borough boundaries, GeoNames (all-the-cities), NASA imagery (three-globe), Kokoro v0.19 voice via sherpa-onnx 1.12.26

## Second film: "If the Earth Were a Marble"

The Earth is 1.5 centimeters wide on the same windowsill, and every distance and width is divided by the same number (12,742 km to 1.5 cm). 2:40, 24 frames a second, 3,840 frames.

- `marble_engine.js` adds a movable focus point, planets and stars, paths and the cat's paw to `engine.js`. `marble_film.js` holds the shots, true model positions and labels.
- `marble_narrate.py <voice model folder>` records the narration. `marble_score.py` writes the music, mix and captions. The cue times are in both `marble_score.py` and `marble_film.js`; keep them the same.
- `node marble_render.js $WS_WORK/fr2 1920x1080 1.6 0 3840 1` draws the frames and skips any that exist. For three workers, start at 0, 1 and 2 with a step of 3. This film is drawn on the graphics chip (Metal, on a Mac), so don't mix its frames with ones from `serve.js`'s software renderer.
- `marble_encode.sh` makes the 1080p master in `$WS_WORK` and `marble.mp4` and `marble.jpg` for the page. Then run `page_build.py`.

## Fifty places to look for life

`fifty_build.py <path to fifty-places-to-look/index.html>` turns that standalone page into `fifty-places.js`, the last section of this page. Edit the standalone page, not the generated file, then rebuild.

## What's out there? (glossary)

The entries are in `src/glossary_data.js` and the drawings and layout are in `src/glossary_ui.js`. Run `glossary_build.py` to join them into `glossary.js`. Styles are in `glossary.css`.

Titles are set in Gloock (`data/fonts/g4.woff2`, from Google Fonts). `page.css` styles the page and `glossary.css` the glossary.
