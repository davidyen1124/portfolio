"""Surfaces of the suburb.  blender/w.sh houzz tex"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))
from tex import *
G = (-.42, .5, .75)      # the sun seen by flat ground (picture up = away from the camera): from the front left
G = (-.45, -.5, .74); W = (-.45, .74, .5)          # ground, walls that face the street
def clap(n, boards, dark=.42, lap=.12):
    """painted boards lapping over each other: lighter at the lower edge that sticks out, a shadow under it"""
    y = (np.arange(n) + .5) / n * boards % 1; s = .93 + .11 * y; s = np.where(y < lap, dark + (1 - dark) * (y / lap) ** 1.3, s); s = np.where(y > .965, 1.16, s); return s[:, None, None]
def boards(k, **a): return lambda d: d * clap(d.shape[0], k, **a) * (1 + .05 * (np.repeat(np.random.default_rng(3).random(k), -(-d.shape[0] // k))[: d.shape[0], None, None] - .5))
def joints(d):
    """expansion joints of a cast sidewalk: a groove at the left edge of the tile, dirt around it"""
    n = d.shape[1]; x = np.minimum(np.arange(n), n - np.arange(n)) / n; return d * (1 - .62 * np.exp(-(x / .0035) ** 2) - .12 * np.exp(-(x / .03) ** 2))[None, :, None]
def lawn(d):
    n = d.shape[0]; b = blobs(n, 7, 3)[..., None]; g = d.mean(-1, keepdims=True) / d.mean(); a, c = lin(np.array([96, 128, 42]) / 255.), lin(np.array([132, 148, 62]) / 255.); return (a * (1 - b) + c * b) * (.35 + .65 * g ** 1.25)
def shingle(d): return d * (.8 + .4 * blobs(d.shape[0], 9, 5)[..., None])
run([S('asphalt', 'asphalt_04', tint=(128, 127, 126), keep=1.5, light=G, bump=1.6, stain=.12, maps=''), S('asphalt_old', 'asphalt_02', tint=(116, 115, 113), keep=1.05, light=G, bump=1.2), S('concrete', 'concrete_floor_worn_001', tint=(176, 171, 160), keep=1.7, light=G, bump=1.6, stain=.1, f=joints),
    S('curb', 'brushed_concrete', 512, tint=(170, 165, 154), keep=1.3, light=G), S('lawn', 'leafy_grass', light=G, bump=1.3, f=lawn), S('mulch', 'wood_chips', 512, tint=(94, 66, 46), keep=1.3, light=G, bump=1.4), S('paint_white', 'stained_pine', 512, tint=(232, 229, 220), keep=.5),
    S('clap_cream', 'stained_pine', tint=(233, 222, 188), keep=.35, f=boards(12)), S('clap_blue', 'stained_pine', tint=(122, 146, 160), keep=.35, f=boards(12)), S('clap_pink', 'stained_pine', tint=(222, 160, 164), keep=.35, f=boards(12)),
    S('shake', 'roof_slates_02', tint=(136, 122, 104), keep=1.1, light=W, bump=1.2), S('brick', 'large_red_bricks', gain=.9, sat=.85, light=W, bump=1.1), S('roof_grey', 'grey_roof_01', tint=(104, 104, 106), keep=1., f=shingle), S('roof_brown', 'grey_roof_01', tint=(122, 92, 74), keep=1., f=shingle),
    S('stucco', 'white_stucco', 512, tint=(222, 214, 198), keep=2.5, light=W, bump=2.), S('cedar', 'raw_plank_wall', tint=(162, 110, 70), keep=1., light=W), S('timber', 'wood_planks', 512, tint=(74, 52, 40), keep=1.1, light=W),
    S('plaster', 'white_plaster_02', 512, tint=(206, 196, 180), keep=.7), S('sage', 'white_plaster_02', 512, tint=(156, 168, 150), keep=.7), S('bluewall', 'white_plaster_02', 512, tint=(150, 168, 186), keep=.7), S('floor', 'oak_wood_planks', tint=(168, 116, 74), keep=1.2), S('wood', 'lacquered_cherry_wood', 512, tint=(128, 78, 48), keep=1.2), S('pine', 'raw_plank_wall', 512, tint=(196, 160, 112), keep=.9), S('ply', 'plywood', 512, tint=(196, 160, 112), keep=1.),
    S('tile', 'long_white_tiles', 512, tint=(196, 212, 206), keep=1.2), S('floortile', 'square_tiled_wall', 512, tint=(208, 206, 198), keep=1.), S('marble', 'marble_01', 512, gain=1.05), S('velvet', 'velour_velvet', 512, tint=(46, 92, 52), keep=1.2, maps='n'), S('linen', 'rough_linen', 512, tint=(226, 214, 190), keep=1.), S('quilt', 'gingham_check', 512, tint=(120, 140, 176), keep=.9), S('rugtex', 'quatrefoil_jacquard_fabric', 512, tint=(150, 58, 48), keep=1.3), S('leather', 'brown_leather', 512, tint=(98, 54, 34), keep=1.2, maps='n') if os.path.exists(f'{P}/brown_leather') else S('leather', 'velour_velvet', 256, tint=(98, 54, 34)),
    S('cardboard', 'plywood', 256, tint=(190, 146, 96), keep=.35), S('insul', 'wool_boucle' if os.path.exists(f'{P}/wool_boucle') else 'velour_velvet', 256, tint=(232, 170, 172), keep=1.6)])
# ---- drawn here: a window pane with curtains and the street in it, two paintings, a rug, the lever's plate, the green sofa
def grid(w, h): return np.meshgrid((np.arange(w) + .5) / w, 1 - (np.arange(h) + .5) / h)
def pane():
    w = h = 512; x, y = grid(w, h); d = np.zeros((h, w, 3)); d[:] = (.012, .013, .014); d += np.exp(-((x - .5) / .35) ** 2 - ((y - .35) / .4) ** 2)[..., None] * np.array([.03, .024, .016])
    e = .27 - .1 * np.sin(np.clip(y, 0, 1) * 3.1) * (y < .75); c = np.clip((e - np.minimum(x, 1 - x)) / .012, 0, 1); f = .55 + .45 * np.sin(np.minimum(x, 1 - x) * 95 + np.sin(y * 5) * .6); d = d * (1 - c[..., None]) + c[..., None] * (np.array([.36, .33, .27]) * (.25 + .5 * f)[..., None]); v = np.clip((y - .9) / .01, 0, 1)[..., None]; d = d * (1 - v) + v * .3
    b = blobs(512, 5, 4); sk = np.clip((y - .42 - .22 * b) / .06, 0, 1) * (.5 + .5 * blobs(512, 4, 9)); d = d * (1 - .35 * sk[..., None]) + sk[..., None] * np.array([.10, .15, .215]); d += (np.clip(.42 + .22 * b - y, 0, 1) * .05)[..., None] * np.array([.5, .8, .3]); save(enc(d), f'{O}/window_diff.jpg')
pane()
def art():
    n = 512; o = np.zeros((n, 2 * n // 2 * 2, 3))[:n, :n]; h = n // 2; x, y = grid(h, h); r = np.random.default_rng(5)
    def hills(sky0, sky1, cols, seed):
        d = np.array(sky0) * y[..., None] + np.array(sky1) * (1 - y[..., None]); b = blobs(256, 6, seed); d = d + (np.clip(b - .55, 0, 1) * 1.1)[..., None] * .6
        for i, c in enumerate(cols): l = .58 - i * .13 + .07 * np.sin(x * (4 + i * 2.3) + seed + i) + .03 * np.sin(x * 17 + i * 3); m = np.clip((l - y) * 60, 0, 1)[..., None]; d = d * (1 - m) + m * np.array(c) * (.7 + .6 * blobs(256, 12 + 4 * i, seed + i)[..., None])
        d *= .85 + .3 * nd.gaussian_filter(r.random((256, 256)), (.4, 2.2))[..., None]; return d
    o = np.zeros((512, 512, 3)); o[:256, :256] = hills((.25, .38, .55), (.8, .62, .38), ((.16, .24, .2), (.2, .27, .08), (.32, .28, .06), (.1, .13, .04)), 2); o[:256, 256:] = hills((.45, .52, .56), (.75, .7, .6), ((.3, .36, .4), (.12, .22, .26), (.24, .3, .16), (.36, .28, .14)), 7); o[256:] = .3; save(enc(o), f'{O}/pics_diff.jpg')
art()
def rug():
    n = 512; x, y = grid(n, n); u, v = np.abs(x * 2 - 1), np.abs(y * 2 - 1); m = np.maximum(u, v); C = [np.array(c) for c in ((.22, .028, .022), (.02, .04, .1), (.52, .36, .2), (.07, .1, .07))]; d = np.zeros((n, n, 3)) + C[0]; dia = (np.abs((x * 8) % 1 - .5) + np.abs((y * 8) % 1 - .5)); d[dia < .3] = C[1]; d[dia < .17] = C[2]; d[np.abs(dia - .47) < .03] = C[2]
    k = (np.abs((x * 3) % 1 - .5) + np.abs((y * 3) % 1 - .5)); d[k < .2] = C[3]; d[np.abs(k - .2) < .03] = C[2]; b = m > .74; d[b] = C[1]; t = (np.sin((x + y) * 80) * np.sin((x - y) * 80) > .25); d[b & t] = C[0]; d[(m > .74) & (m < .77)] = C[2]; d[(m > .93) & (m < .955)] = C[2]; w = np.random.default_rng(1).random((n, n)); d *= (.7 + .45 * nd.gaussian_filter1d(w, 1.5, 1) + .15 * (np.arange(n) % 2)[:, None])[..., None] * (.75 + .5 * blobs(n, 6, 3))[..., None]; save(enc(d), f'{O}/rug_diff.jpg')
rug()
def plate():
    from PIL import ImageDraw, ImageFont
    i = Image.new('RGB', (512, 264), (206, 206, 200)); q = ImageDraw.Draw(i); f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 150); q.rectangle((14, 14, 497, 249), outline=(30, 32, 36), width=6); q.line((256, 40, 256, 224), fill=(30, 32, 36), width=8)
    for t, x in (('A', 74), ('B', 438)): q.text((x, 132), t, font=f, fill=(24, 26, 30), anchor='mm')
    a = lin(np.asarray(i) / 255.) * (.75 + .35 * blobs(512, 9, 2)[:264])[..., None]; save(enc(a), f'{O}/plate_diff.jpg')
plate()
def green(src_, out, col, k=1.):
    import glob
    p = glob.glob(f'{R}/assets/ph/{src_}/textures/*diff*')[0]; d = lin(np.asarray(Image.open(p).convert('RGB')) / 255.); g = d.mean(-1); hsv = np.asarray(Image.open(p).convert('HSV')) / 255.; wood = np.clip((hsv[..., 1] - .42) * 8, 0, 1) * (g > .015); m = np.median(g[wood < .1]); c = lin(np.array(col) / 255.) * np.clip((g / m) ** .8, .25, 3.)[..., None]; save(enc(c * (1 - wood[..., None]) + d * wood[..., None]), f'{O}/{out}_diff.jpg')
green('sofa_02', 'velvet_sofa', (44, 98, 50))

def fire():
    n = 128; y = 1 - (np.arange(n) + .5) / n; r = np.random.default_rng(5); w = nd.gaussian_filter(r.random((n, n)), (9, 3), mode='wrap'); w = (w - w.mean()) / w.std() * .035; v = np.clip(y[:, None] + w, 0, 1); K = np.array([0, .22, .5, .78, 1.]); C = np.array([(1., .86, .46), (1., .66, .17), (1., .36, .05), (.86, .15, .02), (.42, .05, .01)]); save(enc(np.stack([np.interp(v, K, C[:, i]) for i in range(3)], -1)), f'{O}/fire_diff.jpg')
fire()

def cover():
    import glob
    p = sorted(glob.glob(f'{R}/assets/ph/covered_car/textures/*diff*'))[0]; d = lin(np.asarray(Image.open(p).convert('RGB').resize((1024, 1024), Image.LANCZOS)) / 255.); g = d.mean(-1, keepdims=True); m = np.median(g[g > .002]); t = np.clip(g / m, .25, 2.2) ** .55; save(enc(lin(np.array([176, 178, 172]) / 255.) * np.clip(t, .3, 1.5)), f'{O}/cover_diff.jpg'); print('cover', m)
cover()
