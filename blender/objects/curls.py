"""Real curly wool: thousands of small corkscrews as one dense mesh, and a few cheap ones for the outline."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
def curl(o, d, side, R0, turns, length, th, segs, sides, rng, taper=True):
    """one corkscrew from o along d: returns (segs * sides, 3) points"""
    t = np.linspace(0, 1, segs); u = np.cross(d, side); u /= np.linalg.norm(u) + 1e-9; v = np.cross(d, u); ph = rng.uniform(0, tau); r = R0 * (1 - .25 * t) * smst(t, -.15, .12); a = ph + tau * turns * t * (1 if rng.random() < .5 else -1)
    c = o + d * (t * length)[:, None] + u * (r * np.cos(a))[:, None] + v * (r * np.sin(a))[:, None]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    n1 = np.cross(T, d); n1 /= np.linalg.norm(n1, axis=1, keepdims=True) + 1e-9; n2 = np.cross(T, n1); q = np.linspace(0, tau, sides, endpoint=False); w = th * (np.sqrt(np.clip(1 - ((t - .5) * 2) ** 8, .02, 1)) if taper else np.ones(segs))
    return (c[:, None] + n1[:, None] * (np.cos(q)[None, :, None] * w[:, None, None]) + n2[:, None] * (np.sin(q)[None, :, None] * w[:, None, None])).reshape(-1, 3)
def wool(points, nrm, rng, R0=(.030, .055), turns=(1.6, 3.2), length=(.10, .17), th=(.0085, .0125), segs=38, sides=5, lean=.55, name='wool', down=0.):
    """mesh of curls growing at points along nrm; attributes: t (0 root … 1 tip), rn (random per curl), across (0..1 around the yarn)"""
    V, F, tt, rr = [], [], [], []; b = 0
    for p, n in zip(points, nrm):
        d = n + rng.normal(size=3) * lean + np.array([0, 0, -down]); d /= np.linalg.norm(d); s = rng.normal(size=3); q = curl(p, d, s, rng.uniform(*R0), rng.uniform(*turns), rng.uniform(*length), rng.uniform(*th), segs, sides, rng); V.append(q)
        i = np.arange(segs - 1)[:, None] * sides + np.arange(sides)[None]; j = np.arange(segs - 1)[:, None] * sides + (np.arange(sides)[None] + 1) % sides; F.append(np.stack([i, j, j + sides, i + sides], -1).reshape(-1, 4) + b); b += segs * sides; tt.append(np.repeat(np.linspace(0, 1, segs), sides)); rr.append(np.full(segs * sides, rng.random()))
    V, F = np.concatenate(V), np.concatenate(F); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel()); me.loops.add(len(F) * 4); me.loops.foreach_set('vertex_index', F.astype('i').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', (np.arange(len(F)) * 4).astype('i')); me.update(calc_edges=True); me.validate(); me.shade_smooth()
    o = link(bpy.data.objects.new(name, me)); attrf(o, 'tt', np.concatenate(tt)); attrf(o, 'rn', np.concatenate(rr)); return o
def woolm(a='#3d2313', b='#6e4527', c_='#8a5d38', dark='#160b05', dep=None):
    def f(n):
        t, r = n.attr('tt', 'Fac'), n.attr('rn', 'Fac'); fb = n.noise(130, 3, .7); c = n.mix(r, a, b); c = n.mix(n.ss(fb, .45, .75) * .45, c, c_); c = n.mix(n.ss(t, .75, 1) * .25, c, c_); k_ = n.ss(n.attr('deep', 'Fac'), .0, 1.); c = n.mix(k_ * .8, c, dark); c = n.mix(n.cav(.05, .25, .95) * .65, c, dark); return out(c, .82, 0, fb * .0022, 0)
    return f
