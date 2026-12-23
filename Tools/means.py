# Average linear colour of every tiling texture, so a room's tint can BE the surface's average colour (blender/sets.py, Tools/tiles.mjs).
import json, glob, os, numpy as np
from PIL import Image
out = {}
for d in sorted(glob.glob('blender/build/pht/*/1k/diff.jpg')):
    a = np.asarray(Image.open(d).convert('RGB').resize((256, 256)), float) / 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    out[d.split('/')[-3]] = [round(float(v), 4) for v in a.mean((0, 1))]
json.dump(out, open('blender/build/pht/means.json', 'w')); print(len(out))
