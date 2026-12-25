"""Everybody who talks, designed and spoken on this Mac by Qwen3-TTS (Apache-2.0). Nobody real was recorded or copied.
  V=.cache/kid/venv/bin/python
  $V Tools/audio/voices.py design who[,who] [n]   n candidate voices per speaker (and per mood) -> .cache/voice/design/
  $V Tools/audio/voices.py choose who~mode~i …    the candidate becomes art/voice/<who>[-mode].wav (what every line is spoken after)
  $V Tools/audio/voices.py derive who~mode,… [n]  candidates for another mood, cloned from the chosen voice itself
  $V Tools/audio/voices.py pick id~n,…            keep that take (art/voice/picks.json); then make id
  $V Tools/audio/voices.py make [id,…|who]        takes of every new or changed line, the best one -> public/audio/v, src/voices.json
  $V Tools/audio/voices.py barks [id,…]           the little noises -> public/audio/v/hup1…
  $V Tools/audio/voices.py takes id,id [n]        n takes of a line to choose from by ear -> .cache/voice/takes/
  $V Tools/audio/voices.py reel name id,id,…      one wav + list for the listener -> .cache/hear/<name>.wav .txt
  $V Tools/audio/voices.py check                  whisper writes down every finished clip; prints those that differ from the script
Venv: uv venv --python 3.12 .cache/kid/venv && uv pip install --python .cache/kid/venv/bin/python mlx-audio soundfile numpy scipy mlx-whisper   (+ brew install rubberband)
Takes chosen by ear are in art/voice/picks.json {id: [spelling, seed]}."""
import difflib, hashlib, json, os, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, lfilter
from scipy.ndimage import minimum_filter1d, uniform_filter1d

ROOT = Path(__file__).resolve().parents[2]; C = ROOT / '.cache/voice'; RAW = C / 'raw'; OUT = ROOT / 'public/audio/v'; ART = ROOT / 'art/voice'; HEAR = ROOT / '.cache/hear'
for d in (RAW, C / 'design', C / 'takes', OUT, ART, HEAR): d.mkdir(parents=True, exist_ok=True)
SR = 24000; OSR = 44100

# who: {mode: (reference sentence, [voice descriptions to audition])}. The first mode is the everyday one.
A = 'General American accent.'
CAST = {
 'david': {
  'run': ("Wait, wait, wait! Not right now! They're right behind me! Whoa, did you see that? No way am I stopping!", [
   f"A real eight-year-old American boy, scrappy and quick. High, slightly raspy child's voice, talking very fast, out of breath from running, very expressive, a little scared. A real child, not an adult imitating one, not anime. {A}",
   f"A nine-year-old American boy, cheeky underdog. Bright boyish voice that jumps up when excited, rushing his words, breathless, dramatic and funny. Sounds like a real kid recorded at home. {A}",
   f"A small eight-year-old American boy with a thin, husky, high voice, gasping between words as he runs, indignant and lively, big swings of pitch. {A}",
   f"A nine-year-old American boy telling a wild story he can hardly get out: clear child voice, medium-high pitch, hurried, panicky, comic timing, very animated. {A}"]),
 },
 'janet': {
  'sing': ("Hiii! Oh my gosh, it is so great to finally meet you! I just have one teeny tiny question. Do you have fifteen minutes? Amazing!", [
   f"A woman in her thirties, a relentlessly cheerful corporate recruiter. Sing-song sunshine voice that lilts up at the end of every phrase, slightly nasal, bright, a big smile you can hear. {A}",
   f"American woman, thirty-five, a recruiter on a sales call: nasal, chirpy, musical sing-song melody, stretches her vowels, sugary and unstoppable. {A}",
   f"An over-friendly American woman in her thirties with a high nasal lilting voice, like a preschool teacher selling timeshares: sugary, singsong, never stops smiling. {A}",
   f"A bubbly American woman in her early thirties, Californian office cheer, a bit nasal, upspeak, sing-song, very enthusiastic and pushy in the nicest way. {A}"]),
  'soft': ("Oh. Um... I didn't mean to bother you. I just... I really wanted to say hello. Is that okay? Just hello.", [
   f"A bubbly American woman in her early thirties, a bit nasal, suddenly small, shy and sincere, speaking softly and slowly, almost hurt. {A}"] * 4),
 },
 'crowd1': {'a': ("Oh my goodness, look who it is! I have been reading all about you! You are just wonderful!", [
   f"A gushing American woman around forty, high chirpy bird-like voice, breathy swooning delight, over-friendly. {A}",
   f"An over-friendly American woman in her forties, fluttery warbling soprano, theatrical and adoring. {A}",
   f"A warm gushing American aunt-like woman, high and trilling, talks as if to a puppy. {A}"])},
 'crowd2': {'a': ("Oh my god, hi! No way, it's actually you! Can we talk? Like, right now? This is so exciting!", [
   f"An American woman in her early twenties, fast, high, valley-girl fan, squealing and breathless, bubbly and nasal. {A}",
   f"A hyper-excited young American woman, quick clipped upspeak, loud fan-girl energy. {A}",
   f"A peppy American cheerleader type, young woman, sharp bright voice, very fast. {A}"])},
 'crowd3': {'a': ("Hey, buddy! Great to see you! Love it, love the hustle! Here, let me give you my card!", [
   f"A hearty American man in his thirties, loud enthusiastic salesman, booming friendly laugh in the voice, a little too close. {A}",
   f"An American startup bro, male, around thirty, energetic, pumped, surfer-like cheer, loud. {A}",
   f"A jolly big American man, game-show host energy, loud, warm and pushy. {A}"])},
 'crowd4': {'a': ("Well, hello there, friend. We have been hearing such wonderful things. Come on over, we don't bite!", [
   f"A smooth American man around fifty, soft nasal sing-song voice, syrupy friendly, slightly creepy, like a cult recruiter. {A}",
   f"A middle-aged American man with a thin reedy tenor voice, gentle, overly warm, slow smile, a bit unsettling. {A}",
   f"A cheerful American dad-like man, nasal tenor, corny and enthusiastic. {A}"])},
 'crowd5': {'a': ("Hi hi hi! Ooh, look at you! Just one little second, pretty please? This is so so great!", [
   f"A very high-pitched squeaky American adult, like a chirping little bird that can talk, rapid and thrilled. Falsetto. {A}",
   f"A tiny shrill excitable American voice, very high, cartoon parrot-like, fast and happy. {A}",
   f"An American man speaking in an extremely high falsetto, giddy, fluttery, over-friendly. {A}"])},
 'goat': {'a': ("Hey! Hey, you! I was in the middle of something! Who did this? That is my lunch!", [
   f"A grumpy old goat who talks: an American man with a nasal, quavering, bleating voice, impatient and loud. {A}",
   f"A cranky American man with a high wavering stuttering voice that bleats like a goat, irritated, shouting. {A}",
   f"An impatient nasal American office worker, shaky bleating vibrato voice, annoyed. {A}"])},
 'moose': {'a': ("Oh, sorry there. Excuse me, if you don't mind. We'll just set this down right here, eh.", [
   "A very large, polite Canadian man with an extremely deep bass voice, speaking very slowly and calmly. Canadian accent.",
   "A huge gentle Canadian mover, very low rumbling bass, slow, unhurried, courteous, Ontario accent.",
   "A deep-voiced slow polite Canadian man, resonant bass-baritone, deadpan and soft. Canadian accent."])},
 'hippo': {'a': ("Mm-hm. Yes. I see. That goes in the blue folder, honey. I was just resting my eyes.", [
   f"A large sleepy middle-aged American woman, very low husky contralto, slow, dry and unimpressed, half yawning. {A}",
   f"A heavy bored American woman accountant, deep alto voice, monotone, drowsy, deadpan. {A}",
   f"An older American woman with a deep, rich, lazy voice, sleepy and sarcastic, slow. {A}"])},
 'frog1': {'a': ("No. Not today. Come back tomorrow. I have a stamp, and I am not afraid to use it.", [
   f"A tiny croaky American man, hoarse creaky throaty voice like a frog, flat and businesslike. {A}",
   f"A small grumpy creature with a raspy, gravelly, croaking male voice, clipped and official. {A}",
   f"An American man with a very hoarse, froggy, vocal-fry croak, deadpan. {A}"])},
 'frog2': {'a': ("Oh no you don't! Absolutely not! I have told you a hundred times! Never! Not on my watch!", [
   f"A tiny croaky American woman, high raspy squawky voice like a little frog, argumentative and shrill. {A}",
   f"A small hoarse high-pitched old lady voice, croaking, outraged. {A}",
   f"A squeaky raspy little creature voice, female, croaky and indignant. {A}"])},
 'owl1': {'a': ("Hello? Sorry, I've been up all night. Is this thing working? Who is that? I can't see you.", [
   f"A tired American male college student, soft round hooty voice, worried, mouth like saying 'ooh', sleep deprived. {A}",
   f"A nerdy exhausted young American man, hollow breathy head voice, anxious and slow. {A}",
   f"A sleepy American university boy, mellow hooting tone, wide-eyed and worried. {A}"])},
 'owl2': {'a': ("Ugh, seriously? It is three in the morning. Some of us are trying to study here. Please.", [
   f"A tired American female college student, round hooty alto voice, irritable and sleepy. {A}",
   f"A cranky young American woman, hushed, sleep deprived, hollow breathy voice. {A}",
   f"An exhausted American student girl, drawn-out owl-like vowels, grumpy. {A}"])},
 'tortoise': {'a': ("Well... now... there is no hurry... my young friend... I have all the time... in the world.", [
   "An ancient, very kind old man, about a hundred years old, speaking extremely slowly with long pauses, soft, wobbly, warm. American accent.",
   "A very old American grandfather, thin creaky gentle voice, unbelievably slow, serene and patient. American accent.",
   "An extremely elderly wise man, deep soft quavering voice, each word dragged out, loving. American accent."])},
}

# Moods that must stay the same person: the chosen voice is made to say something in that mood (Base model), the best take becomes the reference.
DERIVE = {
 ('david', 'calm'): "Oh. Okay. I guess that's fine. It's just... really quiet in here. I don't know about this.",
 ('david', 'shout'): "NO! Stop it! Leave me ALONE! I said GET OFF! Run, run, RUN! AAAH!",
 ('crowd1', 'run'): "WAIT! Wait for me! Please! Come BACK! I only need ONE second! Hello? HELLO!",
 ('crowd2', 'run'): "HEY! Wait up! Oh my GOD! Don't go! Come BACK! Please, please, PLEASE!",
 ('crowd3', 'run'): "HEY! BUDDY! Hold UP! Don't run! Come ON! One MINUTE! Just ONE!",
 ('crowd4', 'run'): "WAIT! Friend! Come BACK! You'll LOVE it here! PLEASE! Don't GO!",
 ('crowd5', 'run'): "WAIT wait WAIT! Come BACK! Oh PLEASE! Just a SECOND! HELLO!",
}
def derive(pairs, n=6):
    for p in pairs:
        who, mode = p.split('~'); text = DERIVE[who, mode]; main = next(iter(CAST[who])); jobs = [(who, main, text, s) for s in range(1, n + 1)]
        speak_all(jobs)
        for i in range(1, n + 1):
            a, _ = sf.read(rawpath(who, main, text, i)); a, _ = trim(a); sf.write(C / 'design' / f'{who}~{mode}~{i}.wav', a, SR, subtype='FLOAT')
        print('derived', p, flush=True)

def script():
    js = "import('./src/script.ts').then(m=>console.log(JSON.stringify([m.LINES,m.BARKS])))"
    return json.loads(subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', js], capture_output=True, text=True, cwd=ROOT, check=True).stdout)

# ── words ──
NUM = {'65': 'sixty five', '11': 'eleven', '7': 'seven', '4': 'four', '2': 'two', '3': 'three', '1': 'one', '90': 'ninety', '150000': 'a hundred and fifty thousand', '1000': 'one thousand', '10000': 'ten thousand', '300': 'three hundred', '3000': 'three thousand', '2012': 'twenty twelve', '2024': 'twenty twenty four'}
def words(s):
    s = unicodedata.normalize('NFKD', s.replace('’', "'")).encode('ascii', 'ignore').decode()
    s = s.lower().replace('%', ' percent'); s = re.sub(r'(?<=\d),(?=\d)', '', s); s = re.sub(r'\d+', lambda m: NUM.get(m[0], m[0]), s)
    return re.sub(r"[^a-z' ]", ' ', s.replace('-', ' ')).replace("'", '').split()
def squash(s): return ''.join(words(s))

# ── models ──
_M = {}
def model(kind):
    if kind not in _M:
        import mlx.core as mx
        from mlx_audio.tts.utils import load_model
        mx.set_cache_limit(2 ** 29)      # the Mac is shared: don't hoard
        _M.clear(); _M[kind] = load_model(f'mlx-community/Qwen3-TTS-12Hz-1.7B-{kind}-bf16')
    return _M[kind]
def generate(fn, seed, **kw):
    import mlx.core as mx
    r = []; s = seed
    for _ in range(4):      # now and then it says nothing at all
        mx.random.seed(s); r = list(fn(**kw)); s += 100
        if r: break
    y = np.concatenate([np.array(x.audio, np.float32) for x in r] or [np.zeros(SR // 10, np.float32)]); mx.clear_cache(); return y
def refpath(who, mode): first = next(iter(CAST[who])); return ART / (f'{who}.wav' if mode == first else f'{who}-{mode}.wav')

def design(whos, n=4):
    for who in whos:
        for mode, (text, V) in CAST[who].items():
            for i, desc in enumerate(V[:n], 1):
                f = C / 'design' / f'{who}~{mode}~{i}.wav'
                if f.exists(): continue
                m = model('VoiceDesign')
                a = generate(m.generate_voice_design, 10 * i + 1, text=text, language='English', instruct=desc, max_tokens=int(60 + len(text) * 3), temperature=.85)
                sf.write(f, a, SR); print(f.name, round(len(a) / SR, 1), 's', flush=True)

def choose(picks):
    R = ART / 'refs.json'; refs = json.loads(R.read_text()) if R.exists() else {}
    for p in picks:
        who, mode, i = p.split('~'); derived = (who, mode) in DERIVE
        a, _ = sf.read(C / 'design' / f'{who}~{mode}~{i}.wav'); a, _ = trim(a); sf.write(refpath(who, mode), a, SR, subtype='PCM_16')
        refs[refpath(who, mode).stem] = dict(text=DERIVE[who, mode], clone_of=who, seed=int(i)) if derived else dict(text=CAST[who][mode][0], design=CAST[who][mode][1][int(i) - 1], seed=10 * int(i) + 1); print(p, '->', refpath(who, mode).name)
    R.write_text(json.dumps(refs, indent=1) + '\n')

# ── ears ──
def hear(a):
    """What whisper writes down, and when each word is said."""
    import mlx_whisper
    b = np.concatenate([np.zeros(int(.2 * 16000)), resample_poly(a, 2, 3), np.zeros(int(.3 * 16000))]).astype(np.float32)
    r = mlx_whisper.transcribe(b, path_or_hf_repo='mlx-community/whisper-large-v3-turbo', word_timestamps=True, language='en', condition_on_previous_text=False)
    return r['text'].strip(), [(w['word'].strip(), max(0, float(w['start']) - .2), max(0, float(w['end']) - .2)) for s in r['segments'] for w in s.get('words', [])]
def trim(a, sr=SR):
    """Silence at both ends (≤ 15 ms left in front); how much was cut in front."""
    n = int(sr * .008); e = np.sqrt(np.maximum(0, uniform_filter1d(a.astype(np.float64) ** 2, n))); on = np.where(e > max(.004, e.max() * .03))[0]; off = np.where(e > max(.0022, e.max() * .011))[0]
    if not len(on): return a, 0
    i, j = max(0, on[0] - int(.012 * sr)), min(len(a), max(on[-1], off[-1]) + int(.13 * sr)); y = a[i:j].copy()
    k = min(len(y), int(.004 * sr)); y[:k] *= np.linspace(0, 1, k); k = min(len(y), int(.04 * sr)); y[-k:] *= np.linspace(1, 0, k)
    return y, i / sr
def align(text, W, off, d):
    """When every written word is said: match letters, so 'S-D-K' and 'plug-in' find their sounds."""
    T = text.split(); Al = ''; own = []
    for i, w in enumerate(T):
        k = squash(w); Al += k; own += [i] * len(k)
    B = ''; at = []
    for w, s, e in W:
        k = squash(w); B += k; at += [(s + (e - s) * n / max(1, len(k)), s + (e - s) * (n + 1) / max(1, len(k))) for n in range(len(k))]
    got = {}
    for m in difflib.SequenceMatcher(None, Al, B, autojunk=False).get_matching_blocks():
        for n in range(m.size): i = own[m.a + n]; s, e = at[m.b + n]; got[i] = (min(got[i][0], s), max(got[i][1], e)) if i in got else (s, e)
    out = []; last = 0.0
    for i in range(len(T)):
        if i in got: s, e = got[i]
        else:
            nx = next((got[j][0] for j in range(i + 1, len(T)) if j in got), d + off); s = last + off; e = max(s + .05, min(nx, s + .3))
        s, e = max(last if out else 0, s - off), max(0, e - off); out.append([round(min(s, d), 2), round(min(max(e, s + .05), d), 2)]); last = s
    return out

# ── loudness: BS.1770 K-weighting, −16 LUFS, peaks ≤ −1.5 dB ──
def kweight(x):
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]      # 48 kHz coefficients
    y = resample_poly(x, 160, 147); return lfilter(b2, a2, lfilter(b1, a1, y))
def lufs(x):
    y = kweight(x); n, h = 19200, 4800
    if len(y) < n: y = y[np.argmax(np.abs(y) > np.abs(y).max() * .03):]; return -0.691 + 10 * np.log10(np.mean(y ** 2) + 1e-12)
    p = np.array([np.mean(y[i:i + n] ** 2) for i in range(0, len(y) - n + 1, h)]); l = -0.691 + 10 * np.log10(p + 1e-12); g = p[l > -70]; r = -0.691 + 10 * np.log10(g.mean()) - 10; return -0.691 + 10 * np.log10(p[l > max(-70, r)].mean())
def limit(x, top):
    g = np.minimum(1, top / (np.abs(x) + 1e-12)); g = minimum_filter1d(g, int(.006 * OSR)); g = uniform_filter1d(g, int(.004 * OSR)); return np.clip(x * g, -top, top)
def level(x, at=-16.0):
    g = 1.0; y = x
    for _ in range(4):
        y = limit(x * g, 10 ** (-2.2 / 20)); d = at - lufs(y)
        if abs(d) < .2: break
        g *= 10 ** (min(d, 6) / 20)
    return y

def rubber(a, semis, formant=False):
    t, u = C / 'rb-in.wav', C / 'rb-out.wav'; sf.write(t, a, SR, subtype='FLOAT'); subprocess.run(['rubberband', '-3', '-q', '-p', str(semis), *(['-F'] if formant else []), str(t), str(u)], check=True, stdin=subprocess.DEVNULL, capture_output=True); return sf.read(u)[0]
def colour(who, a, i=None):
    """What a costume (and a place) does to a voice. tempo < 1 is slower."""
    for f in (FX.get(who), PLACE.get(i)):
        if f: a = wear(f, a)
    return a
def tempo(who, i=None): return FX.get(who, {}).get('tempo', 1.0) * PLACE.get(i, {}).get('tempo', 1.0)
def wear(f, a):
    if f.get('semis') or f.get('tempo'):
        t, u = C / 'rb-in.wav', C / 'rb-out.wav'; sf.write(t, a, SR, subtype='FLOAT'); subprocess.run(['rubberband', '-3', '-q', '-p', str(f.get('semis', 0)), '-T', str(f.get('tempo', 1.0)), *(['-F'] if f.get('formant') else []), str(t), str(u)], check=True, stdin=subprocess.DEVNULL, capture_output=True); a = sf.read(u)[0]
    if f.get('bleat'):      # a goat: the pitch and the loudness both shiver
        rate, depth = f['bleat']; t = np.arange(len(a)) / SR; d = depth / (2 * np.pi * rate); at = np.clip((t + d * np.sin(2 * np.pi * rate * t)) * SR, 0, len(a) - 1); a = np.interp(at, np.arange(len(a)), a) * (1 - .22 + .22 * np.sin(2 * np.pi * rate * t + 1.2))
    if f.get('croak'):      # a frog: the voice breaks into fast little pulses
        rate, depth = f['croak']; ph = (np.arange(len(a)) / SR * rate) % 1; pulse = np.minimum(1, ph / .12) * np.exp(-np.maximum(0, ph - .12) * 3.2); a = a * (1 - depth + depth * 1.8 * pulse)
    if f.get('af'):
        t, u = C / 'fx-in.wav', C / 'fx-out.wav'; sf.write(t, a, SR, subtype='FLOAT'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(t), '-af', f['af'], '-c:a', 'pcm_f32le', str(u)], check=True, stdin=subprocess.DEVNULL); a = sf.read(u)[0]
    return a
FX = {
    'goat': dict(bleat=(8.5, .055)),
    'moose': dict(semis=-3, tempo=.9),
    'hippo': dict(semis=-2, tempo=.9),
    'frog1': dict(semis=3.5, croak=(36, .68)),
    'frog2': dict(semis=2.5, croak=(44, .68)),
    'crowd2': dict(semis=-2),      # less little girl
    'owl1': dict(semis=-1, af='equalizer=f=420:t=o:w=1.2:g=6,lowpass=f=6500'),
    'owl2': dict(semis=-1, af='equalizer=f=480:t=o:w=1.2:g=6,lowpass=f=7000'),
    'tortoise': dict(semis=-1.5, tempo=.8),
}
PLACE = {      # by line
    'hour': dict(tempo=.83),
    'c_node': dict(tempo=1.2),
    'thex': dict(af='highpass=f=180,lowpass=f=1500,aecho=0.8:0.6:18|31:0.35|0.25'),      # behind a pane
    'b_ok': dict(af='lowpass=f=900,aecho=0.8:0.5:12:0.25'),      # under a pile
    'circle': dict(af='equalizer=f=160:t=o:w=1.5:g=7,acompressor=threshold=0.08:ratio=4:makeup=2,lowpass=f=9000'),      # right on the microphone
}
SAY = {      # other spellings to try when the voice gets a word wrong
    'back': ["It goes backwards! That's how résumés work!", "It goes backwards! That's how rez-oo-mays work!", "It goes backwards. That's how... rezzumays work!"],
    'paper': ["Is this your résumé? ... ... Delicious.", "Is this your rez-oo-may? ... ... Mmm. Delicious.", "Is this your rezzumay? ... Delicious."],
    'p_zoom': ["Zoom! That's now. Don't ask what I do there!", "Zoom! That's now! Shhh... don't ask what I do there.", "Zoom! That's now. Um... don't ask what I do there."],
    'p_chocolabs': ["Choco labs! There's no chocolate. I checked.", "Chocolate Labs! There's no chocolate... I checked."],
    'ninety': ["Ninety percent coverage!", "Ninety percent cover-idge!"],
    'twosec': ["Now it takes two SECONDS!", "Now it takes two secondssss!"],
    'ohhh': ["Ohhhhhhhh!", "Oooooooh!", "Oh... ohhhhh!"],
    'exam': ["Shhh! I have an exam!", "Shhhhh... I have an exam!"],
    'who': ["Whoo?", "Hooo?"], 'who2': ["Whoooooo?", "Hoooooo?"],
    'p_yahoo': ["YAAAAA-HOOOO! Four and a half years of numbers.", "Yeee-HAW! Yahoo! Four and a half years of numbers.", "YA-HOOOOOO! Four and a half years of numbers!"],
    'brakes': ["BRAAAAKES!", "BRAKES!!! "], 'downhill': ["DOWNHILLLLL!", "DOWN HILL!"], 'installs': ["A hundred and fifty thousand... IN-STALLS!", "A hundred and fifty thousand INSTALLS!"],
    'phew': ["Whew! No thank you!", "Hhhhoo! No thank you!"], 'noodles': ["Finally... They're cold.", "Oh. Finally... ... they're cold."],
    'f_momo': ["Moe-moe Sim! You're my cat. Be bad.", "Moh-moh Sim! You're my cat... Be bad."], 'f_rave': ["Moe-moe Rave! Same cat. Night shift.", "Moh-moh Rave! Same cat! Night shift!"], 'f_bar': ["Mini bar PANIC! Don't touch anything!"], 'side': ["He has SIDE PROJECTS!!!", "Oh my gosh! He has SIDE PROJECTS!", "He HAS... SIDE... PROJECTS!!"],
    'standing': ["You're standing on it.", "You're... standing on it."],
    'ab': ["A? ... Or B?", "Hmm. A? Or... Bee?"], 'lcp': ["Blurry... ... blurry... ... there! Faster photos!", "Blurry? ... Blurry... THERE! Faster photos!"],
    'email': ["Your... ... email?", "Um... your... email?"], 'fifteen': ["It's only fifteen MINUTES!", "WAIT! It's only fifteen minutes!"],
    'tested': ["Tested! Tested! Tested!", "Tested. Tested. Tested."], 'pine1': ["PINEAPPLE!", "PINE-APPLE!!"], 'pine2': ["NO!! Pineapple!", "NO pineapple!"],
    'js': ["Sixty-five percent smaller! I feel... flat.", "Sixty-five percent smaller! I feel... ... flat.", "Sixty five percent smaller! ... I feel, flat."],
    'mind': ["Do you MIND?", "Huh? ... Do you MIND?"], 'c_react': ["He does REACT!!!", "He DOES react!!", "He does... REACT!"], 'c_node': ["Node dot Jay Ess! Oh, my heart!", "Node dot J S! Oh my heart!"],
    'aah1': ["Aaaaaaaaaah!", "Noooooooooo!", "Aaaaah! Help!", "Aaaa-aaaaa-aaah!"], 'aah2': ["Waaaaaaaaah!", "Whoaaaaaaaaa!", "Aaaaah! No!", "Aaaa-aaaaa-aaah!"], 'aah3': ["No no no no no!", "Nonono no no no!"], 'hup4': ["Hyup!", "Hah!", "Hnngh!"], 'whee3': ["Whoaaaaaa!", "WHOOOOAAA!"],
}
QUIET = dict(odd=-19.0, exam=-19.0)      # whispers stay small
def finish(a, dst, at=-16.0, br='72k', hp=90):
    y = resample_poly(a, 147, 80)
    from scipy.signal import butter, sosfilt
    y = sosfilt(butter(2, hp, 'high', fs=OSR, output='sos'), y); y = level(y, at)
    for k in range(3):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(OSR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', br, str(dst)], input=y.astype(np.float32).tobytes(), check=True)
        z = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(dst), '-ac', '1', '-ar', str(OSR), '-f', 'f32le', '-'], capture_output=True, stdin=subprocess.DEVNULL, check=True).stdout, np.float32)
        pk = 20 * np.log10(np.abs(z).max() + 1e-9)
        if pk <= -1.5: break
        y = y * 10 ** ((-1.6 - pk) / 20)
    return len(z) / OSR

# ── what the model will not do on request: whispering and the long scream ──
def whisper(a):
    """The same mouth without the voice: where the voice buzzes, each frame keeps its smooth spectral shape with random phase; hisses and clicks stay as they were."""
    from scipy.signal import stft, istft, butter, sosfilt
    n, h = 512, 128; _, _, X = stft(a.astype(float), SR, nperseg=n, noverlap=n - h); rng = np.random.default_rng(3)
    c = np.fft.irfft(np.log(np.abs(X) + 1e-6), axis=0); c[28:-27] = 0; env = np.exp(np.fft.rfft(c, axis=0).real)      # the harmonics are gone, the vowel is left
    env *= np.sqrt(np.sum(np.abs(X) ** 2, 0) / (np.sum(env ** 2, 0) + 1e-12))
    Z = env * np.exp(2j * np.pi * rng.random(X.shape))
    f = np.fft.rfftfreq(n, 1 / SR); Z *= (np.clip(f / 900, .12, 1) * np.where(f > 6000, .6, 1))[:, None]      # breath has little chest in it
    x = np.pad(a.astype(float), (n, n)); v = []
    for k in range(X.shape[1]):      # how much does this frame buzz
        q = x[n // 2 + k * h:n // 2 + k * h + n]; q = q - q.mean() if len(q) else q; r = np.correlate(q, q, 'full')[len(q) - 1:]; v.append(r[48:400].max() / (r[0] + 1e-12) if len(r) > 400 else 0)
    v = uniform_filter1d(np.clip((np.array(v) - .15) / .25, 0, 1), 3)
    Z *= np.sqrt(np.sum(np.abs(X) ** 2, 0) / (np.sum(np.abs(Z) ** 2, 0) + 1e-12)) * .9
    _, y = istft(Z * v + X * (1 - v), SR, nperseg=n, noverlap=n - h); y = y[:len(a)]
    return sosfilt(butter(2, 250, 'high', fs=SR, output='sos'), y)
def post(i, a, W):
    """By line, after the costume. W = [(word, start, end)] of what was heard; comes back moved along with the sound."""
    f = POST.get(i); W = list(W)
    if not f: return a, W
    def word(k):      # where word k begins: a number (from the end if negative) or the first word that starts like this
        if isinstance(k, int): j = k % max(1, len(W))
        else: j = next((n for n, w in enumerate(W) if squash(w[0]).startswith(k)), None)
        return None if j is None or not W else W[j][1]
    def splice(p, q):      # joined with 12 ms of blend
        x = min(int(.012 * SR), len(p), len(q)); r = np.linspace(0, 1, x); return np.concatenate([p[:len(p) - x], p[len(p) - x:] * (1 - r) + q[:x] * r, q[x:]])
    if 'stretch' in f:      # from the start of a word to the end (or for that word alone)
        k, factor, *one = f['stretch']; t0 = word(k)
        if t0 is not None:
            c = int((t0 + .03) * SR); end = len(a)
            if one:
                nxt = [w[1] for w in W if w[1] > t0 + .05]; end = int(min(nxt) * SR) if nxt else len(a)
            mid = wear(dict(tempo=1 / factor, semis=f.get('lift', 0)), a[c:end]); grow = (len(mid) - (end - c)) / SR; t1 = end / SR; y = splice(a[:c], mid); a = splice(y, a[end:]) if end < len(a) else y
            move = lambda t: t if t <= t0 else t0 + (t - t0) * factor if t <= t1 else t + grow
            W = [(w, move(s), move(e)) for w, s, e in W]
    if 'gap' in f:      # a beat of silence before a word
        k, d = f['gap']; t0 = word(k)
        if t0 is not None:
            lo, hi = max(int(.15 * SR), int((t0 - .22) * SR)), min(len(a), int((t0 + .1) * SR)); e = uniform_filter1d(a[lo:hi].astype(float) ** 2, int(.02 * SR)); c = lo + int(np.argmin(e)) if hi > lo else int(t0 * SR); n = int(.02 * SR); head = a[:c].copy(); tail = a[c:].copy(); head[-n:] *= np.linspace(1, 0, min(n, len(head))); tail[:n] *= np.linspace(0, 1, min(n, len(tail))); a = np.concatenate([head, np.zeros(int(d * SR)), tail]); W = [(w, s if s < t0 else s + d, e if e <= t0 else e + d) for w, s, e in W]
    if 'whisper' in f:
        t0 = word(f['whisper'])
        if t0 is not None:
            c = max(0, int((t0 - .04) * SR)); z = whisper(a[c:]); ref = np.sqrt(np.mean(a[c:] ** 2)) + 1e-9; z *= ref / (np.sqrt(np.mean(z ** 2)) + 1e-9) * (.55 if c else 1); mix_ = f.get('mix', 0); a = np.concatenate([a[:c], z * (1 - mix_) + a[c:][:len(z)] * mix_ * .6])
    if 'cut' in f:      # everything from this word on is dropped
        t0 = word(f['cut'])
        if t0 is not None: a = a[:int(max(.2, t0 - .03) * SR)]; W = [w for w in W if w[1] < t0]
    if 'ess' in f:      # an s at the very end, too weak to be heard over music: (seconds, dB)
        t, db = f['ess']; n, r = int(t * SR), int(.02 * SR); g = np.ones(len(a)); g[-n:] = 10 ** (db / 20); g[-n - r:-n] = np.linspace(1, g[-1], r); a = a * g; a[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
    if 'fade' in f:      # a scream the model stops in mid-air
        n = min(len(a), int(f['fade'] * SR)); a = a.copy(); a[-n:] *= np.linspace(1, 0, n) ** 1.4
    return a, W
POST = {
    'odd': dict(whisper=0, mix=.08), 'exam': dict(whisper=0, mix=.12),
    'twosec': dict(stretch=(-1, 1.6)), 'js': dict(gap=(-1, .4), stretch=(-1, 1.35), lift=-2.5), 'ninety': dict(stretch=(-1, 1.7)), 'brakes': dict(stretch=(0, 1.5), lift=1), 'downhill': dict(stretch=(0, 2.1), lift=1), 'ohhh': dict(stretch=(0, 2.4)),
    'who': dict(stretch=(0, 1.5)), 'who2': dict(stretch=(0, 2.0)), 'aah1': dict(cut='help', fade=.2), 'aah2': dict(cut='hoo', fade=.2), 'whee1': dict(stretch=(0, 1.8)),
    'fifteen': dict(ess=(.25, 9)),
    'email': dict(gap=(1, .45)), 'after': dict(gap=(-2, .3)), 'b_role': dict(stretch=('really', 1.6, True)),
}

# ── lines ──
MODE = {      # line or bark -> mood of its speaker's voice (else the first)
  **{i: 'shout' for i in ('what', 'justask', 'downhill', 'brakes', 'threethousand', 'installs', 'twosec', 'space', 'g_hack', 'g_band', 'g_food', 'p_yahoo', 'ninety', 'aah', 'whee', 'home')},
  **{i: 'calm' for i in ('odd', 'hour', 'js', 'standing', 'noodles', 'threehundred', 'edge', 'after')},
  **{i: 'run' for i in ('b_minute', 'b_sync', 'b_fan', 'b_role', 'b_journey', 'b_salary', 'b_connect', 'b_ohno', 'b_starter', 'b_pace', 'b_hats', 'b_remote', 'b_unicorn', 'b_dog', 'b_fit', 'b_options', 'b_equity', 'b_invite')},
  'email': 'soft', 'c_react': 'run', 'side': 'run',
}
PICKF = ART / 'picks.json'
def picks(): return json.loads(PICKF.read_text()) if PICKF.exists() else {}
def refs(): return json.loads((ART / 'refs.json').read_text())
def rawpath(who, mode, text, seed, temp=.85):
    ref = refpath(who, mode); return RAW / f"{hashlib.sha1(f'{hashlib.sha1(ref.read_bytes()).hexdigest()}|{text}|{seed}|{temp}'.encode()).hexdigest()[:10]}.wav"
BATCH = 8
def speak_all(jobs, temp=.85):
    """jobs: (who, mode, text, seed). Everything not on disk yet, a few lines of one voice at a time: far quicker on a busy GPU."""
    import mlx.core as mx
    G = {}
    for who, mode, text, seed in jobs:
        if not rawpath(who, mode, text, seed, temp).exists(): G.setdefault((who, mode, seed), []).append(text)
    for (who, mode, seed), texts in G.items():
        ref = refpath(who, mode); info = refs()[ref.stem]; texts = sorted(set(texts), key=len)
        for k in range(0, len(texts), BATCH):
            T = texts[k:k + BATCH]; m = model('Base'); mx.random.seed(seed)
            kw = dict(ref_audio=str(ref), ref_text=info['text'], lang_code='english', temperature=temp, max_tokens=int(90 + max(map(len, T)) * 3.4))
            out = {r.sequence_idx: np.array(r.audio, np.float32) for r in m.batch_generate(T, **kw)} if len(T) > 1 else {}
            for n, t in enumerate(T):
                a = out.get(n)
                if a is None or len(a) < SR * .15: a = generate(m.generate, seed, text=t, **kw)      # alone, or it came out empty
                sf.write(rawpath(who, mode, t, seed, temp), a, SR, subtype='FLOAT')
            mx.clear_cache(); print(f'  spoke {who}/{mode} seed {seed}: {k + len(T)}/{len(texts)}', flush=True)
def speak(who, mode, text, seed, temp=.85):
    f = rawpath(who, mode, text, seed, temp)
    if not f.exists(): speak_all([(who, mode, text, seed)], temp)
    return f
def judge(say, who, f):
    """(how right, how long, what was heard, words, sound, cut in front, junk)"""
    a, _ = sf.read(f); a, off = trim(a); heard, W = hear(a); q = difflib.SequenceMatcher(None, squash(say), squash(heard), autojunk=False).ratio(); d = len(a) / SR
    junk = 0
    if W: junk = max(0, W[0][1] - .35) + max(0, d - W[-1][2] - .45)      # something before the first word or trailing after the last
    gaps = [W[i + 1][1] - W[i][2] for i in range(len(W) - 1)]; junk += sum(max(0, g - .9) for g in gaps)
    return dict(q=q, d=d, heard=heard, W=W, a=a, off=off, junk=junk)
SLOW = dict(tortoise=.17, moose=.11, hippo=.11, janet=.078)
def want(say, who): return .25 + len(squash(say)) * SLOW.get(who, .068)
def rank(r, say, who): return (-min(1.0, round(r['q'] + .02, 1)), abs(r['d'] - want(say, who)) / want(say, who) + r['junk'])

MARQUEE = ('hi', 'nope', 'fifteen', 'what', 'email', 'standing', 'ohhh', 'justask', 'wedid', 'hi2', 'twosec')
def good(r, say, who): return r['q'] >= .97 and r['junk'] < .15 and .65 < r['d'] / want(say, who) < 1.45
def voiced(i, who, x):
    """A finished take: costume, then the line's own trick -> (sound, words at their new times)"""
    r = x; a = colour(who, r['a'], i); W = [(w, s / tempo(who, i), e / tempo(who, i)) for w, s, e in r['W']]; return post(i, a, W)
def make(only=None):
    L, B = script(); J = ROOT / 'src/voices.json'; old = json.loads(J.read_text()) if J.exists() else {}; S = C / 'stamps.json'; st = json.loads(S.read_text()) if S.exists() else {}; P = picks()
    todo = []
    for l in L:
        if only and l['id'] not in only and l['who'] not in only: continue
        i, who, say = l['id'], l['who'], l.get('say') or l['text']; mode = MODE.get(i, next(iter(CAST[who])))
        if i in P: say = P[i][0]
        key = f"{say}|{P.get(i, 'auto')}|{hashlib.sha1(refpath(who, mode).read_bytes()).hexdigest()[:8]}|{FX.get(who)}|{PLACE.get(i)}|{QUIET.get(i)}|{POST.get(i)}"
        if st.get(i) == key and (OUT / f'{i}.mp3').exists() and i in old: continue
        todo.append(dict(i=i, who=who, mode=mode, say=say, text=l['text'], key=key, R=[]))
    left = todo
    for round_ in ([1, 2], [3], [4], [5]):      # more takes only for what is not right yet
        if not left: break
        J1 = [(x, s) for x in left for s in ([P[x['i']][1]] if x['i'] in P else round_ + ([3] if round_ == [1, 2] and x['i'] in MARQUEE else []))]
        speak_all([(x['who'], x['mode'], x['say'], s) for x, s in J1])
        for x, s in J1:
            if any(r['s'] == s for r in x['R']): continue
            r = judge(x['say'], x['who'], rawpath(x['who'], x['mode'], x['say'], s)); r['s'] = s; x['R'].append(r)
        nxt = []
        for x in left:
            r = min(x['R'], key=lambda r: rank(r, x['say'], x['who']))
            if not (x['i'] in P or good(r, x['say'], x['who']) or round_ == [5]): nxt.append(x)
            a, W = voiced(x['i'], x['who'], r); d = finish(a, OUT / f"{x['i']}.mp3", QUIET.get(x['i'], -16.0))
            V = json.loads(J.read_text()) if J.exists() else {}; V[x['i']] = dict(d=round(d, 2), w=align(x['text'], W, 0, d)); J.write_text(json.dumps(V, separators=(',', ':')) + '\n')
            if x not in nxt:
                st = json.loads(S.read_text()) if S.exists() else {}; st[x['i']] = x['key']; S.write_text(json.dumps(st))
                print(f"{r['q']:.2f} {d:4.1f}s take {r['s']}/{len(x['R'])} {x['who']:8s} {x['i']}: {r['heard']}", flush=True)
        left = nxt
    print('made', len(todo), flush=True)

def barks(only=None):
    _, B = script(); J = ROOT / 'src/voices.json'; P = picks()
    jobs = [(b['who'], MODE.get(f'{k}{n}', MODE.get(k, next(iter(CAST[b['who']])))), t, s) for k, b in B.items() for n, t in enumerate(b['takes'], 1) if not only or f'{k}{n}' in only or k in only for s in (1, 2, 3, 4, 5)]
    speak_all(jobs)
    for k, b in B.items():
        for n, t in enumerate(b['takes'], 1):
            i = f'{k}{n}'
            if only and i not in only and k not in only: continue
            who = b['who']; mode = MODE.get(i, MODE.get(k, next(iter(CAST[who]))))
            seeds = [P[i][1]] if i in P else [1, 2, 3, 4, 5]; R = []
            for s in seeds:
                a, _ = sf.read(speak(who, mode, P[i][0] if i in P else t, s)); a, _ = trim(a); R.append((len(a) / SR, s, a))
            want_ = dict(hup=.35, ow=.6, whee=1.0, aah=1.1, yes=.55)[k]; R.sort(key=lambda r: abs(r[0] - want_)); d0, s, a = R[0]
            if i in POST: a, _ = post(i, colour(who, a), judge(t, who, rawpath(who, mode, P[i][0] if i in P else t, s))['W'])
            else: a = colour(who, a)
            d = finish(a, OUT / f'{i}.mp3'); V = json.loads(J.read_text()) if J.exists() else {}; V[i] = dict(d=round(d, 2)); J.write_text(json.dumps(V, separators=(',', ':')) + '\n'); print(i, t, f'take {s}', round(d, 2), flush=True)

def takes(ids, n=5):
    L, B = script(); D = C / 'takes'; LN = {l['id']: l for l in L}; TJ = D / 'takes.json'; T = json.loads(TJ.read_text()) if TJ.exists() else {}; J = []; plan = {}
    for i in ids:
        k = i.rstrip('0123456789'); l = LN.get(i); who = l['who'] if l else B[k]['who']; say = (l.get('say') or l['text']) if l else B[k]['takes'][int(i[len(k):]) - 1]
        mode = MODE.get(i, MODE.get(k, next(iter(CAST[who])))); V = SAY.get(i, [say]); plan[i] = (who, mode, say, [(V[m % len(V)], 2 + m) for m in range(n)])
        J += [(who, mode, v, s) for v, s in plan[i][3]]
    speak_all(J)
    for i, (who, mode, say, combos) in plan.items():
        for m, (v, s) in enumerate(combos, 1):
            r = judge(v, who, rawpath(who, mode, v, s)); finish(voiced(i, who, r)[0], D / f'{i}~{m}.mp3', QUIET.get(i, -16.0)); T[f'{i}~{m}'] = dict(say=v, seed=s, q=round(r['q'], 2), junk=round(r['junk'], 2), d=round(r['d'], 2), heard=r['heard']); print(f"{r['q']:.2f} {r['d']:4.1f}s junk {r['junk']:.1f} {i}~{m}: {r['heard']}", flush=True)
        TJ.write_text(json.dumps(T, indent=0))
def pick(choices):
    T = json.loads((C / 'takes/takes.json').read_text()); P = picks()
    for c in choices: i = c.split('~')[0]; P[i] = [T[c]['say'], T[c]['seed']]
    PICKF.write_text(json.dumps(dict(sorted(P.items())), indent=0, ensure_ascii=False) + '\n')

def reel(name, items, gap=.8, note=None):
    """items: clip ids (public/audio/v), take ids 'id~3', or paths. One wav at 24 kHz and a list with start times."""
    L, B = script(); LN = {l['id']: l for l in L}; parts = []; t = 0; lines = []
    for it in items:
        p = Path(it) if '/' in it else (C / 'takes' / f'{it}.mp3' if '~' in it else OUT / f'{it}.mp3')
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, stdin=subprocess.DEVNULL, check=True).stdout, np.float32)
        base = p.stem.split('~')[0]; l = LN.get(base); k = base.rstrip('0123456789')
        info = f"{l['who']}: \"{l['text']}\" ({l['mood']})" if l else f"{B[k]['who']}: \"{B[k]['takes'][int(base[len(k):]) - 1]}\" ({B[k]['mood']})" if k in B and '/' not in it else ''
        lines.append(f'{t:6.1f}s  {p.stem:14s} {info}'); parts += [x, np.zeros(int(gap * SR), np.float32)]; t += len(x) / SR + gap
    y = np.concatenate(parts); sf.write(HEAR / f'{name}.wav', y, SR, subtype='PCM_16'); (HEAR / f'{name}.txt').write_text('\n'.join(lines) + '\n'); print(name, round(t), 's', len(items), 'clips')

def check():
    for l in script()[0]:
        a, _ = sf.read(OUT / f"{l['id']}.mp3"); a = resample_poly(a, 80, 147); h, _ = hear(a); say = l.get('say') or l['text']; q = difflib.SequenceMatcher(None, squash(say), squash(h), autojunk=False).ratio()
        if q < .9: print(f"{q:.2f} {l['id']} ({l['who']})\n   script: {say}\n   heard:  {h}")
    print('checked')

if __name__ == '__main__':
    a = sys.argv[1:]; x = a[1].split(',') if len(a) > 1 else None
    if a[0] == 'design': design(x, int(a[2]) if len(a) > 2 else 4)
    elif a[0] == 'choose': choose(a[1:])
    elif a[0] == 'make': make(x)
    elif a[0] == 'barks': barks(x)
    elif a[0] == 'takes': takes(x, int(a[2]) if len(a) > 2 else 5)
    elif a[0] == 'pick': pick(a[1].split(','))
    elif a[0] == 'derive': derive(x, int(a[2]) if len(a) > 2 else 6)
    elif a[0] == 'reel': reel(a[1], a[2].split(','))
    else: check()
