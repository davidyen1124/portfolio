# Sound brief

"Run, David!" is a sideways chase game that is also a résumé (read `docs/DESIGN.md`). You make everything one hears: voices, music, effects. Funny, fast, warm, never a wall of noise.
The machinery of the page (Web Audio) is written elsewhere; you deliver files, two JSON files and honest notes.

## Voices → `public/audio/v/<id>.mp3`, `src/voices.json`
- `src/script.ts` has every line (who, text, mood, `say`) and the barks. Voices are synthetic, made on this Mac with Qwen3-TTS through mlx-audio: `Tools/audio/voices.py` (its Python lives in `.cache/kid/venv`) does designed voice → reference sentence → every line spoken after it → whisper check → word times.
  One reference wav per speaker and manner in `art/voice/<who>.wav`, committed. The mood goes into the instruction if the model follows it (VoiceDesign model for the reference; for lines try the variant that takes an instruction, or design several references per speaker: normal / shouting / whispering).
- Casting: **david**: American boy of eight or nine, scrappy, fast, breathless, very expressive (not the voice of the old duck: choose a new one). **janet**: American woman, thirties, sing-song corporate sunshine, slightly nasal, unstoppable. **crowd1–5**: five clearly different over-friendly adults (two women, two men, one very high),
  a little birdlike. **goat**: bleating impatient. **moose**: very deep, slow, polite Canadian. **hippo**: large sleepy woman, dry. **frog1/2**: small croaky. **owl1/2**: tired students, slightly hooty. **tortoise**: ancient, kind, incredibly slow. American English except the moose.
- Lines are short and *played*, not read: shouting is shouting. Five takes where it matters; pick by whisper correctness, then length, then ear. No line may say something twice, add words or trail off in noise. Trim to the first sound (≤ 30 ms), loudness −16 LUFS, peaks ≤ −1.5 dB, mono 44.1 kHz MP3 72–80 kbit/s.
- `src/voices.json`: `{ id: { d: seconds, w: [[start,end] for every word of `text`] } }`; barks as `hup1`, `hup2`, … with `d` only.
- Astra listens (`Tools/audio/HEAR.md` says how a file is played to it; `codex exec -m gpt-6.3-astra`; David allowed the credits): per speaker one reel; questions: is it the same person every time, does it sound like the casting, American?, acted or read out, funny?, any artefact. Redo what fails. Never play anything through the Mac's speakers.

## Music → `public/audio/m/<name>.mp3`, `src/music.json`
Local ACE-Step (`Tools/audio/music.py`, server: `cd` to where `.cache/old` notes/`ps`/`mdfind` say the ACE-Step checkout is, `uv run --no-sync acestep-api --host 127.0.0.1 --port 8001`; stop your own server by PID when you are done). Instrumental, funny, tuneful, live band. All chase tracks at **150 BPM (or 75 felt)**, 4/4, so that the page can cross-fade on a bar; each world its own band and key, but one family: a cheeky, hummable chase tune.
| name | for | band |
|---|---|---|
| `title` | the office at 2 a.m. | quiet, sneaky: upright bass, brushes, muted trumpet; loops; 100 BPM allowed |
| `zoom` | rooftops, video calls | surf guitar and organ with glassy synth bleeps |
| `typeface` | printing hall | clanking big-band swing, typewriter and anvil percussion, baritone sax |
| `houzz` | suburb, furniture rain | bouncy sunshine ska-polka with tuba, whistle, xylophone |
| `yahoo` | mine carts in a canyon | runaway spaghetti western: twang guitar, whip, galloping snare, whistling |
| `chocolabs` | Taipei lane in the rain | Taiwanese night-market funk: suona, moon lute, slap bass, cowbell |
| `dcard` | midnight forest | spooky klezmer-tango: clarinet, pizzicato, accordion, bongos |
| `sparks` | avalanche | full-speed Balkan brass with guzheng runs and huge drums |
| `edge` | the end of the page | almost nothing: a single toy piano with the tune, slow |
| `parade` | after hours | triumphant marching band with confetti, the tune at its biggest |
60–80 s each, looped without a click (`Tools/audio/loop.py`; loop points in `src/music.json` as `{name:{bpm,start,end,beat0}}` in seconds, `beat0` = time of the first downbeat, measured), −18 LUFS, MP3 ~112 kbit/s. Make 3–4 seeds each, measure tempo and tuning, let Astra pick (tuneful? funny? clean start? does it fit the world?). Never call something finished that is only drums.

## Effects → `public/audio/s/<name><n>.mp3`, `Tools/audio/sfx.py`, `public/audio/SOURCES.md`
Real CC0 recordings from Freesound (`Tools/audio/find.py`, `sfx.py`; old cuts are in `.cache/old/audio/s` with their sources in `.cache/old/audio/SOURCES.md`, reuse what fits). Every file is listed with its source. Short, dry, at the first sample; levels matched (impact −14, small −20 LUFS-ish by ear). Two or three variants of everything that happens often. Names:
`jump` (soft cloth whoosh), `land` (bare feet, small), `landpaper`, `landmetal`, `landwood`, `landsnow`, `slide` (cloth on asphalt .5 s), `slidemetal`, `swing` (rope creak + air), `grab`, `whoosh` (fast pass-by), `page` (one sheet snatched out of the air), `pagegold` (the same + small bell), `paperburst` (body bursting through a big sheet), `paperfly` (many sheets), `inkstep` (wet tiny steps),
`peel` (banana thrown, squelch), `slip` (comic slip: rubber squeak), `pile` (many soft bodies and feathers crashing into each other, .8 s), `squawk` (ostrich/goose/turkey, 5 different), `flap` (big wings), `stampede` (a 4 s loop of many running bird feet, light, no hoofs), `slurp` (noodles), `door` (creak), `window` (sash thrown open + glass rattle), `pop` (squeezed out), `stretch` (rubber), `boing` (sofa springs), `springs`, `bump`, `crash` (furniture), `glass`, `splash`, `chandelier` (crystals),
`clunk` (heavy thing slots in), `button` (big industrial button), `buttonup`, `joinchime` (a friendly two-note *own* sound, not Zoom's), `mute` (the world swallowed: short reverse suck), `glitch`, `barfall` (heavy slab), `crane`, `siren` far away, `press` (steam and iron: down), `pressup`, `belt` (loop), `stamp`, `tick`, `ticks` (fast clock), `plugin` (electric socket thunk + buzz), `spark`, `shutter`, `click` (mouse), `topple` (wooden giant letter falls), `chew` (paper), `spikes`,
`thud` (room lands on grass), `piano` (upright piano dropped, all strings), `snap` (picture gets sharp), `lever`, `spin` (house turns round: big wooden groan + whoosh), `cartroll` (loop, wheels on rails), `cartclack`, `switch`, `rumble` (loop), `boulder`, `wake` (hippo snort), `gate`, `rain` (loop, light), `awning` (canvas boing), `rip` (canvas tears), `train` (express passing, 4 s loop), `horn`, `crossing` (two-tone bell loop), `croak` (4), `hoot` (4), `phones` (many tiny vibrations and clicks, loop), `bridge` (wood creak), `bell1` `bell2` `bell3` (three pitches: C, E, G), `notify` (own sound), `waterfall` (loop, far),
`snowslide` (loop), `avalanche` (4 s rise), `guzheng` (one fast run, 2 variants), `gong`, `chairroll` (loop), `cheer` (crowd of silly birds and people, 2.5 s), `gasp` (crowd), `partyhorn`, `confetti`, `meow` (3), `vinyl`, `chime` (UI), `card` (paper card slides in), `tap` (UI).
Loops loop cleanly (points in `src/sfx.json`: `{name:{n:variants, loop?:[start,end], gain}}`).

## Rules
Nothing through the speakers. Own processes stopped by PID. Everything under `public/audio` ≤ 14 MB in total. Notes for the page in `docs/SOUND-notes.md` (what, how loud, what is weak). Say plainly what nobody has listened to. Don't touch files outside `public/audio`, `src/voices.json`, `src/music.json`, `src/sfx.json`, `Tools/audio`, `art/voice`, `docs/SOUND-notes.md`. No commits.
