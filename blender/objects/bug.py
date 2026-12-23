"""The bug: a wind-up tin ladybug, 1.3 long, looks to -Y. body (shell, head, legs), key (turns round z)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('bug', 512, 4, seed=7); lod(1, 2); b = k.part('body'); y = k.part('key', (0, .30, .66))
red = paint('#d3130f', '#8c8780', .25, .2, .5, .35, .0012, rust=.12, er=.03, prime='#3a3835'); blk = paint('#0e0e11', '#8c8780', .3, .24, .5, .4, .0012, rust=.12, er=.03); white = paint('#f1ece0', '#8c8780', .1, .3, .3, .3, .001, rust=.05); brass = metal('#c39a48', .2, 0, .5, .5, .3, spot=.2); steel = metal('#8f8d88', .3, 0, .5, .7, .3)
C, R = Vector((0, .08, .20)), Vector((.50, .60, .50))
def on(p, up=0.):      # onto the shell, and a hair off it
    d = p - C; l = sqrt((d.x / R.x) ** 2 + (d.y / R.y) ** 2 + (d.z / R.z) ** 2); q = C + d / l; n = Vector(((q.x - C.x) / R.x ** 2, (q.y - C.y) / R.y ** 2, (q.z - C.z) / R.z ** 2)).normalized(); return q + n * up
# the shell: half a ball with a rolled edge, and a dark line down the middle
sh = lathe([(sin(a) , cos(a)) for a in [pi / 2 * (1 - i / 14) for i in range(15)]], 44); deform(sh, lambda p: C + Vector((p.x * R.x, p.y * R.y, p.z * R.z))); k.add(b, sh, red, dens=1.6)
k.add(b, tube([on(C + Vector((R.x * cos(t) * 1.0, R.y * sin(t), .0)), .004) for t in [tau * i / 40 for i in range(40)]], .026, 8, True), red)
k.add(b, tube([on(C + Vector((0, cos(t), sin(t))), .001) for t in [pi * (.02 + .74 * i / 18) for i in range(19)]], .011, 6), blk)
under = lathe(rp([(0, -.10), (.80, -.10, .05), (.97, .0, .02), (0, .0)], n=1), 36); deform(under, lambda p: C + Vector((p.x * R.x, p.y * R.y, p.z * .9))); k.add(b, under, blk, dens=.4)
# seven dots, printed on
for a, e, r in ((0, 0, 0),) and ((58, 62, .105), (122, 62, .105), (28, 36, .115), (152, 36, .115), (-24, 34, .095), (204, 34, .095)):
    d = Vector((cos(radians(a)) * cos(radians(e)), sin(radians(a)) * cos(radians(e)), sin(radians(e)))); c = on(C + Vector((d.x * R.x, d.y * R.y, d.z * R.z))); n = (c - C).normalized(); u = n.cross(Vector((0, 0, 1))).normalized(); v = n.cross(u)
    o = lathe([(0, 0), (.35, 0), (.7, 0), (.94, 0), (1, -.02)], 22); deform(o, lambda p: on(c + u * p.x * r + v * p.y * r, .005 + p.z * .2)); outward(o); k.add(b, o, blk, dens=1.4, cage=.01)
# head, eyes, feelers
hd = ball(1, 26, 14); deform(hd, lambda p: Vector((p.x * .30, -.50 + p.y * .22, .24 + p.z * .22))); k.add(b, hd, blk, dens=1.3)
for s in (-1, 1):
    ey = ball(.088, 16, 10, c=(s * .165, -.655, .335)); k.add(b, ey, white, dens=1.4); k.add(b, ball(.046, 12, 8, c=(s * .172, -.722, .35)), blk, dens=1.4)
    k.add(b, tube(smoothpath([(s * .09, -.60, .42), (s * .14, -.70, .58), (s * .24, -.80, .66)], 6), .013, 6), steel); k.add(b, ball(.04, 12, 8, c=(s * .24, -.80, .67)), blk)
    for yy, out_ in ((-.26, -.12), (.08, 0), (.40, .12)): k.add(b, tube(smoothpath([(s * .34, yy, .16), (s * .54, yy + out_ * .6, .21), (s * .62, yy + out_, .10), (s * .66, yy + out_ * 1.2, .016), (s * .74, yy + out_ * 1.3, .014)], 4), .024, 6), blk, dens=.8)
# the key that winds it up
k.add(y, cyl(.032, .20, .004, 14, z=.62), brass)
for s in (-1, 1): k.add(y, at(lathe(rp([(.052, -.014), (.105, -.014, .006), (.105, .014, .006), (.052, .014, .006)], n=1), 22, close=True), (s * .095, .30 * 0, .88), (pi / 2, 0, 0)), brass, dens=1.3)
k.finish(view=(-32, 24), close=(Vector((0, -.4, .4)), .5))
