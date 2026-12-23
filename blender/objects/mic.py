"""Large-diaphragm studio microphone in an elastic shock mount on a heavy round desk stand; ring light at the foot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('mic', 1024, seed=5); lod(.72, 1); m = k.part('mic'); C = Vector((0, 0, 1.95))
dark = paint('#1d1f24', '#8a8884', .45, .42, .5, .7, .0016, rust=.05, prime='#3a3a3c'); steel = metal('#9a9894', .27, .2, .7, .7, .1, spot=.2); brass = metal('#b08a45', .3, 0, .6, .8, .4, spot=.2); rub = rubber('#17171a', .75, .5); cord = lambda n: out(n.mix(n.ss(n.wave(38, dist=.0, axis='DIAGONAL'), .3, .7), '#15151a', '#34353c'), .85, 0, n.wave(38, axis='DIAGONAL') * .004, 0)
def mesh(n):       # woven steel grille over a dark inside
    x, y, z = n.L(); a = n.m('ARCTAN2', y, x) * .30; f = 74.; u = n.sin((a + z) * f * 2.) ; v = n.sin((a - z) * f * 2.); w = n.max(n.ss(n.abs(u), .72, .95), n.ss(n.abs(v), .72, .95)); wv = n.max(n.abs(u) * (.6 + .4 * n.ss(v, -1, 1)), n.abs(v) * (.6 + .4 * n.ss(u, 1, -1)))
    c = n.mix(w, '#0b0b0d', n.mix(n.noise(6, 4), '#7d7c7a', '#a5a3a0')); c, d = dirt(n, c, .5); return out(c, n.mf(w, .8, .32), w * (1 - d * .5), wv * .010, 0)
# foot
k.add(m, lathe(rp([(0, 0), (.78, 0), (.80, .02, .01), (.80, .055, .01), (.78, .06), (.0, .06)]), 48), rub, dens=.35)
k.add(m, lathe(rp([(.70, .06), (.835, .06, .012), (.835, .105, .02, 3), (.79, .118, .006)]), 56), dark); k.special(m, lathe([(.788, .112), (.786, .128), (.765, .134), (.748, .128), (.746, .112)], 56), 'glow')
k.add(m, lathe(rp([(.75, .116), (.74, .124, .006), (.70, .19, .03, 3), (.30, .235, .10, 4), (.13, .27, .04, 3), (.12, .315, .012), (.075, .325), (.06, .325)]), 56), dark, dens=1.1)
# post, clamp and yoke
k.add(m, lathe(rp([(.043, .31), (.043, 1.0), (.0, 1.0)]), 20), steel); k.add(m, lathe(rp([(.05, .92), (.078, .925, .01), (.078, 1.06, .01), (.05, 1.07), (0, 1.07)]), 20), dark)
k.add(m, at(lathe(rp([(0, 0), (.03, 0), (.03, .07), (.055, .075, .006), (.055, .13, .012), (0, .133)]), 14), (.06, 0, .99), (0, pi / 2, 0)), steel)
yk = [(0, 0, 1.05), (0, 0, 1.12), (.10, 0, 1.17), (.36, 0, 1.24), (.545, 0, 1.40), (.565, 0, 1.62), (.565, 0, 1.76)]
for s in (-1, 1):
    k.add(m, sweep(smoothpath([(s * x, y, z) for x, y, z in yk[1:]], 2), rrect(.085, .034, .008, 1), up=(0, 1, 0)), dark)
    k.add(m, at(lathe(rp([(0, -.045), (.05, -.045), (.05, .03), (.072, .035, .008), (.072, .085, .014), (.03, .10, .01), (0, .10)]), 16), (s * .575, 0, 1.76), (0, s * pi / 2, 0)), steel)
k.add(m, ball(.072, 14, 8, c=(0, 0, 1.12)), dark)
# shock mount: two rings, inner clip, elastic cord zigzag
RO, RI = .50, .345
for z in (1.60, 1.92): k.add(m, lathe([(RO + .022 * cos(t), z + .022 * sin(t)) for t in np.linspace(0, tau, 7)[:-1]], 44, close=True), dark)
for i in range(4): a = pi / 4 + i * pi / 2; k.add(m, tube([(RO * cos(a), RO * sin(a), 1.60), (RO * cos(a), RO * sin(a), 1.92)], .016, 8), dark)
for z in (1.68, 1.84): k.add(m, lathe([(RI - .022 + .014 * cos(t), z + .020 * sin(t)) for t in np.linspace(0, tau, 6)[:-1]], 36, close=True), dark)
Z = []; n_ = 16
for i in range(n_):
    a = tau * i / n_; o = i % 2 == 0; z = 1.92 if i % 4 == 0 else 1.60; r = (RO + .028) if o else (RI + .0); zz = z if o else (1.84 if i % 4 == 1 else 1.68); Z.append((r * cos(a), r * sin(a), zz))
k.add(m, tube(smoothpath(Z, 2, True), .0135, 5, closed=True), cord, dens=.9)
for i in range(0, n_, 2): p = Z[i]; a = tau * i / n_; k.add(m, at(lathe([(.024 + .012 * cos(t), .012 * sin(t)) for t in np.linspace(0, tau, 6)[:-1]], 10, close=True), (RO * cos(a), RO * sin(a), p[2]), (pi / 2, 0, a)), rub, dens=.5)
# body and head basket
k.add(m, lathe(rp([(0, 1.36), (.12, 1.36, .02), (.13, 1.40, .01), (.27, 1.44, .03, 3), (.30, 1.50, .02), (.30, 2.02, .006), (.312, 2.03, .006), (.312, 2.075, .006), (.29, 2.085)]), 44), dark, dens=1.2)
k.add(m, lathe(rp([(.295, 2.075), (.295, 2.10), (.292, 2.62), (.285, 2.70, .05, 3), (.245, 2.83, .12, 4), (.12, 2.885, .10, 3), (0, 2.90)]), 44, out_=True), mesh, sharp=0, dens=1.5)
k.add(m, lathe(rp([(.290, 2.40), (.306, 2.402, .005), (.306, 2.432, .005), (.290, 2.434)]), 44), steel)
for a in (0, pi / 2, pi, 3 * pi / 2):
    a += pi / 4; k.add(m, sweep([Vector((r * cos(a), r * sin(a), z)) for r, z in ((.298, 2.08), (.298, 2.40), (.296, 2.62), (.285, 2.74), (.225, 2.848), (.12, 2.892), (0.0, 2.906))], rrect(.032, .014, .0), up=(-sin(a), cos(a), 0)), steel)
# front badge, pad switch, xlr at the bottom, cable into the foot
k.add(m, at(lathe(rp([(0, 0), (.048, 0), (.048, .010, .005), (0, .014)]), 20), (0, -.296, 1.955), (pi / 2, 0, 0)), brass, dens=1.8); k.add(m, at(prism(rrect(.05, .11, .02, 3), .012, .003, 1), (.0, -.292, 1.55), (pi / 2, 0, 0)), steel, dens=1.4); k.add(m, box(.026, .02, .036, .004, 1, 'sw', (0, -.304, 1.565)), rub)
k.add(m, lathe(rp([(0, 1.18), (.055, 1.18, .01), (.066, 1.20, .006), (.066, 1.36), (0, 1.36)]), 18), steel) if 0 else None
cb = smoothpath([(0, .10, 1.37), (0, .17, 1.27), (.02, .27, 1.05), (.03, .25, .75), (.02, .16, .48), (.0, .11, .30)], 4); k.add(m, tube(cb, .027, 6), rub, dens=.6); k.add(m, tube([(0, .075, 1.40), (0, .125, 1.33), (0, .17, 1.265)], [.055, .05, .036], 12), steel)
k.finish(view=(-22, 7), close=(Vector((0, -.3, 2.25)), .5), close2=(Vector((0, -.3, .3)), .6), glow='#dfe9ff')
