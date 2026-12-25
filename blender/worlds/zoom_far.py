"""The skyline behind the rooftops: towers and sky out of shanghai_bund_16k, nothing below them (there are people on the promenade).  -> build/zoom/tex/far.hdr, exactly the page's far view (100 x 62 degrees)
uv run --with numpy --with opencv-python-headless python blender/worlds/zoom_far.py"""
import os, cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = f'{R}/blender/build/zoom/tex'; os.makedirs(O, exist_ok=True)
A = cv2.imread(f'{R}/assets/ph/hdri/shanghai_bund_16k.hdr', cv2.IMREAD_UNCHANGED); h, w = A.shape[:2]; W, H = 3072, 1550; U0 = 1240 / 2000 * w; DROP = 3.5; CUT = 1.15
x, y = np.meshgrid(((np.arange(W) + .5) / W * 2 - 1) * np.tan(np.radians(50)), (1 - (np.arange(H) + .5) / H * 2) * np.tan(np.radians(50)) * H / W); az = np.arctan2(x, 1); el = np.degrees(np.arctan2(y, np.hypot(x, 1))) + DROP * np.cos(az)
v = (.5 - np.maximum(el, CUT) / 180) * h; m = cv2.remap(A, ((U0 + az / (2 * np.pi) * w) % w).astype('f4'), v.astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP).clip(0)
m = np.minimum(m, 6.); b = cv2.GaussianBlur(m, (0, 0), 1.3); m = (m + (m - b) * .45).clip(0); z = m[(el > 3) & (el < 14)]; base = np.median(z, 0) * np.array([1.0, .8, 1.05]); t = np.clip((el - CUT) / 1.9, 0, 1)[..., None]; t = t * t * (3 - 2 * t)
fall = np.clip((el + 26) / 27, .25, 1)[..., None]; out = m * t + base * fall * 1.25 * (1 - t); cv2.imwrite(f'{O}/far.hdr', out.astype('f4')); cv2.imwrite(f'{O}/far.jpg', np.clip(out * .5, 0, 1) ** (1 / 2.2) * 255); print('far', base)
