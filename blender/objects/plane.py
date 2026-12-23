"""Paper dart folded from squared paper, nose to +x: the grid follows the sheet through its folds. 300 triangles, both sides."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('plane', 512, 4, seed=29); p = k.part('plane'); L = 1.7; N0 = Vector((.85, 0, .30)); 
def paperm(n):
    u, v, w = n.L(); g = n.noise(2.4, 5, .6); c = n.mix(g, '#e6e4db', '#f3f1ea'); sq = .066
    def ln(t): return n.ss(n.abs(n.m('FRACT', t / sq) - .5), .425, .47)
    gr = n.max(ln(u), ln(v)) * n.ss(n.noise(40, 3), .1, .35); c = n.mix(gr * .78, c, '#5f88b8'); mg = n.ss(n.abs(v - .52), .008, .003); c = n.mix(mg * .8, c, '#c25a55'); fb = n.noise(90, 3, .7); c = n.mix(n.ss(fb, .6, .8) * .15, c, '#b9b3a2'); c = n.mix(n.thinedge(.012, .3) * .35, c, '#b7b2a6')
    c = n.mix(n.cav(.07, .15, .9) * .35, c, '#75705f'); c = n.mix(n.gr('dust', .8) * .5, c, '#8d8672'); return out(c, .82, 0, fb * .0012 + n.noise(7, 3, .5, 1.) * .012, 0)
def patch(a, b, c, sa, sb, sc, nu=5, bend=0., tw=None, z=0.):
    """triangle a-b-c as a small grid (a = nose), s* = flat sheet coordinates; bend lifts the outer edge"""
    V, S, F = [], [], []; rows = nu + 1
    for i in range(rows):
        t = i / nu
        for j in range(4):
            s = j / 3; q = b.lerp(c, s); P = a.lerp(q, max(t, .012)); nrm = (b - a).cross(c - a).normalized(); nrm *= 1 if nrm.z >= 0 else -1; P = P + nrm * (bend * t * s * s + .006 * sin(t * 5 + s * 3)) + Vector((0, 0, z)); V.append(P); sq = sb.lerp(sc, s); S.append(sa.lerp(sq, max(t, .012)))
    for i in range(rows - 1):
        for j in range(3): F.append((i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j, i * 4 + 4 + j))
    return V, S, F
def sheet(pt, T=.0045):
    V, S, F = pt; o = mk('s', V, F); N_ = normals(o); bpy.data.objects.remove(o); m = len(V); V2 = [Vector(v) for v in V] + [Vector(v) - Vector(n_) * T for v, n_ in zip(V, N_)]; rows = m // 4; F2 = list(F) + [tuple(q + m for q in f[::-1]) for f in F]; B = [(0, 1, 2, 3)] and [i for i in range(4)] + [4 * i + 3 for i in range(1, rows)] + [(rows - 1) * 4 + j for j in (2, 1, 0)] + [4 * i for i in range(rows - 2, 0, -1)]
    F2 += [(b, a, a + m, b + m) for a, b in zip(B, B[1:] + B[:1])]; o = outward(mk('sheet', V2, F2, None, True)); tag(o, shift=True); a = o.data.attributes['P1']; Q = np.array([(s.x, s.y, 0) for s in S] * 2, 'f'); a.data.foreach_set('vector', Q.ravel()); o['keepP'] = 1
    u = o.data.uv_layers.new(name='UV')
    for pl in o.data.polygons:
        sd = 0 if all(v < m for v in pl.vertices) else (1 if all(v >= m for v in pl.vertices) else 2)
        for l, v in zip(pl.loop_indices, pl.vertices): u.data[l].uv = (Q[v][0] + sd * 5, Q[v][1] + (.01 if sd == 2 and v >= m else 0))
    o['uv'] = 1; return o
T_ = -.85; kb = Vector((T_, 0, .02)); S2 = lambda x, y: Vector((x, y))
for s in (-1, 1):
    ti = Vector((T_, s * .030, .325)); to = Vector((T_ + .02, s * .60, .375 + (.03 if s > 0 else 0)))
    k.add(p, sheet(patch(N0, ti, to, S2(0, s * .02), S2(1.72, s * .32), S2(1.62, s * .90), 6, .045)), paperm, sharp=0, wn=False, dens=1.)            # wing
    k.add(p, sheet(patch(N0 + Vector((-.01, 0, -.004)), Vector((T_, s * .004, .02)), ti + Vector((0, s * -.004, -.004)), S2(0, 0), S2(1.72, 0), S2(1.72, s * .31), 5, .0)), paperm, sharp=0, wn=False, dens=.9)         # keel side
    fi = N0.lerp(ti, .82) + Vector((0, s * .012, .008)); fo = N0.lerp(to, .60) + Vector((0, 0, .012)); k.add(p, sheet(patch(N0 + Vector((-.02, s * .002, .006)), fi, fo, S2(.1, s * .5), S2(1.2, s * 1.0), S2(.7, s * 1.3), 4, .02)), paperm, sharp=0, wn=False, dens=.9)         # folded-in corner lying on the wing
k.finish(view=(-38, 20), close=(Vector((.3, -.1, .33)), .4), back=(150, 38))
