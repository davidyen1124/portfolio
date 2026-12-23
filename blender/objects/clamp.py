"""Big red cast-iron C-clamp lying on its back, jaws press along x. frame, screw (pivot at the pad face, x = 1.15, travels -1.6 in x), handle (child, turns about x).
Jaw faces at rest: fixed -1.25, pad 1.15 -> 2.4 apart; after the travel .8."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('clamp', 1024, seed=12); AX = 2.40; ZB = .78; fr = k.part('frame'); sc = k.part('screw', (1.15, 0, AX)); hd = k.part('handle', (3.62, 0, AX), parent='screw')
iron = paint('#a81f19', '#5f5b57', .72, .40, .7, .95, .004, rust=.75, er=.07, tone='#1d1511', prime='#5c1512'); bare = metal('#8f8b85', .36, .25, .9, .9, .35, '#3b2a1d', spot=.6, dents=.006); blue = paint('#1f3f93', '#8a8782', .55, .33, .6, .8, .003, rust=.3)
def cast(n):
    """old enamel on cast iron: chipped where it sticks out, rust around the chips, greasy dirt in the hollows"""
    cv = n.attr('cvx', 'Fac'); b = n.noise(8, 7, .72); big = n.noise(1.7, 5, .6); sc_ = n.gr('scratch', .42); f = cv * .75 + (b - .5) * 1.5 + (big - .5) * 1.3 + sc_ * .35 + n.gr('pits', .3) * .25
    ch = n.ss(f, .70, .75); pr = n.ss(f, .58, .64) * (1 - ch); c = n.mix(n.noise(1.2, 4, .6), '#8d1712', '#b3261c'); c = n.mix(n.ss(n.noise(3, 5, .7), .5, .8) * .35, c, '#6f1410'); c = n.mix(sc_ * .5, c, '#c4695a'); c = n.mix(pr * .8, c, '#4c1711')
    rs = n.ss(n.noise(6, 6, .7), .40, .56); ir = n.mix(rs, n.mix(b, '#6e6a66', '#3c3835'), n.mix(b, '#6b3216', '#331708')); c = n.mix(ch, c, ir); run = n.ss(n.noise((3.2, 3.2, .7), 5, .7), .60, .78) * n.ss(big, .35, .6); c = n.mix(run * .45, c, '#4a2012')
    g = n.clamp(n.ss(-cv, .15, 1.1) * .8 + n.cav(.2, .15, .8) * .7) * n.ss(n.noise(3.4, 5, .65), .2, .62); c = n.mix(g * .85, c, '#1b120e'); du = n.ss(n.up(), .5, 1) * n.ss(n.noise(4, 6, .7), .4, .75); c = n.mix(du * .35, c, '#8e8073')
    r = n.clamp(n.mf(ch, .36 + n.gr('smudge', .4) * .24 + (b - .5) * .2, n.mf(rs, .45, .9)) + g * .25 + du * .25); return out(c, r, ch * (1 - rs) * .9, n.noise(30, 3, .6) * .004 + n.noise(9, 3) * .006 - ch * .008 - sc_ * .0015, 0)
def thread(n):
    x, y, z = n.L(); f = metal('#8c8780', .30, 0, .8, 0, .3, '#33261a', spot=.4)(n); g = n.ss(1 - n.ao(.07), .18, .55) * .9 + n.ss(n.noise(2.2, 5, .65), .5, .72) * .5; g = n.clamp(g); f['color'] = n.mix(g, f['color'], n.mix(n.noise(5, 4), '#120c06', '#3a2510')); f['rough'] = n.mf(g, f['rough'], .22); f['metal'] = 1 - g; return f
# outline of the C: inner and outer edge at matching stations
IN = rpoly([(-1.45, 3.10), (-1.45, ZB), (1.45, ZB), (1.45, 3.02)], .0); inn = [(-1.45, 2.98), (-1.45, 2.1), (-1.45, 1.75)] + [(-1.45 + .42 - .42 * cos(t), ZB + .42 - .42 * sin(t)) for t in np.linspace(0, pi / 2, 6)] + [(-.5, ZB), (.5, ZB)] + [(1.45 - .42 + .42 * sin(t), ZB + .42 - .42 * cos(t)) for t in np.linspace(0, pi / 2, 6)] + [(1.45, 1.75), (1.45, 2.1), (1.45, 3.04)]
ou = [(-1.90, 2.98), (-2.05, 2.1), (-2.10, 1.75)] + [(-2.16 + .95 - .95 * cos(t), .95 - .95 * sin(t)) for t in np.linspace(0, pi / 2, 6)] + [(-.5, .0), (.5, .0)] + [(2.12 - .95 + .95 * sin(t), .95 - .95 * cos(t)) for t in np.linspace(0, pi / 2, 6)] + [(2.08, 1.75), (2.05, 2.1), (1.96, 3.04)]
def section(D=.40, web0=.15, fl=.17):
    V, F = [], []; m = 12
    for i, ((ax, az), (bx, bz)) in enumerate(zip(ou, inn)):
        web = D - .001 if i in (0, 1, len(ou) - 1, len(ou) - 2) else web0; sec = [(0, -D), (0, D), (1, D), (2, web), (3, web), (4, D), (5, D), (5, -D), (4, -D), (3, -web), (2, -web), (1, -D)]
        d = Vector((bx - ax, bz - az)); L = d.length; d /= L; o = [0, fl, fl + .07, L - fl - .07, L - fl, L]; V += [(ax + d.x * o[q], y, az + d.y * o[q]) for q, y in sec]
    for i in range(len(ou) - 1): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(range(m)), tuple((len(ou) - 1) * m + j for j in range(m))[::-1]]; return outward(mk('c', V, F))
c = section(); X = (0, pi / 2, 0)          # lathe axis -> +x
boss = at(lathe(rp([(0, 1.40), (.50, 1.40, .05, 2), (.54, 1.62, .1, 2), (.50, 2.08, .06, 2), (0, 2.08)]), 28), (0, 0, AX), X); anv = at(lathe(rp([(0, -1.62), (.46, -1.62), (.56, -1.36, .06, 2), (.56, -1.30, .02, 1), (0, -1.30)]), 28), (0, 0, AX - .15), X)
back = at(lathe(rp([(0, -2.10), (.30, -2.10, .05, 2), (.42, -1.9), (0, -1.9)]), 24), (0, 0, AX - .15), X)
pads = [box(.62, .92, .10, .03, 1, 'foot', (s * 1.15, 0, .05)) for s in (-1, 1)]
for o in (boss, anv, back, *pads): bake_xf(o); 'uv' in o and o.__delitem__('uv'); boo(c, o, 'UNION')
hi = dup(c); remesh(hi, .024); mod(hi, 'SMOOTH', factor=.6, iterations=5); sculpt(hi, lambda P, N_: fbm(P, 5, 4, .55, 3) * .012 + fbm(P, 24, 3, .6, 5) * .006 + np.where(np.abs(N_[:, 1]) < .5, .007 * np.exp(-(P[:, 1] / .016) ** 2), 0))
low = dup(hi); dec(low, 3900); bpy.data.objects.remove(c); convex(hi, 16); k.hi(hi, cast); k.add(fr, low, None, high=[hi], cage=.03, dist=.09, sharp=0, wn=False, smart=66)
k.add(fr, at(lathe(rp([(0, -1.31), (.50, -1.31), (.50, -1.262, .012), (.44, -1.25), (.40, -1.256), (.36, -1.25), (.20, -1.25), (0, -1.25)], n=1), 32), (0, 0, AX - .15), X), bare, dens=.9)
k.add(fr, at(lathe(rp([(.20, 2.07), (.30, 2.07), (.30, 2.105, .012), (.215, 2.115, .0), (.20, 2.09)], n=1), 24), (0, 0, AX), X), bare)
# screw: real helical thread
V, F, U = [], [], []; pitch = .15; T0, T1 = 1.44, 3.46; seg = 16; rows = [(0, .150), (.20, .150), (.36, .198), (.72, .198), (.88, .150)]; n_ = int((T1 - T0) / pitch)
for t in range(n_):
    for f, r in rows:
        for j in range(seg): V.append((T0 + (t + f + j / seg) * pitch, r * cos(tau * j / seg), r * sin(tau * j / seg)))
R_ = len(rows); tot = n_ * R_
for i in range(tot - 1):
    for j in range(seg):
        a, b = i * seg + j, i * seg + (j + 1) % seg
        if j == seg - 1: b2, a2 = b + R_ * seg, a; q = (a, b + R_ * seg, b + (R_ + 1) * seg, a + seg); 
        else: q = (a, b, b + seg, a + seg)
        if max(q) >= len(V): continue
        F.append(q); u0 = tau * .18 * j / seg; u1 = u0 + tau * .18 / seg; v0 = i * .055; U += [(u0, v0), (u1, v0), (u1, v0 + .055), (u0, v0 + .055)]
th = outward(mk('thread', V, F, U)); k.add(sc, at(th, (0, 0, AX)), thread, dens=.9, sharp=50)
core = lambda pts, seg=24, n=2: at(lathe(rp(pts, n=n), seg), (0, 0, AX), X)
k.add(sc, core([(0, 1.30), (.152, 1.30), (.152, 1.60), (.0, 1.60)], 14), thread, dens=.5); k.add(sc, core([(0, 3.36), (.152, 3.36), (.152, 3.50), (0, 3.50)], 14), thread, dens=.5)
k.add(sc, core([(0, 1.15), (.20, 1.15), (.22, 1.156), (.26, 1.15), (.40, 1.15), (.42, 1.157), (.46, 1.15), (.60, 1.15), (.65, 1.165, .012), (.65, 1.255, .02, 2), (.58, 1.285, .02), (.30, 1.31, .04), (.27, 1.40, .03), (.16, 1.43), (.14, 1.43)], 36, 1), bare)
# T bar
k.add(hd, core([(0, 3.44), (.20, 3.44, .02), (.25, 3.50, .02), (.25, 3.76, .02), (.19, 3.83, .03), (0, 3.84)], 26), bare); of = .07
k.add(hd, at(lathe(rp([(0, -.92), (.074, -.92), (.074, .92), (0, .92)]), 14), (3.62, 0, AX + of)), bare)
for s in (-1, 1): k.add(hd, at(lathe(rp([(0, .80), (.085, .80), (.10, .82, .01), (.10, .85, .01)] + [(.135 * sin(t), .945 - .125 * cos(t), 0) for t in np.linspace(.75, pi - .3, 6)] + [(0, 1.07)], n=1), 18), (3.62, 0, AX + of), (0 if s > 0 else pi, 0, 0)), blue, dens=1.3)
k.finish(view=(-20, 9), close=(Vector((1.7, -.3, 2.4)), .75), close2=(Vector((-1.6, -.4, .5)), .7))
