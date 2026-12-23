"""The duck's voice: a seven-year-old American, designed and spoken on this Mac by Qwen3-TTS (Apache-2.0). No real child was recorded or copied.
  .cache/kid/venv/bin/python Tools/audio/kid.py make [id,…]    three takes of every new or changed line, the best one -> public/audio/v/<id>.mp3, src/voices.json
  … takes id,id 5       five takes of a line to choose from -> .cache/kid/takes/
  … check               whisper writes down every finished clip; prints the ones that differ from the script
Venv: uv venv --python 3.12 .cache/kid/venv && uv pip install --python .cache/kid/venv/bin/python mlx-audio soundfile numpy mlx-whisper
The voice itself is art/voice/kid.wav: one designed sentence that every line is spoken after, so it stays the same kid."""
import difflib, hashlib, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[2]; C = ROOT / '.cache/kid'; RAW = C / 'raw'; OUT = ROOT / 'public/audio/v'; FX = ROOT / 'public/audio/s'; RAW.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
REF = ROOT / 'art/voice/kid.wav'; REFT = "Hi! I'm a duck! And this is David's shelf! He makes websites go really, really fast. Watch this! Whoa! Do it again! Again!"
PICK = json.loads((ROOT / 'art/voice/picks.json').read_text()) if (ROOT / 'art/voice/picks.json').exists() else {}      # id: the take the listener chose
SR = 24000; NUM = {'65': 'sixty five', '11': 'eleven', '7': 'seven', '4': 'four', '2': 'two', '3': 'three', '1': 'one', '90': 'ninety', '150000': 'a hundred and fifty thousand', '1000': 'one thousand', '10000': 'ten thousand', '300': 'three hundred', '3000': 'three thousand'}
def script():
    js = "import('./src/script.ts').then(m=>console.log(JSON.stringify([m.LINES,m.BARKS])))"
    return json.loads(subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', js], capture_output=True, text=True, cwd=ROOT, check=True).stdout)
def words(s):
    s = s.lower().replace('’', "'").replace('%', ' percent'); s = re.sub(r'(?<=\d),(?=\d)', '', s); s = re.sub(r'\d+', lambda m: NUM.get(m[0], m[0]), s)
    return re.sub(r"[^a-z' ]", ' ', s.replace('-', ' ')).replace("'", '').split()
def squash(s): return ''.join(words(s))
TTS = None
def speak(text, seed):
    global TTS
    f = RAW / (hashlib.sha1(f'{REF.stat().st_size}|{text}|{seed}'.encode()).hexdigest()[:14] + '.wav')
    if not f.exists():
        import mlx.core as mx
        if TTS is None:
            from mlx_audio.tts.utils import load_model
            TTS = load_model('mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16')
        r = []
        while not r: mx.random.seed(seed); seed += 100; r = list(TTS.generate(text=text, ref_audio=str(REF), ref_text=REFT, lang_code='english', max_tokens=int(60 + len(text) * 3.2), temperature=.85))      # now and then it says nothing at all
        sf.write(f, np.concatenate([np.array(x.audio) for x in r]), SR)
    return f
def hear(f, prompt=''):
    import mlx_whisper
    r = mlx_whisper.transcribe(str(f), path_or_hf_repo='mlx-community/whisper-large-v3-turbo', word_timestamps=True, language='en', initial_prompt=prompt or None, condition_on_previous_text=False)
    return r['text'].strip(), [(w['word'].strip(), float(w['start']), float(w['end'])) for s in r['segments'] for w in s.get('words', [])]
def trim(a):
    """Silence at both ends; how much was cut in front."""
    n = int(SR * .01); e = np.sqrt(np.convolve(a.astype(np.float64) ** 2, np.ones(n) / n, 'same')); on = np.where(e > max(.006, e.max() * .02))[0]
    if not len(on): return a, 0
    i, j = max(0, on[0] - int(.03 * SR)), min(len(a), on[-1] + int(.14 * SR)); return a[i:j], i / SR
def score(text, f):
    a, sr = sf.read(f); a, off = trim(a); heard, W = hear(f); q = difflib.SequenceMatcher(None, squash(text), squash(heard)).ratio(); d = len(a) / SR
    return q, d, heard, W, a, off
def align(text, W, off, d):
    """When every written word is said: match letters, so 'A.I.' and 'plug-in' find their sounds."""
    T = text.split(); A = ''; own = []
    for i, w in enumerate(T):
        k = squash(w) or ''; A += k; own += [i] * len(k)
    B = ''; at = []
    for w, s, e in W:
        k = squash(w); B += k; at += [(s + (e - s) * n / max(1, len(k)), s + (e - s) * (n + 1) / max(1, len(k))) for n in range(len(k))]
    got = {}
    for m in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for n in range(m.size): i = own[m.a + n]; s, e = at[m.b + n]; got[i] = (min(got[i][0], s), max(got[i][1], e)) if i in got else (s, e)
    out = []; last = 0.0
    for i in range(len(T)):
        if i in got: s, e = got[i]
        else:
            nx = next((got[j][0] for j in range(i + 1, len(T)) if j in got), d + off); s, e = last + off, min(nx, last + off + .3)
        s, e = max(last if out else 0, s - off), max(0, e - off); out.append([round(min(s, d), 2), round(min(max(e, s + .05), d), 2)]); last = s
    return out
def finish(a, dst, at=-16, extra=''):
    t = C / 'fin.wav'; sf.write(t, a, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(t), '-af', ','.join(x for x in ('highpass=f=110', 'deesser=i=0.25', extra, f'loudnorm=I={at}:TP=-1.5:LRA=9') if x), '-ac', '1', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '72k', str(dst)], check=True, stdin=subprocess.DEVNULL)
def make(only=None):
    L, B = script(); J = ROOT / 'src/voices.json'; old = json.loads(J.read_text()) if J.exists() else {}; S = C / 'stamps.json'; st = json.loads(S.read_text()) if S.exists() else {}; M = {}
    for l in L:
        i, text, say = l['id'], l['text'], l.get('say') or l['text']; seeds = [PICK[i]] if i in PICK else [1, 2, 3]; key = f'{say}|{seeds}|{REF.stat().st_size}'
        if (only and i not in only and i in old) or (st.get(i) == key and (OUT / f'{i}.mp3').exists() and isinstance(old.get(i), dict)): M[i] = old[i]; continue
        R = [(*score(say, speak(say, s)), s) for s in seeds]
        # what was written, first; then the usual length for a kid (a take that is far too long says something twice)
        want = .35 + len(squash(say)) * .072; R.sort(key=lambda r: (-round(r[0], 1), abs(r[1] - want))); q, d, heard, W, a, off, s = R[0]
        finish(a, OUT / f'{i}.mp3'); M[i] = dict(d=round(d, 2), w=align(text, W, off, d)); st[i] = key; S.write_text(json.dumps(st)); print(f'{q:.2f} {d:4.1f}s take {s} {i}: {heard}', flush=True)
        J.write_text(json.dumps({**old, **M}, separators=(',', ':')) + '\n')
    for f in OUT.glob('*.mp3'):
        if f.stem not in M: f.unlink()
    J.write_text(json.dumps(M, separators=(',', ':')) + '\n'); print(len(M), 'lines', round(sum(m['d'] for m in M.values())), 's')
def barks():
    _, B = script()
    for k, T in B.items():
        for n, t in enumerate(T, 1):
            R = [(*score(t, speak(t, s)), s) for s in (1, 2, 3, 4)]; R = [r for r in R if r[1] < 2.2] or R; R.sort(key=lambda r: -r[0]); finish(R[0][4], FX / f'{k}{n}.mp3', -15); print(k, n, t, '->', R[0][2], round(R[0][1], 1), flush=True)
def takes(ids, n):
    D = C / 'takes'; D.mkdir(exist_ok=True); L = {l['id']: l for l in script()[0]}
    for i in ids:
        for s in range(1, n + 1): say = L[i].get('say') or L[i]['text']; q, d, h, W, a, off = score(say, speak(say, s)); finish(a, D / f'{i}~{s}.mp3'); print(f'{q:.2f} {d:4.1f}s {i}~{s}: {h}', flush=True)
def check():
    for l in script()[0]:
        h, _ = hear(OUT / f"{l['id']}.mp3"); say = l.get('say') or l['text']; q = difflib.SequenceMatcher(None, squash(say), squash(h)).ratio()
        if q < .9: print(f"{q:.2f} {l['id']}\n   script: {say}\n   heard:  {h}")
    print('checked')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'make': make(a[1].split(',') if len(a) > 1 else None)
    elif a[0] == 'barks': barks()
    elif a[0] == 'takes': takes(a[1].split(','), int(a[2]))
    else: check()
