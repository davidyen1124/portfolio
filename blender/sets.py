"""The shelf's rooms (src/rooms.json): board, wall, dividers with a duck-sized arch, fascia, wall decoration; baked light.
  ./blender.sh -P sets.py -- room=now [stage=preview|bake] [n=1024] [spp=160]
preview: build/sets/<id>.jpg, a Cycles picture from the page's camera.
bake:    ../assets/raw/room_<id>.glb (UV0 = metres of material, UV1 = lightmap), build/sets/<id>_{fill,key}.exr, build/sets/<id>_env.exr.
The key light and the ceiling spots are real time in the page (moving things need their shadow), so only their BOUNCE is baked;
the fill light, lamps, neon and the room outside are baked whole. Tools/light.py turns the EXRs into public/l and public/e."""
import json, math, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
from util import args, gpu
A = args(); RID = A['room']; STAGE = A.get('stage', 'preview'); N = int(A.get('n', 1024)); SPP = int(A.get('spp', 160))
R = next(r for r in json.load(open(f'{ROOT}/src/rooms.json')) if r['id'] == RID); W = R['w']; B = f'{HERE}/build/sets'; os.makedirs(B, exist_ok=True)
random.seed(RID); t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def rgb(h): h = h.lstrip('#'); h = h if len(h) == 6 else ''.join(c * 2 for c in h); return [lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
MATS = {}; MEAN = json.load(open(f'{HERE}/build/pht/means.json'))
def mat(name, col='#888888', rough=.6, metal=0., emit=None, tex=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; L = m.node_tree.links; nn = m.node_tree.nodes
    b.inputs['Base Color'].default_value = (*rgb(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*rgb(col), 1); b.inputs['Emission Strength'].default_value = emit
    if tex:
        d = f'{HERE}/build/pht/{tex}/1k'
        i = nn.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{d}/diff.jpg', check_existing=True)
        x = nn.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*[c / a for c, a in zip(rgb(col), MEAN[tex])], 1)   # the tint IS the surface's average colour
        L.new(i.outputs[0], x.inputs[6]); L.new(x.outputs[2], b.inputs['Base Color'])
        a = nn.new('ShaderNodeTexImage'); a.image = bpy.data.images.load(f'{d}/arm.jpg', check_existing=True); a.image.colorspace_settings.name = 'Non-Color'
        s = nn.new('ShaderNodeSeparateColor'); L.new(a.outputs[0], s.inputs[0]); L.new(s.outputs[1], b.inputs['Roughness'])
        n = nn.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{d}/nor.jpg', check_existing=True); n.image.colorspace_settings.name = 'Non-Color'
        k = nn.new('ShaderNodeNormalMap'); L.new(n.outputs[0], k.inputs[1]); L.new(k.outputs[0], b.inputs['Normal'])
    MATS[name] = m; return m
for k, (tex, scale, tint) in R['mat'].items(): mat(k, tint, .6, 0, None, tex)
SCALE = {k: v[1] for k, v in R['mat'].items()}
def flat(col, rough=.6, metal=0.): return mat(f'c{col[1:]}_{int(rough * 100)}_{int(metal * 100)}', col, rough, metal)
def glow(col, s): return mat(f'glow{col[1:]}_{int(s * 10)}', col, .5, 0, s)
OBJ = []
def add(me, name, m, smooth=False):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.clear(); me.materials.append(m); OBJ.append(o)
    for p in me.polygons: p.use_smooth = smooth
    return o
def box(m, x0, x1, y0, y1, z0, z1, bev=.03, seg=2, name='box'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    b = min(bev, (x1 - x0) * .45, (y1 - y0) * .45, (z1 - z0) * .45)
    if b > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, affect='EDGES', profile=.7)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return add(me, name, m)
def cyl(m, p, r, h, axis='z', r2=None, seg=28, name='cyl'):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    M = {'z': Matrix.Identity(3), 'x': Matrix.Rotation(math.pi / 2, 3, 'Y'), 'y': Matrix.Rotation(math.pi / 2, 3, 'X')}[axis]
    for v in bm.verts: v.co = M @ v.co + Vector(p)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(me, name, m, True)
    for q in o.data.polygons: q.use_smooth = len(q.vertices) == 4
    return o
def card(name, x0, x1, z0, z1, y, col='#d8d4cc', emit=None):
    """A picture the page draws: material print_<name>, UV 0–1, facing the camera."""
    me = bpy.data.meshes.new(name); me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    o = add(me, name, mat('print_' + name, col, .7, 0, emit)); o['card'] = 1; return o
def framed(name, x0, x1, z0, z1, col='#2a211b', t=.22, d=.22, cardcol='#d8d4cc', emit=None):
    m = flat(col, .45)
    for a in ((x0 - t, x1 + t, z1, z1 + t), (x0 - t, x1 + t, z0 - t, z0), (x0 - t, x0, z0, z1), (x1, x1 + t, z0, z1)): box(m, a[0], a[1], 5 - d, 5, a[2], a[3], .03)
    return card(name, x0, x1, z0, z1, 5 - d * .35, cardcol, emit)
# ---------------------------------------------------------------- shell
P = R['mat']
box(MATS['board'], 0, W, -2.4, 5.0, -.35, 0, .09, 4, 'board')
box(MATS['wall'], 0, W, 5.0, 5.3, -.2, 12.5, 0, 1, 'wall')
def side(x0, x1, closed):
    o = box(MATS['panel'], x0, x1, -2.4, 5.0, -.35, 12.5, .05, 3, 'side'); cy = 0; r = .9; hw, top = 1.35, 2.9
    if closed:
        if RID != 'after1': return
        cy = 2.3; r = .8; hw, top = .85, 2.05; box(mat('dark', '#050505', 1.), x0 + .01, x0 + .03, 1.2, 3.4, 0, 2.4, 0, 1, 'dark')      # the train's tunnel
    bm = bmesh.new(); pts = [(-hw, -.0), (hw, -.0), (hw, top - r)]
    for i in range(1, 9): a = i / 8 * math.pi / 2; pts.append((hw - r + r * math.cos(a), top - r + r * math.sin(a)))
    for i in range(0, 9): a = math.pi / 2 + i / 8 * math.pi / 2; pts.append((-hw + r + r * math.cos(a), top - r + r * math.sin(a)))
    vs = [bm.verts.new((x0 - .5, y + cy, z)) for y, z in pts]; f = bm.faces.new(vs); e = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [v for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]: v.co.x = x1 + .5
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free(); c = bpy.data.objects.new('cut', me); sc.collection.objects.link(c)
    md = o.modifiers.new('b', 'BOOLEAN'); md.object = c; md.solver = 'EXACT'; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c); o.select_set(False)
side(0, .2, R.get('closed') == 'left'); side(W - .2, W, R.get('closed') == 'right')
# the front of the cabinet under the board: drawers with a brass label
y = -2.22; box(MATS['panel'], 0, W, y, y + .2, -8, -.35, 0, 1, 'fascia'); nd = max(3, round(W / 9)); dw = W / nd
for i in range(nd): box(MATS['panel'], i * dw + .12, (i + 1) * dw - .12, y - .14, y + .02, -3.6, -.62, .05, 3, 'drawer'); box(MATS['panel'], i * dw + .12, (i + 1) * dw - .12, y - .14, y + .02, -7.2, -3.8, .05, 3, 'drawer')
brass = flat('#b8904a', .3, 1.)
for i in range(nd):
    cx = (i + .5) * dw; box(brass, cx - 1.1, cx + 1.1, y - .19, y - .13, -1.95, -1.15, .03); card('label', cx - .98, cx + .98, -1.85, -1.25, y - .2, '#efe6d0'); cyl(brass, (cx, y - .3, -2.5), .16, .3, 'y'); cyl(brass, (cx, y - .3, -5.4), .16, .3, 'y')
for s in R['steps']: box(MATS[s['mat']], s['x'], s['x'] + s['w'], -(s['z'] + s['d'] / 2), -(s['z'] - s['d'] / 2), 0, s['h'], .06, 3, 'step')
def neon(text, x, z, size, col, s):
    c = bpy.data.curves.new('neon', 'FONT'); c.body = text; c.size = size; c.align_x = 'CENTER'; c.fill_mode = 'NONE'; c.bevel_depth = .045; c.resolution_u = 6; c.bevel_resolution = 2
    f = '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'
    if os.path.exists(f): c.font = bpy.data.fonts.load(f)
    o = bpy.data.objects.new('neon', c); sc.collection.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, 4.72, z); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); bpy.data.objects.remove(o); return add(me, 'neon', glow(col, s), True)
white = flat('#f1ece2', .5)
if RID == 'now':
    framed('poster', 1.0, 4.0, 3.0, 6.6, '#1d1a18'); framed('notes', 20.4, 26.4, 3.2, 6.97, '#8a5a34', .3, .28, '#b98a5a')
    box(flat('#e9dfcd', .5), 0, W, 4.86, 5.0, 0, .75, .03)
if RID == 'zoom':
    foam = flat('#1b2f73', .95)
    for x0, x1 in ((.7, 8.2), (17.8, 25.3)):
        me = bpy.data.meshes.new('foam'); V, F = [], []; s = .75
        for i in range(int((x1 - x0) / s)):
            for j in range(8): k = len(V); X, Z = x0 + i * s, .5 + j * s; V += [(X, 5, Z), (X + s, 5, Z), (X + s, 5, Z + s), (X, 5, Z + s), (X + s / 2, 4.45, Z + s / 2)]; F += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
        me.from_pydata(V, [], F); add(me, 'foam', foam)
    cyl(glow('#3f7bff', 9), (13, 4.75, 6.75), .09, 23, 'x', name='tube'); box(flat('#0c1020', .4), 8.6, 17.4, 4.72, 5, 2.2, 6.4, .06)
if RID == 'typeface':
    wd = flat('#5b3a26', .5); lead = flat('#6e7076', .42, .9)
    x0, x1, z0, z1 = 1.6, 12.4, 3.0, 6.9; box(flat('#3c2618', .6), x0, x1, 4.9, 5, z0, z1, 0)
    for i in range(12): x = x0 + (x1 - x0) * i / 11; box(wd, x - .05, x + .05, 4.45, 5, z0, z1, .015)
    for j in range(7): z = z0 + (z1 - z0) * j / 6; box(wd, x0 - .05, x1 + .05, 4.42, 5, z - .05, z + .05, .015)
    for i in range(11):
        for j in range(6):
            cx, cz, w = x0 + (x1 - x0) * i / 11 + .1, z0 + (z1 - z0) * j / 6 + .05, (x1 - x0) / 11 - .16; x = cx
            while x < cx + w - .12: q = random.uniform(.07, .16); h = random.uniform(.3, .55); (random.random() < .8) and box(lead, x, x + q - .012, 4.55, 4.9, cz, cz + h, .008, 1); x += q
    framed('poster', 14.6, 17.8, 2.9, 6.9, '#131010')
if RID == 'houzz':
    box(white, 0, W, 4.88, 5, 0, 3.0, 0); box(white, 0, W, 4.74, 5, 0, .5, .04); box(white, 0, W, 4.72, 5, 2.95, 3.15, .05)
    for i in range(9): x = .5 + i * 3.06; box(white, x, x + 2.5, 4.8, 4.9, .85, 2.6, .05)
    x0, x1, z0, z1 = 19.4, 24.6, 3.5, 8.3
    for a in ((x0 - .35, x1 + .35, z1, z1 + .4), (x0 - .5, x1 + .5, z0 - .35, z0), (x0 - .35, x0, z0, z1), (x1, x1 + .35, z0, z1), ((x0 + x1) / 2 - .12, (x0 + x1) / 2 + .12, z0, z1), (x0, x1, (z0 + z1) / 2 - .1, (z0 + z1) / 2 + .1)): box(white, a[0], a[1], 4.7, 5, a[2], a[3], .04)
    card('window', x0, x1, z0, z1, 4.93, '#dff0ff', 2.2)
if RID == 'yahoo':
    box(flat('#e8e0f2', .5), 0, W, 4.86, 5, 0, .6, .03); framed('dashboard', 9.0, 17.0, 3.0, 6.76, '#d9d2e6', .14, .16)
    for x in (4.5, 23.5): cyl(glow('#e3c8ff', 7), (x, 4.7, 7.6), .1, 5, 'z', name='tube'); box(flat('#cfc6dd', .4), x - .25, x + .25, 4.8, 5, 4.9, 10.3, .03)
if RID == 'choco':
    box(flat('#d8a24e', .28, 1.), 0, W, 4.8, 5, 2.55, 2.68, .03); sh = MATS['panel']; box(sh, 1.8, 11.8, 3.5, 5, 4.2, 4.45, .05)
    for x in (2.8, 10.8): box(brass, x - .06, x + .06, 3.7, 5, 4.06, 4.2, .02); box(brass, x - .06, x + .06, 4.9, 5, 3.1, 4.2, .02)
    for i, x in enumerate((2.7, 4.1, 5.6, 7.0, 8.5, 9.9, 11.0)):
        h = (1.5, 1.1, 1.7, 1.0, 1.4, 1.2, 1.6)[i]; r = (.5, .55, .45, .6, .5, .5, .42)[i]; c = ('#f6e6da', '#5a2f1c', '#ff9cb8', '#f6e6da', '#7a4630', '#ff9cb8', '#5a2f1c')[i]
        cyl(flat(c, .25), (x, 4.25, 4.45 + h / 2), r, h, r2=r * .94); cyl(brass, (x, 4.25, 4.45 + h + .06), r * .99, .14); cyl(brass, (x, 4.25, 4.45 + h + .2), .09, .18)
    framed('menu', 15.0, 19.4, 2.95, 6.9, '#5a3522', .25, .2, '#1f1b1a')
if RID == 'dcard':
    m = flat('#dfe8f2', .4); bpy.ops.mesh.primitive_torus_add(major_radius=2.0, minor_radius=.18, major_segments=64, minor_segments=12, location=(17, 4.9, 4.9), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(m); OBJ.append(o); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); vs = [bm.verts.new((17 + 2 * math.cos(a), 4.94, 4.9 + 2 * math.sin(a))) for a in [i / 64 * 2 * math.pi for i in range(64)]]; f = bm.faces.new(vs)
    for l in f.loops: l[uv].uv = ((l.vert.co.x - 15) / 4, (l.vert.co.z - 2.9) / 4)
    f.normal_update(); f.normal.y > 0 and f.normal_flip(); me = bpy.data.meshes.new('night'); bm.to_mesh(me); bm.free(); o = add(me, 'night', mat('print_night', '#8fc4ff', .6, 0, 1.3)); o['card'] = 1
    box(m, 16.93, 17.07, 4.8, 4.95, 2.9, 6.9, .02); box(m, 15, 19, 4.8, 4.95, 4.83, 4.97, .02)
    warm = glow('#ffcf87', 16); wire = flat('#1a1d22', .6); p0 = None
    for i in range(27):
        t = i / 26; x = .5 + t * 13.2; z = 6.7 - 1.4 * math.sin((t * 2 % 1) * math.pi) * .8; bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.09, location=(x, 4.6, z)); o = bpy.context.object; o.data.materials.append(warm); OBJ.append(o)
        if p0: d = Vector((x, 4.62, z + .1)) - p0; bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=.02, depth=d.length, location=p0 + d / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.data.materials.append(wire); OBJ.append(o)
        p0 = Vector((x, 4.62, z + .1))
if RID == 'sparks':
    peg = flat('#c9a779', .8); box(peg, 1.8, 11.2, 4.85, 5, 2.7, 6.9, .03); hole = flat('#3a2a1a', .9)
    for i in range(18):
        for j in range(8): cyl(hole, (2.2 + i * .51, 4.845, 3.0 + j * .52), .05, .012, 'y', seg=8)
    framed('poster', 13.2, 15.8, 2.9, 6.8, '#e9e4d8', .08, .06); framed('poster2', 18.7, 21.3, 3.5, 7.1, '#e9e4d8', .08, .06)
if RID.startswith('after'):
    rail = flat('#0d0d0f', .5, .4); box(rail, 0, W, 1.7, 1.95, 10.2, 10.4, .02)
    if RID == 'after1': neon('AFTER HOURS', 9.5, 4.9, 1.55, '#ff5a36', 11)
    if RID == 'after2': neon('LIVE TONIGHT', 8.0, 5.0, 1.15, '#4fd0ff', 9)
    if RID == 'after2':      # the screen the beaver bounces in
        pk = glow('#ff5fb0', 8); x0, x1, z0, z1 = 12.6, 22.0, 1.75, 7.35; r = .5
        for a, b in (((x0 + r, z0), (x1 - r, z0)), ((x0 + r, z1), (x1 - r, z1))): cyl(pk, ((a[0] + b[0]) / 2, 4.72, a[1]), .055, b[0] - a[0], 'x', name='neon')
        for x in (x0, x1): cyl(pk, (x, 4.72, (z0 + z1) / 2), .055, z1 - z0 - 2 * r, 'z', name='neon')
        for cx, cz, t0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 1), (x0 + r, z0 + r, 2), (x1 - r, z0 + r, 3)):
            q = [(cx + r * math.cos((t0 + i / 6) * math.pi / 2), cz + r * math.sin((t0 + i / 6) * math.pi / 2)) for i in range(7)]
            for a, b in zip(q, q[1:]): d = Vector((b[0] - a[0], 0, b[1] - a[1])); bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=.055, depth=d.length * 1.06, location=((a[0] + b[0]) / 2, 4.72, (a[1] + b[1]) / 2), rotation=d.to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.name = 'neon'; o.data.materials.append(pk); OBJ.append(o)
    if RID == 'after3': neon('GO TO BED', 10.4, 4.9, 1.35, '#ff5fb0', 10)
if RID == 'end':
    box(flat('#efe2cb', .5), 0, W, 4.86, 5, 0, .75, .03); framed('diploma', 24.0, 27.6, 3.4, 6.1, '#4a2d1a', .28, .24, '#f2ead6'); framed('thanks', 6.4, 12.4, 3.0, 6.85, '#1d1a18')
# ---------------------------------------------------------------- UVs, lights
for o in OBJ:
    me = o.data
    if o.get('card'): continue
    uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; uv.name = 'UVMap'; s = SCALE.get(me.materials[0].name, 5); off = random.random() * (me.materials[0].name == 'panel')
    for p in me.polygons:
        n = [abs(c) for c in p.normal]; k = n.index(max(n))
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; q = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[k]; q = (q[1], q[0]) if me.materials[0].name == 'panel' and k != 2 and not o.name.startswith(('fascia', 'drawer')) else q; uv.data[li].uv = (q[0] / s + off, q[1] / s)
def light(kind, name, energy, col, loc, aim=None, **k):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = rgb(col); [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    if aim is not None: o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
KEYDIR = Vector((-.55, -.75, .95)).normalized()
key = light('SUN', 'key', R['key'], R['keyColor'], Vector((W / 2, 0, 2)) + KEYDIR * 30, (W / 2, 0, 2), angle=math.radians(3))
fills = [light('AREA', 'fill', R['fill'] * math.pi * 110 * W / 28, R['fillColor'], (W / 2, -7, 9.5), (W / 2, 1.5, 2.5), shape='RECTANGLE', size=W * .8, size_y=6)]
spots = []
for x, c, e in R['spots']: spots.append(light('SPOT', 'spot', e * 30, c, (x, .6, 10.0), (x, .7, 0), spot_size=math.radians(56), spot_blend=.75, shadow_soft_size=.35))
if RID.startswith('after'):      # washes the back wall from above
    for x, c, e in R['spots']: spots.append(light('SPOT', 'wash', e * 26, c, (x, -1.2, 10.6), (x, 5, 3.4), spot_size=math.radians(74), spot_blend=.9, shadow_soft_size=.6))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*rgb(R['worldColor']), 1); bg.inputs[1].default_value = R['world']
G = []
if R['gobo']:   # the window in front of the shelf; the page has the same bars (src/world.ts)
    dark = flat('#101010', .9); sh = 12 * .55 / .75; n0 = len(OBJ)
    x = -3.
    while x < W + 3: k = round((x + 3) / 3.1) % 4 == 3; box(dark, x - sh - (1.3 if k else .13), x - sh + (1.3 if k else .13), -12.1, -11.9, 0, 40, 0); x += 3.1
    for z in range(8): box(dark, -3 - sh, W + 3 - sh, -12.1, -11.9, 11.4 + z * 3.4 - .13, 11.4 + z * 3.4 + .13, 0)
    G = OBJ[n0:]; del OBJ[n0:]
    for o in G: o.visible_camera = False; o.visible_glossy = False
gpu(sc, SPP, .02 if STAGE == 'preview' else 0, STAGE == 'preview'); sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 6; sc.cycles.sample_clamp_indirect = 8
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
def cam(loc, aim, fov):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = 18 / math.tan(math.radians(fov / 2)); sc.camera = o; return o
if STAGE == 'preview':
    cam((W / 2, -24, 5.4), (W / 2, 0, 3.4), 24); sc.render.resolution_x, sc.render.resolution_y = 1100, 420; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = f'{B}/{RID}.jpg'; bpy.ops.render.render(write_still=True); print('PREVIEW', RID, round(time.time() - t0, 1), flush=True); sys.exit(0)
# ---------------------------------------------------------------- env for the moving things (three.js equirect: the picture's middle looks along +x)
hide = lambda L, v: [setattr(o, 'hide_render', v) for o in L]
c = bpy.data.cameras.new('pano'); o = bpy.data.objects.new('pano', c); sc.collection.objects.link(o); c.type = 'PANO'
try: c.panorama_type = 'EQUIRECTANGULAR'
except Exception: c.cycles.panorama_type = 'EQUIRECTANGULAR'
o.location = (W / 2, -.4, 2.0); o.rotation_euler = (math.pi / 2, 0, -math.pi / 2); sc.camera = o
sc.render.resolution_x, sc.render.resolution_y = 256, 128; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = f'{B}/{RID}_env.exr'; sc.cycles.use_denoising = True; bpy.ops.render.render(write_still=True); sc.cycles.use_denoising = False
# ---------------------------------------------------------------- one mesh, lightmap UVs, export
for m in MATS.values():
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 0
bpy.ops.object.select_all(action='DESELECT')
for o in OBJ: o.select_set(True)
S = OBJ[0]; bpy.context.view_layer.objects.active = S; bpy.ops.object.join(); S.name = 'shell'; me = S.data
bm = bmesh.new(); bm.from_mesh(me)      # faces nobody sees
dead = [f for f in bm.faces if (f.normal.y > .9 and f.calc_center_median().y > 4.4) or (f.normal.z < -.9 and f.calc_center_median().z < -.3 and f.calc_center_median().y > -2.2) or (f.calc_center_median().x < .01 and f.normal.x < -.9) or (f.calc_center_median().x > W - .01 and f.normal.x > .9) or f.calc_area() < 1e-7]
bmesh.ops.delete(bm, geom=dead, context='FACES'); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
lm = me.uv_layers.new(name='LM', do_init=True); me.uv_layers.active = lm
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=4 / N, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT'); S.select_set(True)
img = bpy.data.images.new('bake', N, N, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
for m in MATS.values(): nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; m.node_tree.nodes.active = nd
me.uv_layers['LM'].active_render = False; me.uv_layers['UVMap'].active_render = True
sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
def bake(name, filt):
    bpy.ops.object.bake(type='DIFFUSE', pass_filter=filt, margin=6, use_clear=True); img.filepath_raw = f'{B}/{RID}_{name}.exr'; img.file_format = 'OPEN_EXR'; img.save()
key.hide_render = True; hide(spots, True); bake('fill', {'DIRECT', 'INDIRECT'})
key.hide_render = False; hide(spots, False); hide(fills, True); bg.inputs[1].default_value = 0
for m in MATS.values(): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
bake('key', {'INDIRECT'})
for m in MATS.values():
    for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']: m.node_tree.nodes.remove(n)
for m in MATS.values():
    q = m.name.split('_')
    if m.name[0] == 'c' and len(q) == 3: m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = int(q[2]) / 100
bpy.ops.export_scene.gltf(filepath=f'{ROOT}/assets/raw/room_{RID}.glb', export_format='GLB', use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials='EXPORT', export_animations=False, export_lights=False, export_cameras=False)
print('BAKED', RID, len(me.polygons), 'tris', round(time.time() - t0, 1), 's', flush=True)
