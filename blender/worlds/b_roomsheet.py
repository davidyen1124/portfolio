"""build/b/rooms/*.png → build/b/tex/rooms_diff.png: 4 × 4, each room at its own exposure.  uv run --with pillow --with numpy python blender/worlds/b_roomsheet.py"""
import os, numpy as np
from PIL import Image
B = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build', 'b'); S = Image.new('RGB', (1024, 1024)); DIM = {5: .5, 11: .75, 1: .8, 10: .9, 14: .8, 12: .85}
for i in range(16):
    a = np.asarray(Image.open(f'{B}/rooms/{i:02d}.png').convert('RGB').resize((256, 256), 1), 'f4') / 255; a = a ** 2.2; l = a.max(-1); k = DIM.get(i, 1.) * .85 / max(np.percentile(l, 96), .02); a = a * k; m = np.maximum(a.max(-1, keepdims=True), 1e-6); a = a * np.minimum(1, 1 / m) * (1 - np.clip(m - 1, 0, 1) * 0) ; S.paste(Image.fromarray((a.clip(0, 1) ** (1 / 2.2) * 255).astype('u1')), (i % 4 * 256, i // 4 * 256))
S.save(f'{B}/tex/rooms_diff.png')
