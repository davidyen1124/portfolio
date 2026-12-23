"""Litho print for the tin robot: body front (x -.55….55, z .35…1.45), body side, head front (x -.62….62, z 1.32…2.12)."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'art'); os.makedirs(D, exist_ok=True)
CR, BL, NA, RD, YE = '#eadfc4', '#9cbccb', '#31495c', '#b8382b', '#d9a63a'
def rivet(d, x, y, r=9, c=NA): d.ellipse((x - r, y - r, x + r, y + r), fill='#c9d3d2', outline=c, width=2); d.ellipse((x - r * .55, y - r * .6, x + r * .1, y + r * .05), fill='#f7f5ec')
def panel(d, b, r, fill, line=NA, w=5, gap=12):
    d.rounded_rectangle(b, r, fill=fill, outline=line, width=w); q = (b[0] + gap, b[1] + gap, b[2] - gap, b[3] - gap); d.rounded_rectangle(q, max(4, r - gap), outline=line, width=2)
def dial(d, x, y, r, a, ticks=11):
    d.ellipse((x - r, y - r, x + r, y + r), fill=NA); d.ellipse((x - r * .9, y - r * .9, x + r * .9, y + r * .9), fill='#f4ecd6')
    for i in range(ticks): t = math.radians(210 - 240 * i / (ticks - 1)); s = .66 if i % 5 == 0 else .74; d.line((x + r * s * math.cos(t), y - r * s * math.sin(t), x + r * .84 * math.cos(t), y - r * .84 * math.sin(t)), fill=NA if i < 8 else RD, width=7 if i % 5 == 0 else 4)
    d.arc((x - r * .58, y - r * .58, x + r * .58, y + r * .58), 300, 390, fill=RD, width=10); t = math.radians(a); d.line((x - r * .14 * math.cos(t), y + r * .14 * math.sin(t), x + r * .66 * math.cos(t), y - r * .66 * math.sin(t)), fill=RD, width=8); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=NA)
S = 2048; U = S / 1.1
def P(x, z): return (x + .55) * U, (1.45 - z) * U
i = Image.new('RGB', (S, S), BL); d = ImageDraw.Draw(i)
a = P(-.41, 1.31); b = P(.41, .70); panel(d, (*a, *b), 60, CR)
for sx, an in ((-1, 128), (1, 62)): dial(d, *P(sx * .265, 1.175), 158, an)
x, y = P(0, 1.17); d.ellipse((x - 205, y - 205, x + 205, y + 205), outline=RD, width=9) if 0 else None
a = P(-.34, .985); b = P(.34, .885); panel(d, (*a, *b), 30, BL, w=4, gap=9)
for q, c in enumerate((RD, YE, '#4d8a6b', RD, YE, '#4d8a6b', RD)): x, y = P(-.285 + q * .095, .935); d.ellipse((x - 37, y - 37, x + 37, y + 37), fill=NA); d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=c); d.ellipse((x - 18, y - 20, x - 2, y - 6), fill='#f5e9d0')
for q in range(5): a = P(-.30, .845 - q * .026); b = P(.30, .833 - q * .026); d.rounded_rectangle((*a, *b), 9, fill=NA)
for q in range(12):
    for z in (1.345, .665): rivet(d, *P(-.46 + q * .92 / 11, z))
for q in range(1, 9):
    for x in (-.46, .46): rivet(d, *P(x, .665 + q * .68 / 9))
i.filter(ImageFilter.GaussianBlur(1.1)).save(f'{D}/robot_front.png')
i = Image.new('RGB', (S, S), BL); d = ImageDraw.Draw(i); a = P(-.2, 1.28); b = P(.2, .73); panel(d, (*a, *b), 40, BL)
for q in range(9): a = P(-.14, 1.21 - q * .05); b = P(.14, 1.192 - q * .05); d.rounded_rectangle((*a, *b), 14, fill=NA); d.line((a[0] + 10, a[1] - 4, b[0] - 10, a[1] - 4), fill=CR, width=4)
for q in range(6):
    for z in (1.345, .665): rivet(d, *P(-.25 + q * .1, z))
i.filter(ImageFilter.GaussianBlur(1.1)).save(f'{D}/robot_side.png')
S = 2048; U = S / 1.24
def P(x, z): return (x + .62) * U, (2.34 - z) * U
i = Image.new('RGB', (S, S), CR); d = ImageDraw.Draw(i); a = P(-.62, 1.565); d.rectangle((0, a[1], S, S), fill=BL); d.line((0, a[1], S, a[1]), fill=NA, width=6); d.line((0, a[1] - 16, S, a[1] - 16), fill=NA, width=3)
for q in range(13): rivet(d, *P(-.51 + q * 1.02 / 12, 1.525), 8)
a = P(-.505, 2.005); b = P(.505, 1.60); d.rounded_rectangle((*a, *b), 120, outline=NA, width=5); d.rounded_rectangle((a[0] - 14, a[1] - 14, b[0] + 14, b[1] + 14), 134, outline=RD, width=4)
i.filter(ImageFilter.GaussianBlur(1.1)).save(f'{D}/robot_head.png')
