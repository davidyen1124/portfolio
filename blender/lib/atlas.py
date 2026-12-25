"""Puts the rendered plates into their atlases (colour pushed out under the clear pixels, so that no dark edge appears).  Run by w.sh <id> plates"""
import os, sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
B = f"{os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))}/blender/build/{sys.argv[1]}"; M = json.load(open(f'{B}/meta.json'))
import cv2
for a, P in M['plates'].items():
    A = np.zeros((P['h'], P['w'], 4)); cov = np.zeros(A.shape[:2], bool)
    for k, it in P['items'].items():
        for i, c in enumerate(it['cards']):
            f = f'{B}/plates/{a}__{k}__{i}.png'
            if not os.path.exists(f): print('missing', f); continue
            im = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype('f8') / 65535; im = im[..., [2, 1, 0, 3]]; x, y, w, h = c['rect']; lin = np.where(im[..., :3] <= .04045, im[..., :3] / 12.92, ((im[..., :3] + .055) / 1.055) ** 2.4); pm = np.dstack([lin * im[..., 3:], im[..., 3:]]); pm = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA); al = pm[..., 3]; col = pm[..., :3] / np.maximum(al, 1e-4)[..., None]
            ok = (al > .3) & (col.max(-1) > .0016)      # black = the inside of a trunk that a slice cut open: takes its neighbours' colour
            if ok.any(): idx = nd.distance_transform_edt(~ok, return_indices=True, return_distances=False); col = col[idx[0], idx[1]]
            s = np.where(col <= .0031308, col * 12.92, 1.055 * np.maximum(col, 1e-9) ** (1 / 2.4) - .055); al = np.clip(al * 1.15, 0, 1); al[al < .04] = 0; A[y:y + h, x:x + w] = np.dstack([s, al]); cov[y:y + h, x:x + w] = True
            hi = float((col.max(-1)[ok] > .98).mean()) if ok.any() else 0; print(a, k, i, 'covered', round(float(ok.mean()), 2), 'mean', [round(float(v), 3) for v in col[ok].mean(0)] if ok.any() else None, 'too bright', round(hi, 3))
    e = ~cov; idx = nd.distance_transform_edt(e, return_indices=True, return_distances=False); A[..., :3] = A[idx[0], idx[1], :3]
    Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(f'{B}/tex/{a}_diff.png'); print('ATLAS', a, A.shape)
