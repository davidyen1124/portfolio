"""What he eats at two in the morning: a bowl of ramen, chopsticks, and the noodles he lifts out of it.   (light baked in: one picture, public/m/ramen.*)
  blender/blender.sh -P objects/ramen.py -- shot=1            → build/ramen/shot.jpg  (Cycles, the game's camera)
  blender/blender.sh -P objects/ramen.py -- bake=1            → build/ramen/{raw.glb, bake.exr}; then  node Tools/packramen.mjs  → public/m/ramen.glb
Blender's axes: x right, z up, the viewer stands at -y.  Metres of the page (he is 1.3 m tall), origin under the foot of the bowl."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
from util import args, gpu, activate, deselect, tris
A = args(); HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{HERE}/build/ramen'; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(7); pi, sin, cos = math.pi, math.sin, math.cos
SOUP = .158

# ——— surfaces
def picture(name, a):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h); q = np.ones((h, w, 4), 'f4'); q[..., :3] = a; im.pixels.foreach_set(q[::-1].ravel()); im.pack(); return im
def mat(name, col=(1, 1, 1), rough=.4, img=None, sss=0, sssr=(1, .5, .25), spots=None, scale=30, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = sssr; b.inputs['Subsurface Scale'].default_value = .012; b.inputs['Coat Weight'].default_value = coat
    if img: t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    elif spots:                                       # two colours, by noise
        g = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .36, .64
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*col, 1), (*spots, 1); nt.links.new(g.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    return m
RED, CREAM, GOLD = (.60, .030, .018), (.86, .80, .68), (.80, .48, .10)
def meander():
    """the bowl's outside, unrolled: red, near the rim a cream band with the square spirals every ramen bowl has"""
    cell = ['##########', '#.........', '#.#######.', '#.#.....#.', '#.#.###.#.', '#.#.#...#.', '#.#.#####.', '#.#.......', '#.########', '#.........']; c = np.array([[ch == '#' for ch in row] for row in cell]); n, k = 36, 10
    a = np.zeros((512, n * k * 4, 3), 'f4') + np.array(RED); band = np.kron(np.tile(c, (1, n)), np.ones((10, 4))) > .5; y = 58
    a[y - 22:y + 122] = CREAM; a[y - 22:y - 14] = GOLD; a[y + 114:y + 122] = GOLD; a[y:y + 100][band] = RED; a[:26] = RED; a[-40:] = np.array(RED) * .8; return a
def swirl(n=512):
    """the fish cake: white, with a pink spiral"""
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; r = np.hypot(x, y); t = np.arctan2(y, x) / (2 * pi); d = np.abs(((r * 2.55 - t) % 1) - .5); a = np.zeros((n, n, 3), 'f4') + np.array((.93, .90, .86)); a[(d < .19) & (r < .74) & (r > .06)] = (.90, .16, .27); return a
def pork(n=512):
    """rolled belly: meat and fat in a spiral, a dark roasted edge"""
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; r = np.hypot(x, y); t = np.arctan2(y, x); g = np.random.default_rng(3); w = sum(np.sin(x * g.uniform(3, 9) * s + y * g.uniform(3, 9) + g.uniform(0, 6)) / s for s in (1, 1.6, 2.4, 3.7)) * .035
    d = (r * 1.45 - t / (2 * pi) + 1.7 * w) % 1; a = np.zeros((n, n, 3), 'f4') + np.array((.52, .245, .165)); fib = np.sin((x * .8 + y) * 46 + 9 * w * 28) * .10; a *= (1 + 2.2 * w + fib)[..., None]; f = np.clip((.20 + 1.9 * w - np.abs(d - .5) * 2 + .10 * np.sin(t * 5)) * 5, 0, .9)[..., None] * (r > .16)[..., None]
    f = np.maximum(f, np.clip(.11 - np.abs(r + 1.4 * w - .74), 0, .1)[..., None] * 8); a = a * (1 - f) + np.array((.80, .60, .44)) * f      # one turn of fat, a belt of it under the skin
    e = np.clip((r + w - .83) * 10, 0, 1)[..., None]; return (a * (1 - e) + np.array((.17, .055, .022)) * e).astype('f4')
M = dict(
    red=mat('red', img=picture('meander', meander()), rough=.22), inside=mat('inside', CREAM, .25), soup=mat('soup', (.50, .165, .018), .12, spots=(.66, .27, .045), scale=16), oil=mat('oil', (.80, .42, .10), .1),
    noodle=mat('noodle', (.90, .54, .13), .35, sss=.30, spots=(.95, .67, .24), scale=22), white=mat('white', (.93, .88, .80), .3, sss=.4), yolk=mat('yolk', (.95, .24, .008), .22, spots=(1., .36, .02), scale=40, sss=.3, sssr=(1, .4, .1)),
    swirl=mat('swirl', img=picture('swirl', swirl()), rough=.4, sss=.2), cake=mat('cake', (.93, .90, .86), .4, sss=.2), pork=mat('pork', img=picture('pork', pork()), rough=.4), rind=mat('rind', (.20, .07, .03), .4),
    nori=mat('nori', (.012, .032, .014), .55, spots=(.030, .062, .026), scale=70), green=mat('green', (.10, .36, .035), .4, spots=(.30, .55, .09), scale=50, sss=.2, sssr=(.5, 1, .3)), pale=mat('pale', (.62, .78, .34), .4, sss=.3), menma=mat('menma', (.66, .40, .13), .45, spots=(.76, .52, .22), scale=30),
    wood=mat('wood', (.74, .47, .20), .45, spots=(.82, .57, .28), scale=18), tip=mat('tip', (.50, .02, .015), .3))

# ——— shapes
def obj(name, bm, *ms, smooth=True):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for m in ms: me.materials.append(M[m])
    for p in me.polygons: p.use_smooth = smooth
    if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
    return o
def lathe(name, prof, n, *ms, mi=lambda k: 0, uv=None):
    bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); rows = [[bm.verts.new((r * sin(2 * pi * i / n), -r * cos(2 * pi * i / n), z)) for i in range(n)] if r > 1e-5 else [bm.verts.new((0, 0, z))] * n for r, z in prof]
    for k in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n; vs = [rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]]; us = [(i / n, k), ((i + 1) / n, k), ((i + 1) / n, k + 1), (i / n, k + 1)]; q = []; [q.append(v) for v in vs if v not in q]
            if len(q) < 3: continue
            f = bm.faces.new(q); f.material_index = mi(k)
            for lp in f.loops: a = us[vs.index(lp.vert)]; lp[L].uv = (a[0], uv[a[1]] if uv else a[1])
    return obj(name, bm, *ms)
def tube(bm, pts, r, m=0, seg=7, ends=True, flat=1.):
    """a noodle: a round thread along points, a little flatter than wide"""
    P = [Vector(p) for p in pts]; X = None; rows = []
    for i, p in enumerate(P):
        T = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); X = (X - T * X.dot(T)).normalized() if X else T.cross(Vector((.02, .03, 1))).normalized(); Y = T.cross(X); k = r(i / (len(P) - 1)) if callable(r) else r
        rows.append([bm.verts.new(p + (X * cos(a) + Y * sin(a) * flat) * k) for a in (2 * pi * j / seg for j in range(seg))])
    for a, b in zip(rows, rows[1:]):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j])).material_index = m
    if ends: bm.faces.new(rows[0][::-1]).material_index = m; bm.faces.new(rows[-1]).material_index = m
def slab(name, outline, t, face, edge, seg=2, dome=0.):
    """a slice with rounded edges, its picture on both faces, lying in xy"""
    bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); n = len(outline); mx = max(max(abs(x), abs(y)) for x, y in outline); rows = []
    for ins, z in [(.93, t / 2), (1, t / 4), (1, -t / 4), (.93, -t / 2)]: rows.append([bm.verts.new((x * ins, y * ins, z)) for x, y in outline])
    for a, b in zip(rows, rows[1:]):
        for j in range(n): bm.faces.new((a[(j + 1) % n], a[j], b[j], b[(j + 1) % n])).material_index = 1
    for row, z, s in ((rows[0], t / 2 + dome, 1), (rows[3], -t / 2 - dome, -1)):
        c = bm.verts.new((0, 0, z)); mid = [bm.verts.new((v.co.x * .55, v.co.y * .55, z - dome * .3 * s)) for v in row]
        for j in range(n):
            k = (j + 1) % n
            for vs in ((row[j], row[k], mid[k], mid[j]), (mid[j], mid[k], c)): f = bm.faces.new(vs if s > 0 else vs[::-1]); f.material_index = 0
    for f in bm.faces:
        for lp in f.loops: lp[L].uv = (lp.vert.co.x / mx / 2 + .5, lp.vert.co.y / mx / 2 + .5)
    return obj(name, bm, face, edge)
def face(o, at, to, roll=0):
    """turns a slice's face (its +z) towards `to` and puts it at `at`"""
    z = Vector(to).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); o.matrix_world = Matrix.Translation(at) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z'); return o
def mound(x, y): return SOUP - .020 + .080 * max(0, 1 - (math.hypot(x * .95, y - .020) / .200) ** 2) + .010 * noise.noise((x * 11, y * 11, 1))

# ——— the bowl
prof = [(0, .010), (.088, .010), (.094, .0), (.108, .0), (.112, .012), (.112, .026), (.150, .040), (.190, .070), (.218, .108), (.236, .146), (.246, .180), (.2505, .198), (.2520, .204), (.2500, .209), (.2455, .209), (.2420, .203), (.232, .165), (.216, .125), (.190, .090)]
ln = [0]
for a, b in zip(prof, prof[1:]): ln.append(ln[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
v0, v1 = ln[5], ln[13]; vs = [min(1, max(0, (l - v0) / (v1 - v0))) for l in ln]
bowl = lathe('b_bowl', prof, 112, 'red', 'inside', mi=lambda k: 0 if k < 14 else 1, uv=vs)
soup = lathe('soup', [(0, SOUP), (.12, SOUP), (.2, SOUP), (.2235, SOUP), (.2275, SOUP + .003)][::-1], 64, 'soup')
bm = bmesh.new()
for _ in range(46):                                   # drops of fat
    a, r = R.uniform(0, 2 * pi), R.uniform(.17, .218); c = Vector((r * sin(a), -r * cos(a), SOUP + .0012)); s = R.choice((.004, .006, .009, .012)); q = [bm.verts.new(c + Vector((s * cos(t * pi / 7), s * sin(t * pi / 7), 0))) for t in range(14)]; f = bm.faces.new(q)
oil = obj('oil', bm, 'oil')
# ——— noodles: bundles of threads that run side by side, fold over and dive back into the soup
def bundle(bm, x, y, a, L, n, bend, lift, r=.0088):
    path = []; step = .0085; k = int(L / step); s0 = R.uniform(0, 99)
    for i in range(k):
        path.append((x, y, a)); a += (bend + 5.5 * noise.noise((s0, i * .055, 0))) * step; x += sin(a) * step; y += cos(a) * step
        d = math.hypot(x, y)
        if d > .160: t = math.atan2(-x, -y); da = (t - a + pi) % (2 * pi) - pi; a += da * min(1, (d - .160) * 16)
    ph = [R.uniform(0, 6.3) for _ in range(n)]
    for j in range(n):
        w = (j - (n - 1) / 2) * r * 1.95; pts = []; up = R.uniform(0, .006)
        for i, (px, py, pa) in enumerate(path):
            u = i / (k - 1); c = i * step * 2 * pi / .047; q = w * (1 + .25 * sin(u * 7 + s0)) + .0034 * sin(c + ph[j]); X = px + cos(pa) * q; Y = py - sin(pa) * q; end = min(u, 1 - u) / .14; dip = max(0, 1 - end) ** 2; Q = math.hypot(X, Y); lim = .198 - .030 * dip; X, Y = (X * lim / Q, Y * lim / Q) if Q > lim else (X, Y)      # inside the bowl, also where it dives
            pts.append((X, Y, mound(X, Y) + lift + up + .0036 * cos(c * .97 + ph[j] * 1.3) - .055 * dip))
        tube(bm, pts, r, flat=.92)
bm = bmesh.new()
for i in range(15): t = i * 2.399; q = .03 + .125 * (i / 15) ** .6; bundle(bm, q * sin(t), q * cos(t), t + R.uniform(1., 2.2), R.uniform(.26, .44), R.choice((5, 6, 6, 7)), R.uniform(-9, 9), .001 + .0045 * (i % 5))
for x, y, a, L, b, z in ((-.13, -.03, .9, .40, 7, .016), (.10, -.10, -1.2, .38, -8, .020), (.0, .02, 2.4, .42, 9, .024), (-.05, -.13, 1.5, .36, 4, .018)): bundle(bm, x, y, a, L, 6, b, z)
noodles = obj('noodles', bm, 'noodle')
# ——— on top
T = []
def egg(x, y, z, to, roll):
    bm = bmesh.new(); n, m = 40, 12; ex = lambda a: .066 * (1 + .10 * sin(a))    # the cut face at z 0, the round back below it
    rows = [[bm.verts.new((ex(2 * pi * i / n) * .80 * cos(2 * pi * i / n) * cos(j / m * pi / 2), ex(2 * pi * i / n) * sin(2 * pi * i / n) * cos(j / m * pi / 2), -.050 * sin(j / m * pi / 2))) for i in range(n)] for j in range(m)]; end = bm.verts.new((0, 0, -.050))
    for a, b in zip(rows, rows[1:]): [bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n])) for i in range(n)]
    [bm.faces.new((rows[-1][(i + 1) % n], rows[-1][i], end)) for i in range(n)]
    ring = [bm.verts.new((v.co.x * .62, v.co.y * .60 - .003, -.0015)) for v in rows[0]]; [bm.faces.new((rows[0][i], rows[0][(i + 1) % n], ring[(i + 1) % n], ring[i])) for i in range(n)]
    last = ring
    for s, h in ((.96, .003), (.75, .0062), (.4, .0085)):
        q = [bm.verts.new((v.co.x * s + .0010 * noise.noise((i * .8, s * 9, x)), (v.co.y + .003) * s - .003, h + .0012 * noise.noise((i * .5, s * 5, y)))) for i, v in enumerate(ring)]; [setattr(bm.faces.new((last[i], last[(i + 1) % n], q[(i + 1) % n], q[i])), 'material_index', 1) for i in range(n)]; last = q
    bm.faces.new(last).material_index = 1; T.append(face(obj('egg', bm, 'white', 'yolk'), (x, y, z), to, roll))
egg(-.112, -.098, .232, (-.12, -.80, .62), 24); egg(-.020, -.140, .220, (.03, -.84, .56), -18)
def cake(x, y, z, to, roll, s=1.): T.append(face(slab('cake', [((.056 + .0052 * cos(14 * a)) * s * cos(a), (.056 + .0052 * cos(14 * a)) * s * sin(a)) for a in (2 * pi * i / 112 for i in range(112))], .016, 'swirl', 'cake'), (x, y, z), to, roll))
cake(.082, -.126, .230, (.12, -.86, .50), 10); cake(.150, -.078, .246, (.30, -.80, .52), 70, .92)
def slice_(x, y, z, to, roll, s, seed): q = random.Random(seed); f = [q.uniform(-.05, .05) for _ in range(5)]; T.append(face(slab('pork', [(s * (1 + sum(f[k] * cos((k + 2) * a + k) for k in range(5))) * cos(a), s * .92 * (1 + sum(f[k] * sin((k + 2) * a + k) for k in range(5))) * sin(a)) for a in (2 * pi * i / 72 for i in range(72))], .015, 'pork', 'rind', dome=.002), (x, y, z), to, roll))
slice_(.108, .030, .268, (.22, -.70, .68), 30, .080, 4); slice_(.020, .058, .284, (.02, -.74, .67), 140, .078, 9)
def sheet(x, y, z, to, roll, w=.125, h=.175):
    bm = bmesh.new(); n, m = 10, 12; g = {}
    for s in (0, 1):
        for i in range(n + 1):
            for j in range(m + 1): u, v = i / n - .5, j / m - .5; g[s, i, j] = bm.verts.new((u * w + .0015 * noise.noise((j, s, 3)), v * h, .012 * math.cos(u * 2.6) - .05 * v * v + .0035 * noise.noise((u * 9, v * 9, 5)) + s * .0035))
    for i in range(n):
        for j in range(m): bm.faces.new((g[1, i, j], g[1, i + 1, j], g[1, i + 1, j + 1], g[1, i, j + 1])); bm.faces.new((g[0, i, j + 1], g[0, i + 1, j + 1], g[0, i + 1, j], g[0, i, j]))
    for i in range(n): bm.faces.new((g[0, i, 0], g[0, i + 1, 0], g[1, i + 1, 0], g[1, i, 0])); bm.faces.new((g[1, i, m], g[1, i + 1, m], g[0, i + 1, m], g[0, i, m]))
    for j in range(m): bm.faces.new((g[1, 0, j], g[1, 0, j + 1], g[0, 0, j + 1], g[0, 0, j])); bm.faces.new((g[0, n, j], g[0, n, j + 1], g[1, n, j + 1], g[1, n, j]))
    T.append(face(obj('nori', bm, 'nori', smooth=True), (x, y, z), to, roll))
sheet(-.150, .062, .275, (-.20, -.95, .30), 12); sheet(-.085, .098, .290, (-.06, -.95, .30), 3)
bm = bmesh.new()
for i in range(5): x = -.150 + i * .017; b = Matrix.Translation((x, -.028 + .006 * i, .222 + .006 * (i % 2))) @ Matrix.Rotation(math.radians(-32 + R.uniform(-9, 9)), 4, 'Z') @ Matrix.Rotation(math.radians(20), 4, 'X') @ Matrix.Diagonal((.015, .105, .010, 1)); bmesh.ops.create_cube(bm, size=1, matrix=b)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.0028, segments=2, affect='EDGES'); T.append(obj('menma', bm, 'menma'))
under = BVHTree.FromPolygons([v.co.copy() for v in noodles.data.vertices], [tuple(p.vertices) for p in noodles.data.polygons])
bm = bmesh.new()
def ring(at, tilt, r, h):
    n = 14; Q = Matrix.Translation(at) @ tilt; g = [[bm.verts.new(Q @ Vector((k * cos(2 * pi * i / n), k * sin(2 * pi * i / n), z))) for i in range(n)] for k, z in ((r, -h / 2), (r, h / 2), (r * .56, h / 2), (r * .56, -h / 2))]
    for a in range(4): [setattr(bm.faces.new((g[a][i], g[a][(i + 1) % n], g[(a + 1) % 4][(i + 1) % n], g[(a + 1) % 4][i])), 'material_index', 0 if a == 0 else 1) for i in range(n)]
for i in range(58):
    a, r = R.uniform(0, 2 * pi), .16 * math.sqrt(R.random()); x, y = .01 + r * sin(a), -.03 - r * cos(a) * .95; h = under.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1)))
    if h[0]: ring(h[0] + Vector((0, 0, .0045)), Matrix.Rotation(R.uniform(-.7, .7), 4, 'X') @ Matrix.Rotation(R.uniform(-.7, .7), 4, 'Y'), R.uniform(.0095, .0135), R.uniform(.007, .011))
T.append(obj('scallion', bm, 'green', 'pale'))
# ——— apart from the bowl: chopsticks (their tips at the origin, going up), and the noodles that hang from them (from z 0 down to -.3)
bm = bmesh.new()
for s in (-1, 1): d = Vector((s * .030, 0, 1)).normalized(); tube(bm, [Vector((s * .0065, 0, -.018)) + d * (.47 * i / 12) for i in range(13)], lambda u: .0052 + .0052 * u, 0, 10)
for f in bm.faces:
    if f.calc_center_median().z > .36: f.material_index = 1
sticks = obj('b_sticks', bm, 'wood', 'tip')
bm = bmesh.new()
for i in range(13):
    x0 = (i % 7 - 3) * .0082 + R.uniform(-.002, .002); y0 = -.010 if i < 7 else .010; ph = R.uniform(0, 6.3); L = .30; k = 34; sw = R.uniform(-.012, .012)
    tube(bm, [(x0 * (1 + .55 * u) + .0062 * sin(u * 30 + ph) + sw * u * u, y0 * (1 - .5 * u) * min(1, u * 9) + .0055 * cos(u * 28 + ph * 1.7), .012 * math.cos(min(1, u * 14) * pi / 2) - L * u) for u in (j / k for j in range(k + 1))], .0088, seg=7)
pull = obj('b_pull', bm, 'noodle')

# ——— join, throw away what nobody can see
def join(name, L):
    deselect()
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True) if len(L) else 0; bpy.ops.object.join() if len(L) > 1 else 0; L[0].name = L[0].data.name = name; return L[0]
def cull(o, others):
    V, F = [], []
    for q in [o, *others]: n = len(V); V += [q.matrix_world @ v.co for v in q.data.vertices]; F += [tuple(n + i for i in p.vertices) for p in q.data.polygons]
    t = BVHTree.FromPolygons(V, F); eyes = [Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) for a in np.radians((-75, -50, -25, 0, 25, 50, 75, 130, -130)) for e in np.radians((2, 16, 32, 50, 72))]; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); dead = []
    for f in bm.faces:
        pts = [f.calc_center_median()] + [f.calc_center_median().lerp(v.co, .7) for v in f.verts]
        if not any(d.dot(f.normal) > -.05 and t.ray_cast(p + f.normal * .0006, d)[0] is None for d in eyes for p in pts): dead.append(f)
    n = len(bm.faces); bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(o.data); bm.free(); print('culled', o.name, n, '→', len(o.data.polygons), flush=True)
top = join('top', [noodles, *T]); cull(top, [bowl, soup]); cull(soup, [bowl, top]); cull(oil, [bowl, top, soup]); bowl = join('bowl', [bowl, soup, oil, top])
sticks.name = 'sticks'; pull.name = 'pull'
for o in (bowl, sticks, pull): print(o.name, tris(o), 'triangles', flush=True)

# ——— the light of the office: a warm lamp from the left, the moon from the right, a little of everything
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .58, .66, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
def lamp(p, to, watt, col, size): l = bpy.data.lights.new('l', 'AREA'); l.energy = watt; l.color = col; l.size = size; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
lamp((-.9, -1.3, 1.5), (0, 0, .2), 30, (1, .80, .56), .5); lamp((1.4, -.5, 1.0), (0, 0, .2), 9, (.55, .70, 1), .6); lamp((.1, -1.8, .5), (0, 0, .15), 7, (1, .92, .82), .9)

if A.get('shot'):
    sticks.location = (.055, -.10, .40); sticks.rotation_euler = (math.radians(-28), math.radians(38), 0); pull.location = (.055, -.10, .40); pull.scale = (1, 1, .55); cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c
    gpu(sc, 96, .02, True); sc.view_settings.view_transform = 'AgX'; sc.render.film_transparent = False; sc.render.image_settings.file_format = 'JPEG'
    for name, el, s, d in (('shot', 28, 900, 3.2), ('small', 28, 110, 3.2), ('top', 62, 700, 3.2)):
        e = math.radians(el); c.location = (0, -d * cos(e), .2 + d * sin(e)); c.rotation_euler = (Vector((0, 0, .2)) - c.location).to_track_quat('-Z', 'Y').to_euler(); cam.angle = math.radians(13); sc.render.resolution_x = sc.render.resolution_y = s; sc.render.filepath = f'{OUT}/{name}.jpg'; bpy.ops.render.render(write_still=True)
if A.get('bake'):
    N = 2048; L = [bowl, sticks, pull]; sticks.rotation_euler = pull.rotation_euler = (0, 0, 0); pull.scale = (1, 1, 1); sticks.location = (3, 0, 0); pull.location = (6, 0, .3)      # none of them stands in another's light
    for l in [o for o in sc.objects if o.type == 'LIGHT']:
        for dx in (3, 6): q = l.copy(); sc.collection.objects.link(q); q.location.x += dx
    im = bpy.data.images.new('bk', N, N, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'
    for m in M.values(): n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n      # before the unwrapping: it squeezes everything to the shape of the active picture
    deselect()
    for o in L: o.data.uv_layers.new(name='LM'); o.data.uv_layers.active = o.data.uv_layers['LM']; o.select_set(True)
    bpy.context.view_layer.objects.active = bowl; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0008, area_weight=.3); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    gpu(sc, 256, .005, False); sc.render.bake.margin = 12; sc.render.bake.margin_type = 'EXTEND'; sc.render.bake.use_clear = True; bpy.ops.object.bake(type='COMBINED', pass_filter={'DIRECT', 'INDIRECT', 'DIFFUSE', 'TRANSMISSION', 'EMIT'}, margin=12)
    im.filepath_raw = f'{OUT}/bake.exr'; im.file_format = 'OPEN_EXR'; im.save(); e = bpy.data.materials.new('ramen'); e.use_nodes = True
    for o in L:
        o.location = (0, 0, 0); o.data.uv_layers.remove(o.data.uv_layers['UVMap']); o.data.materials.clear(); o.data.materials.append(e)
        for p in o.data.polygons: p.material_index = 0
    deselect(); [o.select_set(True) for o in L]; bpy.ops.export_scene.gltf(filepath=f'{OUT}/raw.glb', use_selection=True, export_yup=True, export_apply=True); print('BAKED', flush=True)
