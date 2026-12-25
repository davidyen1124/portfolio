"""Shared helpers for the worlds. ALL positions are the page's metres (x right, y up, z to the camera); V() turns them into Blender's (x, -z, y).
Start of a world script:  from kit import *   (blender/lib is on the path). See docs/3D-notes.md for the steps."""
import bpy, bmesh, math, os, re, sys, random, json, numpy as np
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); PH = f'{ROOT}/assets/ph'
WORLD = os.environ.get('WORLD', 'test'); BUILD = f'{ROOT}/blender/build/{WORLD}'; TEX = f'{BUILD}/tex'; os.makedirs(TEX, exist_ok=True)
def args(): return dict(s.split('=', 1) for s in sys.argv[sys.argv.index('--') + 1:] if '=' in s) if '--' in sys.argv else {}
def V(x, y=None, z=None):
    if y is None: x, y, z = x
    return Vector((x, -z, y))
def three(p): return [round(float(p[0]), 4), round(float(p[2]), 4), round(-float(p[1]), 4)]
def gpu(sc, spp=64, thr=.03, dn=True):
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'GPU'; c.samples = spp; c.use_adaptive_sampling = thr > 0; c.adaptive_threshold = max(thr, .001); c.use_denoising = dn; c.denoiser = 'OPENIMAGEDENOISE'
    c.caustics_reflective = c.caustics_refractive = False; c.max_bounces = 8; c.diffuse_bounces = 5; c.glossy_bounces = 3; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 6
# ---------------------------------------------------------------- materials
MATS = {}
def img(p, data=False):
    im = bpy.data.images.load(p, check_existing=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im
def surf(name, tile=1., rough=.7, nor=0., arm=False, metal=0., col=None, tex=None, alpha=False, emit=0., ecol=None, px=None):
    """material from build/<world>/tex/<tex>_{diff,nor,arm}.jpg (made by worlds/<id>_tex.py); tile = metres per repeat (used by the UV helpers; must divide 40 on a strip);
    col = plain colour instead of a texture; px = (colour, normal, roughness) pixels in the exported file (0 = leave that map out)"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; m['px'] = list(px or (1024, 512 if nor else 0, 512 if arm else 0)); nt = m.node_tree; b = nt.nodes['Principled BSDF']; m['tile'] = tile; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    t = tex or name; p = next((q for q in (f'{TEX}/{t}_diff.png', f'{TEX}/{t}_diff.jpg') if os.path.exists(q)), None) if col is None else None
    if p:
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img(p); nt.links.new(n.outputs[0], b.inputs['Base Color'])
        if alpha: nt.links.new(n.outputs[1], b.inputs['Alpha'])
    else: b.inputs['Base Color'].default_value = (*(col or (.5, .5, .5)), 1)
    if nor and os.path.exists(f'{TEX}/{t}_nor.jpg'):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img(f'{TEX}/{t}_nor.jpg', True); k = nt.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value = nor; nt.links.new(n.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs['Normal'])
    if arm and os.path.exists(f'{TEX}/{t}_arm.jpg'):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img(f'{TEX}/{t}_arm.jpg', True); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(n.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness'])
    if emit: b.inputs['Emission Color'].default_value = (*(ecol or (1, 1, 1)), 1); b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m
# ---------------------------------------------------------------- mesh collectors: everything static of one material lands in one mesh
class Geo:
    """faces in three.js metres, box-projected UVs in tiles"""
    def __init__(s): s.v, s.f, s.uv, s.m = [], [], [], []
    def poly(s, P, mat, uv=None, tile=None, n=None):
        P = [Vector(p) for p in P]; t = tile or MATS[mat]['tile']
        if n is not None:
            q = Vector()
            for i in range(len(P)): q += P[i].cross(P[(i + 1) % len(P)])
            if q.dot(Vector(n)) < 0: P = P[::-1]; uv = uv[::-1] if uv else None
        if uv is None:
            q = Vector()
            for i in range(len(P)): q += (P[i] - P[0]).cross(P[(i + 1) % len(P)] - P[0])
            a = max(range(3), key=lambda i: abs(q[i])); uv = [((p.z if a == 0 else p.x) / t, (-p.z if a == 1 else p.y) / t) for p in P]
        k = len(s.v); s.v += [V(p) for p in P]; s.f.append(list(range(k, k + len(P)))); s.uv.append(uv); s.m.append(mat)
    def box(s, c, d, mat, rot=(0, 0, 0), bevel=0., tile=None, along=None, skip=(), jit=0.):
        """centre c, size d; rot = degrees about x, y, z (three axes); along: the box's long axis (0,1,2) runs along the texture's u"""
        t = tile or MATS[mat]['tile']; R = Euler([math.radians(a) for a in rot], 'XYZ').to_matrix(); C = Vector(c); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector((v.co.x * d[0], v.co.y * d[1], v.co.z * d[2]))
        for f in [f for f in bm.faces if any(f.normal.dot(Vector(k)) > .9 for k in skip)]: bm.faces.remove(f)
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(d) * .45), segments=1, affect='EDGES')
        o = Vector((random.random(), random.random())) if jit or along is not None else Vector((0, 0)); w = [C.z, C.x, C.x]
        for f in bm.faces:
            n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); q = [v.co.copy() for v in f.verts]
            if along is None: uv = [(((p + C).z if a == 0 else (p + C).x) / t, (-(p + C).z if a == 1 else (p + C).y) / t) for p in q]
            else:
                e = [i for i in range(3) if i != along]; g = next((i for i in e if i != a), e[0]); uv = [(p[along] / t + o.x, p[g] / t + o.y + a * .31) for p in q]
            k = len(s.v); s.v += [V(R @ p + C) for p in q]; s.f.append(list(range(k, k + len(q)))); s.uv.append(uv); s.m.append(mat)
        bm.free()
    def cyl(s, a, b, r, mat, seg=12, r2=None, cap=True, tile=None, noise_=0.):
        a, b = Vector(a), Vector(b); d = (b - a); L = d.length; d.normalize(); u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u); t = tile or MATS[mat]['tile']; r2 = r if r2 is None else r2; o = random.random(); R = []
        for p, q in ((a, r), (b, r2)): R.append([p + (u * math.cos(k / seg * 2 * math.pi) + w * math.sin(k / seg * 2 * math.pi)) * q * (1 + noise_ * noise.noise(Vector((k * 1.7, o * 9, q)))) for k in range(seg)])
        for k in range(seg):
            j = (k + 1) % seg; c = 2 * math.pi * r / t; s.poly([R[0][k], R[0][j], R[1][j], R[1][k]], mat, [(o, k / seg * c), (o, (k + 1) / seg * c), (o + L / t, (k + 1) / seg * c), (o + L / t, k / seg * c)])
        if cap: s.poly(R[0][::-1], mat, [(.5 + .4 * math.cos(k), .5 + .4 * math.sin(k)) for k in range(seg)]); s.poly(R[1], mat, [(.5 + .4 * math.cos(k), .5 + .4 * math.sin(k)) for k in range(seg)])
    def done(s, name, only=None, smooth=35, origin=None, fix=False):
        idx = [i for i in range(len(s.f)) if only is None or s.m[i] in only]
        if not idx: return None
        me = bpy.data.meshes.new(name); mats = sorted({s.m[i] for i in idx}); vs, fs = [], []
        for i in idx: k = len(vs); vs += [s.v[j] for j in s.f[i]]; fs.append(range(k, k + len(s.f[i])))
        me.from_pydata([tuple(v) for v in vs], [], [tuple(f) for f in fs])
        for m in mats: me.materials.append(MATS[m])
        l = me.uv_layers.new(name='UVMap').data; k = 0
        for p, i in zip(me.polygons, idx):
            p.material_index = mats.index(s.m[i])
            for li, uv in zip(p.loop_indices, s.uv[i]): l[li].uv = uv
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); weld(o, smooth, fix)
        if origin is not None: O = V(origin); me.transform(Matrix.Translation(-O)); o.location = O
        return o
def weld(o, ang=35, fix=False, dist=1e-5):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    if fix: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(ang)
    bm.to_mesh(me); bm.free()
    return o
# ---------------------------------------------------------------- Poly Haven
def comps(bm):
    seen = set()
    for f in bm.faces:
        if f in seen: continue
        st, L = [f], []; seen.add(f)
        while st:
            g = st.pop(); L.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        yield L
def ph(a, name, key=None, node=None, tris=None, nosmall=False, ang=45, px=(512, 256, 256)):
    """import, flatten, weld, split: key(mn, mx, mat, node) -> part name / None to drop. Returns {part: object}; single part -> 'main'"""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/{a}/{a}.gltf'); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in old]; B = {}
    for o in new:
        if o.type != 'MESH' or o.name.startswith('Icosphere') or (node and not node(o.name.split('.')[0])): continue
        me = o.data.copy(); me.transform(o.matrix_world); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6 if max(o.dimensions) < .3 else 1e-5); bm.faces.index_update()
        lay = bm.faces.layers.int.new('part'); names = ['main']
        if key:
            for L in comps(bm):
                P = np.array([v.co for f in L for v in f.verts]); k = key(P.min(0), P.max(0), me.materials[L[0].material_index].name, o.name)
                k = k or '-'
                if k not in names: names.append(k)
                for f in L: f[lay] = names.index(k)
        for k in names:
            if k == '-' or not any(f[lay] == names.index(k) for f in bm.faces): continue
            b2 = bm.copy(); l2 = b2.faces.layers.int['part']; bmesh.ops.delete(b2, geom=[f for f in b2.faces if f[l2] != names.index(k)], context='FACES'); m2 = bpy.data.meshes.new(k); b2.to_mesh(m2); b2.free()
            for m in me.materials: m2.materials.append(m)
            if 'part' in m2.attributes: m2.attributes.remove(m2.attributes['part'])
            q = bpy.data.objects.new(f'{name}_{k}', m2); bpy.context.collection.objects.link(q); B.setdefault(k, []).append(q)
        bm.free()
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    out = {}; tot = sum(ntri(o) for L in B.values() for o in L)
    for k, L in B.items():
        o = join(L); o.name = name if k == 'main' else f'{name}__{k}'; tidy(o); out[k] = o
        if tris: decimate(o, tris[k] if isinstance(tris, dict) and k in tris else (tris if not isinstance(tris, dict) else 1e9) * ntri(o) / (tot if not isinstance(tris, dict) else 1))
        weld(o, ang)
        for m in o.data.materials:
            if not m.name.startswith('ph_'): m.name = 'ph_' + m.name.split('.')[0]
            m['px'] = list(px)
    return out
def tidy(o):
    """drop unused material slots, keep one UV layer called UVMap; reuse materials of the same name"""
    me = o.data; used = sorted({p.material_index for p in me.polygons}); mats = [me.materials[i] for i in used]; idx = [used.index(p.material_index) for p in me.polygons]; me.materials.clear()
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', idx)
    for u in [u.name for u in me.uv_layers][1:]: me.uv_layers.remove(me.uv_layers[u])
    if me.uv_layers: me.uv_layers[0].name = 'UVMap'
    for a in [a.name for a in me.color_attributes]: me.color_attributes.remove(me.color_attributes[a])
def ntri(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def decimate(o, n):
    t = ntri(o)
    if t <= n * 1.03: return o
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / t; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); return o
def sel(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
def join(L):
    L = [o for o in L if o]
    if len(L) > 1: sel(L); bpy.ops.object.join()
    return L[0]
def xf(o, m): o.data.transform(m); o.data.update(); return o
def scale(o, s, c=(0, 0, 0)): return xf(o, Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*((s,) * 3 if isinstance(s, (int, float)) else s), 1)) @ Matrix.Translation(-Vector(c)))
def shift(o, p): return xf(o, Matrix.Translation(V(p)))
def turn(o, ax, deg): return xf(o, Matrix.Rotation(math.radians(deg), 4, {'x': 'X', 'y': 'Z', 'z': 'Y'}[ax] if ax != 'z' else Vector((0, -1, 0))))
def bb(L):
    L = L if isinstance(L, (list, tuple)) else [L]; P = np.array([o.matrix_world @ Vector(c) if False else Vector(c) for o in L for c in o.bound_box]); return P.min(0), P.max(0)
def base(L):
    """origin to the middle of the footprint"""
    L = L if isinstance(L, (list, tuple)) else [L]; a, b = bb(L); T = Matrix.Translation(-Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2])))
    for o in L: xf(o, T)
def put(o, name, pos, ry=0, rx=0, rz=0, parent=None):
    o.name = name; o.data.name = name; o.matrix_basis = Matrix.Translation(V(pos)) @ Matrix.Rotation(math.radians(ry), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(-rz), 4, 'Y'); o['grp'] = 'mover'
    if parent: o.parent = parent; o['grp'] = 'part'
    return o
def child(o, name, parent, pivot=(0, 0, 0)):
    """o's mesh is in the parent's frame; move its origin to pivot (three coords, parent frame)"""
    P = V(pivot); xf(o, Matrix.Translation(-P)); o.name = name; o.data.name = name; o.parent = parent; o.matrix_basis = Matrix.Translation(P); o['grp'] = 'part'; return o
def empty(name, pos, parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.empty_display_size = .02; e.parent = parent; e.matrix_basis = Matrix.Translation(V(pos)); e['grp'] = 'empty'; return e
def planar(o, mat=None):
    """0-1 UVs over the flat front of o (seen from +z); with mat: only that material's faces, measured over those faces"""
    me = o.data; l = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); k = None if mat is None else [m.name for m in me.materials].index(mat); F = [p for p in me.polygons if k is None or p.material_index == k]
    P = np.array([me.vertices[v].co for p in F for v in p.vertices]); a, b = P.min(0), P.max(0)
    for p in F:
        for li in p.loop_indices: c = me.vertices[me.loops[li].vertex_index].co; l.data[li].uv = ((c.x - a[0]) / (b[0] - a[0]), (c.z - a[2]) / (b[2] - a[2]))
    return o
# ---------------------------------------------------------------- more shapes for Geo
def _lathe(s, c, prof, mat, seg=20, rot=(0, 0, 0), tile=None, arc=360., sx=1., sz=1.):
    """turned shape: prof = [(radius, y), …] from the bottom up, axis = y through c; the outside is on the right when walking up"""
    t = tile or MATS[mat]['tile']; R = Euler([math.radians(a) for a in rot], 'XYZ').to_matrix(); C = Vector(c); n = seg if arc >= 360 else seg + 1; ring = []; L = 0.; prev = None
    for r, y in prof:
        if prev: L += math.dist(prev, (r, y))
        prev = (r, y); ring.append(([R @ Vector((math.cos(math.radians(arc) * k / seg) * r * sx, y, -math.sin(math.radians(arc) * k / seg) * r * sz)) + C for k in range(n)], L))
    rm = max(r for r, _ in prof); U = round(2 * math.pi * rm / t) or 1; U = U * arc / 360
    for (A, la), (B, lb), (ra, _), (rb, _) in zip(ring, ring[1:], prof, prof[1:]):
        for k in range(seg):
            j = (k + 1) % n; P = [A[k], A[j], B[j], B[k]]; uv = [(k / seg * U, la / t), ((k + 1) / seg * U, la / t), ((k + 1) / seg * U, lb / t), (k / seg * U, lb / t)]
            if ra < 1e-5: P, uv = [P[0], P[2], P[3]], [uv[0], uv[2], uv[3]]
            elif rb < 1e-5: P, uv = P[:3], uv[:3]
            s.poly(P, mat, uv)
def _tube(s, pts, r, mat, seg=8, tile=None, cap=True, r2=None):
    """a pipe, rope or cable through pts (page metres); r2 = radius at the end"""
    P = [Vector(p) for p in pts]; t = tile or MATS[mat]['tile']; n = len(P); up = None; ring = []; L = 0.; r2 = r if r2 is None else r2
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); up = (d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0)))).normalized() if up is None else (up - d * up.dot(d)).normalized(); w = d.cross(up)
        if i: L += (p - P[i - 1]).length
        q = r + (r2 - r) * i / (n - 1); ring.append(([p + (up * math.cos(k / seg * 2 * math.pi) + w * math.sin(k / seg * 2 * math.pi)) * q for k in range(seg)], L))
    c = 2 * math.pi * r / t
    for (A, la), (B, lb) in zip(ring, ring[1:]):
        for k in range(seg): j = (k + 1) % seg; s.poly([A[k], A[j], B[j], B[k]], mat, [(la / t, k / seg * c), (la / t, (k + 1) / seg * c), (lb / t, (k + 1) / seg * c), (lb / t, k / seg * c)])
    if cap: s.poly(ring[0][0][::-1], mat); s.poly(ring[-1][0], mat)
def _rbox(s, c, d, mat, r=.05, seg=3, rot=(0, 0, 0), tile=None, puff=0.):
    """box with round edges (radius r); puff = the faces swell by that much (cushions)"""
    t = tile or MATS[mat]['tile']; R = Euler([math.radians(a) for a in rot], 'XYZ').to_matrix(); C = Vector(c); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); r = min(r, min(d) * .499)
    for v in bm.verts: v.co = Vector((v.co.x * d[0], v.co.y * d[1], v.co.z * d[2]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, affect='EDGES', profile=.5)
    if puff:
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .3 * max(d)], cuts=5, use_grid_fill=True)
        for v in bm.verts:
            u = [abs(v.co[i]) / (d[i] / 2) for i in range(3)]; k = (1 - min(1, u[0]) ** 3) * (1 - min(1, u[1]) ** 3) if u[2] > .95 else (1 - min(1, u[1]) ** 3) * (1 - min(1, u[2]) ** 3) if u[0] > .95 else (1 - min(1, u[0]) ** 3) * (1 - min(1, u[2]) ** 3) if u[1] > .95 else 0; a = max(range(3), key=lambda i: u[i]); v.co[a] += math.copysign(puff * k, v.co[a])
    o = Vector((random.random(), random.random()))
    for f in bm.faces:
        n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); q = [v.co.copy() for v in f.verts]; uv = [(((p.z if a == 0 else p.x) / t + o.x), ((-p.z if a == 1 else p.y) / t + o.y)) for p in q]
        k = len(s.v); s.v += [V(R @ p + C) for p in q]; s.f.append(list(range(k, k + len(q)))); s.uv.append(uv); s.m.append(mat)
    bm.free()
def _ground(s, x0, x1, z0, z1, mat, fy=0., nx=40, nz=8, tile=None, rot=False):
    """a piece of ground as a grid; fy = height, or a function (x, z) -> height"""
    t = tile or MATS[mat]['tile']; f = fy if callable(fy) else (lambda x, z: fy); X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; Z = [z0 + (z1 - z0) * i / nz for i in range(nz + 1)]; uv = (lambda x, z: (z / t, x / t)) if rot else (lambda x, z: (x / t, -z / t))
    for i in range(nx):
        for j in range(nz): q = [(X[i], Z[j + 1]), (X[i + 1], Z[j + 1]), (X[i + 1], Z[j]), (X[i], Z[j])]; s.poly([(x, f(x, z), z) for x, z in q], mat, [uv(x, z) for x, z in q], n=(0, 1, 0))
def _prism(s, outline, z0, z1, mat, tile=None, back=False, side=None):
    """a flat outline [(x, y), …] (counter-clockwise from the front) pushed from z0 (back) to z1 (front)"""
    from mathutils.geometry import tessellate_polygon
    P = [Vector((x, y, 0)) for x, y in outline]; t = tile or MATS[mat]['tile']
    for T in tessellate_polygon([P]):
        s.poly([(P[i].x, P[i].y, z1) for i in T], mat, tile=t, n=(0, 0, 1))
        if back: s.poly([(P[i].x, P[i].y, z0) for i in T], mat, tile=t, n=(0, 0, -1))
    n = len(P); L = 0
    for i in range(n): a, b = P[i], P[(i + 1) % n]; l = (b - a).length; m = side or mat; tt = tile or MATS[m]['tile']; s.poly([(a.x, a.y, z1), (a.x, a.y, z0), (b.x, b.y, z0), (b.x, b.y, z1)], m, [(L / tt, z1 / tt), (L / tt, z0 / tt), ((L + l) / tt, z0 / tt), ((L + l) / tt, z1 / tt)]); L += l
Geo.lathe, Geo.tube, Geo.rbox, Geo.ground, Geo.prism = _lathe, _tube, _rbox, _ground, _prism
def fromobj(s, o, mat=None, M=None):
    """copy an object's faces (Blender mesh) into a Geo, optionally another material"""
    me = o.data; uv = me.uv_layers.get('UVMap'); M = M or Matrix.Identity(4)
    for p in me.polygons: k = len(s.v); s.v += [M @ me.vertices[v].co for v in p.vertices]; s.f.append(list(range(k, k + len(p.vertices)))); s.uv.append([tuple(uv.data[li].uv) for li in p.loop_indices] if uv else [(0, 0)] * len(p.vertices)); m = mat or me.materials[p.material_index].name; s.m.append(m); MATS.setdefault(m, me.materials[p.material_index])
Geo.add = fromobj
def soft(o, k=.8, lv=1):
    """round everything a little: bevel by angle"""
    m = o.modifiers.new('b', 'BEVEL'); m.width = k; m.segments = lv; m.limit_method = 'ANGLE'; apply(o); return o
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); return o
# ---------------------------------------------------------------- a world's bookkeeping
KIT = {}; META = dict(kit={}, points={}, mid=[]); SPACE = 60.; KY = 400.
def strip(o, which, dens=1.):
    """o belongs to strip 'a' or 'b' (modelled at x 0…40 of its own); dens = lightmap texels per metre, relative"""
    if o is None: return None
    o['grp'] = 'strip'; o['strip'] = which; o['dens'] = dens; o.location.x += 40. * (which == 'b'); return o
def kit(name, o, top=None, points=None, hang=None, dens=1., lamps=()):
    """o (its mesh around its own origin) becomes the kit piece <name>. hang = metres of air under it (None: it stands on the ground patch).
    lamps = [(pos, watt, colour, radius), …] warm lights that belong to it. Parts: child(obj, name, parent, pivot)."""
    k = len(KIT); KIT[name] = o; o.name = name; o.data.name = name; assert o.name == name, f'another object is already called {name}'; o['grp'] = 'kit'; o['dens'] = dens; o['hang'] = -1. if hang is None else float(hang); o.location = (SPACE * (k % 12) - 330, KY + 90 * (k // 12), 0)
    META['kit'][name] = dict(top=top, points=points or {})
    for i, (p, w, c, r) in enumerate(lamps): l = bpy.data.lights.new(f'L_{name}{i}', 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = r; q = bpy.data.objects.new(l.name, l); bpy.context.scene.collection.objects.link(q); q.parent = o; q.location = V(p); q['grp'] = 'lamp'; q.visible_glossy = False
    return o
def lamp(p, w, c=(1, .7, .42), r=.06, name='L_strip'):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = r; q = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(q); q.location = V(p); q['grp'] = 'lamp'; q.visible_glossy = False; return q
# ---------------------------------------------------------------- plants and other heavy scans: linked, never edited, drawn into plates
def plants(a, pick=None, res='1k'):
    """meshes of a .blend from Poly Haven (node Tools/ph.mjs blend 1k <id>), linked: {name: object}"""
    f = f'{PH}/{a}/blend/{a}.blend'
    with bpy.data.libraries.load(f, link=True) as (src, dst): dst.objects = [n for n in src.objects if not pick or re.search(pick, n)]
    return {o.name: o for o in dst.objects if o and o.type == 'MESH'}
def steady(m, v=.2):
    """Poly Haven leaves shift their colour by a random number per object (Object Info): a plate needs a chosen one: 0 sunny … 1 dark"""
    has = lambda t: any((n.type == 'OBJECT_INFO' and n.outputs['Random'].links) or (n.type == 'GROUP' and n.node_tree and has(n.node_tree)) for n in t.nodes)
    if not m or not m.node_tree or not has(m.node_tree): return m
    n = f'{m.name}_s{v}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    def fix(nt):
        for i in list(nt.nodes):
            if i.type == 'GROUP' and i.node_tree and has(i.node_tree): i.node_tree = i.node_tree.copy(); fix(i.node_tree)
            elif i.type == 'OBJECT_INFO' and i.outputs['Random'].links:
                k = nt.nodes.new('ShaderNodeValue'); k.outputs[0].default_value = v
                for t in [l.to_socket for l in i.outputs['Random'].links]: nt.links.new(k.outputs[0], t)
    q = m.copy(); q.name = n; fix(q.node_tree); return q
def heavy(src, pos=(0, 0, 0), ry=0., s=1., grp='cast', rx=0., rz=0., mats=None, shade=.2):
    """an instance of a heavy mesh. grp 'cast': in the strips' light and shadow (previews show it, the export shows its plate instead)"""
    me = src.data
    if grp == 'src': mats = [steady(m, shade) for m in (mats or me.materials)]
    if mats:          # one local copy per set of materials, shared by all its instances
        n = f"{me.name}|{'|'.join(m.name if m else '-' for m in mats)}"; me = next((q for q in bpy.data.meshes if q.get('key') == n), None)
        if me is None:
            me = src.data.copy(); me['key'] = n
            for i, m in enumerate(mats):
                if m: me.materials[i] = m
    o = bpy.data.objects.new('hv_' + src.name, me); bpy.context.scene.collection.objects.link(o); S = s if isinstance(s, (tuple, list)) else (s, s, s)
    o.matrix_basis = Matrix.Translation(V(pos)) @ Matrix.Rotation(math.radians(ry), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(-rz), 4, 'Y') @ Matrix.Diagonal((S[0], S[2], S[1], 1)); o['grp'] = grp
    return o
def tight(objs):
    """exact bounds (page axes) of objects, from their points"""
    A, B = [], []
    for o in objs: v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); A.append(v.min(0)); B.append(v.max(0))
    return [float(x) for x in np.min(A, 0)], [float(x) for x in np.max(B, 0)]
def brighter(m, gain=1.5, sat=1., tint=(1, 1, 1)):
    """a local copy of a (linked) material whose colour picture is brighter: for heavy(..., mats=[…]) (leaf scans are photographed dark)"""
    n = f'{m.name}_b{gain}_{sat}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    q = m.copy(); q.name = n; nt = q.node_tree
    for t in [t for t in nt.nodes if t.type == 'TEX_IMAGE' and t.image and t.image.colorspace_settings.name != 'Non-Color']:
        L = [l.to_socket for l in t.outputs[0].links]; h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; v.inputs[1].default_value = [gain * c for c in tint]; nt.links.new(t.outputs[0], h.inputs['Color']); nt.links.new(h.outputs[0], v.inputs[0])
        for s_ in L: nt.links.new(v.outputs[0], s_)
    return q
class Plates:
    """An atlas of cut-out pictures of heavy things (trees, hedges, flower beds, grass edges), rendered in the world's light, seen the way the game's camera sees them.
    P = Plates('leaf_trees', 2048, 1024); P.add('oak', objs, ppm=150, slices=3) - objs stand around the origin, made with heavy(..., grp='src')
    P.put(G, 'oak', (x, y, z)) puts its cards into a Geo (cards only: G.done → strip(o, 'a') with o['cards'] = 1 is done by P.finish)"""
    ALL = {}
    def __init__(s, name, w=1024, h=1024, light=None):
        s.name, s.w, s.h, s.items = name, w, h, {}; s.rects = []; Plates.ALL[name] = s; m = surf(name, 1., .9, col=None, tex=name, alpha=True, px=(max(w, h), 0, 0)); m['plate'] = 1; s.geo = {}
    def add(s, key, objs, ppm=128, slices=1, tilt=6., pad=.03, at=None, y0=None, box=None, lamps=()):
        """at: where the card stands (z), default: the front of the thing (1 slice) or the middle of each slice; box = (x0, x1, y0, y1) cuts the picture"""
        bpy.context.view_layer.update(); a, b = tight(objs); t = math.tan(math.radians(tilt)); X0, X1 = a[0] - pad, b[0] + pad; out = []
        for i in range(slices):
            z1 = b[2] - (b[2] - a[2]) * i / slices; z0 = b[2] - (b[2] - a[2]) * (i + 1) / slices; zc = at if at is not None else (z1 if slices == 1 else (z0 + z1) / 2)
            lo = (a[1] if y0 is None else y0) - (0 if slices == 1 else pad); hi = b[1] + max(0, (zc - a[2]) * t if slices == 1 else (z1 - z0) / 2 * t) + pad
            bx = box or (X0, X1, lo, hi); w, h = math.ceil((bx[1] - bx[0]) * ppm), math.ceil((bx[3] - bx[2]) * ppm)
            R_ = s.rects; xs = sorted({2} | {q[0] + q[2] + 4 for q in R_}); ys = sorted({2} | {q[1] + q[3] + 4 for q in R_}); at_ = next(((x, y) for y in ys for x in xs if x + w + 2 <= s.w and y + h + 2 <= s.h and all(x >= q[0] + q[2] + 4 or q[0] >= x + w + 4 or y >= q[1] + q[3] + 4 or q[1] >= y + h + 4 for q in R_)), None)
            if not at_: raise RuntimeError(f'plates {s.name}: no room for {key} {w}x{h}')
            s.x, s.y = at_; R_.append([s.x, s.y, w, h])
            out.append(dict(rect=[s.x, s.y, w, h], box=list(bx), z=[z0, z1], zc=zc, tilt=tilt, all=[a[2], b[2]]))
        s.items[key] = dict(cards=out, objs=[o.name for o in objs], lamps=[]);
        for a in lamps: q = lamp(*a, name='L_plate'); q['grp'] = 'src'; s.items[key]['lamps'].append(q.name)      # (pos, watt, colour, radius): a lantern beside it
        print('PLATE', s.name, key, [c['rect'] for c in out], flush=True)
        for o in objs: o['grp'] = 'src'; o['plate'] = f'{s.name}/{key}'
        return s
    def put(s, which, key, pos, k=1., flip=False, ky=None, lean=0.):
        g = s.geo.setdefault(which, Geo()); ky = ky or k
        for c in s.items[key]['cards']:
            x, y, w, h = c['rect']; b = c['box']; z = pos[2] + c['zc'] * k; q = [(b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3])]; u0, u1, v0, v1 = x / s.w, (x + w) / s.w, 1 - (y + h) / s.h, 1 - y / s.h; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            if flip: uv = [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]; q = [(-b[1], b[2]), (-b[0], b[2]), (-b[0], b[3]), (-b[1], b[3])]
            g.poly([(pos[0] + a * k, pos[1] + e * ky, z - lean * e * ky) for a, e in q], s.name, uv)
    def finish(s):
        for w, g in s.geo.items():
            o = g.done(f'cards_{s.name}_{w}', smooth=180)
            if o and w in ('a', 'b'): strip(o, w); o['cards'] = 1; o['grp'] = 'cards'
            elif o and w[0] == '@': child(o, w[1:] + '_leaf', KIT[w[1:]]); o['cards'] = 1; o.data.materials[0]['plate'] = 1      # put('@ledge', …): leaves of a kit piece
            elif o: kit(w, o); o['cards'] = 1; o['hang'] = 0.
    def meta(s): return dict(w=s.w, h=s.h, items=s.items)
