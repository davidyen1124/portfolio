# The rooms' surfaces are photographs of brown, red and green things that get painted another colour. Dividing by the average colour
# alone turns a red cloth's noise green, so the photo is first brought to a neutral grey with its own light and dark:
#   grain  how much of the light-dark contrast stays, hue  how much of the colour variation stays.
# blender/build/pht/<id>/1k/diff.jpg → .cache/t/<id>_c.png + .cache/t/means.json          uv run --with pillow --with numpy python Tools/neutral.py
import json, os, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
GRAIN = dict(quatrefoil_jacquard_fabric=.55, velour_velvet=.7, painted_concrete=.42, wood_table_001=.8, blue_plaster_wall=.8, dirty_carpet=.9, square_tiles_03=.6, painted_brick=.85)
HUE = dict(quatrefoil_jacquard_fabric=0, velour_velvet=0, painted_concrete=.15, wood_table_001=.35, wood_table_worn=.5, dark_wood=.4, painted_brick=.2, painted_plaster_wall=.4, blue_plaster_wall=.3, square_tiles_03=.25, dirty_carpet=.3, black_painted_planks=.4)
ids = sorted({m[0] for r in json.load(open('src/rooms.json')) for m in r['mat'].values()}); os.makedirs('.cache/t', exist_ok=True)
def one(i):
    a = np.asarray(Image.open(f'blender/build/pht/{i}/1k/diff.jpg').convert('RGB').resize((1024, 1024), Image.LANCZOS), np.float32) / 255
    a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) + 1e-4
    r = a / a.mean((0, 1)); l = r @ np.array([.3, .5, .2], np.float32); c = np.clip(r / l[..., None], .3, 3)
    o = l[..., None] ** GRAIN.get(i, .9) * c ** HUE.get(i, .8); o *= .34 / o.mean((0, 1)); o = np.clip(o, 0, 1); m = o.mean((0, 1))
    s = np.where(o <= .0031308, o * 12.92, 1.055 * o ** (1 / 2.4) - .055); Image.fromarray((s * 255 + .5).astype(np.uint8)).save(f'.cache/t/{i}_c.png'); return i, [round(float(v), 4) for v in m]
with ThreadPoolExecutor(5) as ex: means = dict(ex.map(one, ids))
json.dump(means, open('.cache/t/means.json', 'w')); print(len(means), means)
