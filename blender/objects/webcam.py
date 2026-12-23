"""Webcam on a small folding tripod. stand, head (pivot at the ball joint), shutter (child of head, slides +.5 in x over the lens)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('webcam', 1024, seed=3); lod(.9, 1); st = k.part('stand'); BJ = Vector((0, 0, 1.22)); hd = k.part('head', BJ); C = Vector((0, 0, 1.80))
navy = plastic('#0f2140', .40, .0018, .6, .6, .22, .3, .12, '#2a2a2e', 95); blk = plastic('#141416', .34, .0008, .5, .5, .2, .35, .18, '#3a342e', 60); rub = rubber('#19191b', .7, .5); st_ = metal('#a7a6a3', .24, .3, .5, .7, .15, spot=.2); ring = metal('#2a5aa0', .30, .35, .6, .6, spot=.15)
# head: a slightly squashed ball with a flat front, built of two shells with a real gap
R = .50; prof = []
for t in np.linspace(-pi / 2, pi / 2, 17): prof.append((R * cos(t) if abs(t) < pi / 2 - .01 else 0, R * .92 * sin(t)))
def shell(a, b, r=.010):
    z0, z1 = R * .92 * sin(a), R * .92 * sin(b); p = [(R * cos(t), R * .92 * sin(t)) for t in np.linspace(a, b, max(3, int((b - a) / .16)))]; return p
Y = (pi / 2, 0, 0)       # lathe axis z -> looks to -y
rear = [(0, -R * .90)] + shell(-1.32, .30)[0:] + [(R * cos(.30) - .012, R * .92 * sin(.30) + .010), (.40, R * .92 * sin(.30) + .010)]
k.add(hd, at(lathe(rear, 40), C, Y), navy, dens=1.1)
fz = R * .92 * sin(.33); front = [(.40, fz + .004), (R * cos(.33) - .010, fz + .004), (R * cos(.335), fz + .014)] + shell(.36, .86) + rp([(R * cos(.88), R * .92 * sin(.88)), (.305, .372, .012, 2), (.300, .335, .0), (.24, .335)])
k.add(hd, at(lathe(front, 40), C, Y), navy, dens=1.5)
k.add(hd, at(lathe([(.42, fz - .03), (.42, fz + .03)], 36, out_=False), C, Y), blk, dens=.2)
# lens barrel in the front dish
def ln(pts, seg=36): return at(lathe(rp(pts, n=1), seg), C, Y)
k.add(hd, ln([(.300, .33), (.292, .352, .006), (.255, .352, .006), (.25, .336)], 40), ring, dens=1.4)
k.add(hd, ln([(.262, .33), (.25, .345, .004), (.232, .375, .01), (.205, .375, .006), (.195, .36, .0), (.185, .345), (.178, .36), (.165, .345), (.158, .325), (.150, .335), (.135, .31), (.12, .30), (.075, .285, .0), (.06, .29), (0, .275)], 32), blk, dens=1.6)
k.special(hd, ln([(.192, .358), (.17, .384), (.13, .404), (.07, .416), (0, .42)], 32), 'glass')
def coat(n):
    x, y, z = n.L(); r = n.m('SQRT', x * x + y * y); c = n.ramp(r * 10., [(0, '#0a0a14'), (.42, '#141034'), (.75, '#2a1a5a'), (1, '#0b2038')]); return out(c, .06, 0, None, 0)
k.add(hd, ln([(.078, .30), (.06, .318), (.03, .327), (0, .33)], 24), coat, dens=2.5)
# led window and mic holes
k.special(hd, at(lathe([(.017, .0), (.015, .006), (0, .009)], 12), C + Vector((0, -.405, -.232)), (radians(118), 0, 0)), 'glow')
for i in range(-2, 3):
    if i: a = i * .16; k.add(hd, at(cyl(.010, .012, .003, 8), C + Vector((sin(a) * .245, -.395, -.245 + .018 * abs(i))), (radians(118), 0, 0)), blk, dens=1)
# neck and hinge yoke under the ball
k.add(hd, lathe(rp([(0, 1.255), (.062, 1.262, .01), (.062, 1.30, .008), (.10, 1.33, .02), (.135, 1.392, .01), (.10, 1.40)]), 24), blk)
k.add(st, ball(.068, 18, 10, c=tuple(BJ)), st_, dens=1.2)
k.add(st, lathe(rp([(0, 1.02), (.050, 1.02, .006), (.050, 1.05), (.085, 1.06, .008), (.092, 1.20, .012, 2), (.070, 1.222, .006), (.066, 1.20)], n=1), 20), blk)
k.add(st, at(lathe(rp([(0, 0), (.036, 0), (.036, .05, .006), (0, .052)]), 14), (.088, 0, 1.13), (0, pi / 2, 0)), st_)
k.add(st, at(cyl(.052, .055, .008, 14), (.13, 0, 1.13), (0, pi / 2, 0)), rub)
k.add(st, lathe(rp([(0, .70), (.040, .70), (.040, 1.03), (0, 1.03)]), 20), st_)
k.add(st, lathe(rp([(0, .60), (.075, .60, .015), (.105, .64, .012), (.105, .74, .015), (.06, .76, .008), (.052, .79, .006), (.03, .795)], n=1), 22), blk)
for i in range(3):
    a = radians(90 + 120 * i); d = Vector((cos(a), sin(a), 0)); s = Vector((-sin(a), cos(a), 0)); p0 = d * .085 + Vector((0, 0, .68)); p1 = d * .60 + Vector((0, 0, .07)); q = p0.lerp(p1, .52); ax = (p1 - p0).normalized()
    k.add(st, sweep([p0, p0.lerp(p1, .06), q], rrect(.075, .050, .014, 2), up=tuple(s)), blk, dens=.9); k.add(st, sweep([q - ax * .02, p1 - ax * .02], rrect(.052, .032, .010, 2), up=tuple(s)), st_, dens=.9); k.add(st, sweep([q - ax * .03, q + ax * .03], rrect(.085, .058, .014, 2), up=tuple(s)), blk)
    k.add(st, at(cyl(.016, .115, .004, 10, z=-.0575), p0 + ax * .02, (pi / 2, 0, a)), st_); k.add(st, at(rough_up(ball(.056, 14, 8), 0), p1 + Vector((0, 0, -.022)), sc=(1, 1, .86)), rub)
# shutter: a curved slider on a rail across the front, parked left of the lens
sh = k.part('shutter', C + Vector((-.5, -.44, 0)), parent='head')
for z in (-.262, .262):
    k.add(hd, tube([(-.735, -.436, C.z + z), (-.2, -.436, C.z + z), (.25, -.436, C.z + z)], .011, 8), st_)
    for x in (.19, -.27): k.add(hd, at(lathe(rp([(0, 0), (.021, 0), (.021, .10, .006), (0, .102)], n=1), 10), (x, -.350, C.z + z), Y), blk)
    k.add(hd, ball(.020, 8, 6, c=(-.735, -.436, C.z + z)), blk)
pl = prism(rrect(.41, .60, .045, 4), .016, .005, 2); k.add(sh, at(pl, C + Vector((-.5, -.449, 0)), Y), blk, dens=1.2)
for z in (-.262, .262): k.add(sh, box(.40, .030, .034, .010, 2, 'guide', tuple(C + Vector((-.5, -.438, z)))), blk)
for i in range(4): k.add(sh, box(.010, .012, .17, .004, 1, 'grip', tuple(C + Vector((-.533 + i * .022, -.468, 0)))), blk)
k.finish(view=(-18, 6), close=(C + Vector((0, -.35, 0)), .42), close2=(Vector((0, 0, .75)), .5), glow='#ff3a24')
