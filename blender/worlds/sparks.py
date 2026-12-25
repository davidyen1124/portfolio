"""Winter Break: a snow slope on a bright cold morning.  Everything in the page's metres (level; the page tilts it)."""
from kit import *
import numpy as np
from green import *
from yahoo import merge, at, beam, smooth, patch
LIGHT = dict(key=(.62, .42, .66), k=1.75, col=(1, .94, .84), angle=.55, hdri='kloofendal_48d_partly_cloudy_puresky', res='8k', rot=-70, sky=.36, sky_col=(.98, 1., 1.05), clamp=5, back=(.85, 1.6), mid_range=1.8, patch=(.72, .75, .80), plate_ground=(.7, .74, .8), fog=dict(color=[.62, .74, .90], near=40, far=190))
R = random.Random; TAU = math.tau
def n3(*p): return noise.noise(Vector((*p, .5)[:3]))
def ring(x, y, f=1., r=80 / TAU): a = x / r; return (math.cos(a) * r * f, math.sin(a) * r * f, y * f)
def mats():
    S = surf; S('snow', 4, .75, .5); S('snow_wind', 5, .75, .5); S('snow_track', 4, .75, px=(1024, 0, 0)); S('ice', 5, .12, px=(1024, 0, 0)); S('rock', 4, .9); S('wood', 1.4, .85, px=(512, 0, 0)); S('bark', 1.5, .95, px=(512, 0, 0)); S('rope', 1, .95, col=(.32, .25, .17)); S('iron', 1, .45, col=(.05, .05, .055))
    for n, c in dict(f_blue=(.03, .14, .42), f_white=(.74, .73, .70), f_red=(.50, .035, .03), f_green=(.03, .24, .09), f_yellow=(.74, .46, .04)).items(): S(n, 1, .9, col=c)
# ---------------------------------------------------------------- snow on things
def snowcap(o, name, up=.55, th=.07, tex='snow', n=3):
    """snow lies on every face of a scan that looks up: a lifted, softened copy of those faces"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < up], context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bm.normal_update()
    for L in list(comps(bm)):
        if len(L) < 6: bmesh.ops.delete(bm, geom=[f for f in L if f.is_valid], context='FACES')
    bm.verts.ensure_lookup_table(); B = {v for e in bm.edges if e.is_boundary for v in e.verts}; bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v not in B], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    dist = {v: 0 for v in B}; fr = list(B)
    while fr:
        nx = []
        for v in fr:
            for e in v.link_edges:
                q = e.other_vert(v)
                if q not in dist: dist[q] = dist[v] + 1; nx.append(q)
        fr = nx
    for v in bm.verts: k = min(1, dist.get(v, 0) / n); v.co.z += th * (k ** .5 if k else -.25) * (1 + .4 * noise.noise(v.co * 2))
    me2 = bpy.data.meshes.new(name); bm.to_mesh(me2); bm.free(); [me2.uv_layers.remove(u) for u in list(me2.uv_layers)]; l = me2.uv_layers.new(name='UVMap').data; me2.materials.clear(); me2.materials.append(MATS[tex]); t = MATS[tex]['tile']
    for p in me2.polygons:
        p.material_index = 0; p.use_smooth = True
        for li in p.loop_indices: c = me2.vertices[me2.loops[li].vertex_index].co; l[li].uv = (c.x / t, c.y / t)
    q = bpy.data.objects.new(name, me2); bpy.context.scene.collection.objects.link(q); return join([o, q])
def retint(o, tex):
    for m in o.data.materials: im = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name != 'Non-Color'); im.image = img(f'{TEX}/{tex}_diff.jpg')
BO = dict(namaqualand_boulder_03='bould3', namaqualand_boulder_04='bould4', boulder_01='bould1', namaqualand_boulder_02='bould2')
def stone(a, name, w, tris, px=(1024, 0, 0), ry=0, th=.07, sy=1.):
    o = ph(a, name, tris=tris, px=px)['main']; retint(o, BO[a]); q = tight([o]); s = w / max(q[1][0] - q[0][0], q[1][2] - q[0][2]); scale(o, (s, s, s * sy)); turn(o, 'y', ry); base(o); return snowcap(o, name, th=th)
def snowy(m, gain=1.4, amount=.55):
    """leaf material with snow on what looks up"""
    n = f'{m.name}_snow'
    if n in bpy.data.materials: return bpy.data.materials[n]
    q = brighter(m, gain, .8, (.85, 1, .9)).copy(); q.name = n; nt = q.node_tree; b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    if not b: return q
    c = b.inputs['Base Color']; g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], (tn := nt.nodes.new('ShaderNodeTexNoise')).inputs['Vector']); tn.inputs['Scale'].default_value = 2.2; tn.inputs['Detail'].default_value = 6; nt.links.new(g.outputs['Normal'], s.inputs[0]); ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(s.outputs[2], ab.inputs[0]); ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(ab.outputs[0], ad.inputs[0]); nt.links.new(tn.outputs[0], ad.inputs[1]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 1.32 - amount; mr.inputs['From Max'].default_value = 1.62 - amount; nt.links.new(ad.outputs[0], mr.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(mr.outputs[0], mx.inputs['Factor'])
    col = [i for i in mx.inputs if i.type == 'RGBA']; col[1].default_value = (.86, .89, .94, 1)
    if c.links: nt.links.new(c.links[0].from_socket, col[0])
    else: col[0].default_value = c.default_value
    nt.links.new([o for o in mx.outputs if o.type == 'RGBA'][0], c); return q
def firs(): f = plants('fir_tree_01', r'01_[abc]_LOD1$'); print('FIR', {n: (len(o.data.polygons), [round(v, 1) for v in o.dimensions]) for n, o in f.items()}); return [o for n, o in sorted(f.items()) if 'LOD1' in n and o.dimensions.z > 5]
def plates():
    mats(); L = firs(); P = Plates('leaf_firs', 2048, 2048); H = 9.
    def full(o, h, bare, ry, amount=.5):          # a young, dense fir: the same tree twice, turned; its bare foot stays under the snow
        H_ = h / (1 - bare); return [heavy(q, (0, -H_ * bare, 0), ry + a, H_ * f / q.dimensions.z, 'src', mats=[snowy(m, 1.5, amount) for m in q.data.materials]) for q, a, f in ((o, 0, 1.), (o, 118, .97), (L[1], 236, .93))]
    for i, (o, h, bare, ry, ppm) in enumerate(((L[0], 9.2, .27, 20, 108), (L[1], 8., .27, 140, 108), (L[0], 6.6, .3, 260, 104))): P.add(f'fir{i}', full(o, h, bare, ry), ppm=ppm, slices=2, y0=0, tilt=0)
    P.add('firkit', full(L[0], 5., .3, 80), ppm=122, slices=2, y0=0, tilt=0); sh = plants('searsia_lucida', 'LOD[12]') or plants('searsia_lucida', '.'); print('TWIG', {n: (len(o.data.polygons), [round(v, 1) for v in o.dimensions]) for n, o in sh.items()}); s = max(sh.values(), key=lambda o: o.dimensions.z); P.add('twig', [heavy(s, (0, -.05, 0), 0, 1.1 / max(s.dimensions), 'src', mats=[snowy(m, 1.2, .62) for m in s.data.materials])], ppm=170); globals().update(FP=P)
def pl(w, k, x, y, z, s=1., flip=False):
    FP.put(w, k, (x, y, z), s, flip)
    for n in FP.items[k]['objs']: o = bpy.data.objects[n]; q = o.copy(); bpy.context.scene.collection.objects.link(q); q['grp'] = 'cast'; q.matrix_basis = Matrix.Translation(V(x + 40 * (w == 'b'), y, z)) @ Matrix.Scale(s, 4) @ o.matrix_basis
def opn(x): return smooth(46, 53, x) * (1 - smooth(68, 76, x))
def fy(x, z):
    """level in the lane; banks behind (higher in A), a hollow for the frozen stream in B, soft drifts in front"""
    e = max(0, -z - 1.7); f = max(0, z - 1.7); b = opn(x % 80); h = (1 - b) * (.9 * (1 - math.exp(-e / 3.2)) + .10 * e) * (1 + .45 * n3(*ring(x, z * .4, .22))) + b * (-.42 * math.exp(-((z + 6.4 + .8 * math.sin(x * .55)) / 1.5) ** 2) + .05 * max(0, -z - 8.5) + .25 * n3(*ring(x, z * .5, .3)) * min(1, e)); return h + .16 * n3(*ring(x, z * .8 + 5, .55)) * min(1, (e + f) * .8) - .07 * f + .014 * n3(*ring(x, z * 2, 1.4))
def bunting(G, a, b, sag, r, n=None):
    P = [Vector(a).lerp(Vector(b), i / 14) - Vector((0, sag * 4 * (i / 14) * (1 - i / 14), 0)) for i in range(15)]; G.tube(P, .014, 'rope', 5); L = (Vector(b) - Vector(a)).length; n = n or int(L / .52); C = ('f_blue', 'f_white', 'f_red', 'f_green', 'f_yellow')
    for i in range(n):
        t = (i + .5) / n * 14; k = int(t); p = P[k].lerp(P[min(14, k + 1)], t - k); q = P[k].lerp(P[min(14, k + 1)], t - k + .42 * n / n * 14 / L / 1.); d = (P[min(14, k + 1)] - P[k]).normalized() * .4; w = r.uniform(-.12, .2); h = r.uniform(.40, .46); c = C[i % 5]; K = 4
        def f(u, v): return p + d * (u - .5) + Vector((w * v * v * .5, -h * v, w * v + .05 * math.sin(u * 7 + v * 3 + i) * v))
        for iu in range(3):
            for iv in range(K): q = [f(iu / 3, (iv + 1) / K), f((iu + 1) / 3, (iv + 1) / K), f((iu + 1) / 3, iv / K), f(iu / 3, iv / K)]; G.poly(q, c, n=(0, 0, 1))
def post(G, x, z, y, h, r):
    a = r.uniform(-.06, .06); beam(G, (x, y - .3, z), (x + a, y + h, z + r.uniform(-.05, .05)), .16, None, 'wood', .02); G.lathe((x + a, y + h - .01, z), [(.13, 0), (.14, .03), (.11, .09), (.05, .13), (0, .14)], 'snow', 9)
def strips():
    st = [stone('namaqualand_boulder_03', 'st3', 2.4, 1500, (512, 0, 0)), stone('namaqualand_boulder_04', 'st4', 2.2, 1500, (512, 0, 0)), stone('boulder_01', 'st1', 1.6, 1500, (512, 0, 0)), stone('namaqualand_boulder_02', 'st2', 2.6, 2200, (512, 0, 0))]
    def rk(w, i, x, z, s, ry, sink=.2):
        o = st[i].copy(); o.data = st[i].data.copy(); bpy.context.scene.collection.objects.link(o); o.data.transform(Matrix.Scale(s, 4)); put(o, f'rk_{w}{x}', (x, fy(x + 40 * (w == 'b'), z) - sink * s, z), ry); strip(o, w, .55)
    for w in 'ab':
        X0 = 40 * (w == 'b'); g, G, r = Geo(), Geo(), R(4 + (w == 'b')); f = lambda x, z: fy(x + X0, z); g.ground(0, 40, 8, 1.6, 'snow_wind', f, 80, 8); g.ground(0, 40, 1.6, -1.8, 'snow_track', f, 80, 4); g.ground(0, 40, -1.8, -16, 'snow', f, 80, 22)
        if w == 'b':      # the frozen stream, with a snowy lip
            Z = lambda x: -6.4 - .8 * math.sin((x + 40) * .55); X = [8 + 21 * i / 42 for i in range(43)]; k = lambda x: .95 * math.sin(math.pi * (x - 8) / 21) ** .45 if 8 < x < 29 else 0
            for a, b in zip(X, X[1:]): q = [(a, -.235, Z(a) + k(a)), (b, -.235, Z(b) + k(b)), (b, -.235, Z(b) - k(b)), (a, -.235, Z(a) - k(a))]; G.poly([Vector(p) for p in q if True], 'ice', [(p[0] / 5, -p[2] / 5) for p in q], n=(0, 1, 0))
        for i, x, z, s, ry in (((0, 6.6, -4.4, .8, 20), (1, 12.9, -5.2, 1., 80), (2, 19.2, -3.9, .7, 0), (3, 25.6, -6.2, 1.25, 10), (0, 34.6, -5., 1.1, 200), (2, 28.8, 4.2, .5, 90), (1, 9.4, 4.4, .45, 10), (2, 37.8, -4., .6, 140)) if w == 'a' else ((3, 9.2, -8.6, 1.5, -10), (0, 14.8, -9.4, 1.7, 160), (1, 21.4, -8.7, 1.9, 30), (2, 25.4, -4.4, .8, 40), (2, 12.4, -4.4, .6, 210), (1, 30.4, -6.1, 1.2, 100), (0, 36.2, -4.7, .8, 60), (2, 18.4, 4.3, .55, 0))): rk(w, i, x, z, s, ry)
        for k, x, z, s, fl in ((('fir0', 3.4, -6.6, 1., 0), ('fir1', 9.8, -8.2, 1.05, 1), ('fir2', 15.9, -6.4, .95, 0), ('fir0', 21.6, -9.2, .8, 1), ('fir1', 24.8, -10.5, .36, 0), ('fir2', 31., -9.4, .45, 1), ('fir2', 33.6, -9., 1.05, 1), ('fir0', 38.1, -7.8, .92, 0), ('fir2', 6.4, -12.2, 1.2, 1), ('fir1', 18.8, -13, 1.2, 0), ('fir0', 27.6, -13.4, .5, 0), ('fir1', 36., -13.2, 1.2, 1)) if w == 'a' else (('fir1', 3.2, -7.4, 1., 1), ('fir2', 6.6, -11.4, 1.1, 0), ('fir0', 32.6, -9.6, 1.05, 1), ('fir2', 38., -7.2, .95, 0), ('fir1', 35.2, -13.4, 1.15, 0), ('fir0', 12.4, -14.4, .5, 0), ('fir2', 25.6, -14.6, .62, 1), ('fir1', 21.2, -14.8, .34, 0))): pl(w, k, x, f(x, z) - .12, z, s, bool(fl))
        for x, z, s in (((8.3, -3.3, 1.), (17.4, -3.2, .8), (31.4, -3.6, 1.1), (23.6, 3.6, .8)) if w == 'a' else ((6., -3.4, 1.), (16.7, -4.7, .9), (28.2, -3.9, 1.), (33.6, -3.3, .8), (10.2, 3.8, .8))): pl(w, 'twig', x, f(x, z) - .05, z, s, r.random() < .5)
        # fence posts with rope; bunting between tall poles
        xs = [1.2 + i * 2.75 for i in range(15)] if w == 'a' else [1.2 + i * 2.75 for i in range(4)] + [31.45 + i * 2.75 for i in range(4)]; T = []
        for x in xs: h = r.uniform(.85, 1.05); post(G, x, -2.75, f(x, -2.75), h, r); T.append(Vector((x, f(x, -2.75) + h - .16, -2.66)))
        for a, b in zip(T, T[1:]):
            if b.x - a.x < 3: G.tube([a.lerp(b, i / 6) - Vector((0, .30 * 4 * (i / 6) * (1 - i / 6), 0)) for i in range(7)], .022, 'rope', 5)
        Q = ((11.4, 24.), (24., 35.6)) if w == 'a' else ((11.2, 21.), (21., 30.4))
        for x in sorted({v for q in Q for v in q}): beam(G, (x, f(x, -3.6) - .4, -3.6), (x + .05, 5.6, -3.6), .13, None, 'wood', .02); G.lathe((x + .05, 5.59, -3.6), [(.1, 0), (.11, .03), (.05, .1), (0, .11)], 'snow', 8)
        for a, b in Q: bunting(G, (a + .05, 5.45, -3.55), (b + .05, 5.45, -3.55), .62, r)
        o = strip(g.done(f'ground_{w}', smooth=80), w, 1.); o['ground'] = 1; strip(G.done(f'things_{w}'), w, .8)
    [bpy.data.objects.remove(o) for o in st]
def peaks(name, at_, s=(1, 1, 1), step=1, haze=None, gain=1.):
    """the eroded mountains of sparks_peaks.py: 200 m wide (periodic), 100 m deep; at_ = left front corner; haze = (colour, metres)"""
    h = np.load(f'{TEX}/peaks.npy')[::step]; h = np.concatenate([h, h[:, :1]], 1)[:, ::step]; nz, nx = h.shape; x, z = np.meshgrid(np.linspace(0, 200, nx), np.linspace(0, 100, nz)); vs = np.stack([at_[0] + x * s[0], -(at_[2] - z * s[2]), at_[1] + h * s[1]], -1).reshape(-1, 3)
    a = (np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); f = np.stack([a, a + 1, a + nx + 1, a + nx], 1); f = f if s[0] > 0 else f[:, ::-1]; me = bpy.data.meshes.new(name); me.vertices.add(len(vs)); me.vertices.foreach_set('co', vs.astype('f4').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    uv = np.stack([x / 200, z / 100], -1).reshape(-1, 2)[f.ravel()]; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype('f4').ravel()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o['grp'] = 'mid'
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .15; L = nt.links.new; N = lambda t, **k: [q := nt.nodes.new('ShaderNode' + t), [setattr(q, c, d) for c, d in k.items()]][0]
    t = N('TexImage'); t.image = img(f'{TEX}/peaks_diff.jpg'); L(t.outputs[0], b.inputs['Base Color']); n = N('TexNoise'); n.inputs['Scale'].default_value = 2.2 / abs(s[0]); n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .66; g = N('NewGeometry'); L(g.outputs['Position'], n.inputs['Vector']); bu = N('Bump'); bu.inputs['Strength'].default_value = .55; bu.inputs['Distance'].default_value = .35 * abs(s[0]); L(n.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    if haze: cd = N('CameraData'); e = N('Math', operation='DIVIDE'); L(cd.outputs['View Distance'], e.inputs[0]); e.inputs[1].default_value = -haze[1]; ex = N('Math', operation='EXPONENT'); L(e.outputs[0], ex.inputs[0]); em = N('Emission'); em.inputs[0].default_value = (*haze[0], 1); ms = N('MixShader'); L(ex.outputs[0], ms.inputs[0]); L(em.outputs[0], ms.inputs[1]); L(b.outputs[0], ms.inputs[2]); L(ms.outputs[0], nt.nodes['Material Output'].inputs[0])
    me.materials.append(m); return o
def back():
    """farther chains, half in the air, under the sky"""
    bpy.data.objects['KEY'].hide_render = False; hz = ((.58, .74, .98), 1500.)
    peaks('far1', (-1890, -40, -620), (9.5, 4.4, 9.5), 2, hz); peaks('far2', (1900, -40, -640), (-9.5, 4.8, 9.5), 2, hz); peaks('far3', (-2500, -30, -1700), (25, 9.5, 14), 2, ((.60, .76, .98), 1900.))
from sparks_kit import kits, mids
def dress(): return [('phone_big', (10, .1, 0), 0), ('rock_a', (17, 0, 0), 0), ('table', (24, 0, 0), 0), ('drift', (32, 0, 0), 0), ('guzheng', (49, .0, 0), 0), ('gong', (54, 0, -.4), 0), ('desk', (61, 0, 0), 0), ('chair', (68, 0, 0), 0), ('sign', (73, 0, -1), 0)] + [('phone', (36 + i * .8, .1 + .3 * (i % 3), -.6 + .5 * (i % 4)), i * 40) for i in range(7)]
