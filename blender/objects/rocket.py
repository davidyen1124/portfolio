"""Firework rocket: red and white spiral paper tube, card nose cone, stick bound on with twine, fuse; singed at the foot. Ends in its stick: put it into something."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('rocket', 512, 4, seed=31); p = k.part('rocket'); R0, Z0, Z1 = .27, 1.04, 2.02
def wrap(n):
    x, y, z = n.L(); an = n.m('ARCTAN2', y, x) / tau; v = z * 1.75 - an + n.noise(2, 2) * .02; f = n.abs(n.m('FRACT', v) - .5); red = n.ss(f, .262, .25); hv = z - Z0; g = n.noise(3, 5, .6); c = n.mix(red, n.mix(g, '#ddd2ba', '#efe7d5'), n.mix(g, '#a81b1a', '#c42a22')); reg = n.ss(n.abs(f - .256), .012, .004); c = n.mix(reg * .5, c, '#e08a72')
    fb = n.noise((60, 60, 18), 4, .75); c = n.mix(n.ss(fb, .55, .8) * .2, c, '#cbb79a'); s = n.gr('scratch', .8); c = n.mix(s * .5, c, '#e6d9c2'); c = n.mix(n.ss(n.gr('dust', 1.2), .2, .8) * .4, c, '#8a7358'); e = n.edge(.03); c = n.mix(e * .5, c, '#d9c9ae'); seam = n.ss(n.abs(n.m('FRACT', v * 1. + .13) - .5), .008, .003); c = n.mix(seam * .35, c, '#5c3a2a')
    si = n.ss(z + (n.noise(5, 5, .65) - .5) * .55 + (n.noise(17, 3) - .5) * .10, Z0 + .30, Z0 - .02); c = n.mix(n.clamp(si * 1.1) * .9, c, n.mix(n.noise(14, 4), '#1a120d', '#3c2818')); br = n.ss(si, .02, .25) * n.ss(si, .7, .3); c = n.mix(br * .5, c, '#7a4a1e'); c = n.mix(n.cav(.08) * .5, c, '#2a1c12')
    return out(c, n.clamp(.60 + si * .3 + (fb - .5) * .1 - red * .12), 0, fb * .001 + seam * .003 + n.noise(4, 3) * .010 + red * .0008, 0)
body = lathe(rp([(R0 - .035, Z0 + .16), (R0 - .035, Z0, .004), (R0, Z0, .006), (R0 + .002, (Z0 + Z1) / 2), (R0, Z1 - .02), (R0 - .02, Z1)], n=1), 40); deform(body, lambda v: Vector((v.x * (1 + .012 * sin(v.z * 5)), v.y * (1 - .014 * sin(v.z * 4 + 1)), v.z))); k.add(p, body, wrap, dens=1.2)
k.add(p, lathe([(R0 - .02, Z0 + .10), (.09, Z0 + .11), (.075, Z0 + .13), (0, Z0 + .14)], 24), lambda n: out(n.mix(n.noise(20, 5, .7), '#2b231d', '#6d6258'), .95, 0, n.noise(22, 5, .7) * .02, 0), dens=.8)      # clay plug
def cone(n):
    x, y, z = n.L(); d = paper('#b3211d', .5, .4, .02, .5, .5, '#3d0f0c')(n); s = n.gr('scratch', .8); d['color'] = n.mix(s * .5, d['color'], '#dcae9c'); d['color'] = n.mix(n.edge(.03) * .6, d['color'], '#e2cdb4'); an = n.m('ARCTAN2', y, x); sm = n.ss(n.abs(an - 1.2), .035, .015); d['color'] = n.mix(sm * .5, d['color'], '#5c100e'); d['bump'] = d['bump'] + n.ss(an, 1.18, 1.2) * .004; return d
co = lathe(rp([(R0 - .02, Z1 + .02), (R0 + .115, Z1 - .012), (R0 + .122, Z1 - .004), (.02, 2.585, .02), (0, 2.60)], n=2), 40); deform(co, lambda v: Vector((v.x + .012 * smst(v.z, 2.3, 2.6), v.y, v.z + .008 * sin(3 * atan2(v.y, v.x))))); k.add(p, co, cone, dens=1.2)
# stick at the back right, bound with twine
stickm = wood('white_maple_veneer', .8, rough=.7, varnish=False, wear=.1, dust=.1, tint='#d9b98a', tfac=.5); sx, sy = .19, .23; st = box(.062, .052, 1.86, .006, 1, 'stick', (sx + .02, sy, .93)); rough_up(st, .006, 2); k.add(p, st, stickm)
def twine(n): x, y, z = n.L(); w = n.sin((x + y + z * .6) * 260); c = n.mix(w * .5 + .5, '#8a6a42', '#c3a273'); return out(n.mix(n.cav(.05) * .6, c, '#3a2817'), .9, 0, w * .0025, 0)
hull = [(R0 * cos(t), R0 * sin(t)) for t in np.linspace(radians(80), radians(-260 + 360 - 330), 2)] 
for zc in (1.30, 1.66):
    for i in range(4):
        a = [(R0 + .010) * Vector((cos(t), sin(t), 0)) for t in np.linspace(radians(72), radians(395) , 20)]; pts = [Vector((q.x, q.y, zc + i * .026 + .006 * sin(j))) for j, q in enumerate(a)] + [Vector((sx + .066, sy - .02, zc + i * .026)), Vector((sx + .062, sy + .034, zc + i * .026)), Vector((sx - .02, sy + .036, zc + i * .026))]; k.add(p, tube(pts, .013, 4, True), twine, dens=.5, sharp=0)
# fuse: green safety fuse out of the plug, curling on the ground
fu = smoothpath([(0, 0, Z0 + .16), (.0, -.02, Z0 - .06), (-.05, -.08, Z0 - .20), (-.01, -.17, Z0 - .34), (.10, -.20, Z0 - .40), (.19, -.18, Z0 - .34), (.24, -.20, Z0 - .24)], 5)
def fuse(n): x, y, z = n.L(); d = twine(n); e = n.ss(x, .19, .23); d['color'] = n.mix(e, n.mix(.65, d['color'], '#5a6a3c'), '#17110d'); return d
k.add(p, tube(fu, .024, 7), fuse, dens=.9, sharp=0)
k.finish(view=(-20, 8), close=(Vector((0, -.1, 2.2)), .45), close2=(Vector((0, -.15, .95)), .45), margin=.006)
