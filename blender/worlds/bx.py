"""More tools for the b-worlds (zoom, typeface, office, chocolabs, desk), on top of lib/kit.py: surfaces straight from assets/ph/tex with a tint, plates with holes,
single pieces of modular scans, facades with lit rooms behind the windows.   from bx import *"""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib')]
from kit import *
import kit as K
PHT = f'{ROOT}/assets/ph/tex'; TEXB = f'{ROOT}/blender/build/b/tex'; os.makedirs(TEXB, exist_ok=True)
def hexc(h): return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
def find(t, k):
    return next((p for p in (f'{TEX}/{t}_{k}.png', f'{TEX}/{t}_{k}.jpg', f'{TEXB}/{t}_{k}.png', f'{TEXB}/{t}_{k}.jpg', *(f'{PHT}/{t}/{r}/{k}.jpg' for r in ('1k', '2k'))) if os.path.exists(p)), None)
def px_of(im):
    a = np.empty(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def newimg(name, a, data=False):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; im.pixels.foreach_set(np.ascontiguousarray(a, 'f4').ravel()); os.makedirs(TEX, exist_ok=True); im.filepath_raw = f'{TEX}/_{name}.png'; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); return img(f'{TEX}/_{name}.png', data)
def tinted(p, t):
    """the picture with the (linear) tint already in it: a page's colour factor can't go above 1"""
    n = os.path.basename(os.path.dirname(os.path.dirname(p))) if '/ph/tex/' in p else os.path.basename(p)[:-9]; n = f"t_{n}_{'_'.join(str(round(v * 1000)) for v in t)}"; f = f'{TEX}/_{n}.png'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(p): return img(f)
    im = bpy.data.images.load(p); a = px_of(im); bpy.data.images.remove(im); c = a[..., :3]; l = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * np.array(t, 'f4'); l = np.where(l > .8, .8 + .2 * np.tanh((l - .8) / .2), l); a[..., :3] = np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055); return newimg(n, a)
def surf(name, tex=None, tile=1., tint=None, rough=None, nor=1., metal=None, col=None, alpha=False, emit=0., mr=False, px=None):
    """tex = a Poly Haven surface (assets/ph/tex) or our own (build/b/tex/<tex>_diff|nor|arm); tile = metres per repeat; tint multiplies the picture (linear or '#hex');
    rough/metal: a number, or None = from the arm map; mr = the page keeps the metal/roughness map; emit = strength (glow: colour = picture or col)"""
    if name in MATS: return MATS[name]
    tint = hexc(tint) if isinstance(tint, str) else tint; col = hexc(col) if isinstance(col, str) else col
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; m['tile'] = tile; m['mr'] = bool(mr); m['px'] = list(px or (1024, 512 if nor else 0, 512 if mr else 0)); L = nt.links; out = None
    if tex:
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = tinted(find(tex, 'diff'), tint) if tint else img(find(tex, 'diff')); out = n.outputs[0]
        if alpha: L.new(n.outputs[1], b.inputs['Alpha'])
        L.new(out, b.inputs['Base Color'])
        p = find(tex, 'nor')
        if nor and p: n = nt.nodes.new('ShaderNodeTexImage'); n.image = img(p, True); k = nt.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value = nor; L.new(n.outputs[0], k.inputs[1]); L.new(k.outputs[0], b.inputs['Normal'])
        p = find(tex, 'arm')
        if p and (rough is None or metal is None and mr):
            n = nt.nodes.new('ShaderNodeTexImage'); n.image = img(p, True); q = nt.nodes.new('ShaderNodeSeparateColor'); L.new(n.outputs[0], q.inputs[0])
            if rough is None: L.new(q.outputs[1], b.inputs['Roughness'])
            if metal is None and mr: L.new(q.outputs[2], b.inputs['Metallic'])
    else: b.inputs['Base Color'].default_value = (*(col or (.5, .5, .5)), 1)
    if rough is not None: b.inputs['Roughness'].default_value = rough
    if metal is not None: b.inputs['Metallic'].default_value = metal
    if emit:
        if out: L.new(out, b.inputs['Emission Color'])
        else: b.inputs['Emission Color'].default_value = (*col, 1)
        b.inputs['Emission Strength'].default_value = emit; m['emit'] = emit
    MATS[name] = m; return m
def _slab(s, O, z0, z1, mat, side=None, holes=(), bevel=0., tile=None, back=False, M=None):
    """outline in x,y (counterclockwise) with holes, from z0 (back) to z1 (front); M = 4x4 in three.js space"""
    from mathutils.geometry import tessellate_polygon
    X = (lambda p: M @ Vector(p)) if M else Vector
    def inset(L, d):
        n = len(L); Q = []
        for i in range(n):
            a, b, c = Vector(L[i - 1]), Vector(L[i]), Vector(L[(i + 1) % n]); e, f = (b - a).normalized(), (c - b).normalized(); m = Vector((-e.y - f.y, e.x + f.x)); k = m.length_squared; Q.append(tuple(b + m * (2 * d / k if k > .1 else 0)))
        return Q
    ar = lambda l: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(l, [*l[1:], l[0]])); O = [tuple(p) for p in O]; O = O if ar(O) > 0 else O[::-1]; holes = [[tuple(p) for p in h] for h in holes]; holes = [h if ar(h) < 0 else h[::-1] for h in holes]      # the outline runs counterclockwise, holes the other way: then every side wall faces the air
    L = [list(O), *[list(h) for h in holes]]; F = [inset(l, bevel) for l in L] if bevel else L; P = [[Vector((*p, z1)) for p in l] for l in F]; A = [p for l in P for p in l]; t = tile or MATS[mat]['tile']
    for q in tessellate_polygon(P):
        a, b, c = [A[i] for i in q]
        if (b - a).cross(c - a).z < 0: b, c = c, b
        s.poly([X(a), X(b), X(c)], mat, [(p.x / t, p.y / t) for p in (a, b, c)])
        if back: s.poly([X((p.x, p.y, z0)) for p in (a, c, b)], mat, [(p.x / t, p.y / t) for p in (a, c, b)])
    for l, f in zip(L, F):
        n = len(l); d = 0
        for i in range(n):
            j = (i + 1) % n; e = math.dist(l[i], l[j]); zb = z1 - bevel; w = side or mat; s.poly([X((*l[i], z0)), X((*l[j], z0)), X((*l[j], zb)), X((*l[i], zb))], w, [(d / t, z0 / t), ((d + e) / t, z0 / t), ((d + e) / t, zb / t), (d / t, zb / t)])
            if bevel: s.poly([X((*l[i], zb)), X((*l[j], zb)), X((*f[j], z1)), X((*f[i], z1))], w, [(d / t, zb / t), ((d + e) / t, zb / t), ((d + e) / t, z1 / t), (d / t, z1 / t)])
            d += e
def _mesh(s, me, M, only=None, swap=None):
    """a finished mesh (Blender axes) placed with a Blender matrix; swap = {material name: other name}"""
    l = me.uv_layers[0].data if me.uv_layers else None; k = len(s.v); s.v += [M @ v.co for v in me.vertices]; flip = M.determinant() < 0; names = [m.name for m in me.materials]
    for p in me.polygons:
        n = names[p.material_index]
        if only and not only(n): continue
        n = (swap or {}).get(n, n); MATS.setdefault(n, me.materials[p.material_index]); f = [k + i for i in p.vertices]; uv = [tuple(l[i].uv) for i in p.loop_indices] if l else [(0, 0)] * len(f); s.f.append(f[::-1] if flip else f); s.uv.append(uv[::-1] if flip else uv); s.m.append(n)
Geo.slab, Geo.mesh = _slab, _mesh
def scale(o, s, c=(0, 0, 0)): return xf(o, Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*(tuple(s) if hasattr(s, '__len__') else (float(s),) * 3), 1)) @ Matrix.Translation(-Vector(c)))
LIBN = {}
def mod(a, node, ang=2., tris=None):
    """mesh of one node (Blender axes, its own origin), flat areas dissolved"""
    k = (a, node, ang, tris)
    if k in LIBN: return LIBN[k]
    if a not in LIBN:
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/{a}/{a}.gltf'); bpy.context.view_layer.update(); D = {}
        for o in [o for o in bpy.data.objects if o not in old]:
            if o.type == 'MESH': me = o.data.copy(); R = o.matrix_world.copy(); R.translation = (0, 0, 0); me.transform(R); D[o.name.split('.')[0].replace(a + '_', '')] = me
            bpy.data.objects.remove(o, do_unlink=True)
        for me in D.values():
            for m in me.materials:
                if not m.name.startswith('ph_'): m.name = 'ph_' + m.name; MATS.setdefault(m.name, m); m['tile'] = 1.; m['px'] = [1024, 512, 0]
        LIBN[a] = D
    me = LIBN[a][node].copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(ang), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL', 'UV', 'SEAM'}); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free()
    if tris and sum(len(p.vertices) - 2 for p in me.polygons) > tris: o = bpy.data.objects.new('d', me); bpy.context.collection.objects.link(o); decimate(o, tris); me = o.data; bpy.data.objects.remove(o)
    LIBN[k] = me; return me
def T3(x=0, y=0, z=0, s=1., ry=0, rx=0, rz=0):
    """three.js place + turn (degrees) + scale as a Blender matrix"""
    S = Matrix.Diagonal((*(s if hasattr(s, '__len__') else (s, s, s)), 1)); return Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(-rz), 4, 'Y') @ S
# ---------------------------------------------------------------- facades: scanned wall and window modules, a lit room or dark glass behind every window
UA, UF = 'modular_urban_apartments_facade', 'modular_factory_facade'
WIN = {}
def front(bm, small=.02):
    """only what a camera in front can see: no backs, no slivers of bar sides"""
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > .25 or (f.normal.y > -.2 and f.calc_area() < small)], context='FACES'); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(3), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL', 'UV'}); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
def window(a, node, tris=260):
    """(mesh without glass and without backs, [[x0, x1, y0, y1, depth of the glass], …] per window)"""
    k = (a, node, tris)
    if k in WIN: return WIN[k]
    me = mod(a, node, 8).copy(); g = [i for i, m in enumerate(me.materials) if 'glass' in m.name]; bm = bmesh.new(); bm.from_mesh(me); F = [f for f in bm.faces if f.material_index in g]
    B = sorted([min(v.co.x for v in f.verts), max(v.co.x for v in f.verts), min(v.co.z for v in f.verts), max(v.co.z for v in f.verts), sum(v.co.y for v in f.verts) / len(f.verts)] for f in F); out = []
    for b in B:
        if out and b[0] < out[-1][1] + .22: o = out[-1]; o[1] = max(o[1], b[1]); o[2] = min(o[2], b[2]); o[3] = max(o[3], b[3]); o[4] = min(o[4], b[4])
        else: out.append(list(b))
    if a == UF: F += [f for f in bm.faces if f.material_index not in g and me.materials[f.material_index].name.endswith('_windows')]      # its thin bars don't survive simplifying: bars() draws them again
    bmesh.ops.delete(bm, geom=F, context='FACES'); front(bm, .012); bm.to_mesh(me); n0 = sum(len(p.vertices) - 2 for p in me.polygons); bm.free(); o = bpy.data.objects.new('w', me); bpy.context.collection.objects.link(o)
    if n0 > tris * 1.6: decimate(o, tris)
    me = o.data; print('WINDOW', node, n0, ntri(o)); bpy.data.objects.remove(o); WIN[k] = (me, out); return WIN[k]
def roommats(k=1.):
    surf('glow_rooms', 'rooms', 1., emit=k, rough=.6, px=(1024, 0, 0)); surf('sash', col=(.10, .115, .12), rough=.5); surf('win_dark', col=(.012, .016, .024), rough=.07); MATS['glow_rooms']['cut'] = 0
def room(G, x0, x1, y0, y1, z, i, ry=0, c=None):
    """picture i (0-15) of the lit rooms on a window opening"""
    w, h = x1 - x0, y1 - y0; fx, fy = min(1, max(.5, w / 3 * 1.45)), min(1, max(.62, h / 2.8 * 1.25)); u, v = (i % 4) / 4, 1 - (i // 4 + 1) / 4; e = .004; flip = (i * 7 + int(x0 * 13 + y0 * 5 + z * 3)) % 2; a0, a1 = u + (.5 - fx / 2) / 4 + e, u + (.5 + fx / 2) / 4 - e; b0, b1 = v + (.5 - fy / 2) / 4 + e, v + (.5 + fy / 2) / 4 - e
    P = [Vector((x0, y0, z)), Vector((x1, y0, z)), Vector((x1, y1, z)), Vector((x0, y1, z))]
    if flip: a0, a1 = a1, a0
    if ry: R = Matrix.Rotation(math.radians(ry), 4, 'Y'); C = Vector(c); P = [R @ p + C for p in P]
    G.poly(P, 'glow_rooms', [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
def bars(G, q, z, M, nx, ny, mat='sash'):
    """steel window bars over the opening q = (x0, x1, y0, y1), front and side faces only; M = Blender matrix of the module"""
    x0, x1, y0, y1 = q; P = lambda x, y, d: three(M @ Vector((x, d, y))); 
    def bar(a, b, c, d, t):
        G.poly([P(a, c, z - t), P(b, c, z - t), P(b, d, z - t), P(a, d, z - t)], mat)
        for e, f in (((a, c), (a, d)), ((b, d), (b, c)), ((b, c), (a, c)), ((a, d), (b, d))): G.poly([P(*e, z), P(*e, z - t), P(*f, z - t), P(*f, z)], mat)
    for i in range(nx + 1): x = x0 + (x1 - x0) * i / nx; w = .045 if i in (0, nx) else .016; bar(x - w, x + w, y0, y1, .06 if i in (0, nx) else .035)
    for i in range(ny + 1): y = y0 + (y1 - y0) * i / ny; w = .045 if i in (0, ny) else .03 if i == ny // 2 else .016; bar(x0, x1, y - w, y + w, .055 if w > .02 else .03)
def facade(G, x0, y0, z, cols, floors, a, wins, W=3.3, H=3.3, lit=.35, rooms=range(16), seed=1, tris=260, swap=None, skip=(), ry=0, blind=()):
    """wall of cols × floors modules, left bottom corner at (x0, y0, z), facing +z (or turned ry about that corner). wins = window types ('centered_large_01', …, None = plain wall), used column by column;
    lit = share of lit windows, or a function of the height; returns the windows as (x, y, z, w, h, lit)"""
    r = random.Random(seed); B = T3(x0, y0, z, 1, ry); out = []; rooms = list(rooms); last = -1; q = [three(B @ V(x, y, -.62)) for x, y in ((0, 0), (W * cols, 0), (W * cols, H * floors), (0, H * floors))]; G.poly(q, 'black')
    for f in range(floors):
        for c in range(cols):
            if (c, f) in skip: continue
            t = wins[f] if isinstance(wins, dict) and f in wins else wins['*'] if isinstance(wins, dict) else wins; t = t[c % len(t)] if isinstance(t, (list, tuple)) else t
            M = B @ T3(W * (c + 1), H * f, 0, (W / 3, 1, H / 3)); G.mesh(mod(a, 'wall_window_' + t if t else 'wall_standard_standard_01'), M, swap=swap)
            if not t: continue
            me, gl = window(a, 'window_' + t, tris); G.mesh(me, M, swap=swap)
            for g in gl:
                P = lambda x, y, d: three(M @ Vector((x, d, y))); y = P(0, g[2], 0)[1]; p = lit(y) if callable(lit) else lit; on = r.random() < p
                if a == UF: bars(G, g[:4], g[4], M, max(2, round((g[1] - g[0]) * W / 3 / .4)), max(3, round((g[3] - g[2]) * H / 3 / .42)))
                if on:
                    i = r.choice(rooms); i = r.choice(rooms) if i == last else i; last = i; d = g[4] + .22; m = .2; q = [P(g[0] - m, g[2] - m, d), P(g[1] + m, g[2] - m, d), P(g[1] + m, g[3] + m, d), P(g[0] - m, g[3] + m, d)]
                    T = Geo(); room(T, 0, (g[1] - g[0] + 2 * m) * W / 3, 0, (g[3] - g[2] + 2 * m) * H / 3, r.randint(0, 9), i); G.poly(q, 'glow_rooms', T.uv[0])
                else: m, d = .13, g[4] + .015; G.poly([P(g[0] - m, g[2] - m, d), P(g[1] + m, g[2] - m, d), P(g[1] + m, g[3] + m, d), P(g[0] - m, g[3] + m, d)], 'win_dark')
                out.append((*P((g[0] + g[1]) / 2, (g[2] + g[3]) / 2, g[4]), (g[1] - g[0]) * W / 3, (g[3] - g[2]) * H / 3, on))
    return out
def trim(G, x0, y, z, cols, a, node, W=3.3, s=1., tris=200, swap=None, ry=0):
    """a cornice / crown module repeated along a facade"""
    k = (a, node, 'trim', tris); me = LIBN.get(k)
    if not me:
        me = mod(a, node, 8).copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > .25], context='FACES'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('w', me); bpy.context.collection.objects.link(o); decimate(o, tris); me = o.data; bpy.data.objects.remove(o); LIBN[k] = me
    for c in range(cols): G.mesh(me, T3(x0, y, z, 1, ry) @ T3(W * (c + 1), 0, 0, (W / 3, s, s)), swap=swap)
def scan(G, a, node=None, tris=None, pos=(0, 0, 0), ry=0, s=1., rx=0, rz=0, h=None, w=None, px=(512, 256, 0), drop=None, center=True, swap=None):
    """a whole Poly Haven model (or the nodes picked by a function), decimated, stood at pos; h or w = wanted height or width"""
    k = (a, 'scan', node.__name__ if callable(node) else node, tris); me = LIBN.get(k)
    if not me:
        f = node if callable(node) or node is None else (lambda n, q=node: n == q); D = ph(a, a, node=f, tris=tris, px=px, key=(lambda mn, mx, m, n: None if drop and re.search(drop, m) else 'main')); o = D['main']
        if center: base(o)
        me = o.data; me.name = '_'.join(map(str, k)); bpy.data.objects.remove(o); LIBN[k] = me
    P = np.array([v.co for v in me.vertices]); d = P.max(0) - P.min(0); s = h / float(d[2]) if h else w / float(d[0]) if w else s; G.mesh(me, T3(*pos, s, ry, rx, rz), swap=swap); return s
def arealight(p, to, watt, c, w, h, name='L_strip', spread=180, parent=None):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h; l.energy = watt; l.color = c; l.spread = math.radians(spread); o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); d = V(to) - V(p); o.matrix_basis = Matrix.Translation(V(p)) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); o['grp'] = 'lamp'; o.visible_camera = o.visible_glossy = False
    if parent: o.parent = parent
    return o
# ---------------------------------------------------------------- flat outlines for slab() / prism()
def rrect(w, h, r, n=6, c=(0, 0)):
    return [(c[0] + sx * (w / 2 - r) + r * math.cos(math.radians(a0 + 90 * i / n)), c[1] + sy * (h / 2 - r) + r * math.sin(math.radians(a0 + 90 * i / n))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(n + 1)]
def disc(r, n=32, c=(0, 0)): return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def arc(r0, r1, a0, a1, n=20, c=(0, 0)):
    """a bent bar: from angle a0 to a1 (degrees) between radius r0 and r1"""
    A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; return [(c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a)) for a in A] + [(c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a)) for a in A[::-1]]
FLAT = Matrix.Rotation(math.radians(-90), 4, 'X')        # slab(…, M=Matrix.Translation(…) @ FLAT): the outline lies on the ground, its top away from the camera

# ---------------------------------------------------------------- fewer materials: every material is a draw call on the phone
def srgb(l): l = np.maximum(np.asarray(l, 'f4'), 0); return np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055)
def upstream(sock):
    """the picture node behind a socket"""
    todo = [l.from_node for l in sock.links]
    while todo:
        n = todo.pop(0)
        if n.type == 'TEX_IMAGE': return n.image
        todo += [l.from_node for i in n.inputs for l in i.links]
def merge(which, glow=(), scans=True, cell=512, own=()):
    """after strips() / kits(): plain colours -> one material 'flat' with a palette, the neon colours in `glow` -> 'glow_sign', small scans (px 512) -> one atlas 'scans_<which>'. own = names that stay"""
    grp = ('strip',) if which == 'strip' else ('kit', 'part'); O = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('grp') in grp]; used = {m.name: m for o in O for m in o.data.materials if m}; to = {}; keepn = re.compile(r'^(glass|screen|print|leaf|glow)'); bs = lambda m: m.node_tree.nodes['Principled BSDF']
    flat = [n for n, m in used.items() if not keepn.match(n) and n not in own and not upstream(bs(m).inputs['Base Color']) and not upstream(bs(m).inputs['Roughness'])]; gl = [n for n in used if n in glow]
    def cells(name, L, emit):
        k = 8; a = np.zeros((k * 8, k * 8, 4), 'f4'); r = np.zeros_like(a); a[..., 3] = r[..., 3] = 1
        for i, n in enumerate(sorted(L)):
            b = bs(used[n]); y, x = (i // k) * 8, (i % k) * 8; a[y:y + 8, x:x + 8, :3] = srgb(b.inputs['Base Color'].default_value[:3]); r[y:y + 8, x:x + 8, :3] = (1, b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value); to[n] = (name, (lambda u, i=i: np.tile([((i % k) + .5) / k, ((i // k) + .5) / k], (len(u), 1))))
        if name in MATS: del MATS[name]
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = bs(m); n = nt.nodes.new('ShaderNodeTexImage'); n.image = newimg(f'{name}_{which}', a); n.interpolation = 'Closest'; nt.links.new(n.outputs[0], b.inputs['Base Color']); m['tile'] = 1.
        if emit: nt.links.new(n.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit; m['px'] = [64, 0, 0]
        else: q = nt.nodes.new('ShaderNodeTexImage'); q.image = newimg(f'{name}_{which}_arm', r, True); q.interpolation = 'Closest'; c = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(q.outputs[0], c.inputs[0]); nt.links.new(c.outputs[1], b.inputs['Roughness']); nt.links.new(c.outputs[2], b.inputs['Metallic']); m['px'] = [64, 0, 64]
        new[name] = m
    new = {}
    if len(flat) > 1: cells('flat', flat, 0)
    if len(gl) > 1: cells('glow_sign', gl, 4.)
    if scans:
        S = {}
        for n, m in used.items():
            if not n.startswith('ph_') or n in to or m.get('px', [1024])[0] > 512 or not upstream(bs(m).inputs['Base Color']) or bs(m).inputs['Alpha'].links: continue
            bad = 0
            for o in O:
                me = o.data; idx = [i for i, x in enumerate(me.materials) if x and x.name == n]
                if not idx: continue
                l = me.uv_layers[0].data
                for p in me.polygons:
                    if p.material_index in idx: u = np.array([l[i].uv for i in p.loop_indices]); f = np.floor(u.mean(0)); bad += bool(((u - f) < -.02).any() or ((u - f) > 1.02).any())
            if bad > 20: print('MERGE keeps', n, bad, 'faces tile')
            else: S[n] = m
        if len(S) > 1:
            g = math.ceil(math.sqrt(len(S))); gy = math.ceil(len(S) / g); A = np.full((gy * cell, g * cell, 4), .5, 'f4'); Nn = np.zeros((gy * cell, g * cell, 4), 'f4'); Nn[...] = (.5, .5, 1, 1); A[..., 3] = 1; pad = 6
            def small(im):
                q = im.copy(); q.scale(cell - 2 * pad, cell - 2 * pad); a = px_of(q); bpy.data.images.remove(q); return np.pad(a, ((pad, pad), (pad, pad), (0, 0)), 'edge')
            for i, n in enumerate(sorted(S)):
                x, y = (i % g) * cell, (i // g) * cell; b = bs(S[n]); a = small(upstream(b.inputs['Base Color'])); a[..., 3] = 1; A[y:y + cell, x:x + cell] = a; q = upstream(b.inputs['Normal'])
                if q: q = small(q); q[..., 3] = 1; Nn[y:y + cell, x:x + cell] = q
                def f(u, x=x, y=y): c = np.floor(u.mean(0)); return (np.array([x, y]) + pad + np.clip(u - c, 0, 1) * (cell - 2 * pad)) / np.array([g * cell, gy * cell])
                to[n] = (f'scans_{which}', f)
            name = f'scans_{which}'; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = bs(m); n = nt.nodes.new('ShaderNodeTexImage'); n.image = newimg(name, A); nt.links.new(n.outputs[0], b.inputs['Base Color']); q = nt.nodes.new('ShaderNodeTexImage'); q.image = newimg(name + '_nor', Nn, True); k = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(q.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .6; m['tile'] = 1.; m['px'] = [max(g, gy) * cell, max(g, gy) * cell // 2, 0]; new[name] = m; print('ATLAS', name, g, 'x', gy, sorted(S))
    done = set()
    for o in O:
        me = o.data
        if me.name in done: continue
        done.add(me.name); names = [m.name if m else '' for m in me.materials]
        if not any(n in to for n in names): continue
        l = me.uv_layers[0].data; u = np.empty(len(l) * 2, 'f4'); l.foreach_get('uv', u); u = u.reshape(-1, 2); out = []; mi = []; idx = {}
        for p in me.polygons:
            n = names[p.material_index]; r = list(p.loop_indices); t = n
            if n in to: t, f = to[n]; u[r] = f(u[r])
            mi.append(idx.setdefault(t, len(idx)))
        ms = {n: m for n, m in zip(names, me.materials)}; l.foreach_set('uv', u.ravel()); me.materials.clear()
        for t in idx: me.materials.append(new.get(t) or ms[t])
        me.polygons.foreach_set('material_index', mi); me.update()
    left = sorted({m.name for o in O for m in o.data.materials if m}); print('MERGED', which, len(used), '->', len(left), left)
