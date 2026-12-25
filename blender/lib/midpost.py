"""haze + colour pushed out under clear pixels: out/mid<i>.png -> out/mid<i>_f.png"""
import sys, os, json, glob, numpy as np, cv2
from scipy import ndimage as nd
B = f"{os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))}/blender/build/{sys.argv[1]}/out"; i = sys.argv[2]; d = json.load(open(f'{B}/mid{i}.json')); a = cv2.imread(f'{B}/mid{i}.png', cv2.IMREAD_UNCHANGED).astype('f4') / 65535; h = d.get('haze')
c = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4)
if h:
    k = h[1]; m = sorted(glob.glob(f'{B}/mist{i}*.exr'))
    if d.get('mist') and m:
        import OpenEXR; ch = OpenEXR.File(m[-1]).channels(); z = list(ch.values())[0].pixels.astype('f4'); z = z[..., 0] if z.ndim == 3 else z; k = (np.clip(z, 0, 1) * h[1])[..., None]
    rg = json.load(open(f'{B}/../meta.json')).get('light', {}).get('mid_range') or 1; c = c * (1 - k) + np.array(h[0][::-1], 'f4') / rg * k
al = a[..., 3]; ok = al > .5
if not ok.all(): ix = nd.distance_transform_edt(~ok, return_indices=True, return_distances=False); soft = c[ix[0], ix[1]]; c = np.where(ok[..., None], c, soft)
s = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); cv2.imwrite(f'{B}/mid{i}_f.png', (np.clip(np.dstack([s, al]), 0, 1) * 255 + .5).astype('u1'))
