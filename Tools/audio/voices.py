"""The spoken lines, ElevenLabs eleven_v4, made at build time from src/script.ts. Only finished audio ships.
  python3 Tools/audio/voices.py audition         several voices per part -> .cache/voice/audition/<part>-<voice>.mp3
  python3 Tools/audio/voices.py [id,…]           every line whose words, voice or seed changed -> public/audio/v/<id>.mp3, src/voices.json
  python3 Tools/audio/voices.py check            whisper writes down every clip; prints the ones that differ from the script
The key is read from ~/.config/elevenlabs/tts.key and never printed."""
import concurrent.futures as cf, hashlib, json, os, re, subprocess, sys
from pathlib import Path
from urllib import request, error
ROOT = Path(__file__).resolve().parents[2]; CACHE = ROOT / '.cache/voice'; OUT = ROOT / 'public/audio/v'
CACHE.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
V = dict(george='JBFqnCBsd6RMkjVDRZzb', daniel='onwK4e9ZLuTAKqWW03F9', brian='nPczCjzI2devNBz1zQrb', bill='pqHfZKP75CvOlQylNhV4',
         callum='N2lVS1w4EtoT3dr4eOWO', charlie='IKne3meq5aSn9XLyUdCD', alice='Xb7hH8MSUJpSbSDYk0k2', lily='pFZP5JQG7iQjIQuC4Bku',
         liam='TX3LPaxmHKxFdv7VOQHJ', jessica='cgSgspJ2msm6clMCkdW9', eric='cjVigY5qzO86Huf0OWal', chris='iP95p4xoKVk53GoZ742B',
         will='bIHbv24MWmeRgasZH58o', matilda='XrExE9yKIg1WjnnlVkGX', laura='FGY2WhTYpPnrIDTdsKH5', river='SAz9YHcvj6GT2YYXdXww',
         sarah='EXAVITQu4vr4xnSDxMaL', harry='SOYHLrjzK2X1ezoPC6cr')
# who: voice, direction put before every line, stability, sound treatment
CAST = {
    'duck': ('george', '[grave, dry, unhurried documentary narrator]', .5, ''),
    'hr': ('alice', '[polite airport announcement]', .5, 'highpass=f=320,lowpass=f=4300,aecho=0.8:0.5:46|83:0.22|0.12,volume=1.1'),
    'bot': ('chris', '[excited toy robot, clipped syllables]', .4, 'asetrate=44100*1.13,aresample=44100,atempo=0.95,flanger=delay=3:depth=1.2:speed=0.3:regen=35,highpass=f=280,lowpass=f=5200'),
    'mom': ('jessica', '[warm mother on the phone, talking fast]', .4, 'highpass=f=330,lowpass=f=3500,acompressor=threshold=-20dB:ratio=4,volume=1.2'),
    'recruiter': ('liam', '[very enthusiastic voicemail]', .35, 'highpass=f=260,lowpass=f=4600'),
    'webpack': ('river', '[fragile, on a therapist\'s couch]', .35, ''),
    'tile1': ('will', '[video call]', .4, 'highpass=f=260,lowpass=f=5000'),
    'tile2': ('laura', '[video call]', .4, 'highpass=f=260,lowpass=f=5000'),
    'tile3': ('eric', '[video call]', .4, 'highpass=f=260,lowpass=f=5000'),
}
SEED = {'cookie-awkward': 11, 'name2': 22, 'cookie-no': 21, 'recruiter': 21, 'sdk': 22, 'plug': 22, 'search': 22, 'choco': 23, 'counter': 21, 'ff': 22, 'gong': 22, 'mom': 23, 'tools': 21, 'idle1': 22, 'bot-money': 22, 'bot-alive': 22, 'bot-what1': 21, 'midnight': 33, 'bang': 33}   # id: the take the listener chose
CUT = {'gong': 1.56}      # the voice says some short lines twice: seconds to keep
def tts(voice, text, stab, seed):
    key = open(os.path.expanduser('~/.config/elevenlabs/tts.key')).read().strip()
    body = json.dumps(dict(text=text, model_id='eleven_v4', seed=seed, language_code='en', voice_settings=dict(stability=stab, similarity_boost=.8))).encode()
    for i in range(4):
        try: return request.urlopen(request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{V[voice]}?output_format=mp3_44100_128', body, {'xi-api-key': key, 'Content-Type': 'application/json'}), timeout=120).read()
        except error.HTTPError as e:
            m = e.read().decode()[:200]
            if e.code != 429 or i == 3: raise SystemExit(f'ElevenLabs {e.code} {m}')
            import time; time.sleep(3 + 4 * i)
def raw(voice, text, stab=.5, seed=7):
    h = hashlib.sha1(f'{voice}|{text}|{stab}|{seed}'.encode()).hexdigest()[:14]; f = CACHE / f'{h}.mp3'
    if not f.exists(): f.write_bytes(tts(voice, text, stab, seed))
    return f
def finish(src, dst, fx, at=-17):
    # trim the silence at both ends, the treatment, then one loudness for everybody
    trim = 'silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.09,areverse'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-af', ','.join(x for x in (trim, fx, f'loudnorm=I={at}:TP=-1.5:LRA=11') if x), '-ac', '1', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '64k', str(dst)], check=True, stdin=subprocess.DEVNULL)
def seconds(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout)
def script():
    js = "import('./src/script.ts').then(m=>console.log(JSON.stringify(m.LINES)))"
    return json.loads(subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', js], capture_output=True, text=True, cwd=ROOT, check=True).stdout)
def audition():
    A = CACHE / 'audition'; A.mkdir(exist_ok=True); T = {l['id']: l.get('say') or l['text'] for l in script()}
    P = [('duck', v, ['hello', 'crush']) for v in 'george daniel brian bill callum charlie'.split()] + [('hr', v, ['hr1', 'hr5']) for v in 'alice lily sarah matilda'.split()] + \
        [('mom', v, ['mom']) for v in 'matilda sarah lily laura jessica'.split()] + [('bot', v, ['bot-hi', 'bot-joke']) for v in 'chris harry will charlie'.split()] + [('recruiter', v, ['recruiter']) for v in 'liam jessica laura will'.split()] + [('webpack', v, ['webpack']) for v in 'river callum eric'.split()]
    def one(p):
        who, v, ids = p; c = CAST[who]; fs = []
        for i in ids:
            f = A / f'{who}-{v}-{i}.mp3'; finish(raw(v, f'{c[1]} {T[i]}', c[2]), f, c[3]); fs.append(f)
        o = A / f'{who}-{v}.mp3'; subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', str(f)] for f in fs), []), '-filter_complex', ''.join(f'[{n}:a]apad=pad_dur=0.5[a{n}];' for n in range(len(fs))) + ''.join(f'[a{n}]' for n in range(len(fs))) + f'concat=n={len(fs)}:v=0:a=1', str(o)], check=True, stdin=subprocess.DEVNULL)
        for f in fs: f.unlink()
        return o.name, round(seconds(o), 1)
    with cf.ThreadPoolExecutor(5) as ex:
        for r in ex.map(one, P): print(*r, flush=True)
def make(only=None):
    L = script(); M = {}
    def one(l):
        v, d, st, fx = CAST[l['who']]; fx = ','.join(x for x in (fx, f"atrim=end={CUT[l['id']]},afade=out:st={CUT[l["id"]] - .08:.2f}:d=0.08" if l['id'] in CUT else '') if x); src = raw(v, f"{d} {l.get('say') or l['text']}", st, SEED.get(l['id'], 7)); dst = OUT / f"{l['id']}.mp3"
        stamp = CACHE / f"{l['id']}.stamp"; want = f'{src.name}|{fx}'
        if not dst.exists() or not stamp.exists() or stamp.read_text() != want: finish(src, dst, fx); stamp.write_text(want)
        return l['id'], round(seconds(dst), 2)
    with cf.ThreadPoolExecutor(5) as ex: M = dict(ex.map(one, L))
    for f in OUT.glob('*.mp3'):
        if f.stem not in M: f.unlink()
    (ROOT / 'src/voices.json').write_text(json.dumps(M, separators=(',', ':')) + '\n')
    print(len(M), 'lines', round(sum(M.values())), 's', round(sum(f.stat().st_size for f in OUT.glob('*.mp3')) / 1e6, 2), 'MB')
def takes(ids, seeds):
    T = CACHE / 'takes'; T.mkdir(exist_ok=True); L = {l['id']: l for l in script()}
    def one(p):
        i, k = p; l = L[i]; v, d, st, fx = CAST[l['who']]; f = T / f'{i}~{k}.mp3'; finish(raw(v, f"{d} {l.get('say') or l['text']}", st, k), f, fx); return f.name, round(seconds(f), 1)
    with cf.ThreadPoolExecutor(5) as ex: print(*ex.map(one, [(i, k) for i in ids for k in seeds]))
def check():
    W = os.path.expanduser('~/.cache/whisper-cpp/ggml-small.bin'); N = {'0': 'zero'}
    norm = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' ')).split()
    def one(l):
        w = CACHE / f"{l['id']}.wav"; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / f"{l['id']}.mp3"), '-ar', '16000', '-ac', '1', str(w)], check=True, stdin=subprocess.DEVNULL)
        r = subprocess.run(['whisper-cli', '-m', W, '-f', str(w), '-nt', '-np', '-l', 'en', '-t', '3'], capture_output=True, text=True).stdout.strip(); w.unlink()
        a, b = norm(l['text']), norm(r); import difflib
        return difflib.SequenceMatcher(None, a, b).ratio(), len(b) / max(1, len(a)), l['id'], l['text'], ' '.join(r.split())
    with cf.ThreadPoolExecutor(3) as ex: R = sorted(ex.map(one, script()))
    for q, n, i, t, r in R:
        if q < .86 or n > 1.25: print(f'{q:.2f} {n:.2f} {i}\n   script: {t}\n   heard:  {r}')
    print('checked', len(R))
a = sys.argv[1] if len(sys.argv) > 1 else ''
audition() if a == 'audition' else takes(sys.argv[2].split(','), [int(x) for x in sys.argv[3].split(',')]) if a == 'takes' else check() if a == 'check' else make()
