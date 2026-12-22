# Everything, from a windowsill

A 2:43 narrated film: one continuous zoom across 43 powers of ten, rendered entirely from code (WebGL2, headless Chromium).

Rebuild: set `WS_WORK` to a working folder with the source data in `dl/`, then run
`sky.py hb.py web.py cat.py extras.py cities.js geo.py narrate.py timeline.py score.py`, then `all.sh` (frames), then `encode.sh` (a master, plus 1080p AV1 and 720p H.264 for the page), then `page_build.py`.
`stills.js` renders single frames at any scale.

- `glsl.js` shaders; `engine.js` scenes and camera; `overlay.js` scale bar, place names, title
- `timeline.py` camera schedule and narration cues; `score.py` music and sound
- Sources: PDB 4HHB, HYG v4.1 stars, Natural Earth, NYC borough boundaries, GeoNames (all-the-cities), NASA imagery (three-globe), Kokoro v0.19 voice via sherpa-onnx 1.12.26
