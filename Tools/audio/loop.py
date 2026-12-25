"""A take of the music -> a loop nobody hears the seam of: uv run -q --with numpy --with scipy python Tools/audio/loop.py name=take [name=take…]  (take@4: the round starts 4 bars in)
.cache/music/<take>.wav -> public/audio/m/<name>.mp3 + src/music.json {name:{bpm,start,end,beat0}} (seconds in the file).
A cover keeps the guide's clock (Tools/audio/tune.py), so the loop is a whole number of bars; its first bar is blended with what the
take plays after the last one (the guide repeats its head there). The downbeat and the tempo are measured on the take."""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import stft
SR = 44100; PAD = .1; OUT = 'public/audio/m'
SPEC = dict(title=(100, 32, '96k'), edge=(75, 16, '96k')); DEFAULT = (150, 40, '112k')      # bpm, bars in a round, bitrate
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, stdin=subprocess.DEVNULL, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def onsets(m):
    """how much gets louder, 200 times a second"""
    f, t, Z = stft(m, SR, nperseg=1024, noverlap=1024 - 220, boundary=None); S = np.log1p(80 * np.abs(Z) / (np.abs(Z).max() + 1e-9)); o = np.maximum(0, np.diff(S, axis=1)).sum(0); o = np.concatenate([[o[0]], o]); return np.maximum(0, o - np.convolve(o, np.ones(80) / 80, 'same'))
HOP = 220 / SR
def tempo(o, bpm):
    a = np.correlate(o, o, 'full')[len(o) - 1:]; ref = 60 / bpm / HOP; P = np.arange(ref * .97, ref * 1.03, .01); return 60 / (max(P, key=lambda p: sum(np.interp(p * k, np.arange(len(a)), a) for k in (4, 8, 16, 32, 64))) * HOP)
def phase(o, g):
    """how far the take runs behind the guide, seconds (a cover keeps the clock: chroma agrees at 0, so only look close by)"""
    n = min(len(o), len(g), int(20 / HOP)); best = max(range(-int(.1 / HOP), int(.12 / HOP)), key=lambda l: float(np.dot(o[max(0, l):n + l], g[max(0, -l):n][:len(o[max(0, l):n + l])]))); return best * HOP
def tuning(m):
    """cents off concert pitch, and the loudest pitch classes"""
    f, t, Z = stft(m, SR, nperseg=8192, noverlap=4096); S = np.abs(Z); sel = (f > 110) & (f < 2000); S = S[sel]; f = f[sel]; k = (S[1:-1] > S[:-2]) & (S[1:-1] >= S[2:]) & (S[1:-1] > .08 * S.max())
    i, j = np.where(k); i = i + 1; a, b, c = np.log(S[i - 1, j] + 1e-9), np.log(S[i, j] + 1e-9), np.log(S[i + 1, j] + 1e-9); d = .5 * (a - c) / (a - 2 * b + c); hz = f[i] + d * (f[1] - f[0]); w = S[i, j]; midi = 69 + 12 * np.log2(hz / 440)
    z = np.sum(w * np.exp(2j * np.pi * midi)); cents = np.angle(z) / (2 * np.pi) * 100; chroma = np.bincount(np.round(midi - cents / 100).astype(int) % 12, w, 12); return cents, chroma / chroma.sum()
def lufs(x):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
def one(name, take):
    take, _, later = take.partition('@'); bpm, bars, br = SPEC.get(name, DEFAULT); x = rd(f'.cache/music/{take}.wav'); m = x.mean(1); o = onsets(m)
    g = rd(f'.cache/music/guide/{name}.wav').mean(1); b = tempo(o, bpm); lag = phase(o, onsets(g)); cents, chroma = tuning(m)
    if abs(b - bpm) > .6: print(f'!! {name}: {b:.2f} BPM, wanted {bpm}')
    L = bars * 4 * 60 / b; n = int(round(L * SR)); s = max(0, int(round(lag * SR))); xf = int(.14 * SR)
    if later: s += int(round(int(later) * 4 * 60 / b * SR))      # start the round this many bars in; its end then flows from the bar before
    have = len(x) - s - n
    if later and have < xf:
        y = x[s:s + n].copy(); w = np.linspace(0, 1, xf)[:, None] * np.pi / 2; y[-xf:] = y[-xf:] * np.cos(w) + x[s - xf:s] * np.sin(w); return finish(name, take, x, y, s, n, b, lag, br, bars, cents, chroma, x[s:s + xf])
    if have < xf: raise SystemExit(f'!! {name}: take too short to loop ({have / SR:.2f} s left)')
    y = x[s:s + n].copy(); w = np.linspace(0, 1, xf)[:, None]; tail = x[s + n:s + n + xf]; same = name == 'edge'; y[:xf] = x[s:s + xf] * (w if same else np.sin(w * np.pi / 2)) + tail * (1 - w if same else np.cos(w * np.pi / 2))
    finish(name, take, x, y, s, n, b, lag, br, bars, cents, chroma, tail)
def finish(name, take, x, y, s, n, b, lag, br, bars, cents, chroma, tail):
    rms = lambda a: 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9); bar = int(n / bars)
    seamdb = (rms(y[-bar:]), rms(y[:bar]), rms(tail))
    p = int(PAD * SR); z = np.concatenate([y[-p:], y, y[:p * 2]])
    z *= 10 ** ((-18 - lufs(z)) / 20); top = 10 ** (-1.5 / 20)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g_ = np.minimum(1, top / (np.abs(z).max(1) + 1e-12)); g_ = uniform_filter1d(minimum_filter1d(g_, int(.008 * SR)), int(.006 * SR)); z = np.clip(z * g_[:, None], -top, top)
    os.makedirs(OUT, exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', br, f'{OUT}/{name}.mp3'], input=z.astype(np.float32).tobytes(), check=True)
    os.makedirs('.cache/hear', exist_ok=True); seam = np.concatenate([z[p + n - 8 * SR:p + n], z[p:p + 8 * SR]]).mean(1); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '24000', f'.cache/hear/seam-{name}.wav'], input=seam.astype(np.float32).tobytes(), check=True)
    J = 'src/music.json'; M = json.load(open(J)) if os.path.exists(J) else {}
    M[name] = dict(bpm=round(b, 2), start=PAD, end=round(PAD + n / SR, 5), beat0=round(PAD + max(0, lag - (s - (int(round(s / (4 * 60 / b * SR))) * 4 * 60 / b * SR)) / SR), 3))
    with open(J + '.tmp', 'w') as f: json.dump(M, f, separators=(',', ':'))
    os.replace(J + '.tmp', J)
    N = 'C C# D D# E F F# G G# A A# B'.split(); top3 = ' '.join(N[i] for i in np.argsort(chroma)[::-1][:5])
    print(f'{name:10s} {take}: {b:.2f} BPM, downbeat {lag:+.3f} s, {cents:+.0f} cents, loudest notes {top3}, loop {n / SR:.2f} s; last bar {seamdb[0]:.1f} dB, first {seamdb[1]:.1f}, after {seamdb[2]:.1f}; {os.path.getsize(f"{OUT}/{name}.mp3") // 1024} kB', flush=True)
if __name__ == '__main__':
    for a in sys.argv[1:]: one(*a.split('='))
