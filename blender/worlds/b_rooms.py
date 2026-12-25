"""16 lit rooms seen through their windows → build/b/tex/rooms_diff.png (1024², 4 × 4), the pictures behind every lit window.   WORLD=b ./blender.sh -P worlds/b_rooms.py -- [only=3,5] [spp=96]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bx import *
A = args(); random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ONLY = [int(i) for i in A['only'].split(',')] if 'only' in A else range(16)
W, H, D = 3., 2.8, 3.6
def lamp(p, w, c, r=.06):
    l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = V(p); return o
def put_(a, x, y, z, h=None, ry=0, node=None):
    o = ph(a, a, node=node)['main']; base(o); lo, hi = bb(o)
    if h: scale(o, h / (hi[2] - lo[2]))
    o.matrix_basis = T3(x, y, z, 1, ry); return o
def curtain(G, x0, x1, y0, y1, z, mat, fold=.12, amp=.035):
    n = max(6, int((x1 - x0) / fold * 6)); P = [(x0 + (x1 - x0) * i / n, z + amp * math.sin(i / 6 * 2 * math.pi + random.random() * .5) + amp * .4 * math.sin(i * .37)) for i in range(n + 1)]
    for (a, za), (b, zb) in zip(P, P[1:]): G.poly([(a, y0, za), (b, y0, zb), (b, y1, zb * .3 + z * .7), (a, y1, za * .3 + z * .7)], mat)
WARM, TUNG, COOL, FLUO = (1, .66, .36), (1, .52, .22), (.55, .72, 1), (.86, 1, .86)
#        wall colour, lamp, power, window dressing, things
R = [('#c9b18f', WARM, 60, 'curtains', 'sofa'), ('#8b3b33', TUNG, 34, 'half', 'shelf'), ('#d8d4c8', FLUO, 90, 'blind', 'office'), ('#54708a', WARM, 38, 'curtains', 'dine'),
     ('#d7c59f', WARM, 45, 'sheer', 'plant'), ('#3a4152', COOL, 16, 'none', 'tv'), ('#b98a5a', TUNG, 45, 'shade', 'lamp'), ('#cfd6cf', FLUO, 80, 'none', 'kitchen'),
     ('#7a8a63', WARM, 45, 'curtains', 'arm'), ('#e0d5c2', WARM, 70, 'none', 'shelf2'), ('#a7694c', TUNG, 26, 'sheer', 'lamp'), ('#cbbfd0', (1, .35, .72), 30, 'none', 'plant2'),
     ('#c8a15a', WARM, 42, 'half', 'clock'), ('#d9d9d2', FLUO, 60, 'blind', 'desk'), ('#6b4a3a', TUNG, 40, 'curtains', 'cabinet'), ('#aebfc4', (1, .8, .56), 66, 'shade', 'bed')]
G = Geo(); surf('floor', 'weathered_brown_planks', 1.4); surf('ceil', col='#d9d4c8', rough=.9); surf('cloth_l', 'cotton_jersey', .4, col=None, tint=(1.5, 1.45, 1.3)); surf('cloth_r', 'cotton_jersey', .4, tint=(1.1, .32, .25)); surf('cloth_g', 'cotton_jersey', .4, tint=(.4, .7, .65)); surf('paper', col='#e9dcc0', rough=.9); surf('slat', col='#dcdcd6', rough=.5); surf('white', col='#e7e4da', rough=.4); surf('steel', col='#9a9a98', rough=.3, metal=1.)
for n in ('cloth_l', 'cloth_r', 'cloth_g', 'paper'): b = MATS[n].node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 0; b.inputs['Subsurface Weight'].default_value = 0
def trans(n, k):        # cloth lets lamp light through
    nt = MATS[n].node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeBsdfTranslucent'); c = b.inputs['Base Color']; m = nt.nodes.new('ShaderNodeMixShader'); m.inputs[0].default_value = k
    if c.links: nt.links.new(c.links[0].from_socket, t.inputs[0])
    else: t.inputs[0].default_value = c.default_value
    o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); nt.links.new(b.outputs[0], m.inputs[1]); nt.links.new(t.outputs[0], m.inputs[2]); nt.links.new(m.outputs[0], o.inputs[0])
for n in ('cloth_l', 'cloth_r', 'cloth_g', 'paper'): trans(n, .6)
for i, (wall, lc, pw, dress, th) in enumerate(R):
    if i not in ONLY: continue
    X = i * 8.; w = f'wall{i}'; surf(w, 'grey_plaster_02', 2.5, tint=[c * 2.4 for c in hexc(wall)], nor=.4); x0, x1 = X - W / 2, X + W / 2
    G.poly([(x0, 0, -D), (x1, 0, -D), (x1, H, -D), (x0, H, -D)], w, n=(0, 0, 1)); G.poly([(x0, 0, 0), (x0, 0, -D), (x0, H, -D), (x0, H, 0)], w, n=(1, 0, 0)); G.poly([(x1, 0, 0), (x1, 0, -D), (x1, H, -D), (x1, H, 0)], w, n=(-1, 0, 0)); G.poly([(x0, 0, 0), (x1, 0, 0), (x1, 0, -D), (x0, 0, -D)], 'floor', n=(0, 1, 0)); G.poly([(x0, H, 0), (x1, H, 0), (x1, H, -D), (x0, H, -D)], 'ceil', n=(0, -1, 0)); G.box((X, .06, -D + .01), (W, .12, .02), 'white'); G.box((X, H - .04, -D + .02), (W, .08, .04), 'white')
    P = (X + random.uniform(-.5, .5), 2.1, -1.9)
    if th in ('sofa', 'dine', 'plant', 'shelf2', 'clock', 'cabinet'): o = put_('hanging_industrial_lamp' if th in ('dine', 'cabinet') else 'modern_ceiling_lamp_01', P[0], 0, P[2]); lo, hi = bb(o); o.matrix_basis = T3(P[0], H - (hi[2] - lo[2]), P[2])
    lamp((P[0], 1.55 if th in ('sofa', 'dine', 'plant', 'shelf2', 'clock', 'cabinet') else 2.1, P[2]), pw, lc); lamp((X, 1.5, -.35), pw * .22, lc, .3)
    if th == 'sofa': put_('sofa_02', X, 0, -D + .55); put_('hanging_picture_frame_01', X - .3, 1.45, -D + .05, .6); put_('potted_plant_02', X + 1.15, 0, -1.2, 1.3); put_('desk_lamp_arm_01', X - 1.2, .5, -2.6, .8)
    if th == 'shelf': put_('wooden_bookshelf_worn', X - .3, 0, -D + .3, 2.1); put_('ArmChair_01', X + .8, 0, -1.6, 1., 200); lamp((X - 1.1, 1.3, -1.2), 14, TUNG, .1)
    if th == 'office': put_('metal_office_desk', X, 0, -1.4); put_('classic_laptop', X + .3, .76, -1.3, None, 180); put_('steel_frame_shelves_01', X - .6, 0, -D + .3, 2.2); put_('wall_clock', X + .9, 1.8, -D + .05, .35)
    if th == 'dine': put_('dining_table', X, 0, -1.8); put_('painted_wooden_chair_01', X - .9, 0, -1.6, .95, 90); put_('painted_wooden_chair_01', X + .9, 0, -1.8, .95, -90); put_('hanging_picture_frame_02', X + .2, 1.5, -D + .05, .7)
    if th == 'plant': put_('pachira_aquatica_01', X + .7, 0, -.9, 1.9); put_('potted_plant_04', X - .8, .75, -.35, .5); put_('ornate_mirror_01', X - .5, 1.3, -D + .05, .9)
    if th == 'tv': put_('sofa_03', X + .4, 0, -1., .85, 180); put_('modern_wooden_cabinet', X - .2, 0, -D + .3, .6); G.box((X - .2, 1.15, -D + .3), (1.3, .75, .06), 'steel'); surf('tv', col=(.35, .6, 1.), emit=2.2); G.box((X - .2, 1.15, -D + .335), (1.22, .67, .01), 'tv')
    if th == 'lamp': put_('side_table_01', X + .8, 0, -1., .7); put_('mid_century_lounge_chair', X - .5, 0, -1.5, 1., 30); G.lathe((X + .8, 0, -1.), [(.22, 1.05), (.15, 1.35)], 'paper'); G.cyl((X + .8, .7, -1), (X + .8, 1.1, -1), .02, 'steel'); lamp((X + .8, 1.2, -1.), 22, TUNG, .05); put_('fancy_picture_frame_01', X - .4, 1.4, -D + .05, .7)
    if th == 'kitchen': G.box((X, .45, -D + .35), (W, .9, .6), 'white', bevel=.01); G.box((X, .92, -D + .36), (W, .04, .64), 'steel'); G.box((X, 1.95, -D + .2), (W, .7, .35), 'white', bevel=.01); [G.box((X - 1.5 + .5 * k, 1.95, -D + .38), (.01, .68, .01), 'steel') for k in range(1, 6)]; surf('tile', 'rectangular_facade_tiles', .5, tint=(5, 5, 4.6)); G.box((X, 1.27, -D + .02), (W, .66, .02), 'tile'); put_('potted_plant_01', X - .9, .94, -D + .3, .4); G.box((X + 1.1, 1., -D + .4), (.62, 2., .65), 'white', bevel=.02)
    if th == 'arm': put_('modern_arm_chair_01', X + .3, 0, -1.6, .9, 30); put_('vintage_wooden_drawer_01', X - .9, 0, -D + .3, 1.); put_('hanging_picture_frame_03', X + .5, 1.5, -D + .05, .5); put_('calathea_orbifolia_01', X - .9, 1., -D + .3, .6)
    if th == 'shelf2': put_('wooden_display_shelves_01', X, 0, -D + .3, 2.2); put_('potted_plant_02', X - 1., 0, -1., 1.2); put_('Chandelier_03', X, 1.8, -1.6, .9)
    if th == 'plant2': [put_(a, X + dx, y, z, h, random.uniform(0, 360)) for a, dx, y, z, h in (('potted_plant_01', -1., .8, -.5, .8), ('potted_plant_02', 0, .8, -.6, .7), ('calathea_orbifolia_01', .8, .8, -.5, .8), ('potted_plant_04', .35, 1.7, -.4, .5), ('pachira_aquatica_01', -.4, 0, -2.4, 2.))]; G.box((X, .78, -.55), (2.8, .04, .5), 'white'); G.box((X, 2.5, -.6), (1.2, .05, .1), 'white')
    if th == 'clock': put_('vintage_grandfather_clock_01', X - .7, 0, -D + .3, 2.1); put_('ArmChair_01', X + .7, 0, -1.8, 1., -30)
    if th == 'desk': put_('metal_office_desk', X, 0, -1.2); put_('television_02', X - .3, .76, -1.2, .4, 180); put_('steel_frame_shelves_01', X + .5, 0, -D + .3, 2.2)
    if th == 'cabinet': put_('vintage_cabinet_01', X, 0, -D + .3, 2.2); put_('dining_table', X, 0, -1.4)
    if th == 'bed': put_('GothicBed_01', X, 0, -2.2, 1.6, 90); put_('ClassicNightstand_01', X + 1.2, 0, -D + .4, .6); lamp((X + 1.2, .95, -D + .4), 10, TUNG)
    if th in ('sofa', 'dine', 'arm'): c = 'cloth_l' if th != 'arm' else 'cloth_g'; curtain(G, x0, x0 + .62, 0, H, -.12, c); curtain(G, x1 - .62, x1, 0, H, -.12, c)
    if th == 'cabinet': curtain(G, x0, x0 + 1.15, 0, H, -.12, 'cloth_r'); curtain(G, x1 - .55, x1, 0, H, -.12, 'cloth_r')
    if dress == 'sheer': curtain(G, x0, x1, 0, H, -.1, 'cloth_l', .09, .02)
    if dress == 'half': curtain(G, x0, x1, 0, 1.45, -.1, 'cloth_l' if th == 'clock' else 'cloth_r', .1, .025)
    if dress == 'shade': G.box((X, H - .55, -.08), (W, 1.1, .004), 'paper'); G.box((X, H - 1.1, -.08), (W, .03, .02), 'white')
    if dress == 'blind':
        for k in range(30 if th == 'desk' else 17): G.box((X, H - .08 - k * .075, -.08), (W, .003, .07), 'slat', rot=(48 if th == 'desk' else 20, 0, 0))
G.done('geo'); gpu(sc, int(A.get('spp', 96)), .03); sc.render.resolution_x = sc.render.resolution_y = 512; sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0; sc.render.use_persistent_data = True
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; c.lens = 36 * 7 / 2.8; c.clip_start = .1; sc.view_settings.view_transform = 'Khronos PBR Neutral'; os.makedirs(f'{BUILD}/rooms', exist_ok=True)
for i in ONLY: o.matrix_basis = Matrix.Translation(V(i * 8., H / 2, 7)) @ V(0, 0, -1).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); sc.render.filepath = f'{BUILD}/rooms/{i:02d}.png'; bpy.ops.render.render(write_still=True); print('ROOM', i, flush=True)
