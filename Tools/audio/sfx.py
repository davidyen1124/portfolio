# public/audio/s: cuts of CC0 recordings on Freesound (the ids below; who made them: public/audio/SOURCES.md).
#   uv run -q --with numpy --with scipy python Tools/audio/sfx.py [name…]      (also writes .cache/sfx/sheet.wav + sheet.txt to listen to)
# A cut: (id, start, seconds, dB at the ear, options). start None = from the first sound on. rate: pitched. hp/lp: filters in Hz. rev: backwards.
import json, os, re, subprocess, sys, time, urllib.request
import numpy as np
from scipy.signal import butter, sosfiltfilt, resample
SR = 44100; C = '.cache/freesound'; O = 'public/audio/s'; os.makedirs(C, exist_ok=True); os.makedirs(O, exist_ok=True); os.makedirs('.cache/sfx', exist_ok=True)
def P(i, a, l, db=-20, **k): return dict(i=i, a=a, l=l, db=db, **k)
PEARLS = [P(i, None, l, round(-23 - 9 * (t / 2.2) ** .7, 1), rate=r, at=round(t, 3), hp=180) for i, l, r, t in ((*((240313, .28), (646755, .5), (682661, .26))[k % 3], round(.75 + (k * 37 % 23) / 34, 2), 2.2 * ((k + (k * 53 % 17) / 17) / 27) ** 1.5) for k in range(27))]      # one marble after another, and closer together at first
S = dict(
    quack1=[P(350917, None, .42, -15)], quack2=[P(403507, None, .45, -17, rate=.93)], quack3=[P(861824, None, .45, -17)],
    mega=[P(403507, None, .7, -12, rate=.55), P(805297, None, .67, -13, at=.02), P(215162, None, .17, -19)],
    wood1=[P(63535, None, .2, -20)], wood2=[P(742356, None, .2, -20)], wood3=[P(245922, None, .35, -20)],
    metal1=[P(109436, None, .95, -21, fo=.4)], metal2=[P(585575, None, .9, -21)], metal3=[P(181115, None, 1.3, -23, fo=.5)],
    plastic1=[P(197472, None, .6, -21)], plastic2=[P(150501, None, .5, -20)],
    glass1=[P(178178, None, 1.1, -22)], glass2=[P(416288, None, .72, -23, fo=.3)], smash=[P(336425, None, 2.6, -17, fi=.004, fo=.8)],
    paper1=[P(353125, None, .7, -22)], paper2=[P(397548, None, .5, -23)], pages=[P(136778, None, 1.55, -22, fo=.45)],
    cardboard1=[P(575290, None, .6, -20)], cardboard2=[P(339364, None, .4, -20)], crunch=[P(563736, None, .55, -15), P(33915, None, .6, -18, at=.18)],
    soft1=[P(728541, None, .55, -22, fo=.25)], soft2=[P(119906, None, .4, -22, lp=1200)],
    ceramic1=[P(568758, None, .65, -22)], ceramic2=[P(441601, None, .44, -23, rate=.88)],
    cookie1=[P(106392, None, .24, -20)], cookie2=[P(452570, None, .4, -21)], tiny1=[P(240313, None, .28, -24)], tiny2=[P(682661, None, .26, -25)], tiny3=[P(646755, None, .5, -24)],
    heavy1=[P(215162, None, .17, -14), P(245922, None, .4, -27, rate=.7)], heavy2=[P(470710, None, .7, -15)],
    key1=[P(378085, None, .28, -21)], key2=[P(570754, None, .3, -21)], key3=[P(766639, None, .2, -21)], key4=[P(734201, None, .25, -21)],
    step1=[P(468443, None, .16, -31, lp=3500, rate=1.5)], step2=[P(187343, None, .16, -33, rate=.9)],
    jump=[P(389590, None, .3, -25)], boing=[P(540790, None, 1.0, -19)], spring=[P(663831, None, 1.4, -18, fo=.5)],
    click=[P(566176, None, .09, -18)], clunk=[P(186362, None, .5, -15, rate=.89)], button=[P(219479, None, .55, -17)], lamp=[P(496330, None, .35, -18, rate=.7)],
    vibrate=[P(529979, None, 1.0, -21)], ring=[P(332073, None, 2.3, -20, lp=6500)], hangup=[P(467200, None, 1.3, -18)],
    ching=[P(209578, None, 2.4, -17)], printer=[P(345057, .2, 5.0, -27, fo=.5)],
    fuse=[P(675769, .5, 2.4, -28, fi=.1, fo=1.2)], cannon=[P(448002, None, 3.2, -11, fi=.006, fo=1.)], gong=[P(112507, None, 7.5, -13, fo=4.5)], horn=[P(591874, .4, 3.0, -23, fi=.12, fo=.8)], rails=[P(669023, 3, 6, -22)],
    rocket=[P(140726, None, 1.85, -18)], boom=[P(587193, None, 3.0, -11)], boom2=[P(587184, None, 1.7, -14, fo=.9)],
    spill=[P(319418, None, .95, -18)], pearls=PEARLS, bubbles=[P(423959, .5, 5.0, -25)], splash=[P(464577, None, 1.8, -18)],
    ratchet=[P(616628, None, .7, -20, rate=.88)], ticks=[P(275802, .2, 2.0, -20, rate=1.8)], ding=[P(434627, None, 1.2, -18)], chime=[P(352493, None, 1.5, -18, fo=.6)],
    ff=[P(372876, None, 2.88, -20, lp=6500)], tape=[P(721612, 1.0, 1.2, -21, lp=7000)], scratch=[P(43404, None, .82, -21)],
    snap=[P(278151, None, .44, -12)], crack=[P(164472, None, .6, -15)], squeak=[P(536753, None, .36, -22)], creak=[P(94359, .3, 2.6, -18)],
    drawer=[P(486081, None, 1.0, -18)], drawer2=[P(683413, None, 1.1, -20)], stamp=[P(470710, None, .5, -13, fo=.3), P(215162, None, .17, -16)], zap=[P(530356, None, .45, -19)], spark=[P(556717, None, 1.3, -20, fo=.5)],
    aww=[P(547589, None, 1.1, -21)], cheer=[P(182571, .2, 4.0, -22, fo=1.6)], laugh=[P(678668, None, 1.7, -22)], clap=[P(117592, None, 4.3, -22, fo=.8)],
    whoosh=[P(507466, None, .8, -19)], whoosh2=[P(171321, None, 1.3, -23, lp=5000, fo=.5)], cards=[P(256508, .2, 2.2, -20)], deal=[P(571577, None, .7, -21)],
    rub=[P(443543, None, .41, -22)], pop=[P(447910, None, .24, -18)], squeal=[P(329946, 6.3, 1.4, -19, rate=1.3, fi=.02)], dominoes=[P(465579, None, 1.29, -18)],
    type=[P(752747, None, .3, -21)], bell=[P(96521, None, 2.4, -22, fo=1.2)], foil1=[P(337522, None, .4, -20)], party=[P(170583, None, 1.7, -19)],
    pluck=[P(847157, None, 4.0, -18)], lid=[P(344397, None, 1.4, -18)], shutter=[P(170229, None, .29, -19)], static=[P(478760, 2, 3.0, -31, fi=.05, fo=.6)], crickets=[P(129678, 1, 6.0, -37, fi=.8, fo=1.8)], hum=[P(626096, 2, 6.0, -40, fi=.8, fo=1.2)],
    tick=[P(268108, None, .2, -22)], inflate=[P(491734, None, 2.4, -20)], heart=[P(540985, None, .66, -19, lp=400)], fall=[P(395443, None, 1.9, -17, fo=.3)],
)
TXT = ''.join(open(f'.cache/find{n}.txt').read() for n in ('', 2, 3, 4) if os.path.exists(f'.cache/find{n}.txt')); WHERE = {m[0]: m[1] for m in re.findall(r'(\d+) [\d.]+ .*? (\d+_\d+)-hq\.mp3', TXT)}
WHERE = {a.split('_')[0]: a for a in re.findall(r'(\d+_\d+)-hq\.mp3', TXT)}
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
    y = band(np.pad(x, 400), 150, 'high') if len(x) > 60 else x; y = y + .5 * band(np.pad(y, 0), 2000, 'high'); n = int(w * SR); c = np.concatenate([[0], np.cumsum(y ** 2)])
    return 10 * np.log10(max(((c[n:] - c[:-n]) / n).max() if len(c) > n else c[-1] / n, 1e-9))
def cut(p):
    x = load(p['i']); a = p['a']
    if a is None: e = np.abs(x); a = max(0, int(np.argmax(e > e.max() * .09)) / SR - .004)
    y = x[int(a * SR):int((a + p['l'] / 1 * p.get('rate', 1)) * SR)].copy()
    if p.get('rate'): y = resample(y, int(len(y) / p['rate']))
    y = band(y, p.get('hp', 55), 'high')
    if p.get('lp'): y = band(y, p['lp'], 'low')
    f0, f1 = max(40, int(p.get('fi', 0) * SR)), min(int(p.get('fo', .18) * SR), int(len(y) * .8)); y[:f0] *= np.linspace(0, 1, f0); y[-f1:] *= np.linspace(1, 0, f1) ** 1.5
    if p.get('rev'): y = y[::-1]
    y *= 10 ** ((p['db'] - ear(y)) / 20); return np.concatenate([np.zeros(int(p.get('at', 0) * SR)), y])
if sys.argv[1:2] == ['try']:      # candidates: python3 Tools/audio/sfx.py try .cache/try.json  ({name: [[id, seconds, dB, options], …]}) -> .cache/try/<name>~<id>.wav
    os.makedirs('.cache/try', exist_ok=True)
    for n, L in json.load(open(sys.argv[2])).items():
        for i, l, db, k in L:
            a = k.pop('a', None)
            try: y = cut(P(i, a, l, db, **k)); y *= min(1, .89 / np.abs(y).max()); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', f'.cache/try/{n}~{i}.wav'], input=y.astype(np.float32).tobytes())
            except Exception as e: print('!!', n, i, e)
    sys.exit()
sheet, notes, t, used = [], [], 0, set(); only = sys.argv[1:]
for n, ps in S.items():
    if only and n not in only: continue
    try: L = [cut(p) for p in ps]
    except Exception as e: print('!!', n, e); continue
    y = np.zeros(max(map(len, L)))
    for q in L: y[:len(q)] += q
    pk = np.abs(y).max(); y *= min(1, .89 / pk)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '80k', f'{O}/{n}.mp3'], input=y.astype(np.float32).tobytes(), capture_output=True)
    if r.stderr: print(n, r.stderr.decode()[:200])
    notes.append(f'{t:7.1f}s  {n:10s} {len(y) / SR:4.1f}s  {" + ".join(str(p["i"]) for p in ps)}'); sheet += [y, np.zeros(int(.6 * SR))]; t += len(y) / SR + .6
y = np.concatenate(sheet); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '.cache/sfx/sheet.wav'], input=y.astype(np.float32).tobytes()); open('.cache/sfx/sheet.txt', 'w').write('\n'.join(notes))
print(len(notes), 'noises', round(sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O)) / 1024), 'kB', 'sheet', round(t), 's')
