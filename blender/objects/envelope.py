"""Stout kraft envelope, a bit bent, wax seal behind and stamp-free front (print), standing in an oak slot base."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('envelope', 1024, 2, seed=35); p = k.part('envelope'); W, H = 3.4, 2.2; Z0 = .17
def bend(x, z): return .10 * (x / 1.7) ** 2 * (.4 + .6 * (z / H)) - .05 * sin(z / H * 2.6 + .3) + .030 * sin(x * 1.7 + 1) * (z / H) + .085 * smst(x + z * .8, 1.7, 3.5) ** 1.5      # one corner folds back
def kraft(n):
    x, y, z = n.L(); c = n.mix(n.noise(1.4, 5, .65), '#a77b4d', '#bf9563'); f1 = n.noise((90, 40, 14), 4, .75); f2 = n.noise((14, 60, 110), 4, .75); c = n.mix(n.ss(f1, .56, .72) * .4, c, '#7c5530'); c = n.mix(n.ss(f2, .58, .74) * .4, c, '#d3b083'); rib = n.sin(z * 95) * .5 + .5; c = n.mix(rib * .07, c, '#7c5530')
    c = n.mix(n.ss(n.gr('dust', .7), .1, .8) * .5, c, '#6f4c2b'); c = n.mix(n.edge(.03, .1, .7) * .4, c, '#d9bf98'); c = n.mix(n.cav(.10, .1, .8) * .55, c, '#4a3119'); cr = n.gr('scratch', .3, rot=(0, 0, .6)); c = n.mix(cr * .4, c, '#8a6238'); st = n.ss(n.noise(1.1, 5, .7, .5), .62, .68) * n.ss(n.noise(1.1, 5, .7, .5), .76, .68); c = n.mix(st * .3, c, '#7a532d')
    return out(c, n.clamp(.80 - rib * .05 + (f1 - .5) * .1), 0, f1 * .0016 + rib * .0006 + n.noise(1.8, 4, .55, .8) * .05 - cr * .003, 0)
from mathutils.bvhtree import BVHTree
BV = []
def sheet(poly, y, T, sx=1, bx=None, b=.0):
    """flat piece (x, z outline) → subdivided solid that follows the bend; y = offset of its middle"""
    o = prism(poly, T, 0); at(o, (0, T / 2, 0), (pi / 2, 0, 0)); bake_xf(o)
    for ax, n_ in (((1, 0, 0), 14), ((0, 0, 1), 9)):
        for i in range(1, n_): c = (-W / 2 + W * i / n_) if ax[0] else H * i / n_; bm_do(o, lambda q: bmesh.ops.bisect_plane(q, geom=q.verts[:] + q.edges[:] + q.faces[:], plane_co=(c * ax[0], 0, c * ax[2]), plane_no=ax))
    'uv' in o and o.__delitem__('uv'); tag(o, shift=True); L = o.data.attributes['P1']; a = verts(o).copy(); L.data.foreach_set('vector', a.ravel()); deform(o, lambda v: Vector((v.x, v.y + y(v.x, v.z) + bend(v.x, v.z), v.z + Z0))); bm_do(o, lambda q: bmesh.ops.triangulate(q, faces=q.faces[:])); BV.append(BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons])); return o
fat = lambda x, z: .050 * max(0, 1 - (abs(x) / 1.68) ** 4) * max(0, 1 - (abs(z - 1.1) / 1.08) ** 4)      # letters inside: it bulges
front = sheet(rpoly([(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], .035, 2), lambda x, z: -.012 - fat(x, z), .014)
k.add(p, front, kraft, dens=1.1, sharp=50, wn=False)
cx, cz = 0, H * .50
k.add(p, sheet([(-W / 2, .03), (-W / 2, H - .03), (.05 - .12, cz + .12), (-.02, cz), (-.12, cz - .10)], lambda x, z: .008 + fat(x, z), .011), kraft, dens=.75, sharp=50, wn=False); k.add(p, sheet([(W / 2, .03), (.12, cz - .10), (.02, cz), (.12, cz + .12), (W / 2, H - .03)], lambda x, z: .010 + fat(x, z), .011), kraft, dens=.75, sharp=50, wn=False)
k.add(p, sheet(rpoly([(-W / 2 + .03, 0, .02), (W / 2 - .03, 0, .02), (.16, cz + .02, .12), (-.16, cz + .02, .12)], .05, 3), lambda x, z: .024 + fat(x, z), .011), kraft, dens=.75, sharp=50, wn=False); k.add(p, sheet(rpoly([(-W / 2 + .02, H, .02), (-.20, cz - .16, .14), (.20, cz - .16, .14), (W / 2 - .02, H, .02)], .05, 3), lambda x, z: .040 + fat(x, z) + .02 * (1 - z / H), .012), kraft, dens=.75, sharp=50, wn=False)
# wax seal on the flap
N1 = 96; h = lathe([(0, .055), (.05, .054), (.10, .052), (.15, .050), (.170, .060), (.19, .075), (.215, .078), (.24, .062), (.255, .03), (.258, .0), (0, 0)], N1); sub(h, 1)
def wax(P, N_): an = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1]); o_ = np.stack([np.cos(an), np.sin(an), an * 0], 1) * (smst(r, .15, .24) * (.030 * pn(np.c_[np.cos(an) * 1.6, np.sin(an) * 1.6, an * 0], 3) + .012 * pn(np.c_[np.cos(an) * 5, np.sin(an) * 5, an * 0], 4)))[:, None]; hrt = np.abs((np.abs(P[:, 0]) - .055) ** 2 * 1.0 + (P[:, 1] - .02 - .7 * np.abs(P[:, 0]) * .5) ** 2) ** .5; o_[:, 2] += np.where(r < .148, .013 * smst(np.abs(r - .125), .010, .004) + .016 * smst(np.maximum(np.abs(P[:, 0]) * 1.1 + np.abs(P[:, 1]) * .9 - .085, 0), .012, .0), 0) + fbm(P, 9, 3) * .004; return o_
sculpt(h, wax); convex(h, 8)
def waxm(n): cv = n.attr('cvx', 'Fac'); c = n.mix(n.noise(5, 5, .6), '#6e0f12', '#9a1a1a'); c = n.mix(n.ss(cv, .3, 1.2) * .5, c, '#c23f35'); c = n.mix(n.ss(-cv, .2, 1.1) * .6, c, '#35060a'); c = n.mix(n.gr('dust', .8) * .4, c, '#a58a7d'); return out(c, n.clamp(.28 + n.gr('smudge', .8) * .3), 0, n.noise(40, 3) * .0012, 0)
lo = dup(h); dec(lo, 420); zc = cz - .06; T_ = (0, .075 + fat(0, zc) + bend(0, zc) + .000, zc + Z0); [at(q, T_, (-pi / 2, 0, 0)) for q in (h, lo)]; k.hi(h, waxm); k.add(p, lo, None, high=[h], cage=.02, dist=.05, sharp=0, wn=False, dens=1.4)
pr = plane(W - .26, H - .24, '-Y', sx=26, sy=17, c=(0, 0, H / 2)); deform(pr, lambda v: Vector((v.x, min(h_[0].y for h_ in (b_.ray_cast(Vector((v.x, -2, v.z + Z0)), Vector((0, 1, 0))) for b_ in BV) if h_[0]) - .008, v.z + Z0))); k.special(p, pr, 'print')
# slot base
ow = wood('teak_veneer', .35, rough=.42, wear=.4, val=.85, dust=.3); ba = prism(rrect(2.5, .80, .06, 3), .30, 0, holes=[]); boo(ba, box(3.0, .24, .5, 0, c=(0, .02, .16 + .25))); 'uv' in ba and ba.__delitem__('uv'); k.add(p, grainx(bev(ba, .022, 2, 40)), ow)
k.finish(view=(-22, 10), close=(Vector((1.1, -.2, 2.0)), .5), close2=(Vector((-.6, -.2, .3)), .5), back=(160, 12))
