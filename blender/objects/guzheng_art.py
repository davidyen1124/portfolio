"""Lacquer panels of the guzheng: red = lacquer field, green = gold line, blue = dark holes. top.png (cap seen from above), side.png (long side)"""
from PIL import Image, ImageDraw, ImageFilter
from math import *
import os
O = os.path.dirname(os.path.abspath(__file__)) + '/../build/art'; os.makedirs(O, exist_ok=True)
def spiral(d, cx, cy, r, a0, turns, flip, w, s=60):
    p = []
    for i in range(s + 1): t = i / s; a = a0 + flip * turns * tau * t; q = r * (1 - .86 * t); p.append((cx + q * cos(a), cy + q * sin(a)))
    d.line(p, 255, w, 'curve'); x, y = p[-1]; e = w * 1.0; d.ellipse((x - e, y - e, x + e, y + e), 255); return p[0]
def cloud(d, cx, cy, s, fl=1, w=9):
    """ruyi cloud: two facing scrolls, a small head and trailing tails"""
    a = spiral(d, cx - fl * s * .42, cy, s * .36, 0 if fl > 0 else pi, 1.4, -1 * fl, w); b = spiral(d, cx + fl * s * .42, cy, s * .36, pi if fl > 0 else 0, 1.4, 1 * fl, w); spiral(d, cx, cy - s * .44, s * .22, pi / 2, 1.1, 1, w)
    for q, k in ((1, 1), (-1, 1)):
        P = [(cx + q * s * (.78 + .75 * t), cy + s * (.10 + .26 * sin(t * pi * 1.25))) for t in [i / 24 for i in range(25)]]; d.line(P, 255, w, 'curve')
def frame(d, b, r, w, f): d.rounded_rectangle(b, r, f, 255, w) if w else d.rounded_rectangle(b, r, f)
S = 2; W, H = 700 * S, 1040 * S; R, G, B = (Image.new('L', (W, H), 0) for _ in range(3)); r, g, b = map(ImageDraw.Draw, (R, G, B))      # u = along x outwards, v = y
m = 60 * S; frame(r, (m, m, W - m, H - m), 70 * S, 0, 255); frame(g, (m, m, W - m, H - m), 70 * S, 9 * S, 0); frame(g, (m + 24 * S, m + 24 * S, W - m - 24 * S, H - m - 24 * S), 52 * S, 4 * S, 0)
for i, y in enumerate((.25, .5, .75)): cloud(g, W * (.56 if i % 2 else .52), H * y, 128 * S, 1 if i % 2 else -1, 8 * S)
im = Image.merge('RGB', (R, G, B)).resize((W // S, H // S), Image.LANCZOS); im.save(f'{O}/gz_top.png')
W, H = 4096, 160; S = 2; R, G, B = (Image.new('L', (W * S, H * S), 0) for _ in range(3)); r, g, b = map(ImageDraw.Draw, (R, G, B)); q = S
for x0, x1 in ((60, 640), (4096 - 640, 4096 - 60), (1700, 2396)):
    frame(r, (x0 * q, 26 * q, x1 * q, 134 * q), 40 * q, 0, 255); frame(g, (x0 * q, 26 * q, x1 * q, 134 * q), 40 * q, 5 * q, 0); n = 3
    for i in range(n): cloud(g, (x0 + (x1 - x0) * (i + .5) / n) * q, (84) * q, 48 * q, 1 if i % 2 else -1, 4 * q)
for x0, x1 in ((700, 1640), (2456, 3396)): frame(g, (x0 * q, 40 * q, x1 * q, 120 * q), 24 * q, 4 * q, 0)
Image.merge('RGB', (R, G, B)).resize((W, H), Image.LANCZOS).save(f'{O}/gz_side.png')
