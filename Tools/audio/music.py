"""The music, from the local ACE-Step 1.5 (MIT): python3 Tools/audio/music.py name[,name…]|all [seeds] [cover strengths | t]
-> .cache/music/<name>-<seed>[-c<strength>].wav. "cover" re-plays the guide of Tools/audio/tune.py with that band (run tune.py first);
"t" makes it from the words alone. Server (in ~/.local/share/ace-step): uv run --no-sync acestep-api --host 127.0.0.1 --port 8001"""
import json, os, sys, time, urllib.request, uuid
API = 'http://127.0.0.1:8001'; OUT = '.cache/music'; os.makedirs(OUT, exist_ok=True)
MIX = 'instrumental, no vocals, funny cartoon chase music, hummable melody, tight live band, real musicians, warm analog studio recording, clean, punchy'
I = '[Intro]\n[Main Theme]\n[Main Theme]\n[Bridge]\n[Main Theme]\n[Outro]'
# name: (bpm, key, seconds of its own when made from words, caption)
S = dict(
    title=(100, 'C minor', 62, 'Very quiet late night jazz trio, soft walking upright acoustic double bass, gentle brushes on a snare, one muted trumpet with a harmon mute playing softly, sparse, hushed, tiptoeing, lots of silence, 1950s film noir sneaking'),
    zoom=(150, 'E major', 72, 'Surf rock chase, twangy reverb surf guitar lead, combo organ, driving surf drums, electric bass, glassy synth bleeps and bloops'),
    typeface=(150, 'F major', 72, 'Clanking big band swing, brass section, baritone saxophone lead and honks, typewriter and anvil percussion, walking bass, swinging drums'),
    houzz=(150, 'G major', 72, 'Bouncy sunshine ska polka, oompah tuba, skanking offbeat guitar, whistled melody, xylophone, cheerful trombone'),
    yahoo=(150, 'A minor', 72, 'Cinematic spaghetti western, Ennio Morricone style, deep twangy tremolo baritone electric guitar lead, galloping snare and horse hoof rhythm, loud whip cracks, lone human whistle, jaw harp, mariachi trumpet, dusty desert'),
    chocolabs=(150, 'D major', 72, 'Taiwanese night market funk, suona lead melody, plucked yueqin moon lute, slap bass, cowbell, tight funk drums'),
    dcard=(150, 'D minor', 72, 'Spooky klezmer tango chase, clarinet lead, pizzicato strings, accordion, bongos, mischievous midnight mood'),
    sparks=(150, 'E minor', 72, 'Full speed Balkan brass band, blazing trumpets and tubas, fast guzheng glissando runs, huge pounding drums, breathless'),
    edge=(75, 'C major', 40, 'A single toy piano playing a simple childlike melody alone, slow, quiet room, nothing else, delicate and a little lonely'),
    parade=(150, 'Bb major', 72, 'Huge triumphant military marching band on parade, a hundred players, massed trumpets and trombones playing the melody in unison, booming bass drum, rolling field snare drums, crashing cymbals, sousaphones, glockenspiel, John Philip Sousa, proud and enormous'),
)
def multipart(fields, files):
    b = uuid.uuid4().hex; body = b''
    for k, v in fields.items(): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, p in files.items(): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(p)}"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + open(p, 'rb').read() + b'\r\n'
    return body + f'--{b}--\r\n'.encode(), f'multipart/form-data; boundary={b}'
def post(p, body, kind='application/json'):
    return json.load(urllib.request.urlopen(urllib.request.Request(API + p, body, {'Content-Type': kind}), timeout=180))
def submit(n, seed, how):
    bpm, key, sec, cap = S[n]; d = dict(prompt=f'{cap}, {MIX}', bpm=bpm, key_scale=key, time_signature='4', inference_steps=8, use_random_seed=False, seed=seed, batch_size=1, audio_format='wav')
    if how == 't':
        d.update(task_type='text2music', lyrics=I, thinking=True, use_cot_caption=False, use_cot_language=False, vocal_language='unknown', audio_duration=sec)
        return post('/release_task', json.dumps(d).encode())
    d.update(task_type='cover', lyrics='[Instrumental]', thinking=False, audio_cover_strength=float(how)); form = {k: (str(v).lower() if isinstance(v, bool) else v) for k, v in d.items()}
    return post('/release_task', *multipart(form, {'src_audio': f'{OUT}/guide/{n}.wav'}))
if __name__ == '__main__':
    names = list(S) if sys.argv[1] == 'all' else sys.argv[1].split(',')
    seeds = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '11,12,13').split(',')]
    hows = (sys.argv[3] if len(sys.argv) > 3 else 't').split(',')
    T = {}
    for s in seeds:
        for n in names:
            for how in hows:
                tag = f'{n}-{s}' + ('' if how == 't' else f'-c{how}')
                if os.path.exists(f'{OUT}/{tag}.wav'): continue
                r = submit(n, s, how); T[r['data']['task_id']] = tag
    t0 = time.time()
    while T:
        time.sleep(3)
        for d in post('/query_result', json.dumps(dict(task_id_list=list(T))).encode())['data']:
            if d['status'] == 0: continue
            tag = T.pop(d['task_id'])
            try: r = json.loads(d['result'])[0]
            except Exception: r = {}
            if d['status'] == 1 and r.get('file'):
                open(f'{OUT}/{tag}.wav', 'wb').write(urllib.request.urlopen(API + r['file'], timeout=180).read()); print(tag, 'ok', round(time.time() - t0), 's', flush=True)
            else: print(tag, 'FAILED', str(d)[:300], flush=True)
