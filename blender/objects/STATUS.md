# Finished objects (assets/raw/<name>.glb)
One line per object that I have looked at. Not in the list = not ready, even if a GLB is already in assets/raw.
Nodes: `part` = empty at its pivot, `part_mesh` = baked atlas mesh under it, `part_glass` / `part_screen` / `part_print` / `part_glow` / `part_tint` = the
special material, also a child of the part. Units u, origin bottom centre, front -Y in Blender (= +Z in three.js). Atlas material is named like the object;
`tint` carries the same three maps. All maps PNG: baseColor, normal (OpenGL), ORM (red = AO).

| object | size x × y × z | tris | nodes | notes, doubts |
|---|---|---|---|---|
| jar | 2.00 × 2.00 × 2.60 | 7.7k (glass 4.3k) | jar (`glass`), lid | glass is a closed thick shell (outer + inner wall), room for cookies inside: r .87, z .12 … 1.9 |
| pearl | .16 | 80 | pearl | 256² maps |
| boba | .96 × .96 × 1.76 | 7.0k | cup (`glass` wall + condensation drops, tea with pearls baked in), lid (pivot at the film), straw (pivot where it goes through the film) | wall is one outward layer (not closed at the rim, the film hides it). Milk tea is opaque. |
| phone | .78 × .12 × 1.60 | 3.0k | phone (`screen`, rounded; three small `glass` camera lenses behind) | 512² |
| button | 1.50 × 1.30 × .75 | 2.1k | base (`print` 1.2 × .32), cap (`tint`, travels −.14 z) | the tint maps are light grey: multiply with your colour |
| webcam | 1.33 × 1.13 × 2.30 | 7.9k | stand, head (pivot at the ball joint; `glass`, `glow`), shutter (child of head) | shutter hangs on two rails beside the lens, +.5 in x covers it |
| robot | 1.62 × 1.05 × 2.34 | 6.6k | body (`glow` chest lamp), head (`screen`), arm_l (his left, at +x), arm_r (−x), key (in the back, axis = y) | screen is about 1.5 : 1 wide; whole face plate |
| mic | 1.67 × 1.67 × 2.92 | 8.8k | mic (`glow` ring at the foot) | one node, nothing moves |
| stamp | 1.78 × .90 × 1.90 | 3.0k | stamp (`print` underneath, looks down) | walnut-brown handle, brass collar, red rubber |
| folder | 2.48 × 3.21 × .30 | 4.3k | back (paper stack, elastic band), cover (hinge at the left edge x −1.15, axis = y in Blender, −z in three.js; `print` = whole cover) | the band belongs to `back` and stays when the cover opens: hide it or open only a crack |
| house | 2.20 × 1.62 × 2.17 | 7.1k | house (`glow` = window panes) | on a small lawn board with hedges and pots |
| hourglass | 1.36 × 1.36 × 2.46 | 11.4k | frame (`glass`), sand_top (pivot at the neck: scale z down), sand_bottom (pivot z .305, its floor; includes the thin falling thread) | final |
| clamp | 6.00 × 1.30 × 3.55 | 9.6k | frame, screw (pivot x 1.15 on the axis z 2.40; travels −1.6 in x), handle (child of screw, turns about x) | jaw faces at rest −1.25 and +1.15 (2.4 apart), .8 apart after the travel; inside of the frame ±1.45, spine top z .78. Wider than 5.2 because the screw needs free thread for the travel |
| bell | 1.00 × 1.00 × .62 | 6.0k | base, dome, pin (pivot z .56, travels −.05 z) | clean chrome, 512² |
| bundle | 2.37 × 2.42 × 2.32, crushed 1.08 × 2.81 × 2.85 | 8.1k | bundle (`print` label on the front, about 1.1 × 1.0) | morph target `crush` on both bundle_mesh and bundle_print, default 0: drive both. Simulated crush between two plates along x; about .8 wide where the plates press, 1.1 at the foot. |
| gong | 4.01 × 1.31 × 4.00 | 10.8k | stand, disc (pivot 0, 0, 3.22 at the cords; swings about x), mallet (pivot = its cord loop on the hook of the right post, 1.60, −.30, 2.60) | mallet hangs head down; to strike, move the node. Gong centre z 1.80. |
| plug | 1.97 × .84 × .84 (body 1.5, pins to x +.94, cable stub to −1.0) | 5.4k | plug | points +x, axis z .42, 512² |
| rosette | 1.05 × .27 × 1.57 | 7.7k | rosette (`print` = round card centre) | stands on its ribbon tails; thin satin, both sides modelled |
| loco | 5.45 × 1.20 × 1.64 | 13.1k | loco (`glow` = the two headlights and the roof lamp) | nose to +x, no lettering; z 0 is the wheel tread, so put it on the rail top (track rail tops z .28) |
| car | 5.41 × 1.22 × 1.66 | 14.4k | car | same height rule as the loco; coupling pitch about 5.35 |
| floppy | .90 × .05 × .94 | 154 (all relief is in the maps) | floppy (`tint` body, `print` label) | steel shutter and hub; stands upright, write-protect holes at the bottom |
| choc | 1.00 × .80 × .33 | 480 | choc | moulded milk chocolate, broken edge on two sides, bloom, 512² |
| foil | 1.07 × .90 × .37 | 480 | foil | same square in gold foil, 512². Final since 12:51: finer creases, less yellow |
| plane | 1.68 × 1.19 × .44 | 552 | plane | squared paper dart, nose to +x, both sides modelled, 512² |
| oldphone | .70 × .17 × 1.32 | 2.6k | oldphone (`screen`, small `glass` camera lens behind) | cracked lower right corner below the screen. Final since 12:53 |
| cookie | .83 × .88 × .27 | 700 each | a, b, c (all at the origin) | one 1024 atlas for the three |
| headphones | 1.72 × 1.02 × 1.85 | 9.7k | headphones | stand on their ear cups, chocolate leather band, pink pads, copper caps |
| enoki | 1.37 × 1.39 × 2.50 | 9.7k | enoki (`print` on the hanging paper tag) | |
| rocket | .78 × .78 × 2.60 | 3.1k | rocket | paper rocket on its stick, no fins: the stick needs something to stand in (bottle, holder, hole) |
| socket | 1.30 × 1.23 × 1.60 | 2.4k | socket (`glow` = lamp on the front) | mouth faces −x, hole centre z .72. The plug's axis is z .42 when it lies on the shelf: lift it .30 to plug it in |
| bang | 1.43 × 1.35 × 5.21 | 5.2k | bar (pivot z 1.46, its bottom end), dot | scuffed purple gelcoat; steel stub of the bar goes into the dot. Final since 12:58: rounder top |
| island | 1.70 × .95 × 1.15 with stools and tap (body .85 deep, top z .95) | 936 | island | marble top, green doors front and back, 2 stools joined |
| turntable | 4.40 × 3.50 × 1.04 | 10.7k | plinth, platter (pivot −.55, −.05, .60, turns about z; `print` = ø 1.0 label), arm (pivot 1.62, 1.08, .60) | arm is parked along −y: turn it about the vertical by −28.6° for the outer groove, −48.9° for the inner one. Record top z .758 |
| track | 2.15 × 2.37 × .32, repeats every 2.0 in x | 7.9k | track | rail tops z .28, rail centres y ±.31; put loco and car at z .28. Final since 12:50: loose stones along the edge |
| guzheng | 9.00 × 1.60 × .92 | 4.6k | guzheng, strings (all 21 in one mesh) | low strings at the back |
| envelope | 3.40 × .80 × 2.37 | 3.4k | envelope (`print` = front) | kraft with a red wax seal behind, in a wooden slot base. Fixed at 12:44: the paper no longer pokes through the print |
| tube | 3.31 × 2.33 × 3.26 | 10.9k | tube (`screen`, bulged) | final since 12:43: smooth screen, straight picture mapping (corners are cut round by the glass), paler concrete |
| easel | 1.73 × 1.43 × 2.95 | 2.6k | easel (`screen` 1.7 × 1.3, leans back 9°) | two paint tubes on the tray. Fixed at 12:42: loose screws and tubes no longer lie under it |
| painter | 2.60 × 1.58 × 2.27 with arms and hair (pebble 1.9) | 10.3k | painter, arm (his right hand with the brush, pivot at the shoulder −.545, −.16, .80) | wool afro and beard, bead eyes, palette in his left hand. Final since 12:55: calmer veins |
| keycap | 1.70 × 1.70 × 1.18 | 1.7k | keycap (`print` on top, .68 × .50) | final since 12:46: clean red, AO clean everywhere outside, also under the print |
| cursor | 1.63 × .62 × 2.76 | 2.2k | cursor | clean black enamel face, white enamel border, steel foot. Final since 12:49 |
| beaver | 2.72 × 2.80 × 1.34 | 10.1k | ring, beaver (both at the origin, so it can bob or spin in the ring) | on its back, sunglasses, scaly tail over the ring. Final since 12:51 |
| counter | 2.98 × 1.11 × 1.02 | 8.8k | case, d0 … d5 (d0 = leftmost wheel, pivot = its axle) | rotate a wheel about x by +36° × digit to show that digit (same sign in three.js); in-between angles roll like the real thing |
| trophy | 2.02 × 1.25 × 2.34 | 9.8k | trophy (`print` = plaque, .72 × .20) | gilt cup, tarnish only in the flutes, green marble. Shorter than the brief's 2.7: scale by 1.15 if you need that height |
