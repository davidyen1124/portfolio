"""Digit band for the counter wheels: 0-9 upright, stacked from the bottom up (0 at the bottom), and small maker-less scale plate"""
from PIL import Image, ImageDraw, ImageFont
import os
H = os.path.dirname(os.path.abspath(__file__)); O = f'{H}/../build/art'; os.makedirs(O, exist_ok=True); W, C = 300, 256
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf', 236); im = Image.new('L', (W, C * 10), 0); d = ImageDraw.Draw(im)
for i in range(10):
    y = C * (9 - i) + C / 2; d.text((W / 2, y), str(i), 255, font=f, anchor='mm')
im.save(f'{O}/digits.png')
