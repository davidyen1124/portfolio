"""The one chase tune, written down, and played plainly so that ACE-Step can re-play it with each world's band.
  python3 (numpy, scipy) Tools/audio/tune.py  ->  .cache/music/guide/<name>.wav
Everything is 40 bars of 4/4 (A A B A A'), then the first 4 bars again so that a loop has something to flow into."""
import sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 44100; OUT = Path(__file__).resolve().parents[2] / '.cache/music/guide'
# eighth-note lengths; written in C major
A = """G4:1 G4:1 C5:2 G4:1 E4:1 G4:2 | A4:1 G4:1 E4:2 r:2 G4:1 A4:1 | C5:1 C5:1 D5:1 C5:1 A4:2 F4:2 | G4:3 E4:1 C4:2 r:2 |
       G4:1 G4:1 C5:2 G4:1 E4:1 G4:2 | A4:1 C#5:1 E5:2 D5:1 C#5:1 A4:2 | D5:1 r:1 D5:1 C5:1 B4:1 A4:1 G4:1 B4:1 | C5:2 r:2 G4:1 r:1 C5:2"""
A2 = A.rsplit('|', 1)[0] + "| C5:1 E5:1 G5:2 r:1 G5:1 C5:2"
B = """A4:2 C5:2 F5:3 E5:1 | D5:1 C5:1 A4:2 C5:4 | G4:2 C5:2 E5:3 D5:1 | C5:1 G4:1 E4:2 G4:4 |
       F#4:1 A4:1 D5:2 F#4:1 A4:1 D5:2 | E5:1 D5:1 C5:1 A4:1 F#4:2 A4:2 | B4:1 B4:1 r:1 B4:1 B4:1 r:1 B4:1 C5:1 | D5:2 r:2 G4:1 A4:1 B4:1 B4:1"""
CA = [['C'], ['C'], ['F'], ['C'], ['C'], ['A7'], ['Dm', 'G7'], ['C']]; CB = [['F'], ['F'], ['C'], ['C'], ['D7'], ['D7'], ['G7'], ['G7']]
FORM = [(A, CA), (A2, CA), (B, CB), (A, CA), (A2, CA)]
CH = dict(C=(0, (0, 4, 7)), F=(5, (0, 4, 7)), A7=(9, (0, 4, 7, 10)), Dm=(2, (0, 3, 7)), G7=(7, (0, 4, 7, 10)), D7=(2, (0, 4, 7, 10)))
def midi(n):
    p = 'C D EF G A B'.index(n[0]); acc = n[1:-1].count('#') - n[1:-1].count('b'); return 12 * (int(n[-1]) + 1) + p + acc
def minor(m): return m - 1 if m % 12 in (4, 9) else m      # E and A down: the same tune with a darker face
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def bars():
    """[(melody [(midi|None, eighth, length)], chords)] for the 40 bars."""
    out = []
    for text, chords in FORM:
        for b, c in zip(text.split('|'), chords):
            at = 0; N = []
            for tok in b.split():
                n, l = tok.split(':'); N.append((None if n == 'r' else midi(n), at, int(l))); at += int(l)
            assert at == 8, b; out.append((N, c))
    return out

def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a=.005, r=.04):
    e = np.ones(n); i, j = min(n, int(a * SR)), min(n, int(r * SR)); e[:i] = np.linspace(0, 1, i); e[n - j:] *= np.linspace(1, 0, j); return e
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def lead(f, d, kind):
    t = t_(d); vib = 1 + .006 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - .12) * 6, 0, 1); ph = np.cumsum(f * vib) / SR
    if kind == 'toy':
        t = t_(max(d, 1.4)); y = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / k) for m, a, k in ((1, 1, .55), (3.01, .34, .2), (5.95, .16, .08), (9.1, .07, .04))); return y * env(len(y), .002, .2)
    saw = 2 * (ph % 1) - 1; sq = np.sign(np.sin(2 * np.pi * ph)); return lp(.6 * saw + .4 * sq, min(9000, f * 7)) * env(len(t), .012, .05)
def bass(f, d): t = t_(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) + .15 * np.sin(6 * np.pi * f * t)) * np.exp(-t / .35) * env(len(t), .004, .03)
def stab(ms, d): t = t_(d); return sum(lp(2 * ((hz(m) * t) % 1) - 1, 2500) for m in ms) * np.exp(-t / .09) * env(len(t), .003, .02) / len(ms)
rng = np.random.default_rng(1)
def kick(): t = t_(.16); return np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t / .025)) / SR) * np.exp(-t / .06)
def snare(): t = t_(.14); return (rng.standard_normal(len(t)) * .7 + np.sin(2 * np.pi * 190 * t)) * np.exp(-t / .045)
def hat(): t = t_(.05); n = rng.standard_normal(len(t)); return sosfilt(butter(2, 6000, 'high', fs=SR, output='sos'), n) * np.exp(-t / .015)

def render(name, bpm=150, shift=0, mode=None, kind='reed', band=True, tail=4, nbars=40, hush=False, big=False):
    B_ = bars(); seq = B_[:nbars] + B_[:tail]; e8 = 30 / bpm; y = np.zeros(int((len(seq) * 8 * e8 + 3) * SR))
    def put(at, x, g):
        i = int(round(at * SR)); y[i:i + len(x)] += x[:len(y) - i] * g
    f = (lambda m: minor(m) + shift) if mode == 'minor' else (lambda m: m + shift)
    for b, (mel, chords) in enumerate(seq):
        t0 = b * 8 * e8
        for m, at, l in mel:
            if m is not None:
                put(t0 + at * e8, lead(hz(f(m)), l * e8 * (.6 if hush else .92), kind), .22 if hush else .34)
                if big: put(t0 + at * e8, lead(hz(f(m) - 12), l * e8 * .92, kind), .3)
        if not band: continue
        for q in range(4):
            name_ = chords[q * len(chords) // 4]; root, iv = CH[name_]; fifth = 7
            r = 36 + root + (0 if q % 2 == 0 else fifth); r = r - 12 if r > 47 else r
            put(t0 + q * 2 * e8, bass(hz(f(r + 12) - 12), e8 * 1.8), .36)
            if hush:      # a walking bass and a brush, nothing else
                put(t0 + q * 2 * e8, hat(), .05); put(t0 + (q * 2 + 1) * e8, hat(), .025 if q % 2 == 0 else .05); continue
            put(t0 + (q * 2 + 1) * e8, stab([f(60 + root + i) for i in iv], e8 * .8), .2)
            put(t0 + q * 2 * e8, kick() if q % 2 == 0 else snare(), .42 if q % 2 == 0 else .2)
            for k in (0, 1): put(t0 + (q * 2 + k) * e8, hat(), .07)
            if big:      # a marching drum: rolls between the beats
                for k in range(1, 4): put(t0 + (q * 2 + 1 + k / 4) * e8, snare(), .06 + .02 * k)
    y = y[:int(len(seq) * 8 * e8 * SR)]; y *= .8 / np.abs(y).max()
    OUT.mkdir(parents=True, exist_ok=True); sf.write(OUT / f'{name}.wav', y, SR, subtype='PCM_16'); return OUT / f'{name}.wav'

# name: how its guide is played. Every chase world has its own key; the darker ones their own mode.
GUIDES = dict(
    zoom=dict(shift=-8), typeface=dict(shift=-7), houzz=dict(shift=-5), yahoo=dict(shift=-3, mode='minor'), chocolabs=dict(shift=2), dcard=dict(shift=2, mode='minor'),
    sparks=dict(shift=4, mode='minor'), parade=dict(shift=-2, big=True), title=dict(shift=0, mode='minor', bpm=100, nbars=32, hush=True), edge=dict(shift=0, kind='toy', band=False, bpm=75, nbars=16, tail=0))

def toyroom():
    """`edge` is the guide itself: a toy piano alone in a quiet room, its round folded onto itself so that it has no seam."""
    x, _ = sf.read(render('edge', **{**GUIDES['edge'], 'tail': 0})); n = int(round(GUIDES['edge']['nbars'] * 4 * 60 / GUIDES['edge']['bpm'] * SR)); x = np.pad(x, (0, max(0, n - len(x))))[:n]
    r = np.random.default_rng(5); t = t_(1.8); ir = np.zeros((n, 2)); ir[:len(t)] = lp(r.standard_normal((2, len(t))), 4500).T * np.exp(-t / .42)[:, None]; ir[:int(.012 * SR)] = 0; ir *= .2 / np.sqrt((ir ** 2).sum(0))
    y = np.stack([x + np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(ir[:, c]), n) for c in (0, 1)], 1); y *= .8 / np.abs(y).max()
    f = OUT.parent / 'edge-toy.wav'; sf.write(f, np.concatenate([y, y[:SR * 2]]), SR, subtype='PCM_16'); return f

if __name__ == '__main__':
    for n in sys.argv[1:] or [*GUIDES, 'toyroom']: print(toyroom() if n == 'toyroom' else render(n, **GUIDES[n]), flush=True)
