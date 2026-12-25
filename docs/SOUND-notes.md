# Sound notes (for the page)

## effects v1
`public/audio/s/<name><n>.mp3` + `src/sfx.json` (`{name:{n, loop?:[start,end], gain}}`), sources in `public/audio/SOURCES.md`.
Every name has a digit, also single ones (`gong1`). `bell` is one name with n=3: `bell1` C, `bell2` E, `bell3` G.
Loops: belt, cartroll, chairroll, crossing, phones, rain, rumble, snowslide, stampede, train, waterfall (play `loop` seconds with `loopStart/loopEnd`).
Levels are in the files (impacts loudest, small things about 6 dB under, beds about 10 under); `gain` is 1.

**Listened (Astra), three rounds:** weak ones replaced; on the last re-listen all fine but `snowslide1` (slight). Nobody has heard them in the game.

## voices v2 (second pass, listened)
`public/audio/v/<id>.mp3` + `src/voices.json` (`{id:{d, w:[[start,end] per word of text]}}`; barks `hup1…`, `ow1…`, `whee1…`, `aah1…`, `yes1…` have `d` only). All 130 lines and barks of `src/script.ts`, 2.2 MB, mono 72 kbit/s, peaks ≤ −1.5 dB, median −16.4 LUFS. The whispers (`odd`, `f_pig`, `exam`) and the muffled `thex` are about 3.5 dB quieter on purpose.

- **Made how:** Qwen3-TTS on this Mac (`Tools/audio/voices.py`); references in `art/voice`, chosen takes in `art/voice/picks.json`. The model cannot whisper or hold a scream, so whispers and long shouts are signal processing on its takes. Some ids changed since v1: the page only needs the new files and `voices.json`.
- **What the listener said:** David is a consistent, convincing American kid of about nine, scrappy and funny; Janet and the other animals hold their voices; no accent switches. The five clips it marked "must redo" (`js`, `odd`, `exam`, `c_react`, `aah1`) were remade and passed, as did `aah2`, `email`, `after`, `f_rice`.
- **Weak:** many of David's moods come out as the same excited announcement, and his quiet lines are the least good (`p_dcard`, `threehundred`, `ab`, `modal`). `f_pig` is still raspy, `f_momo` is not really a whisper. `installs`, `ninety`, `search` sound proud where they should panic. Janet's `fifteen` and `b_reply` don't project enough, `ohhh` is more squeal than "ohhh". `b_role`, `b_salary` sound recited. `paper` has no chewing; the frogs and owls sound more like people than animals.
- **After the mix was heard:** `c_node` now says "Node dot JS! Oh, my heart!", `p_zoom` is a real "Shhh…" take without the whisper processing, `js` ends deadpan, `twosec` lost its shrill lift. While anybody speaks, music and effects step back and a running shout fades (`duck()` in `src/sound.ts`).
- **Nobody has heard:** no person has listened to any of it (only Astra and whisper); nothing was tried on a phone speaker.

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
