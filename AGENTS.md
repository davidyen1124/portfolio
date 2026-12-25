# Agent notes

"Run, David!": a 3D sideways chase that is also David's résumé. He is a monkey (his Chinese zodiac sign), the recruiters are ostriches, and
the pages fall out of his backpack. TypeScript + Vite + three.js + Rapier, deployed to GitHub Pages at
https://davidyen1124.github.io/portfolio/ by every push to `main`. There is no custom domain. Keep it that way.
The story, world by world: `docs/DESIGN.md`. The contract for a world's files: `docs/3D.md`; how they are made: `docs/3D-notes.md`. Sounds: `docs/SOUND.md`.

## Facts
- Years of experience: 11+ (133 months of professional roles as of Sep 2026: Dcard 23 + Yahoo 55 + Houzz 21 + Typeface/Zoom 34; the student-era Sparks Lab and CHOCOLABS are not counted). The résumé PDF's 9+ is stale. It becomes 12+ around Aug 2027.
- Facts must match `public/resume.pdf`, except Zoom (2025 to now), which David added directly and wants kept mysterious: Zoom's Meeting SDK and Video SDK for the web, nothing more. Describe the products only the way Zoom's own docs do (developers.zoom.us), and never invent what David built. Jokes are welcome, but only when they are obviously jokes.
- American spelling, few words, no private names. Janet is an ostrich.
- Everything that happens shows what the company does or what David did there. No unrelated gags. Nobody can lose, nothing is locked, nothing may cover him.
- GitHub Pages is the only host. Look at a change in `npm run preview` before pushing it: a push is live a few minutes later.

## Where things are
- `src/cv.mjs`: the résumé, the ten side projects, the other repositories. `npm run page` writes it into `index.html`; edit cv.mjs or `Tools/page.mjs`, never index.html.
- `src/facts.ts`: the words on the fact cards. `src/script.ts`: every spoken line and its caption.
- `src/stops.ts`: the companies in order, their light, music and printed page. `src/levels/*.ts`: one class per company; x counts from the start of the level. `src/level.ts`: what a level is made of (`block`, `fall`, `plat`, `wall`, `hook`, `page`, `at`, `tick`, `over`, `actor`, `tumble`).
- `src/game.ts`: phases, loading ahead, pages, being caught, the camera. `src/runner.ts`: him. `src/flock.ts`: them. `src/office.ts`: the first and the last picture. `src/parade.ts`: the ten wagons. `src/levels/edge.ts`: the end of the page.
- `src/actor.ts`, `src/species.ts`, `src/paint.ts`: how a drawn animal moves, how a herd of one species is drawn in two calls, how it is painted. `src/crowd.ts`: thousands of small pictures of them.
- `src/world.ts`: the photographed places (colour × baked light, dimmed where an animal stands in the sun). `src/paperway.ts`: the printed page between two worlds.
- `src/gfx.ts` (renderer, camera, the one quality setting), `src/warm.ts` (puts things on the graphics chip before anybody sees them), `src/phys.ts` (loose things), `src/hud.ts`, `src/sound.ts`, `src/main.ts`.

## Making things
| What | How |
|---|---|
| An animal | `Tools/cast.mjs`, `Tools/cast-locals.mjs` (signed distance shapes), `npm run cast` → `public/m/cast.bin`; look at it in `Tools/cast.html` with the dev server |
| The pictures of the crowd | `node Tools/crowd.mjs` (dev server running) → `public/art/crowd.webp` |
| A world | `blender/worlds/<id>.py`, `blender/w.sh <id> …` (see `docs/3D-notes.md`) → `public/w/<id>.*` |
| The big letters | `Tools/fonts.py` → `public/m/type.json` |
| The pictures on the wagons | `node Tools/frames.mjs` → `public/art/p/` |
| A noise | `Tools/audio/find.py`, `sfx.py`, `sources.py`. CC0 only |
| A voice line | `src/script.ts`, then `Tools/audio/voices.py` (Qwen3-TTS on the Mac). It writes the MP3 and the time of every word for the caption |
| Music | `Tools/audio/music.py` (local ACE-Step), `loop.py` |
| Link preview, icons, README cover | `npm run cover`, with the dev server running; then raise `V` in `Tools/page.mjs` |

## Gotchas that already bit once
- **No shader program may be built while somebody plays.** It stops the picture for up to 15 s on a phone's first visit. `warm()` builds them in the background and draws everything once, off screen. All species have the same number of colours (`PALS`) so that they share one program. Whatever is made later has to be warmed too.
- Never draw the scene into a render target: it needs its own version of every program.
- A world loads while he runs through the one before it. If it isn't ready, he runs on the spot on the printed page; nothing stops.
- Materials of a world are baked per piece: a kit piece's light doesn't change when it moves, only the animals' shadows do.
- A phone that runs out of memory takes the graphics chip away (`webglcontextlost`). `src/main.ts` covers the picture with paper, `forget()` + `warm()` put everything back, and the game goes on where it was. Test it with `WEBGL_lose_context`.
- He faces the camera at an angle while he runs. `Runner.put()` sets it; whatever turns him (the office, the parade, the edge) must not be the last to do so.
- His head never goes behind the fact card: `hud.lid()` tells the camera how low the card hangs.
- `rapier3d` is loaded as a .wasm file by a small plugin in `vite.config.ts`. The `-compat` package puts 4 MB of base64 into the JavaScript.
- iPhones allow sound only from a tap, so `sound.unlock()` is called from every button.
- A track's loop points are in `src/music.json`: MP3 files start with a gap that decoders don't agree on.
- `voices.py` rewrites `src/voices.json` after every line, which reloads the dev server's page.
- `◀` and `▶` turn into emoji on an iPhone. Draw arrows.
- The page's own address (link previews) comes from `VITE_SITE` in `vite.config.ts`.
- Tests are silent (`--mute-audio`). Nothing in the page is there for tests.

## Before pushing
```bash
npm run build && npm run preview &
npm run check      # four silent browsers, about a minute; pictures land in .cache/shots
```
Then look at the pictures: a check that passes says nothing about how it looks. With the dev server: `node Tools/whole.mjs 951x537t name` plays one whole
round at normal speed (4 minutes) and counts programs, pictures and stalls; `node Tools/mix.mjs 3 40 out.webm` records what a stretch sounds like, silently.
