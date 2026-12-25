# 3D notes

**PIPELINE READY** (2026-12-24). The whole way for one world: `blender/w.sh <id> all`, or step by step as in the table below. Proven on zoom: the exported files in three.js look like the Blender preview.

Interface changes since "PIPELINE READY" go here, newest first:
- `blobs()` in `tex.py` is exactly seamless now; before, a thin line could show where a surface repeats. A world profits after `tex` + `build` … `pack`; yahoo and houzz still have the old surfaces.
- `leaves(…, wild=0…1)`: how much the leaves stray from their direction (.04 = falling water). `limb(…, cap='shroom')` in `dcard.py` names the wood of the cut ends.
- `LIGHT['mid_range']=1.8`: the pictures behind the strip keep brighter light than white (sunlit snow); their haze is scaled along.
- **Bug fixed in `Tools/packworld.mjs`**: scans whose roughness picture is left out (`px=(…, …, 0)`) came out as pure metal = black in the page. `w.sh <id> repack` cures an exported world.
- `heavy(…, grp='src', shade=0…1)`: Poly Haven leaves shift their colour by a random number per object; in a plate that number is now fixed (.2; 0 = sunny, 1 = dark). Before, a tree could come out much darker than in the photos.
- `LIGHT['fill']=dict(dir, k, col, angle)`: a second, very soft light from far away (for night worlds); baked, not in the key share.
- `P.add(…, lamps=[(pos, watt, colour, radius)])`: a lantern beside a plant picture.
- `LIGHT['tex']=.72` makes every surface picture of a world that much smaller at `pack` (not plants, not the names in `tex_keep`): for files over 5 MB. `surf` pictures are now packed a little harder.
- `Geo.ground` always faces up, whichever way z runs.
- `w.sh <id> build dry=1`: runs every statement of the world by itself and lists all the errors at once, saves nothing.

Note 17:20: while cleaning up I also deleted Blender's automatic backups `scene.blend1` in the other worlds' build folders (not only my four). Every `scene.blend` and `lm.blend` is untouched, no script reads the backups, the next build writes new ones.


Exports:
chocolabs v2 exported 17:41 (heart box walls, umbrella, softer puddles; signs, sizes, `top` as in v1)
typeface v2 exported 17:17 (drum label, 192 samples)
zoom v2 exported 17:09 (dish, 192 samples)
dcard v2 exported 17:46 (branch ends closed, no black under the bushes, real waterfall, better rock, moon with craters, trunks reach out of the frame; kit names, sizes, points, tops as in v1)
sparks v2 exported 17:30 (sunny light, real mountains, no tile lines, clean flags; kit names, sizes, tops as in v1)
desk v1 exported 17:02
yahoo v2 exported 16:56 (new mesas and sky; strip and kit as in v1)
office v2 exported 16:42
houzz v3 exported 17:39 (no black spot in the road, far trees complete; kit names, sizes, tops as in v2)

## One world, step by step (repo root; `<id>` = world id)
A world is two files: `blender/worlds/<id>_tex.py` (its surfaces) and `blender/worlds/<id>.py` (its geometry, plants, light). Everything made lands in `blender/build/<id>/` (git-ignored), the results in `public/w/`. Blender waits for its turn by itself (one at a time on this Mac), so just start the steps.

| Step | Command | Makes |
|---|---|---|
| Downloads | `node Tools/ph.mjs 1k <models>` · `… blend 1k <plants>` · `… tex 2k <surfaces>` · `… hdri 8k <skies>` | `assets/ph/` |
| Surfaces | `blender/w.sh <id> tex` | `build/<id>/tex/<name>_{diff,nor,arm}.jpg` |
| Scene | `blender/w.sh <id> build` | `scene.blend`, `meta.json`; prints sizes, triangles, materials, `IN THE LANE` warnings |
| Photos (Cycles, the game's camera) | `blender/w.sh <id> shot at=10,30,50,70 fmt=wide,tall spp=32 s=.6` · one free camera: `shot cam=x,y,z,tx,ty,tz,fov name=foo` · `hide=dress` leaves the kit out | `shot/*.jpg` |
| Kit sheet | `blender/w.sh <id> kit [only=a,b] [side=30] [spp=32] [s=.6]` | `shot/kit.jpg` |
| Plates (plants as pictures) | `blender/w.sh <id> plates [only=atlas/key,…] [spp=64]` | `tex/<atlas>_diff.png` |
| Second UV set | `blender/w.sh <id> lm` | `lm.blend`; prints texels per metre |
| Light bake + denoise | `blender/w.sh <id> bake [atlas=strip,kit] [spp=192]` | `out/<id>_{strip,kit}{,_key}.webp` |
| Far picture, reflections | `blender/w.sh <id> sky [what=back,env]` | `out/back.png`, `out/<id>_env.hdr` |
| Plates behind | `blender/w.sh <id> mid [only=0,1] [s=.5]` | `out/mid<i>.png` |
| Files for the page | `blender/w.sh <id> pack` (`repack` = without Blender) | `public/w/<id>.*` |
| Pictures of those files (three.js, silent headless Chromium) | `blender/w.sh <id> view at=10,30 fmt=wide,tall` · `view kit=all` · `light=1` · `who=0` (no stand-in animals) | `view/*.jpg` |

**Order: `tex` → `build` → `plates` → `build` → `lm` → `bake` → `sky` → `mid` → `pack` → `view`.** The second `build` puts the new plant pictures on their cards (not needed when the pictures were there already).
- Geometry changed: `build`, `lm`, `bake`, `pack` (the light UVs move).
- Only a surface changed: `tex`, `build`, `lm`, `bake`, `pack`.
- A plant or the light changed: `plates` too.
- Only file sizes: `repack`.

## The world script
See `blender/worlds/houzz.py`. Metres of the page everywhere (x right, y up, z to the camera).
```python
from kit import *            # Geo, surf, ph, strip, kit, child, lamp, Plates, plants, heavy …      (lib/kit.py)
from green import *          # hedge, bush, blossoms, grass, leafmat, link                            (lib/green.py)
LIGHT = dict(key=(x, y, z), k=1., col=(r, g, b), angle=.55, hdri='…', res='8k', rot=0, sky=.42, sky_col=(1, 1, 1), clamp=5, back=(gain, range), patch=(…), plate_ground=(…))
def plates(): …              # called first: Plates atlases
def strips(): …              # strip(obj, 'a'|'b', dens)
def kits():   …              # kit('sofa', obj, top=.8, points={'seat': (x, y, z)}, hang=None, dens=1, lamps=[(pos, watt, colour, radius)])
def dress():  return [('sofa', (x, y, z), ry), …]      # kit pieces standing in the preview, the reflections and the viewer
def back():   …              # optional: things added to the far picture (a moon)
def mids():   return [near, far]                       # functions that place heavy things around x 0…w and return dict(z, w, y0, h, ppm, haze=((r, g, b), k), tilt, mist=(z near, z far))
```
- `surf(name, tile, rough, nor, arm, metal, col, tex, px=(colour, normal, roughness pixels))` makes a material from `tex/<name>_*`; `tile` in metres must divide 40 on a strip.
- `g = Geo(); g.box(centre, size, 'mat', rot, bevel, along); g.cyl; g.lathe; g.tube; g.rbox (round, puffed cushions); g.ground; g.prism; g.poly; g.add(obj); o = g.done('name')`.
- `ph('scan_id', 'name', tris=2500, px=(512, 256, 0))['main']` = a Poly Haven model as one mesh; then `scale`, `turn`, `base`, `put(o, name, pos, ry)`.
- Parts that move: `child(obj, 'name', parent, pivot)` after `kit(...)`; mesh in the parent's frame.
- Light numbers are "outgoing light of a white wall": `k` = what the key gives a surface facing it, `sky` = what the sky gives an open floor. Material names `glow* screen* glass*` and plates get no baked light (they sit on one white texel, light 1.0). Lamps: `lamp(pos, watt, colour, radius)` for the strip.
- **Plates**: heavy plants (millions of leaves) are drawn by Cycles as cut-outs in the world's light, seen from the game's camera, and stand in the strip as cards; the real plant still throws its shadow in the bake. `P = Plates('leaf_beds', 2048, 1024); P.add('hedge', objs, ppm=150, slices=1)`, then `P.put('a', 'hedge', (x, y, z), size, flip)` and an instance `heavy(obj, pos)` for the shadow. Big trees: `slices=2` or 3 (depth). Kit pieces made of cards: `P.put('fir', key, (0, 0, 0))`.
- A kit piece that carries plant cards on top (moss, ferns on a ledge): `P.put('@ledge_a', key, …)`; they become its child `ledge_a_leaf`.
- Preview = real plants; export = plates. Judge both.
- All plain colours of a world (a `surf` without pictures) are merged into one material `plain` with a small palette at `pack`.
- Optional in `LIGHT`: `fog=dict(color, near, far)` goes into `<id>.json` as `fog` (linear colour, metres from the camera; the viewer applies it); `back_img='sky.png'` takes a painted sky from `tex/` as the far picture instead of the HDRI.
- `lm` swaps the real plants for light stand-ins (fewer, larger leaves): with the real ones a bake took 20 GB.

## For the page
- `outgoing light = texel_linear × lm.<atlas>.range × albedo`; in three.js `lightMapIntensity = range × π`, `lightMap.channel = 1`, `flipY = false`, sRGB. `lm.<atlas>.white` = the uv (three.js, flipY false) of the white cell.
- `key.k × key.color × max(0, n·dir)` is what the key gives in the same units, `sky` what an open floor gets from the sky.
- `strip.points`, `kit.<name>.top/points/parts/min/size`: metres, in the piece's own frame.
- Nodes with several materials become a Group in three.js that carries the node's name.
- `blender/lib/view.html` is a complete small loader (materials, reflections, back, mid).

## Traps
- Poly Haven plants come as `.blend` with LODs; take `LOD1`, link them (`plants()`), never `LOD0`. Their leaves are photographed dark: `brighter(material, 2)`.
- **Something bakes pure black:** its faces look inwards (Blender's preview hides that). `Geo.poly(…, n=(0, 1, 0))` turns a face the right way; meshes copied out of `bmesh` with y and z swapped have to be reversed. Or it stands inside something that only throws shade: slide that along the sun's direction, the shadow stays the same (houzz, trees across the street).
- Dark specks on thin cloth: front and back sheet lie too close together for the light map. Build only the side the camera sees.
- Mountains made of plain noise look like melted cement. `sparks_peaks.py` lets rain carve them (13 s, no Blender) and puts snow only where it can lie.
- A mid picture must reach higher than the tall phone sees: about y 20 at z -22 and y 33 at z -50, more where he climbs.

## The b-worlds (zoom, typeface, office, chocolabs, desk)
- `from bx import *` (`blender/worlds/bx.py`) on top of the kit: `surf(name, tex, tile, tint=…)` straight from `assets/ph/tex` (the tint is written into the picture, because a page's colour factor can't go above 1), `Geo.slab` (plates with holes), `scan()`, `facade()` with 16 lit rooms from one atlas behind the windows, `arealight()`.
- `merge('strip' | 'kit')` at the end of `strips()` / `kits()`: all plain colours become one material `flat` with a palette, small scans one atlas `scans_*`, neon colours `glow_sign`. That is how 40 materials become 20. Names that start with glass, screen, print, leaf, glow stay as they are.
- `LIGHT['gain']` (default 1): `pack` multiplies the ranges of the light maps, `key.k` and `sky` by it. Brighter or darker without a new bake (office uses it).
- `pack` keeps every material whose name starts with print or screen apart, even if they look alike (dedup used to make one `print_a1` out of twelve signs).
- `lib/view.mjs` takes the newest headless Chromium that is installed when Playwright's own one is missing.
- `lib/mid.py`: Blender 5.2 needs `media_type = 'IMAGE'` before a mist file can be an EXR (fixed there).
- **office**: `door`, `sash_l`, `sash_r` are kit pieces with the hinge at their origin. `office.json` → `strip.points`: where they hang, and `open` = the angle about y (degrees) at which they stand open.
- **chocolabs**: signs are `print_a1 … print_b6`; `strip.points.signs` has [x, y, z, w, h] of each. Each is one quad with its own four corners (`src/levels/chocolabs.ts` counts on that: one connected piece per sign, sorted by x). The extra lamps on the kit pieces in `kits()` made no visible difference in the bake; why is not known. The page lifts this world itself with `world.gain(1.5)`.
- **zoom**: the far picture is made by `blender/worlds/zoom_far.py` (towers and sky only; the panorama has people on its promenade, they are cut away). Run it before `w.sh zoom sky` on a clean checkout. The back street had one neon sign in Chinese; `public/w/zoom_back.webp` was painted over by hand afterwards (HELLO). After a new bake, do it again: the page is English only.
- **desk**: its surroundings are the office itself, out of focus: `WORLD=office blender/blender.sh -P worlds/desk_pano.py`, then `desk_blur.py`, then `w.sh desk …`.
