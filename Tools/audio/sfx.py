# public/audio/s/<name><n>.mp3 + src/sfx.json: cuts of CC0 recordings on Freesound, and a few notes made here.
#   uv run -q --with numpy --with scipy python Tools/audio/sfx.py [name…]     then: python3 Tools/audio/sources.py
# A cut: P(id, start, seconds, level, …). start None = from the first sound on. level = dB at the ear (loudest 50 ms): impacts −14, small −20.
# rate: pitched. hp/lp: filters in Hz. fi/fo: fades. rev: backwards. at: seconds later. A variant is one cut or a list of them.
import json, os, re, subprocess, sys, time, urllib.request
import numpy as np
from scipy.signal import butter, sosfiltfilt, resample
from scipy.ndimage import minimum_filter1d, uniform_filter1d
SR = 44100; C = '.cache/freesound'; O = 'public/audio/s'; MAP = 'Tools/audio/freesound.json'; os.makedirs(C, exist_ok=True); os.makedirs(O, exist_ok=True)
def P(i, a, l, db=-17, **k): return dict(i=i, a=a, l=l, db=db, **k)
HIT, MID, SM, BED = -14, -17, -20, -24

# name: [variants]
S = dict(
    # ── the runner
    jump=[[P(494797, None, .3, -20), P(9509, None, .15, -24, lp=7000)], [P(494797, .0, .3, -21, rate=.85), P(719637, None, .35, -22, lp=4000, rate=1.15)], P(127197, .0, .25, -22, lp=6000, rate=.85)],
    land=[P(449949, None, .2, -21, lp=6000, hp=120, fo=.1), P(321810, None, .18, -21, lp=4500, hp=140), P(504020, .0, .16, -22, lp=4000, hp=140, rate=1.3)],
    landpaper=[[P(321810, None, .18, -20, hp=140), P(398898, .3, .3, -22, fo=.2)], [P(67040, None, .3, -20), P(828802, .0, .35, -23, at=.03, fo=.2)]],
    landmetal=[[P(398554, None, .25, -19), P(278173, None, .5, -23, fo=.35)], [P(816413, None, .3, -19), P(337872, None, .6, -24, fo=.4)]],
    landwood=[[P(485238, None, .3, -18, hp=120), P(449955, None, .3, -20, hp=150)], P(485220, None, .32, -18, hp=120)],
    landsnow=[P(369779, None, .35, -19), P(369777, None, .35, -19), P(369778, None, .35, -19)],
    slide=[P(481863, .35, .55, -19, fi=.02, fo=.2, hp=200), P(731862, None, .55, -19, fi=.02, fo=.2, hp=250)],
    slidemetal=[P(530075, None, .6, -19, fo=.25), P(448418, None, .6, -19, fo=.25)],
    swing=[[P(676988, None, .8, -19), P(683096, .05, .7, -23, lp=4000, at=.12, fo=.35)], [P(676988, .0, .9, -20, rate=.75, fo=.3), P(683096, .0, .8, -18, rate=.8, at=.1, fo=.4)]],
    grab=[[P(719637, None, .2, -24, rate=1.2), P(321810, None, .2, -18, rate=1.15, hp=200, at=.09)], [P(9509, None, .12, -24), P(494797, .05, .22, -20, rate=1.2, at=.05), P(321810, None, .18, -19, rate=1.3, hp=250, at=.12)]],
    whoosh=[P(683096, None, .7, -19, fo=.35), P(719637, None, .45, -19), P(127197, None, .45, -19)],
    # ── the pages
    page=[P(828802, None, .5, -18), P(614083, None, .45, -18), P(676674, None, .42, -18)],
    pagegold=[[P(828802, None, .5, -18), P(96521, None, 1.2, -22, rate=1.33, at=.04, fo=.8)], [P(614083, None, .45, -18), P(96521, None, 1.2, -22, rate=1.5, at=.04, fo=.8)]],
    paperburst=[[P(342541, None, .6, HIT), P(389437, .1, 1.0, -19, at=.05, fo=.5), P(215162, None, .17, -20)], [P(181773, None, .7, HIT), P(389441, .1, 1.0, -19, at=.08, fo=.5)]],
    paperfly=[[P(389437, None, 1.7, -19, fo=.6), P(751980, None, 1.3, -22, at=.1, fo=.5)], [P(205911, None, 1.45, -19, fo=.5), P(389442, .2, 1.4, -22, at=.05, fo=.6)]],
    inkstep=[P(495117, None, .14, -23, rate=1.5, fo=.07), P(495118, None, .14, -23, rate=1.6, fo=.07), P(445109, None, .13, -23, rate=1.35, fo=.07)],
    chew=[[P(106127, None, .22, -19), P(106127, .2, .2, -20, at=.27, rate=1.15), P(398898, .5, .22, -19, at=.52), P(106127, .1, .22, -21, at=.8, rate=.9), P(398898, .9, .25, -20, at=1.05)], [P(398898, .2, .2, -19), P(106127, .3, .2, -19, at=.25), P(398898, 1.1, .22, -20, at=.5, rate=1.1), P(106127, .0, .25, -20, at=.78, rate=1.05)]],
    card=[P(444431, None, .7, -20, fo=.2), [P(470189, None, .37, -20), P(223445, None, .12, -22, at=.34)]],
    # ── bananas, birds, bodies
    peel=[[P(9509, None, .15, -22), P(445117, None, .45, -18, at=.1)], [P(127197, None, .2, -23), P(515620, None, .45, -18, at=.1)]],
    slip=[[P(187343, None, .3, -18, rate=1.1), P(495646, None, .7, -19, at=.1, fo=.25)], [P(468443, None, .2, -19), P(541507, None, .25, -18, at=.08)]],
    pile=[[P(257928, None, .7, -15, fo=.35), P(346695, .0, .6, -19, at=.14), P(728541, None, .5, -16, at=.04), P(389634, None, .7, -18, at=.08, fo=.3), P(240476, None, .7, -19, at=.2, fo=.3), P(875142, None, .4, -23, at=.24)], [P(346695, None, .7, HIT, fo=.35), P(276600, None, .4, -18, at=.1), P(240476, None, .7, -18, at=.08, fo=.3), P(504626, None, .5, -19, at=.28, fo=.25), P(233120, None, .45, -22, at=.3)]],
    squawk=[P(875142, None, .46, -18), P(879227, None, .4, -18), P(233123, None, .9, -18, fo=.2), P(418509, None, .7, -18, rate=.78, fo=.2), P(233125, None, .8, -18, rate=.8, fo=.2)],
    flap=[P(389634, None, .9, -19, fo=.25), P(389633, None, 1.0, -19, fo=.25), P(561009, None, 1.0, -19, fo=.3)],
    pop=[P(447910, None, .24, -17), [P(221091, None, .15, -17), P(447910, None, .2, -20, rate=1.3)]],
    boing=[P(540790, None, .9, -17, fo=.3), P(161122, None, .9, -18, fo=.35)],
    springs=[P(238866, None, 1.4, -18, fo=.4), P(882277, None, 1.7, -18, fo=.5)],
    bump=[P(276600, None, .3, -16, lp=3000), P(447922, None, .3, -16, lp=4000), [P(321810, None, .25, -16, lp=2500), P(449955, None, .25, -21)]],
    slurp=[P(344593, .0, 1.1, -19, fi=.03, fo=.2), P(445974, None, .5, -19)],
    # ── the office, doors, glass
    door=[P(219499, None, .95, -19), P(352716, None, 1.4, -20, fo=.35)],
    window=[[P(422867, None, .9, -16), P(416288, None, .72, -23, at=.3, fo=.3)], [P(371296, None, 1.3, -17, fo=.35), P(416288, None, .72, -21, at=.35, fo=.3)]],
    crash=[[P(512246, None, 1.8, HIT, fo=.6), P(596484, None, 1.0, -19, at=.06, fo=.4)], [P(536777, None, 1.0, HIT), P(245922, None, .4, -19, at=.1)]],
    glass=[[P(221528, None, 1.4, -15, fo=.5), P(757363, None, 1.4, -19, fo=.5)], [P(465946, None, 1.4, -15, fo=.5), P(249549, None, 1.4, -19, fo=.5)]],
    splash=[P(442773, None, 1.6, -16, fo=.5), P(469608, None, 1.5, -16, fo=.5)],
    chandelier=[[P(84526, .5, 2.0, -19, fo=1.0, hp=900), P(352493, None, .9, -22, rate=2.0, fo=.6), P(352493, None, .9, -24, rate=2.4, at=.13, fo=.6), P(352493, None, .9, -23, rate=1.78, at=.29, fo=.6), P(352493, None, .9, -25, rate=2.7, at=.41, fo=.6)], P(84526, None, 2.2, -19, fo=1.0)],
    # ── machines
    clunk=[[P(96137, None, .5, HIT, rate=.8), P(186362, None, .5, -17, at=.03, rate=.85)], [P(94129, None, .37, -16, rate=.8), P(96137, None, .5, -15)]],
    button=[[P(615298, None, .6, -16, fo=.2), P(96137, None, .4, -19, at=.04)], [P(219479, None, .55, -16), P(215162, None, .17, -19, at=.03)]],
    buttonup=[P(874829, None, .3, -20, fo=.1), P(566176, None, .1, -20)],
    glitch=[P(332711, None, .5, -20, fo=.1), P(237607, None, .39, -20), [P(456827, None, .16, -20), P(2314, .0, .45, -21, at=.14, fo=.12)]],
    barfall=[[P(321477, None, .9, HIT, rate=.7, fo=.4), P(215162, None, .17, -14, rate=.55)], [P(96137, None, .58, HIT, rate=.6), P(257928, None, .7, -16, rate=.7, fo=.3), P(321477, None, .7, -18, rate=.65, fo=.3)]],
    crane=[P(340710, None, 2.3, -21, fi=.04, fo=.4), P(683807, .5, 2.0, -22, fi=.08, fo=.5)],
    siren=[P(451068, 3.4, 4.0, -28, fi=1.2, fo=1.6, lp=1900, hp=450)],
    press=[[P(96137, None, .58, HIT, rate=.75), P(234782, None, 1.2, -19, at=.1, fo=.5), P(94127, None, .6, -19)], [P(94120, None, .7, -15, rate=.8), P(479296, .0, 1.3, -20, at=.14, fo=.6), P(215162, None, .17, -17, rate=.8)]],
    pressup=[P(479296, .4, .8, -21, fi=.02, fo=.45), [P(94121, None, .55, -20), P(234782, .2, .7, -23, at=.08, fo=.35)]],
    stamp=[[P(470710, None, .45, HIT, fo=.25), P(215162, None, .17, -18)], P(683031, None, .5, HIT)],
    tick=[P(268108, None, .12, -22), P(534094, None, .2, -22)],
    ticks=[P(275802, .2, 2.0, -21, rate=1.8, fo=.3)],
    plugin=[[P(594301, None, .5, HIT, rate=.7), P(215162, None, .17, -17, rate=.8), P(130137, .05, .7, -24, at=.2, fo=.35, lp=4000)]],
    spark=[P(189630, None, .17, -18), P(512471, None, .22, -18), [P(189630, None, .17, -19, rate=1.2), P(512471, None, .2, -19, at=.09, hp=600)]],
    shutter=[P(170229, None, .29, -19), P(61059, None, .45, -19)],
    click=[P(365648, None, .2, -21), P(223445, None, .13, -21)],
    lever=[P(151271, None, .62, -17), [P(404049, None, .4, -17, rate=.85), P(94127, None, .6, -20)]],
    switch=[P(278205, None, .6, -18), P(874828, None, .5, -18, fo=.2)],
    gate=[[P(571419, None, 2.0, -16, fo=.6)], [P(104365, None, 1.0, -20, fo=.2), P(406557, None, 1.2, -18, at=.85, fo=.6), P(96137, None, .5, -18, at=.85)]],
    snap=[[P(541507, None, .24, -22), P(167556, None, .6, -17, at=.16)], [P(541507, None, .24, -22, rate=1.2), P(61059, None, .45, -17, at=.14)]],
    # ── falling and breaking
    topple=[[P(596484, None, 1.2, HIT, rate=.8, fo=.5), P(449955, None, .45, -16, rate=.7)], [P(245922, None, .4, -15, rate=.7), P(457741, None, .9, HIT, rate=.75, fo=.3), P(215162, None, .17, -19, rate=.7)]],
    spikes=[P(466216, None, .6, -19, fo=.2), P(107589, None, .7, -19, fo=.2), P(545695, None, .38, -19)],
    thud=[[P(257928, None, .9, HIT, rate=.65, fo=.45, lp=2500), P(215162, None, .17, -16, rate=.6)], [P(257928, None, .9, HIT, rate=.7, fo=.45), P(215162, None, .17, -15, rate=.55)]],
    piano=[[P(512246, None, 1.2, -16, fo=.4), P(794519, None, 4.0, HIT, fo=1.8)], [P(596484, None, 1.0, -15, fo=.4, rate=.85), P(215162, None, .17, -15, rate=.6), P(548430, None, 3.2, HIT, fo=1.2)]],
    cartclack=[P(532874, None, .45, -18, fo=.2), [P(94129, None, .37, -18), P(398554, None, .2, -22, at=.07)], [P(96137, None, .25, -18), P(396032, None, .24, -24, at=.02), P(96137, None, .2, -20, at=.11, rate=1.2)]],
    boulder=[P(567249, .0, 1.8, -16, fo=.7), [P(567251, .0, 2.0, -17, rate=.6, fo=.6, lp=3500), P(215162, None, .17, -17, rate=.55, at=.9)]],
    wake=[P(233183, None, 1.3, -17, rate=.68, fo=.3), P(475483, .0, 1.2, -17, rate=.72, fo=.3)],
    rip=[P(221680, None, .85, -16, fo=.15), P(172628, None, 1.3, -16, fo=.2)],
    horn=[P(662553, None, .85, -17, fo=.2), P(209970, None, 2.4, -19, fo=1.2)],
    bridge=[P(802595, .2, 1.1, -19, fi=.03, fo=.3), P(802595, 1.5, 1.1, -19, fi=.03, fo=.3, rate=.85), P(676988, None, 1.0, -19, rate=.7, fo=.3)],
    # ── animals
    croak=[P(536759, None, .55, -19), P(251938, None, .5, -19), P(361117, None, .8, -19, fo=.2), P(536759, None, .55, -19, rate=1.18)],
    hoot=[P(828066, None, 1.5, -20, fo=.35, rate=.86), P(164652, None, 1.3, -20, fo=.35, rate=.9), P(828066, None, 1.5, -20, fo=.35), P(164652, None, 1.2, -20, fo=.35, rate=1.12)],
    meow=[P(412017, None, 1.2, -18, fo=.2), P(448084, None, .6, -18), P(479272, None, .9, -18, fo=.2)],
    # ── people and parties
    gasp=[[P(763875, .0, 1.6, -18, fo=.6, rate=1.12), P(207779, None, .9, -20, at=.0)], [P(764319, .0, 1.6, -18, fo=.6, rate=1.1), P(341908, None, .9, -20)]],
    cheer=[[P(393402, None, 1.9, -18, fo=.5), P(333421, .1, 2.4, -21, fo=1.0), P(875142, None, .46, -19, at=.25), P(233123, None, .9, -20, at=.7), P(879227, None, .4, -20, at=1.35), P(418509, None, .6, -21, at=1.7, rate=1.2), P(182571, .2, 2.5, -22, fo=1.0)], [P(752709, .0, 2.5, -18, fo=.8), P(353923, .0, 2.4, -22, fo=1.0), P(879227, None, .4, -20, at=.3), P(233125, None, .8, -21, at=.8, rate=1.25), P(875142, None, .46, -20, at=1.5, rate=1.15)]],
    partyhorn=[P(170583, None, 1.5, -18, fo=.3), P(662393, None, .69, -18)],
    confetti=[[P(458398, None, .28, -15, fo=.12), P(389442, .2, 1.4, -23, at=.1, fo=.8, hp=700), P(389437, .3, 1.1, -26, at=.2, fo=.7, hp=900)]],
    vinyl=[P(71853, None, .45, -18), P(431779, .25, .9, -19, fo=.3)],
    chime=[P(878249, None, .9, -21, fo=.3)],
    tap=[P(878237, None, .2, -22)],
    gong=[P(121800, None, 5.0, -15, fo=3.0)],
)
# loops: (seconds of one round, crossfade, cuts, level) — several cuts are laid over each other
LOOPS = dict(
    
    cartroll=(3.2, .4, [P(435711, .4, 0, -23)]),
    rumble=(4.0, .8, [P(258341, 5.5, 0, -22, lp=900), P(109360, .6, 0, -27, lp=2500, rate=.7)]),
    rain=(6.0, 1.0, [P(595717, 2.0, 0, -28)]),
    waterfall=(6.0, 1.2, [P(670518, 2.0, 0, -28, lp=5000)]),
    chairroll=(1.2, .35, [P(855665, .15, 0, -23)]),
)

WHERE = json.load(open(MAP)) if os.path.exists(MAP) else {}
for f in sorted(os.listdir('.cache')):
    if f.startswith('find') and f.endswith('.txt'):
        for a in re.findall(r'(\d+_\d+)-hq\.mp3', open(f'.cache/{f}').read()): WHERE.setdefault(a.split('_')[0], a)
USED = {}
def load(i, memo={}):
    if i in memo: return memo[i]
    f = f'{C}/{i}.mp3'
    if not os.path.exists(f):
        a = WHERE[str(i)]
        for k in range(5):
            try: open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://cdn.freesound.org/previews/{i // 1000}/{a}-hq.mp3', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()); break
            except Exception as e: time.sleep(3 * (k + 1)); err = e
        else: raise err
        time.sleep(.4)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, stdin=subprocess.DEVNULL).stdout
    memo[i] = np.frombuffer(r, np.float32).astype(float); return memo[i]
def band(x, f, kind): return sosfiltfilt(butter(2, f, kind, fs=SR, output='sos'), x)
def ear(x, w=.05):      # loudest 50 ms, roughly as the ear hears it
    y = band(np.pad(x, 400), 150, 'high'); y = y + .5 * band(y, 2000, 'high'); n = int(w * SR); c = np.concatenate([[0], np.cumsum(y ** 2)])
    return 10 * np.log10(max(((c[n:] - c[:-n]) / n).max() if len(c) > n else c[-1] / n, 1e-9))
def onset(x): e = np.abs(x); return max(0, int(np.argmax(e > e.max() * .09)) / SR - .004)
def gain(y, db): return y * 10 ** ((db - ear(y)) / 20)
def cut(p, loop=0):
    x = load(p['i']); a = p['a']; r = p.get('rate', 1)
    if a is None: a = onset(x)
    n = loop or p['l']; y = x[int(a * SR):int((a + n * r) * SR)].copy()
    if loop and len(y) < int(n * r * SR) - 10: y = np.resize(y, int(n * r * SR))
    if r != 1: y = resample(y, int(len(y) / r))
    if p.get('glide'):
        r0, r1 = p['glide']; rate = np.linspace(r0, r1, int(len(y) / ((r0 + r1) / 2))); at = np.concatenate([[0], np.cumsum(rate)[:-1]]); y = np.interp(at, np.arange(len(y)), y)
    y = band(y, p.get('hp', 55), 'high')
    if p.get('lp'): y = band(y, p['lp'], 'low')
    if p.get('rev'): y = y[::-1].copy()
    if not loop:
        f0, f1 = max(40, int(p.get('fi', 0) * SR)), max(int(.008 * SR), min(int(p.get('fo', .12) * SR), int(len(y) * .8))); y[:f0] *= np.linspace(0, 1, f0); y[-f1:] *= np.linspace(1, 0, f1) ** 1.5
    USED.setdefault(p['i'], set()); y = gain(y, p['db'])
    return np.concatenate([np.zeros(int(p.get('at', 0) * SR)), y])
def mix(L):
    y = np.zeros(max(map(len, L)))
    for q in L: y[:len(q)] += q
    return y
def limit(x, top=.84):
    g = np.minimum(1, top / (np.abs(x) + 1e-12)); g = minimum_filter1d(g, int(.004 * SR)); g = uniform_filter1d(g, int(.003 * SR)); return np.clip(x * g, -top, top)
def save(name, n, y):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '72k', f'{O}/{name}{n}.mp3'], input=limit(y).astype(np.float32).tobytes(), check=True)
def seam(y, L, xf):
    """y is at least L + xf long: its end flows into its beginning."""
    L, xf = int(L * SR), int(xf * SR); z = y[:L].copy(); g = np.linspace(0, 1, xf) * np.pi / 2; z[:xf] = y[:xf] * np.sin(g) + y[L:L + xf] * np.cos(g); return z
PAD = .1
def saveloop(name, z):
    p = int(PAD * SR); save(name, 1, np.concatenate([z[-p:], z, np.resize(z, p * 2)])); return [PAD, round(PAD + len(z) / SR, 5)]
def pitch(x):
    """the loudest tone, Hz"""
    n = min(len(x), 1 << 15); X = np.abs(np.fft.rfft(x[:n] * np.hanning(n), 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1 / SR); X[f < 150] = 0; k = int(np.argmax(X)); return f[k]
def circle(L, hits, seed):
    """hits laid round a loop, so it has no end: [(sound, level)], (count)"""
    rng = np.random.default_rng(seed); n = int(L * SR); z = np.zeros(n)
    for snd, count, lo, hi in hits:
        for k in range(count):
            h = snd[rng.integers(len(snd))]; r = rng.uniform(.85, 1.2); h = resample(h, int(len(h) / r)) * 10 ** (rng.uniform(lo, hi) / 20); at = int((k + rng.uniform(0, .9)) * n / count) % n
            idx = (at + np.arange(len(h))) % n; z[idx] += h
    return z
def grains(i, l, count, **k):
    """short pieces of a recording, each starting at one of its sounds"""
    x = load(i); n = int(.02 * SR); e = np.sqrt(np.maximum(0, uniform_filter1d(x ** 2, n))); out = []; last = -SR
    order = np.argsort(e)[::-1]; taken = []
    for j in order[::64]:
        if all(abs(j - t) > int(l * SR) for t in taken): taken.append(j)
        if len(taken) >= count: break
    for t in taken:
        a = max(0, t - int(.015 * SR)); y = x[a:a + int(l * SR)].copy(); y = band(y, k.get('hp', 100), 'high'); y[:200] *= np.linspace(0, 1, 200); f = len(y) // 2; y[-f:] *= np.linspace(1, 0, f) ** 1.5; out.append(y / (np.abs(y).max() + 1e-9))
    USED.setdefault(i, set()); return out

def t_(sec): return np.arange(int(sec * SR)) / SR
def mallet(f, sec, parts=((1, 1, 1), (3.93, .28, .35), (9.2, .09, .15)), tau=.28):
    t = t_(sec); y = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (tau * d)) for m, a, d in parts); y[:90] *= np.linspace(0, 1, 90); y[-400:] *= np.linspace(1, 0, 400); return y
def MADE():
    """notes and tricks made here: name -> [variants]"""
    out = {}
    a, b = mallet(587.33, .9), mallet(880, .9, tau=.34); out['joinchime'] = [gain(np.concatenate([a[:int(.13 * SR)], np.zeros(len(b))]) + np.concatenate([np.zeros(int(.13 * SR)), b]), -19)]
    g = ((1, 1, 1), (2.76, .2, .4), (5.4, .06, .2)); a, b = mallet(1567.98, .5, g, .09), mallet(1046.5, .55, g, .2); y = np.zeros(int(.66 * SR)); y[:len(a)] += a; k = int(.09 * SR); y[k:k + len(b)] += b[:len(y) - k]; out['notify'] = [gain(y, -20)]
    # the world swallowed: a whoosh backwards, its brightness closing, cut dead
    x = load(683096); USED.setdefault(683096, set()); x = x[int(onset(x) * SR):][:int(1.0 * SR)][::-1].copy(); x = x[-int(.6 * SR):]; dark = band(x, 500, 'low'); w = np.linspace(0, 1, len(x)) ** 2; y = x * (1 - w) + dark * w * 1.6
    t = t_(len(y) / SR); y = y * np.clip(t / .12, 0, 1) + .25 * np.abs(y).max() * np.sin(2 * np.pi * np.cumsum(np.linspace(520, 70, len(t))) / SR) * (t / t[-1]) ** 2; y[-260:] *= np.linspace(1, 0, 260); out['mute'] = [gain(y, -17)]
    # three bells from one glockenspiel note: C, E, G
    x = load(352493); USED.setdefault(352493, set()); x = x[int(onset(x) * SR):][:int(2.2 * SR)].copy(); f0 = pitch(x); base = 1046.5
    while base * 1.45 < f0: base *= 2
    while base / 1.45 > f0: base /= 2
    V = []
    for f in (base, base * 2 ** (4 / 12), base * 2 ** (7 / 12)):
        r = f / f0; y = resample(x, int(len(x) / r))[:int(1.6 * SR)]; y[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR)) ** 1.5; V.append(gain(y, -17))
    print(f'bell source {f0:.1f} Hz -> C/E/G from {base:.1f}', flush=True); out['bell'] = V
    # guzheng: one plucked string, run up (and down) a pentatonic
    x = load(847157); USED.setdefault(847157, set()); x = x[int(onset(x) * SR):][:int(2.5 * SR)].copy(); f0 = pitch(x[int(.05 * SR):]); D = 293.66
    notes = [D * 2 ** ((o * 12 + s) / 12) for o in (0, 1, 2) for s in (0, 2, 4, 7, 9)] + [D * 8]
    while f0 > D * 2.8: f0 /= 2
    def run(seq, step, seed):
        rng = np.random.default_rng(seed); y = np.zeros(int((len(seq) * step + 1.6) * SR)); at = 0
        for k, f in enumerate(seq):
            n = resample(x, int(len(x) * f0 / f))[:int(1.3 * SR)]; fo = min(int(.5 * SR), len(n)); n[-fo:] *= np.linspace(1, 0, fo); n = n * (.55 + .45 * k / len(seq)); i = int(at * SR); y[i:i + len(n)] += n[:len(y) - i]; at += step * rng.uniform(.85, 1.15) * (1.25 - .5 * k / len(seq))
        y = y[:int((at + 1.2) * SR)]; y[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR)); return gain(y, -16)
    print(f'guzheng source {f0:.1f} Hz', flush=True); out['guzheng'] = [run(notes, .048, 1), run(notes[::-1], .044, 2)]
    # rubber under strain: the skin sticks and slips, faster and higher as it goes
    V = []
    for k, (f0, f1, d) in enumerate(((28, 105, .9), (36, 140, .7))):
        rng = np.random.default_rng(61 + k); t = t_(d); rate = f0 * (f1 / f0) ** (t / d) * (1 + .08 * band(rng.standard_normal(len(t)), 30, 'low') * 6); ph = np.cumsum(rate) / SR; pulse = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
        y = sum(band(pulse, [f * .9, f * 1.1], 'band') * a for f, a in ((620, 1.0), (1350, .7), (2300, .35))); y += .3 * np.abs(y).max() * np.sin(2 * np.pi * np.cumsum(rate * 9) / SR) * (t / d) ** 2; y *= np.minimum(1, t / .08) * np.minimum(1, (d - t) / .06) * (.5 + .5 * t / d); V.append(gain(y, -18))
    out['stretch'] = V
    # a house turning round: a deep timber groan in rushing air
    V = []
    for k, (src, a0, r) in enumerate(((802595, .4, .55), (676988, .0, .5))):
        n = int(2.0 * SR); g = cut(P(src, a0, 1.9, -18, rate=r, lp=2200, fi=.08, fo=.5)); g = np.pad(g, (0, max(0, n - len(g))))[:n]; t = t_(2.0); air = rushing(2.0, 31 + k, 120, 1400) * (1 - k * .2) + rushing(2.0, 41 + k, 900, 4000) * .25; air *= np.sin(np.pi * np.clip(t / 1.8, 0, 1)) ** 2 * (1 + .45 * np.sin(2 * np.pi * (1.5 + 1.2 * t) * t)); y = g + .5 * np.abs(g).max() * air / np.abs(air).max(); y[-int(.2 * SR):] *= np.linspace(1, 0, int(.2 * SR)); V.append(gain(y, -16))
    out['spin'] = V
    # a taut canvas: a slap, then the skin sings down and bounces
    V = []
    for k, f in enumerate((150.0, 118.0)):
        t = t_(.8); bend = f * (1 + .7 * np.exp(-t / .07)) * (1 + .12 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / .3)); ph = 2 * np.pi * np.cumsum(bend) / SR; y = (np.sin(ph) + .35 * np.sin(2.3 * ph) * np.exp(-t / .08)) * np.exp(-t / .22); y[:120] *= np.linspace(0, 1, 120); y[-800:] *= np.linspace(1, 0, 800)
        slap = cut(P(67040, None, .22, -17, lp=3500)); slap = slap / np.abs(slap).max(); y[:len(slap)] += .7 * slap; V.append(gain(y, -16))
    out['awning'] = V; USED.setdefault(67040, set())
    # avalanche: four seconds of it coming
    n = int(5.4 * SR); rise = np.interp(t_(5.4), [0, 4.0, 4.3, 5.4], [0, 1, .8, 0]) ** 2.0; a = snow(5.4, 11); a /= np.abs(a).max(); deep = rushing(5.4, 21, 30, 180); c = np.resize(cut(P(258341, 4.0, 5.4, -17, lp=600, fi=.01, fo=.01)), n); r = np.resize(cut(P(567249, .0, 5.4, -20, lp=1400, rate=.6, fi=.01, fo=.01)), n)
    y = (a[:n] + .6 * deep[:n] + c / (np.abs(c).max() + 1e-9) * .7 + r / (np.abs(r).max() + 1e-9) * .35) * (.03 + .97 * rise); y[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR)); out['avalanche'] = [gain(y, -14)]
    return out
def rushing(seconds, seed, lo, hi):
    """snow on the move: noise with a moving weight"""
    rng = np.random.default_rng(seed); n = int(seconds * SR); x = band(rng.standard_normal(n + SR), [lo, hi], 'band')[SR // 2:][:n]; w = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * (np.fft.rfftfreq(n, 1 / SR) < 3), n); w = 1 + .5 * w / (np.abs(w).max() + 1e-9); return x * w / np.abs(x).max()
def snow(seconds, seed):
    crumbs = grains(369779, .1, 2, hp=200) + grains(369777, .1, 2, hp=200) + grains(369778, .1, 2, hp=200)
    return circle(seconds, [([band(c, 3000, 'low') for c in crumbs], int(12 * seconds), -28, -20)], seed) + rushing(seconds, seed + 1, 130, 1100) * .45 + rushing(seconds, seed + 2, 2000, 5000) * .05
def loose(L, hits, seed):
    """like circle, but anywhere: no beat"""
    rng = np.random.default_rng(seed); n = int(L * SR); z = np.zeros(n)
    for snd, count, lo, hi in hits:
        for k in range(count):
            h = snd[rng.integers(len(snd))]; h = resample(h, int(len(h) / rng.uniform(.85, 1.2))) * 10 ** (rng.uniform(lo, hi) / 20); idx = (rng.integers(n) + np.arange(len(h))) % n; z[idx] += h
    return z
def MADELOOPS():
    out = {}
    feet = grains(449949, .06, 3, hp=450) + grains(485238, .05, 2, hp=500) + grains(321810, .05, 1, hp=450); soft = grains(504020, .07, 3, hp=350)
    y = circle(4.0, [(feet, 46, -8, 0), (soft, 38, -9, -2), (feet, 26, -14, -7)], 7); out['stampede'] = gain(y, -21)
    # many phones buzzing on a floor: little motors, never together
    rng = np.random.default_rng(9); n = int(4.0 * SR); y = np.zeros(n)
    for k in range(26):
        d = rng.uniform(.09, .3); t = t_(d); f = rng.uniform(140, 230); w = np.tanh(4 * np.sin(2 * np.pi * f * t)) * .6 + band(rng.standard_normal(len(t) + 400), [900, 4000], 'band')[200:-200][:len(t)] * np.maximum(0, np.sin(2 * np.pi * f * t)) * 1.3
        env = np.minimum(1, np.minimum(t / .015, (d - t) / .03)); i = rng.integers(n); y[(i + np.arange(len(t))) % n] += band(w * env, 2600, 'low') * 10 ** (rng.uniform(-14, 0) / 20)
    tk = grains(365648, .05, 1) + grains(223445, .05, 1); y += loose(4.0, [(tk, 30, -22, -12)], 5); out['phones'] = gain(y, -23)
    # a conveyor: motor, belt on rollers, a soft knock at every roller
    t = t_(3.0); hum = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((50, .5), (100, .35), (150, .2), (233 + 1 / 3, .06))); m = rushing(3.0, 51, 300, 1500) * .16 + hum * .3; k = load(532874); k = band(k[int(onset(k) * SR):][:int(.12 * SR)].copy(), 1800, 'low'); k = k / np.abs(k).max() * np.linspace(1, 0, len(k)) ** 2; USED.setdefault(532874, set())
    for j in range(8):
        i = int(j * .375 * SR); idx = (i + np.arange(len(k))) % len(m); m[idx] += k * (.8 if j % 2 == 0 else .55)
    out['belt'] = gain(seam(np.concatenate([m, m[:int(.2 * SR)]]), 3.0, .12), -24)
    out['snowslide'] = gain(snow(4.0, 3), -23)
    # an express going by: swells and fades inside one round, so it can loop or play once
    t = t_(4.0); env = .22 + .78 * np.exp(-((t - 1.9) / 1.0) ** 2); y = cut(P(534502, 1.6, 0, -18), loop=4.6); y = seam(y, 4.0, .5); clack = np.zeros(len(y)); k = load(532874); k = k[int(onset(k) * SR):][:int(.16 * SR)]; k = k / np.abs(k).max() * np.linspace(1, 0, len(k)); USED.setdefault(532874, set())
    for at in np.arange(.05, 3.9, .4):
        for d in (0, .11): i = int((at + d) * SR); clack[i:i + len(k)] += k[:len(clack) - i]
    out['train'] = gain((y / np.abs(y).max() + .5 * clack) * env, -17)
    # crossing: a small bell struck high, low, high, low
    x = load(96521); USED.setdefault(96521, set()); x = x[int(onset(x) * SR):][:int(.7 * SR)].copy(); x[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR)); step = .36; n = int(step * 4 * SR); y = np.zeros(n)
    for k in range(4):
        h = resample(x, int(len(x) / (1.0 if k % 2 == 0 else .794))); idx = (int(k * step * SR) + np.arange(len(h))) % n; y[idx] += h
    out['crossing'] = gain(y, -23)
    return out

if __name__ == '__main__':
    only = sys.argv[1:]; J = 'src/sfx.json'; M = json.load(open(J)) if os.path.exists(J) else {}; bad = []
    def put(name, n, **k):
        M[name] = dict(n=n, **k, gain=M.get(name, {}).get('gain', 1))
    for name, V in S.items():
        if only and name not in only: continue
        try:
            Y = [mix([cut(p) for p in (v if isinstance(v, list) else [v])]) for v in V]
            for n, y in enumerate(Y, 1): save(name, n, y)
            put(name, len(Y))
        except Exception as e: bad.append((name, repr(e)))
    for name, (L, xf, cuts, *_) in LOOPS.items():
        if only and name not in only: continue
        try: put(name, 1, loop=saveloop(name, seam(mix([cut(p, loop=L + xf + .05) for p in cuts]), L, xf)))
        except Exception as e: bad.append((name, repr(e)))
    try:
        for name, V in MADE().items():
            if only and name not in only: continue
            for n, y in enumerate(V, 1): save(name, n, y)
            put(name, len(V))
    except Exception as e: bad.append(('made', repr(e)))
    try:
        for name, z in MADELOOPS().items():
            if only and name not in only: continue
            put(name, 1, loop=saveloop(name, z))
    except Exception as e: bad.append(('madeloops', repr(e)))
    json.dump(dict(sorted(M.items())), open(J, 'w'), separators=(',', ':'))
    # who was used, for sources.py and for the next run on another day
    U = {}
    for name, V in S.items():
        for v in V:
            for p in (v if isinstance(v, list) else [v]): U.setdefault(p['i'], set()).add(name)
    for name, (L, xf, cuts, *_) in LOOPS.items():
        for p in cuts: U.setdefault(p['i'], set()).add(name)
    for i, n in ((683096, 'mute'), (352493, 'bell'), (847157, 'guzheng'), (258341, 'avalanche'), (567249, 'avalanche'), (369779, 'avalanche'), (369777, 'avalanche'), (369778, 'avalanche'), (369779, 'snowslide'), (369777, 'snowslide'), (369778, 'snowslide'),
                 (449949, 'stampede'), (485238, 'stampede'), (321810, 'stampede'), (504020, 'stampede'), (476836, 'phones'), (515295, 'phones'), (173562, 'phones'), (365648, 'phones'), (223445, 'phones'), (534502, 'train'), (532874, 'train'), (532874, 'belt'), (96521, 'crossing'), (802595, 'spin'), (676988, 'spin'), (67040, 'awning')): U.setdefault(i, set()).add(n)
    json.dump({str(i): dict(names=sorted(n), file=WHERE.get(str(i), str(i))) for i, n in sorted(U.items())}, open('Tools/audio/used.json', 'w'), indent=0)
    json.dump({str(i): WHERE[str(i)] for i in sorted(U) if str(i) in WHERE}, open(MAP, 'w'), indent=0)
    for b in bad: print('!!', *b)
    print(len(M), 'names', sum(m['n'] for m in M.values()), 'files', round(sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O)) / 1024), 'kB')
