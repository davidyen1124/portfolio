// What the shelf is stocked with. src: a Poly Haven id (assets/ph) or 'raw' (assets/raw/<name>.glb, made in blender/objects).
// size: [axis, units] (1 unit = 10 cm) scales the whole thing; raw models already have their size. turn: degrees about y.
// pick: only these nodes. parts: keep them apart ({part: node pattern}); otherwise everything becomes one mesh.
const ph = (name, src, size, o = {}) => ({ name, src, size, tris: 5000, tex: 512, ...o })
const raw = (name, o = {}) => ({ name, src: 'raw', tris: 9000, tex: 1024, ...o })
export const MODELS = [
  // now
  ph('duck', 'rubber_duck_toy', ['y', 1.15], { tris: 4300, tex: 1024 }),
  ph('laptop', 'classic_laptop', ['x', 3.5], { tris: 7000, tex: 1024, parts: { base: /laptop$/, screen: /screen/ } }),
  ph('books', 'book_encyclopedia_set_01', ['y', 2.3], { tris: 700, tex: 1024, pick: /book0[1-8]$/, parts: Object.fromEntries([1, 2, 3, 4, 5, 6, 7, 8].map((n) => ['b' + n, new RegExp(`book0${n}$`)])) }),
  ph('lamp', 'desk_lamp_arm_01', ['y', 5.2], { tris: 7000 }),
  ph('succulent', 'potted_plant_04', ['y', 1.9], { tris: 5000 }),
  ph('wetfloor', 'WetFloorSign_01', ['y', 2.5]),
  ph('croissant', 'croissant', ['x', 1.7], { tris: 1900 }),
  ph('penpot', 'stationery_supplies', ['y', 1.15], { pick: /pencilcup/, tris: 760 }),
  ph('pencil', 'stationery_supplies', ['x', 1.8], { pick: /pencil_new_a/, tris: 280, tex: 256 }),
  ph('biro', 'stationery_supplies', ['x', 1.6], { pick: /pen_blue/, tris: 500, tex: 256 }),
  ph('stapler', 'vintage_stapler', ['x', 1.9], { pick: /top|base/, tris: 2500 }),
  ph('notebook', 'binder_notebook', ['z', 2.0], { pick: /closed/, tris: 1800 }),
  ph('glasses', 'round_spectacles', ['x', 1.35], { tris: 3000 }),
  ph('mousetrap', 'mousetrap', ['z', 1.5], { tris: 3000 }),
  // zoom, typeface
  ph('camera', 'security_camera_02', ['z', 2.6], { tris: 6000, parts: { mount: /mount/, head: /02$/ } }),
  ph('megaphone', 'Megaphone_01', ['x', 2.6], { tris: 6000 }),
  ph('clock', 'wall_clock', ['y', 3.4], { tris: 2600, tex: 1024, parts: { face: /clock$/, hour: /hours/, minute: /minute/, second: /second/ } }),
  ph('box', 'cardboard_box_01', ['x', 1.9], { tris: 2600 }),
  ph('crate', 'plastic_crate_01', ['x', 2.0], { tris: 5000 }),
  // houzz
  ph('sofa', 'sofa_02', ['x', 5.8], { tris: 2700, tex: 1024 }),
  ph('pillow', 'throw_pillows_01', ['x', 1.5], { pick: /pillow01/, tris: 900 }),
  ph('plant', 'potted_plant_02', ['y', 4.4], { tris: 9000, tex: 1024 }),
  ph('drawers', 'vintage_wooden_drawer_01', ['x', 5.0], { tris: 3000, tex: 1024, parts: { body: /body/, ...Object.fromEntries([1, 2, 3, 4, 5, 6].map((n) => ['d' + n, new RegExp(`drawer0${n}$`)])) } }),
  ph('frame', 'fancy_picture_frame_01', ['x', 2.6], { pick: /01$/, tris: 900 }),
  // yahoo
  ph('cannon', 'cannon_01', ['z', 5.2], { tris: 9000, tex: 1024 }),
  ph('tv', 'television_02', ['y', 3.5], { tris: 2300, tex: 1024 }),
  ph('microscope', 'industrial_microscope', ['y', 3.7], { pick: /microscope$/, tris: 6000 }),
  ph('magnifier', 'magnifying_glass_01', ['y', 3.0], { tris: 3500 }),
  ph('rat', 'street_rat', ['z', 2.4], { tris: 7000 }),
  // chocolabs
  ph('boombox', 'boombox', ['x', 4.6], { tris: 6500, tex: 1024 }),
  ph('beaker', 'chemistry_set', ['y', 1.7], { pick: /beaker_med/, tris: 1300 }),
  ph('flask', 'chemistry_set', ['y', 2.8], { pick: /beaker_large/, tris: 800 }),
  ph('cake', 'strawberry_chocolate_cake', ['x', 2.2], { tris: 5000, tex: 1024 }),
  // dcard
  ph('mantel', 'mantel_clock_01', ['x', 4.2], { tris: 8000, tex: 1024, pick: /01$/ }),
  ph('pawn', 'chess_set', ['y', 1.0], { pick: /pawn_white_01/, tris: 700 }),
  ph('pawnb', 'chess_set', ['y', 1.0], { pick: /pawn_black_01/, tris: 700 }),
  ph('watch', 'vintage_pocket_watch', ['y', 2.0], { tris: 6000 }),
  // sparks
  ph('pipelamp', 'industrial_pipe_lamp', ['y', 3.8], { tris: 5000 }),
  ph('tapedeck', 'cassette_player', ['y', 4.6], { tris: 4800, tex: 1024 }),
  ph('bulb', 'lightbulb_01', ['y', 1.2], { tris: 1600 }),
  // after hours
  ph('bust', 'marble_bust_01', ['y', 3.3], { tris: 9000, tex: 1024 }),
  ph('woodcrate', 'wooden_crate_01', ['x', 4.6], { pick: /crate_01$/, tris: 3500, tex: 1024 }),
  ph('avocado', 'food_avocado_01', ['y', 1.5], { tris: 2500 }),
  ph('onion', 'yellow_onion', ['y', 1.45], { tris: 2500 }),
  ph('sweetpotato', 'sweet_potato', ['y', 1.8], { tris: 2000 }),
  ph('lemon', 'lemon', ['y', 1.25], { tris: 1800 }),
  ph('trashbag', 'trashbag', ['y', 2.3], { tris: 3000 }),
  ph('gnome', 'garden_gnome', ['y', 2.3], { tris: 7000 }),
  ph('cat', 'concrete_cat_statue', ['y', 2.6], { tris: 6000 }),
  // the end
  ph('payphone', 'korean_public_payphone_01', ['y', 5.0], { tris: 14000, tex: 1024, error: 0.2 }),
  ph('till', 'CashRegister_01', ['y', 4.0], { tris: 7500, tex: 1024, parts: { body: /body/, drawer: /drawer/ } }),
  ph('toolchest', 'metal_tool_chest', ['x', 4.2], { tris: 9000, tex: 1024 }),
  ph('deskframe', 'standing_picture_frame_01', ['y', 2.6], { tris: 1600 }),
  ph('clipboard', 'clipboard', ['z', 2.9], { tris: 2500 }),
  ph('plunger', 'plunger', ['y', 3.0], { tris: 1400 }),
  // made for this shelf
  ...['boba', 'button', 'cookie', 'jar', 'robot', 'webcam', 'mic', 'folder', 'clamp', 'bundle', 'stamp', 'trophy', 'rosette', 'hourglass', 'house', 'bang', 'turntable', 'headphones',
    'guzheng', 'counter', 'loco', 'car', 'track', 'gong', 'beaver', 'enoki', 'rocket', 'painter', 'easel', 'tube', 'envelope', 'cursor', 'keycap'].map((n) => raw(n)),
  raw('fortune', { tris: 8000, error: 0.03 }), raw('pearl', { tex: 256, tris: 100 }), raw('phone', { tex: 512 }), raw('plug', { tex: 512 }), raw('socket', { tex: 512 }), raw('island', { tex: 512, tris: 1800 }), raw('choc', { tex: 512 }), raw('foil', { tex: 512 }),
  raw('bell', { tex: 512 }), raw('plane', { tex: 512 }), raw('oldphone', { tex: 512 }), raw('floppy', { tex: 512 }),
  // the names, as letters (blender/letters.py), and the rooms themselves (blender/sets.py)
  raw('w_name', { tex: 2048, tris: 99999 }), ...['zoom', 'typeface', 'houzz', 'yahoo', 'choco', 'dcard', 'sparks'].map((n) => raw('w_' + n, { tris: 24000 })),
  ...['now', 'zoom', 'typeface', 'houzz', 'yahoo', 'choco', 'dcard', 'sparks', 'after1', 'after2', 'after3', 'end'].map((n) => raw('room_' + n, { tris: 999999, uv: 14 })),
]
