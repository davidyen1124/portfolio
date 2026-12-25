# Agent notes

"Run, David!": a 3D sideways chase that is also David's résumé. He is a monkey (his Chinese zodiac sign), the recruiters are ostriches, and
the pages fall out of his backpack. TypeScript + Vite + three.js + Rapier, deployed to GitHub Pages at
https://davidyen1124.github.io/portfolio/ by every push to `main`. There is no custom domain. Keep it that way.
The story, world by world: `docs/DESIGN.md`. The contract for a world's files: `docs/3D.md`; how they are made: `docs/3D-notes.md`. Sounds: `docs/SOUND.md`.

## Facts
- Years of experience: 11+ (133 months of professional roles as of Sep 2026: Dcard 23 + Yahoo 55 + Houzz 21 + Typeface/Zoom 34; the student-era Sparks Lab and CHOCOLABS are not counted). The résumé PDF's 9+ is stale. It becomes 12+ around Aug 2027.
- Facts must match `public/resume.pdf`, except Zoom (2025 to now), which David added directly and wants kept mysterious: Zoom's Meeting SDK and Video SDK for the web, nothing more. Describe the products only the way Zoom's own docs do (developers.zoom.us), and never invent what David built. Jokes are welcome, but only when they are obviously jokes.
- American spelling, few words, no private names. Janet is an ostrich.
- **English only, everywhere**: signs, shop names, the skyline, the pictures of the projects (their own screens are partly in Chinese: `Tools/frames.mjs` writes English over them).
- Nothing gets old: what somebody calls out is said once in a round (`Game.once`). A new line needs a reason to be heard twice.
- Few buttons: Email David, Résumé, GitHub, from the moment his address stands there until the end. After hours is a place he runs through, not a menu.
- School is only in the written résumé. The run goes from the first job straight to the side projects; every stop begins with the same kind of printed page, and only the last one ends.
- The email comes last, after the projects. The recruiters bring back every page he missed, so the counter always ends full: a "35 of 38" looks like something went wrong.
- Everything that happens shows what the company does or what David did there. No unrelated gags. Nobody can lose, nothing is locked, nothing may cover him.
- GitHub Pages is the only host. Look at a change in `npm run preview` before pushing it: a push is live a few minutes later.

## Where things are
- `src/cv.mjs`: the résumé, the ten side projects, the other repositories. `npm run page` writes it into `index.html`; edit cv.mjs or `Tools/page.mjs`, never index.html.
- `src/facts.ts`: the words on the fact cards. `src/script.ts`: every spoken line and its caption.
- `src/stops.ts`: the companies in order, their light, music and printed page. `src/levels/*.ts`: one class per company; x counts from the start of the level. `src/level.ts`: what a level is made of (`block`, `fall`, `plat`, `wall`, `hook`, `page`, `at`, `tick`, `over`, `actor`, `tumble`).
- `src/game.ts`: phases, loading ahead, pages, being caught, the camera. `src/runner.ts`: him. `src/flock.ts`: them. `src/office.ts`: the first and the last picture. `src/ramen.ts`: his bowl, how he eats from it, how it flies. `src/levels/after.ts`: After hours, the ten wagons on the desk. `src/levels/email.ts`: the last page, 3,214 ostriches and his address. It has no button on the map.
- `src/actor.ts`, `src/species.ts`, `src/paint.ts`: how a drawn animal moves, how a herd of one species is drawn in two calls, how it is painted. `src/crowd.ts`: thousands of small pictures of them.
- `src/world.ts`: the photographed places (colour × baked light, dimmed where an animal stands in the sun). `src/paperway.ts`: the printed page between two worlds.
- `src/gfx.ts` (renderer, camera, the one quality setting), `src/warm.ts` (puts things on the graphics chip before anybody sees them), `src/phys.ts` (loose things), `src/hud.ts`, `src/sound.ts`, `src/main.ts`.

## Making things
| What | How |
|---|---|
| An animal | `Tools/cast.mjs`, `Tools/cast-locals.mjs` (signed distance shapes), `npm run cast` → `public/m/cast.bin`; look at it in `Tools/cast.html` with the dev server |
| The pictures of the crowd | `node Tools/crowd.mjs` (dev server running) → `public/art/crowd.webp` |
| A world | `blender/worlds/<id>.py`, `blender/w.sh <id> …` (see `docs/3D-notes.md`) → `public/w/<id>.*` |
| The ramen | `blender/blender.sh -P objects/ramen.py -- shot=1` (look) or `bake=1`, then `node Tools/packramen.mjs` → `public/m/ramen.glb` |
| The big letters | `Tools/fonts.py` → `public/m/type.json` |
| The pictures on the wagons | `node Tools/frames.mjs` → `public/art/p/`, from screenshots of the live projects in `.cache/ref/en/` (not in git) |
| A noise | `Tools/audio/find.py`, `sfx.py`, `sources.py`. CC0 only |
| A voice line | `src/script.ts`, then `Tools/audio/voices.py` (Qwen3-TTS on the Mac). It writes the MP3 and the time of every word for the caption |
| Music | `Tools/audio/music.py` (local ACE-Step), `loop.py` |
| Link preview, icons, README cover | `npm run cover`, with the dev server running; then raise `V` in `Tools/page.mjs` |

## Gotchas that already bit once
- **No shader program may be built while somebody plays.** It stops the picture for up to 15 s on a phone's first visit. `warm()` builds them in the background and draws everything once, off screen. All species have the same number of colours (`PALS`) so that they share one program. Whatever is made later has to be warmed too.
- A picture of several megapixels goes to the graphics chip in strips (`send()` in `src/warm.ts`): in one piece it stopped the game for 60 ms. The letters of the
  next printed page are cut out a few per frame (`later` in `src/paperway.ts`), and those of the last two pages before the page is made (`ahead`). To find the next one: a CPU profile of the frames longer than 28 ms.
- Never draw the scene into a render target: it needs its own version of every program.
- A world loads while he runs through the one before it. If it isn't ready, he runs on the spot on the printed page; nothing stops.
- Materials of a world are baked per piece: a kit piece's light doesn't change when it moves, only the animals' shadows do.
- A phone that runs out of memory takes the graphics chip away (`webglcontextlost`). `src/main.ts` covers the picture with paper, `forget()` + `warm()` put everything back, and the game goes on where it was. Test it with `WEBGL_lose_context`.
- He faces the camera at an angle while he runs. `Runner.put()` sets it; whatever turns him (the office, the last page) must not be the last to do so.
- His head never goes behind the fact card: `hud.lid()` tells the camera how low the card hangs.
- `rapier3d` is loaded as a .wasm file by a small plugin in `vite.config.ts`. The `-compat` package puts 4 MB of base64 into the JavaScript.
- iPhones allow sound only from a tap. Any first tap or key starts it (`src/main.ts`), and the speaker shows what can be *heard*, never what is wished for: crossed out until sound
  really runs. Tapping it while nothing is heard always means "on". Headless Chromium has no such rule: `strict` in `Tools/check.mjs` puts it in.
- The title has music (`title`). `Game.run()` must not silence it: the first company changes the tune.
- A tap needs a moment (0.3 s on a phone) before anything can be heard. Whoever starts something with a tap waits for it (`sound.ready()`), or the first line is only a caption: for days nobody heard "Hiii! David?" when "Run!" was the first tap.
- What must sound at once is asked for ahead (`sound.ahead()`); everything else is fetched quietly after the title (`sound.rest()`). Before that, every noise was silent the first time it was needed.
- `say()`: whoever has begun a sentence ends it, the next one waits. What a page is about (`key`) goes before chatter, `over` waits as long as it takes; chatter whose moment has passed is dropped. A shout without a caption (`bark`) stays quiet while somebody talks. After adding lines run `Tools/hear.mjs`: it lists every line that is never heard or cut.
- A line about something one can see ("Where's the X?", the tortoise's question) needs its place to itself: `L.hushed.push([from, to])` keeps chatter out of that stretch. After hours is hushed all the way, or the names come a wagon late.
- A track's loop points are in `src/music.json`: MP3 files start with a gap that decoders don't agree on.
- `voices.py` rewrites `src/voices.json` after every line, which reloads the dev server's page.
- `◀` and `▶` turn into emoji on an iPhone. Draw arrows.
- The page's own address (link previews) comes from `VITE_SITE` in `vite.config.ts`.
- Whoever jumps up through something one can stand on passes in front of it (`Level.above`, `Level.past`), and the birds duck under what hangs low. A new thing to stand on needs its `o`, or the page guesses how deep it is.
- What stands in his way is one of these, never just `wall: false` (he would run through it): `block`/`wall` (he bounces off it), `plat: { step: true }` (knee-high: he hops up by himself), `solid` (a house: nobody comes up through it), `L.aside` (the birds run around it), `beside()` (he comes down in front of it).
- What `zoo` draws (dominoes, ostriches, fruit) is an empty object in the level: a box measured around it is empty, and `Infinity` in his position erases his head, arms and legs until he is put somewhere new. Ask `isEmpty()` first. To look for it: play a stretch and check that every number of `run.a` is finite.
- An own shader (`RawShaderMaterial`) on an `InstancedMesh` needs `flat(hex, { many: true })`: three.js doesn't tell it about the instances, and then nothing is drawn, without any error. The pages and all flying papers were invisible for a day.
- The height one stands on is the real one, not the box around the piece: `TOPS` in `src/world.ts`. A piece isn't always drawn around its middle either (`kit[..].min`): `block()` knows, `plat()` doesn't.
- A world ends where the page begins: `len` is the end of the last thing to stand on, or he falls between the two, where no level rescues him.
- Nothing that flies covers his face: whatever comes near it on our side shrinks away (`fx.face`).
- A shiny surface that isn't metal mirrors with its flat normal. With the compressed normal map the light breaks into blocks.
- `#fact` lets touches through to the game, its link doesn't.
- What carries him tells the actor how fast (`drift`), or his hands and feet stay behind. Loose paper flies behind him (`LOOSE` in `src/fx.ts`), never across his face.
- Something as deep as the lane (a room, the open lid of a watch) gets a `yard`: he runs along its front.
- Right after the phone is turned `view.h` is still the old one: plan a shot with `base()`.
- `fall()` drops a thing so that it is down before he gets there. Measure walls and plats of a falling thing from where it comes to rest (`dy`), not from the sky.
- A thing he hangs from is made with `hangs()`: it leans over, but the place his tail holds stays where the hook is.
- A somersault is a whole number of turns, or he snaps upright when he lands. Arms and legs have a longest length (`src/actor.ts`).
- Captions are always one line: the font shrinks instead.
- Upright screens: the opening scene shows only as much as the room is high, and the address on the last page has three rows (`Email.tall`). Look at both after touching the camera.
- The light's direction is `aim` (`src/gfx.ts`): it turns there. Setting `key` by hand makes every shadow jump.
- The iPhone simulator puts white paper into one big gray shadow (it can't compare depths). A real iPhone doesn't.
- The takes of a line that were chosen by ear are in `art/voice/picks.json`, spelling included: after changing a line's text, pick again, or `make` speaks the old words.
- Tests are silent (`--mute-audio`). Nothing in the page is there for tests.

## Before pushing
```bash
npm run build && npm run preview &
npm run check      # four silent browsers, about a minute; pictures land in .cache/shots
```
With the dev server: `node Tools/moments.mjs 402x712t` presses every button at bad moments (1 minute), and `node Tools/hear.mjs 402x712t` plays a whole round and says which
lines and noises could not be heard (the other tests are muted and may play sound without a tap, so they notice nothing).
Then look at the pictures: a check that passes says nothing about how it looks. With the dev server: `node Tools/whole.mjs 951x537t name` plays one whole
round at normal speed (4 minutes) and counts programs, pictures and stalls; `node Tools/mix.mjs 3 40 out.webm` records what a stretch sounds like, silently.
