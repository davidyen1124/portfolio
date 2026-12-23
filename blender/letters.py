"""The names as real letters: ./blender.sh -P letters.py -- name=zoom [spp=6]   -> assets/raw/w_<name>.glb, nodes L0… (origin: middle of the
letter's foot), standing where they stand in the word (the word is centred on x = 0)."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/objects'); from kit import *
F = ROOT + '/.cache/fonts/'
def choc(n):
    c = n.mix(n.noise(1.7, 5, .6), '#3a1d0f', '#5b3019'); e = n.edge(.05) * n.ss(n.noise(9, 5, .7), .35, .7); c = n.mix(e * .5, c, '#8a5a3a')
    b = n.ss(n.noise(2.6, 6, .7), .52, .8); c = n.mix(b * .35, c, '#a07d68'); c, dd = dirt(n, c, .5, '#1d0d06')
    return out(c, n.clamp(.36 + b * .3 + (n.noise(5, 4) - .5) * .15), 0., n.noise(3.2, 4, .55) * .012 + n.gr('pits', .5) * -.004, .02)
def foil(n):
    c = n.mix(n.noise(1.2, 3), '#d9ccf7', '#f1ebff'); w = n.noise((9, 9, 9), 5, .62, 1.2); s = n.ss(n.abs(n.noise(4.2, 3, .6, 1.5) - .5), .06, .0)
    return out(c, n.clamp(.16 + n.gr('smudge', .4) * .12), .92, w * .02 + s * .012, 0)
def lead(n):
    d = metal('#d2d3d8', .3, .35, .5, .4, .1, '#5b5a62', .2, .12)(n); return d
STYLE = dict(
    name=('DAVID YEN', 'bricolage', 2.25, .62, .05, paint('#c4161c', '#efe9dc', .66, .2, .6, .85, .0016, prime='#8f1015', rust=.2), 2048),
    zoom=('ZOOM', 'archivo-black', 2.3, .6, .035, paint('#0f55ee', '#c9ced6', .42, .24, .4, .5, .0014, prime='#0a2f86', rust=.15), 1024),
    typeface=('TYPEFACE', 'alfa-slab-one', 1.75, .95, .03, lead, 1024),
    houzz=('HOUZZ', 'poppins', 2.3, .6, .06, wood('ash_veneer', .3, (0, pi / 2, 0), '#3f9a14', .82, .42, .006, .6, .5, worn='#d8b988'), 1024),
    yahoo=('YAHOO', 'fredoka', 2.6, .8, 0, foil, 1024),
    choco=('CHOCOLABS', 'titan-one', 1.75, .72, .09, choc, 1024),
    dcard=('DCARD', 'archivo-black', 2.2, .5, .04, paint('#eef2f4', '#5d6a78', .42, .18, .35, .6, .0014, prime='#aab6c0', rust=.3), 1024),
    sparks=('SPARKS LAB', 'bebas-neue', 2.5, .55, .02, paint('#f0e3c2', '#7b7c78', .55, .3, .5, .8, .002, prime='#2f7d52', rust=.7), 1024),
)
nm = A['name']; TXT, FONT, H, D, BEV, M, SIZE = STYLE[nm]; k = Kit('w_' + nm, SIZE, 1 if SIZE > 1024 else 2)
font = bpy.data.fonts.load(F + FONT + '.ttf')
def glyph(ch, depth, bevel=0., off=0.):
    c = bpy.data.curves.new('g', 'FONT'); c.body = ch; c.font = font; c.size = 1; c.extrude = depth / 2; c.bevel_depth = bevel; c.bevel_resolution = 2; c.offset = off; c.resolution_u = 5; o = link(bpy.data.objects.new('g', c)); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = link(bpy.data.objects.new('g', me)); o.data.materials.clear(); return o
def clean(o): bm_do(o, lambda b: (bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4), bmesh.ops.recalc_face_normals(b, faces=b.faces))); return o
ref = glyph('H', .1); zs = [v.co.y for v in ref.data.vertices]; S0 = H / (max(zs) - min(zs)); bpy.data.objects.remove(ref)
GAP = dict(name=.13, yahoo=.02).get(nm, .1); x = 0; L = []
for ch in TXT:
    if ch == ' ': x += H * .32; continue
    if nm == 'yahoo':
        o = glyph(ch, D * .5 / S0); o.data.transform(Matrix.Scale(S0, 4)); clean(o); o = remesh(o, .055)
        mod(o, 'SMOOTH', factor=.5, iterations=16); vs = verts(o); w = 1 - np.abs(vs[:, 2]) / (D * .25); setverts(o, vs * np.array([1, 1, 1.35])); mod(o, 'SMOOTH', factor=.5, iterations=6); bm_do(o, lambda b: [setattr(v, 'co', v.co + v.normal * .07) for v in b.verts])
        dec(o, 2600)
    else:
        o = glyph(ch, (D - 2 * BEV) / S0, BEV / S0, -BEV * .9 / S0); o.data.transform(Matrix.Scale(S0, 4)); clean(o)
    vs = verts(o); a, b = vs.min(0), vs.max(0); w = b[0] - a[0]; o.data.transform(Matrix.Rotation(pi / 2, 4, 'X') @ Matrix.Translation(-Vector(((a[0] + b[0]) / 2, a[1], 0))))
    L.append((ch, o, x + w / 2, w)); x += w + GAP
W = x - GAP; n = 0
for i, (ch, o, cx, w) in enumerate(L):
    p = k.part(f'L{i}', (cx - W / 2, 0, 0)); bulbs = []
    if nm == 'sparks':      # bulbs down the middle of every stroke, in brass sockets
        vs = verts(o); fr = [q for q in o.data.polygons if q.normal.y < -.95]; g = .05; xs = np.arange(-w / 2, w / 2 + g, g); zz = np.arange(0, H + g, g); I = np.zeros((len(zz), len(xs)), bool); o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:
            if t.normal.y > -.95: continue
            A_, B_, C_ = [np.array(o.data.vertices[q].co)[[0, 2]] for q in t.vertices]; X, Z = np.meshgrid(xs, zz); den = (B_[1] - C_[1]) * (A_[0] - C_[0]) + (C_[0] - B_[0]) * (A_[1] - C_[1])
            if abs(den) < 1e-9: continue
            l1 = ((B_[1] - C_[1]) * (X - C_[0]) + (C_[0] - B_[0]) * (Z - C_[1])) / den; l2 = ((C_[1] - A_[1]) * (X - C_[0]) + (A_[0] - C_[0]) * (Z - C_[1])) / den; I |= (l1 >= -.01) & (l2 >= -.01) & (l1 + l2 <= 1.01)
        P = np.pad(I, 1); dist = np.zeros(P.shape); q = P.copy(); d = 0
        while q.any(): d += 1; dist[q] = d; q = q & np.roll(q, 1, 0) & np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)
        dist = dist[1:-1, 1:-1]; cand = sorted([(-dist[j, m], j, m) for j in range(len(zz)) for m in range(len(xs)) if dist[j, m] >= dist.max() * .72]); got = []
        for dd, j, m in cand:
            if all((xs[m] - a) ** 2 + (zz[j] - b) ** 2 > .30 ** 2 for a, b in got): got.append((xs[m], zz[j]))
        y0 = min(vs[:, 1])
        for a, b in got:
            s = at(lathe(rp([(.085, 0), (.085, .035, .01), (.05, .035), (.05, 0)]), 12), (a + cx - W / 2, y0 + .005, b), (pi / 2, 0, 0)); bulbs.append((s, (a + cx - W / 2, y0 - .02, b)))
    o.location = (cx - W / 2, 0, 0); k.add(p, o, M, sharp=30 if nm != 'yahoo' else 0, smart=55, wn=nm != 'yahoo')
    for s, q in bulbs: k.add(p, s, metal('#b08a45', .3) if 0 else M, dens=.6); g = ball(.062, 10, 7, 'glow'); g.location = q; k.special(p, g, 'glow')
k.finish(spp=int(A.get('spp', 6)), view=(-18, 10), duck=True)
print('LETTERS', nm, round(W, 2), 'wide', [(ch, round(cx - W / 2, 2), round(w, 2)) for ch, o, cx, w in L], flush=True)
