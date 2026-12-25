"""Surfaces of the red canyon.  blender/w.sh yahoo tex"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))
from tex import *
W = (-.55, .4, .6); G = (-.55, -.5, .5)          # the low sun, seen by a wall that faces the camera and by the ground
run([S('cliff', 'cliff_side', tint=(180, 112, 78), keep=1.05, light=W, bump=1.2, maps='n'), S('cliff_cream', 'cliff_side', tint=(214, 164, 116), keep=.8, light=W, bump=1.1, maps=''), S('cliff_dark', 'rock_face', tint=(134, 78, 58), keep=1.1, light=W, bump=1.3),
    S('sand', 'red_sand', tint=(198, 128, 86), keep=1.3, light=G, bump=1.6, stain=.1), S('ballast', 'rocky_trail', tint=(158, 118, 92), keep=1.2, light=G, bump=1.5),
    S('timber', 'weathered_brown_planks', tint=(138, 104, 76), keep=1.2, light=W), S('planks', 'raw_plank_wall', 512, tint=(150, 112, 80), keep=1.2, light=W), S('cab_green', 'green_metal_rust', tint=None, gain=1.25, sat=.8), S('cab_grey', 'green_metal_rust', 512, tint=(150, 146, 136), keep=.9), S('cab_tan', 'green_metal_rust', 512, tint=(188, 158, 112), keep=.8),
    S('rust', 'rust_coarse_01', 512, tint=(120, 78, 54), keep=1.2), S('cardboard', 'plywood', 512, tint=(196, 156, 108), keep=.35), S('rope', 'rough_linen', 256, tint=(176, 142, 96), keep=1.4)])
def edges(name, n, lines, seed, dark=.5):
    """the side of a stack of paper: hundreds of sheets, a few folders between them"""
    r = np.random.default_rng(seed); y = np.arange(n); v = np.repeat(r.uniform(.72, 1, lines), -(-n // lines))[:n]; c = np.ones((n, n, 3)) * np.array([.72, .62, .46]) * v[:, None, None]; c *= (.9 + .2 * nd.gaussian_filter1d(r.random((n, n)), 14, 1, mode='wrap'))[..., None]
    for _ in range(9): k = r.integers(0, n - 14); h = r.integers(4, 11); c[k:k + h] *= np.array(((.75, .5, .28), (.5, .3, .2), (.95, .8, .5), (.42, .5, .55))[r.integers(0, 4)]); c[k + h:k + h + 2] *= dark
    save(enc(c), f'{O}/{name}_diff.jpg')
edges('paper', 512, 190, 3)
def form():
    """a sheet from a report: grey lines, a table, a small bar chart, no readable words"""
    n = 512; c = np.ones((n, n, 3)) * np.array([.82, .77, .66]); r = np.random.default_rng(8); c *= (.95 + .1 * blobs(n, 6, 2))[..., None]
    for i in range(6): c[60 + i * 22: 66 + i * 22, 50:50 + r.integers(230, 410)] *= .35
    for i in range(8): c[230 + i * 24: 232 + i * 24, 50:300] *= .45
    for x in (50, 130, 210, 299): c[230:400, x:x + 2] *= .45
    for i, h in enumerate((50, 84, 66, 120, 148)): c[400 - h:400, 330 + i * 26: 348 + i * 26] = np.array([(.36, .08, .30), (.40, .22, .06)][i % 2])
    save(enc(c), f'{O}/form_diff.jpg')
form(); print('drawn')
