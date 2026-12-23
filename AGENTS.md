# Agent notes

"The Shelf": a 3D sideways game that is also David's résumé. TypeScript + Vite + three.js + Rapier, deployed to GitHub Pages at
https://davidyen1124.github.io/portfolio/ by every push to `main`. There is no custom domain. Keep it that way.
The design, room by room, is in `docs/DESIGN.md`; the brief for the objects is `docs/3D.md`.

## Facts
- Years of experience: 11+ (133 months of professional roles as of Sep 2026: Dcard 23 + Yahoo 55 + Houzz 21 + Typeface/Zoom 34; the student-era Sparks Lab and CHOCOLABS are not counted). The résumé PDF's 9+ is stale. It becomes 12+ around Aug 2027.
- Facts must match `public/resume.pdf`, except Zoom (2025 to now), which David added directly and wants kept mysterious: Zoom's Meeting SDK and Video SDK for the web, nothing more. Describe the products only the way Zoom's own docs do (developers.zoom.us), and never invent what David built. Jokes are welcome, but only when they are obviously jokes.
- American spelling, few words, no private names.

## Where things are
- `src/cv.mjs`: the résumé page. `npm run page` writes it into `index.html`; edit cv.mjs or `Tools/page.mjs`, never index.html.
- `src/facts.ts`: the words on the fact cards. `src/script.ts`: every spoken line and its caption.
- `src/rooms/*.ts`: one class per company (`after.ts` holds the three after-hours rooms). `src/rooms.json`: where each room is, its light and its steps; Blender reads it too.
- `src/phys.ts` (Thing: a model, a body, a price), `src/duck.ts`, `src/stage.ts` (Room), `src/main.ts` (loading, loop, fast forward), `src/gfx.ts` (renderer, materials, camera).
- `src/models.json`, `src/voices.json`, `src/music.json`, `src/tiles.json`: written by the tools.

## Making things
| What | How |
|---|---|
| A scan | an entry in `Tools/models.mjs`, `node Tools/ph.mjs`, `npm run models` → `public/m/` |
| An object of our own | `blender/objects/<name>.py` through `blender/blender.sh` → `assets/raw/` (git-ignored) → `npm run models` |
| A room's walls or light | `blender/sets.py`, `blender/bakes.sh <room>` → `public/l/`, `public/e/`, then `npm run models` |
| Company names | `blender/letters.py` |
| A picture on a wall | `art/manifest.mjs`, `Tools/gen.mjs` (Codex image_gen), `Tools/prints.mjs` → `public/p/` |
| A noise | `Tools/audio/find.py`, `sfx.py`, then `sources.py`. CC0 only |
| A voice line | `src/script.ts`, then `Tools/audio/voices.py`. The ElevenLabs key stays in David's home folder; only the MP3s are in git |
| Music | `Tools/audio/music.py` (local ACE-Step), `loop.py` |
| Link preview, icons, README cover | `npm run cover`, with the dev server running |

## Gotchas that already bit once
- The duck's lane is z = 0 and it is .44 wide to each side. A turned box that reaches into it stops the duck without looking like it does. Give deep things their own `shape`.
- Rooms load around the duck. Anything that touches all rooms (tidy, fast forward) has to skip the ones that aren't `ready`.
- Only the room the duck is in, and what stands within 7 units of it, has live bodies.
- Hull colliders are made from 12 points around the foot as well as the outline. Without them, cups fall over by themselves.
- `rapier3d` is loaded as a .wasm file by a small plugin in `vite.config.ts`. The `-compat` package puts 4 MB of base64 into the JavaScript.
- iPhones allow sound only from a tap, so `sound.unlock()` is called from the start button.
- A track's loop points are in `src/music.json`: MP3 files start with a gap that decoders don't agree on.
- Tests are silent (`--mute-audio`). Nothing in the page is there for tests.

## Before pushing
```bash
npm run build && npm run preview &
npm run check
node Tools/look.mjs 402x712 "go; wait 3; right 4; shot phone"     # dev server; pictures land in .cache/shots
```
Then look at the pictures: a check that passes says nothing about how it looks.
