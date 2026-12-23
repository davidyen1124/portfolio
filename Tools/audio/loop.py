"""Takes of the music → loops nobody hears the seam of: uv run -q --with numpy --with scipy python Tools/audio/loop.py [name…]
.cache/music/<take>.wav → public/audio/m/<name>.mp3 + src/music.json (length of one round in seconds).
The end is looked for near `end`, where what would follow sounds most like the beginning, a whole number of beats later. The file holds
the loop with a bit of itself on both sides, so an MP3 decoder may shift it as it likes: the page loops from .1 to .1 + length."""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import stft
SR = 44100; PAD = .1; OUT = 'public/audio/m'
T = dict(caper=('caper-12', 112, 72, 3.0), waddle=('waddle-11', 118, 50, 3.0), office=('office-23', 100, 28.8, 1.6), after=('after-11', 96, 78, 0), credits=('credits-11', 92, 63, 4.0))
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, stdin=subprocess.DEVNULL).stdout, np.float32).reshape(-1, 2).astype(float)
def feat(m):
    f, t, Z = stft(m, SR, nperseg=2048, noverlap=2048 - 441); S = np.abs(Z); e = np.geomspace(60, 12000, 41); B = np.array([S[(f >= a) & (f < max(b, a + 25))].mean(0) if ((f >= a) & (f < max(b, a + 25))).any() else np.zeros(S.shape[1]) for a, b in zip(e, e[1:])]); return np.log1p(60 * B / B.max())      # 100 frames a second
def beat(F, bpm):
    o = np.maximum(0, np.diff(F, axis=1)).sum(0); o -= o.mean(); a = np.correlate(o, o, 'full')[len(o) - 1:]; L = np.arange(20, 900); ref = 6000 / bpm; best = max(np.arange(ref * .94, ref * 1.06, .02), key=lambda p: sum(np.interp(p * k, np.arange(len(a)), a) for k in (1, 2, 4, 8, 16, 32))); return best / 100
def one(n):
    f, bpm, end, wide = T[n]; x = rd(f'.cache/music/{f}.wav')
    if not wide: y = x[:int(end * SR)].copy(); k = int(3.5 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.6; return save(n, y, 'fades out and starts again')      # no two places of this take sound alike
    m = x.mean(1); F = feat(m); b = beat(F, bpm); on = np.maximum(0, np.diff(F, axis=1)).sum(0); s0 = int(np.argmax(np.abs(m) > .02) / SR * 100)
    W = int(b * 8 * 100); best = None
    for s in range(s0, s0 + int(b * 4 * 100), 1):
        if on[s - 2 if s > 2 else 0:s + 3].max() < np.percentile(on, 82): continue
        for k in range(int((end - wide) / b), int((end + wide) / b) + 1):
            if k % 4: continue
            for j in range(-2, 3):
                e = int(round(s + k * b * 100)) + j
                if e + W > F.shape[1]: continue
                A, C = F[:, s:s + W].ravel(), F[:, e:e + W].ravel(); q = np.corrcoef(A, C)[0, 1] - .35 * np.abs(F[:, max(0, e - 12):e].mean() - F[:, max(0, s - 12):s].mean() if s > 12 else 0)
                if best is None or q > best[0]: best = (q, s, e, k)
    q, s, e, k = best; a, z = s * 441, e * 441; w = 3000; ref = m[a:a + 12000]
    z = max(range(z - 660, z + 661, 3), key=lambda p: np.dot(m[p:p + 12000], ref) / (np.linalg.norm(m[p:p + 12000]) + 1e-9)); a = max(0, a - 220); z -= 220 if s else 0
    y = x[a:z].copy(); xf = int(.045 * SR); g = np.linspace(0, 1, xf)[:, None]; y[:xf] = x[a:a + xf] * np.sin(g * np.pi / 2) + x[z:z + xf] * np.cos(g * np.pi / 2)
    return save(n, y, f'from {a / SR:5.2f} to {z / SR:6.2f} s, {k} beats at {60 / b:.1f}, likeness {q:.2f}')
def save(n, y, how):
    p = int(PAD * SR); L = len(y); y = np.concatenate([y[-p:], y, y[:p * 2]])
    r = subprocess.run(['ffmpeg', '-v', 'info', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], input=y.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i']); G = -18 - I; y *= 10 ** (G / 20); pk = np.abs(y).max(); y *= min(1, .97 / pk)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', f'{OUT}/{n}.mp3'], input=y.astype(np.float32).tobytes())
    os.makedirs('.cache/hear', exist_ok=True); t = np.concatenate([y[p + L - 9 * SR:p + L], y[p:p + 7 * SR]]).mean(1); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '24000', f'.cache/hear/seam-{n}.wav'], input=t.astype(np.float32).tobytes())
    print(f'{n:8s} {how}, {os.path.getsize(f"{OUT}/{n}.mp3") // 1024} kB', flush=True); return n, round(L / SR, 5)
if __name__ == '__main__':
    import multiprocessing as mp
    R = json.load(open('src/music.json')) if os.path.exists('src/music.json') else {}
    with mp.Pool(5) as p: R.update(p.map(one, sys.argv[1:] or list(T)))
    json.dump(dict(sorted(R.items())), open('src/music.json', 'w'))
