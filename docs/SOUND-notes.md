# Sound notes (for the page)

## effects v1
`public/audio/s/<name><n>.mp3` + `src/sfx.json` (`{name:{n, loop?:[start,end], gain}}`), sources in `public/audio/SOURCES.md`.
Every name has a digit, also single ones (`gong1`). `bell` is one name with n=3: `bell1` C, `bell2` E, `bell3` G.
Loops: belt, cartroll, chairroll, crossing, phones, rain, rumble, snowslide, stampede, train, waterfall (play `loop` seconds with `loopStart/loopEnd`).
Levels are in the files (impacts loudest, small things about 6 dB under, beds about 10 under); `gain` is 1.

## voices v1
`public/audio/v/<id>.mp3` + `src/voices.json` (`{id:{d, w:[[start,end] per word of text]}}`; barks `hup1…`, `ow1…`, `whee1…`, `aah1…`, `yes1…` have `d` only). −16 LUFS, peaks ≤ −1.5 dB, mono 72 kbit/s. All lines and barks of `src/script.ts` exist. Not yet heard by the listener; second pass to come.

## music v1 (final levels, listened)
All ten in `public/audio/m/<name>.mp3` + `src/music.json` (`{name:{bpm,start,end,beat0}}`, seconds in the file): title, zoom, typeface, houzz, yahoo, chocolabs, dcard, sparks, parade, edge. 8.4 MB.

- **Level:** every file is −18.4 LUFS, true peak −4 dB or lower. Suggested bus: music 0 dB while nobody speaks, −8 dB under a line (100 ms down, 400 ms back). `edge` is very sparse, so it sounds quieter than the number; +2 dB is fine.
- **Loop:** `loopStart = start`, `loopEnd = end`; `beat0 = start` is the first downbeat. Do not use `<audio loop>`.
- **Cross-fading:** zoom, typeface, houzz, yahoo, chocolabs, dcard, sparks, parade are all 40 bars at 150 BPM (64.0 s) over one written tune in one form, so swap on a bar line and start the new track at the same position (`(t − beat0) mod 64`). Keys differ: E, F, G, A minor, D, D minor, E minor, B♭.
- **title** (100 BPM, 76.8 s, the tune in C minor) and **edge** (75 BPM, 51.2 s, the tune on a toy piano) don't share the grid: just fade.
- **Made how:** the tune is written in `Tools/audio/tune.py`; ACE-Step "cover" re-plays that guide with each band (`music.py`, strength 0.85; title 0.6, yahoo and parade 0.72). `edge` is the guide's own synthetic toy piano in a synthetic room, not ACE-Step.
- **Takes used** (for `loop.py`): zoom-11-c0.85, title-12-c0.6@1, typeface-11-c0.85, houzz-11-c0.85, yahoo-12-c0.72, chocolabs-11-c0.85, dcard-11-c0.85, sparks-11-c0.85, parade-12-c0.72, edge-toy.
- **What the listener said (Astra, first 30 s of each and every seam):** the tune is recognisable in all of them; typeface, dcard, chocolabs best. All seams smooth.
- **Weak:** the bands sound more alike than the brief asked (the cover keeps the guide's shape): zoom is more funk than surf, houzz has little tuba, dcard more haunted than tango, chocolabs' suona sounds synthetic, sparks has small drums, parade could be bigger, yahoo never quite gallops and has a squeaky almost-voice now and then.
- **Nobody has heard:** the tracks past their first 30 s as a whole (only excerpts and seams), and nothing on a phone speaker or under speech.
