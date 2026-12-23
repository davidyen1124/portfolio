"""Hourglass: turned dark wood stained purple, blown glass, sand as its own nodes (page scales them)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('hourglass', 1024, seed=20); lod(.95, 1); f = k.part('frame'); NZ = 1.25; st = k.part('sand_top', (0, 0, NZ)); sb = k.part('sand_bottom', (0, 0, .305))
wd = wood('american_walnut_veneer', .55, (0, pi / 2, 0), '#4a2378', .82, .27, .005, .75, .9, sat=.7, val=1.1, worn='#a97a55'); wflat = wood('american_walnut_veneer', .42, (0, 0, .2), '#4a2378', .82, .27, .005, .75, .9, sat=.7, val=1.1, worn='#a97a55'); br = metal('#b08c48', .28, .1, .6, .8, .5, spot=.3)
def disc(z, flip): pr = [(0, 0), (.64, 0, .02), (.68, .03, .02), (.68, .09, .03), (.62, .12, .015), (.61, .145, .02), (.57, .155, .01), (0, .155)]; return lathe(rp([(q[0], z + (-q[1] if flip else q[1])) + tuple(q[2:]) for q in pr]), 48)
k.add(f, disc(.04, False), wflat); k.add(f, disc(2.46, True), wflat)
for a in (0, 1, 2): t = a * tau / 3 + .5; k.add(f, at(lathe(rp([(0, 0), (.07, 0), (.075, .025, .015), (.055, .045), (0, .045)]), 12), (.5 * cos(t), .5 * sin(t), 0)), wd, dens=.5)
post = rp([(.0, .19), (.075, .19), (.08, .215, .012), (.045, .26, .02), (.085, .34, .05), (.05, .43, .03), (.045, .50, .02), (.066, .78, .3), (.070, 1.13, .2), (.045, 1.19, .02), (.072, 1.25, .035)], n=2); post = post + [(r, 2.5 - z) for r, z in post[::-1][1:]]
for a in range(3): t = a * tau / 3 + pi / 2 + .0; k.add(f, at(lathe(post, 16), (.525 * cos(t), .525 * sin(t), 0)), wd, dens=1.2); 
for z in (.195, 2.285): k.add(f, lathe(rp([(.23, z), (.29, z, .006), (.28, z + .02, .006), (.24, z + .022)], n=1), 32) , br)
# glass bulbs: closed shell
bulb = [(.0, .20)] + [(.30 * sin(min(1, t * 2.6) * pi / 2), .20 + .03 * t) for t in (.15, .3, .45)] + [(.36, .26), (.405, .40), (.42, .56), (.405, .72), (.345, .90), (.25, 1.05), (.14, 1.155), (.07, 1.205), (.042, 1.25)]
half = smoothpath([(r, 0, z) for r, z in bulb[4:]], 2); half = [(.0, .205), (.20, .205), (.30, .215)] + [(p.x, p.z) for p in half]; full = half + [(r, 2.5 - z) for r, z in half[::-1][1:]]
k.special(f, lathe(full, 36), 'glass', sharp=70)
inr = lambda z: np.interp(z, [q[1] for q in half], [q[0] for q in half]) - .016
def sand(n):
    g = n.noise(130, 2, .6); s = n.voro(95, out='Color'); c = n.mix(n.bw(s), '#8d6fc0', '#c3abe6'); c = n.mix(n.ss(g, .62, .72) * .7, c, '#efe6fb'); c = n.mix(n.ss(g, .36, .28) * .6, c, '#5b3d8a'); x, y, z = n.W(); c = n.mix(n.ss(n.noise((2, 2, 34), 3), .5, .7) * .3, c, '#7a5cb0'); return out(c, .82, 0, n.voro(95) * -.0045 + g * .002, 0)
zt = 1.80; top = [(0, zt - .16), (.10, zt - .085), (.22, zt - .03), (float(inr(2.5 - zt)), zt)]; side = [(float(inr(2.5 - z)), z) for z in (1.72, 1.62, 1.52, 1.42, 1.34, 1.28, 1.255)]; k.add(st, lathe(top + side + [(0, 1.252)], 36), sand, dens=1.1)
zb = .50; k.add(sb, lathe([(0, .222), (.29, .222), (float(inr(.26)), .26), (float(inr(.36)), .36), (float(inr(.44)), .44), (float(inr(zb)), zb), (.28, zb + .06), (.14, zb + .165), (.04, zb + .245), (0, zb + .26)], 36), sand, dens=1.1); k.parts['sand_bottom']['p'] = Vector((0, 0, .222))
k.add(sb, tube([(0, 0, zb + .25), (0, 0, 1.0), (0, 0, 1.255)], .008, 6, cap=False), sand, dens=.4)
k.finish(view=(-16, 7), close=(Vector((0, -.3, 1.25)), .5), close2=(Vector((0, -.4, .25)), .45))
