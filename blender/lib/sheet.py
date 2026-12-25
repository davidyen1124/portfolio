"""contact sheet: python sheet.py out.jpg <cell width> pictures…"""
import sys
from PIL import Image, ImageDraw
o, s, F = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; L = [Image.open(f).convert('RGB') for f in F]; n = min(len(L), max(1, 1600 // s)); h = max(int(i.height * s / i.width) for i in L); S = Image.new('RGB', (n * s, -(-len(L) // n) * (h + 13)), (30, 30, 30)); d = ImageDraw.Draw(S)
for k, (f, i) in enumerate(zip(F, L)): i = i.resize((s, int(i.height * s / i.width)), Image.LANCZOS); x, y = k % n * s, k // n * (h + 13); S.paste(i, (x, y)); d.text((x + 3, y + h), f.split('/')[-1][:-4], fill=(255, 255, 255))
S.save(o, quality=88); print(o)
