"""Side, nose and end drawings of the train: red = red paint, green = grooves and gaps, blue = raised (rivets, louvres, corrugation)"""
from PIL import Image, ImageDraw, ImageFilter
from math import *
import os
O = os.path.dirname(os.path.abspath(__file__)) + '/../build/art'; os.makedirs(O, exist_ok=True); S = 2
class Art:
    def __init__(s, x0, x1, z0, z1, ppu): s.x0, s.z1, s.p = x0, z1, ppu * S; s.sz = (round((x1 - x0) * s.p), round((z1 - z0) * s.p)); s.im = [Image.new('L', s.sz, 0) for _ in range(3)]; s.R, s.G, s.B = map(ImageDraw.Draw, s.im)
    def q(s, x, z): return ((x - s.x0) * s.p, (s.z1 - z) * s.p)
    def line(s, d, pts, w, v=255): d.line([s.q(*a) for a in pts], v, max(1, round(w * s.p)), 'curve')
    def rect(s, d, x0, z0, x1, z1, r=0, v=255, w=0):
        b = (*s.q(x0, z1), *s.q(x1, z0)); W = max(1, round(w * s.p)) if w else 0; d.rounded_rectangle(b, r * s.p, None if w else v, v if w else None, W)
    def rivets(s, a, b, step, r=.007):
        n = max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / step))
        for i in range(n + 1): x, y = s.q(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); s.B.ellipse((x - r * s.p, y - r * s.p, x + r * s.p, y + r * s.p), 235)
    def louvre(s, x0, z0, x1, z1, step=.034):
        s.rect(s.G, x0 - .012, z0 - .012, x1 + .012, z1 + .012, .01, 255, .007); n = round((z1 - z0) / step)
        for i in range(n): z = z0 + (i + .5) * (z1 - z0) / n; s.rect(s.B, x0 + .012, z - step * .12, x1 - .012, z + step * .30, .004, 230); s.rect(s.G, x0 + .012, z - step * .42, x1 - .012, z - step * .14, .002, 240)
    def flute(s, x0, z0, x1, z1, step=.036):
        n = round((z1 - z0) / step)
        for i in range(n): z = z0 + (i + .5) * (z1 - z0) / n; s.rect(s.B, x0, z - step * .26, x1, z + step * .26, .005, 170)
    def save(s, n): Image.merge('RGB', [i.resize((s.sz[0] // S, s.sz[1] // S), Image.LANCZOS) for i in s.im]).save(f'{O}/{n}.png')
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
# ─── loco side, nose at the right
a = Art(-2.6, 2.6, .36, 1.54, 400); X = [-2.6 + 5.2 * i / 160 for i in range(161)]; lo = lambda x: .86 - .22 * sm(x, .7, 1.9); hi_ = lambda x: 1.08 - .10 * sm(x, .7, 1.9)
a.R.polygon([a.q(x, hi_(x)) for x in X] + [a.q(x, lo(x)) for x in X[::-1]], 255); a.line(a.R, [(x, lo(x) - .045) for x in X], .018); a.line(a.R, [(x, hi_(x) + .04) for x in X], .012)
a.flute(-2.52, .44, 1.18, .74); 
for x in (-2.52, -1.72, -.92, -.12, .66, 1.22): a.line(a.G, [(x, .38), (x, 1.50)], .009); a.rivets((x - .025, .42), (x - .025, 1.46), .055); a.rivets((x + .025, .42), (x + .025, 1.46), .055)
a.line(a.G, [(-2.6, 1.40), (1.75, 1.40)], .006); a.rivets((-2.55, 1.425), (1.7, 1.425), .06); a.rivets((-2.55, .405), (2.2, .405), .06)
for x0, x1 in ((-2.38, -1.86), (-1.58, -1.06)): a.louvre(x0, 1.14, x1, 1.35)
for x0 in (-.78, -.40, .02, .34): a.louvre(x0, 1.15, x0 + .26, 1.34)
for x0, x1 in ((1.27, 1.55), (-2.22, -1.96) if False else (1.27, 1.55)): a.rect(a.G, x0, .43, x1, 1.40, .03, 255, .011); a.rect(a.B, x0 + .20, .80, x0 + .25, .83, .005, 255); [a.rivets((x0 - .012, z), (x0 - .012, z + .05), .025, .010) for z in (.5, .9, 1.28)]
a.rect(a.G, -.80, .50, -.30, .72, .02, 255, .008); a.save('loco_side')
# ─── loco nose, seen from the front (y, z)
a = Art(-.62, .62, .36, 1.54, 400); a.rect(a.R, -.62, .64, .62, .98); a.rect(a.R, -.62, .586, .62, .604); a.rect(a.R, -.62, 1.014, .62, 1.026); a.rect(a.G, -.13, .44, .13, 1.03, .02, 255, .010); a.rivets((-.5, .42), (.5, .42), .05); a.rivets((-.16, .46), (-.16, 1.0), .05); a.rivets((.16, .46), (.16, 1.0), .05); a.louvre(-.46, .455, -.20, .555, .026); a.louvre(.20, .455, .46, .555, .026); a.rect(a.B, .07, .74, .10, .80, .004, 255); a.save('loco_nose')
# ─── car side
a = Art(-2.6, 2.6, .28, 1.62, 400); a.rect(a.R, -2.6, .885, 2.6, .955); a.rect(a.R, -2.6, .855, 2.6, .867); a.rect(a.R, -2.6, 1.385, 2.6, 1.425); a.flute(-2.50, .34, -.56, .47); a.flute(.56, .34, 2.50, .47)
for x in (-2.54, -1.88, -1.22, -.55, .55, 1.22, 1.88, 2.54): a.line(a.G, [(x, .30), (x, 1.44)], .007); a.rivets((x - .02, .33), (x - .02, 1.43), .05, .006); a.rivets((x + .02, .33), (x + .02, 1.43), .05, .006)
a.rivets((-2.5, .835), (2.5, .835), .05, .006); a.rivets((-2.5, 1.365), (2.5, 1.365), .05, .006); a.rivets((-2.5, 1.445), (2.5, 1.445), .05, .006); a.line(a.G, [(-2.6, 1.462), (2.6, 1.462)], .006)
a.rect(a.G, -.44, .31, .44, 1.33, .03, 255, .012); a.line(a.G, [(0, .31), (0, 1.33)], .012)
for s in (-1, 1): a.rect(a.G, min(s * .03, s * .41), .40, max(s * .03, s * .41), .80, .02, 130, .006); a.rect(a.B, s * .06 - .012, .86, s * .06 + .012, 1.0, .006, 255)
a.save('car_side')
a = Art(-.62, .62, .28, 1.62, 300); a.rect(a.R, -.62, .885, .62, .955); a.rect(a.R, -.62, 1.385, .62, 1.425); a.rect(a.G, -.18, .34, .18, 1.12, .02, 255, .012); a.rivets((-.5, .34), (-.5, 1.4), .05); a.rivets((.5, .34), (.5, 1.4), .05); a.rivets((-.24, .34), (-.24, 1.2), .05); a.rivets((.24, .34), (.24, 1.2), .05); a.save('car_end')
