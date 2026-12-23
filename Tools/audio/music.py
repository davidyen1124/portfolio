"""Background music from text with the local ACE-Step 1.5 (MIT): python3 Tools/audio/music.py [name,…|all] [seeds]
-> .cache/music/<name>-<seed>.wav. The server (uv run --no-sync acestep-api --host 127.0.0.1 --port 8001) must be up."""
import json, os, sys, time, urllib.request
API = 'http://127.0.0.1:8001'; OUT = '.cache/music'; os.makedirs(OUT, exist_ok=True)
MIX = 'tight live band, real musicians, warm analog studio recording, dynamic human performance, clean, punchy and full'
I = '[Intro]\n[Main Theme]\n[Answer]\n[Main Theme]\n[Break]\n[Solo]\n[Main Theme]\n[Outro - final hit]'
HOE = """[Verse]
Well I was sittin' in a crate, lookin' green and gettin' ripe
When the avocado told the onion, son, you've got the type
[Chorus]
Hey ho, farmer's daughter, ring us up and take us home
We're the freshest band in produce and we're ninety cents a pound
Hey ho, turn it over, check the sticker, check the stem
There's no cover charge for singing, but you squeezed it, so you buy it!
[Outro]"""
S = {  # bpm, key, seconds, sung, lyrics, caption
 'caper': (112, 'D minor', 80, 0, I, f'Mischievous comedy heist caper, instrumental, sneaky walking upright bass, finger snaps, brushed drums with a cheeky swing, muted trumpet with a singable sly melody, bass clarinet answers, pizzicato strings, vibraphone sparkle, playful and slightly out of control, {MIX}'),
 'waddle': (118, 'F Major', 80, 0, I, f'Goofy strutting funk for a very confident small animal, instrumental, bouncy tuba and slap bass, clavinet, hand claps, whistled hook you can sing, baritone saxophone honks, tight pocket drums, trombone slides, joyful and silly, {MIX}'),
 'office': (100, 'G minor', 80, 0, '[Groove]\n[Riff]\n[Groove]\n[Riff]\n[Groove]\n[Riff]\n[Groove]', f'Instrumental deadpan 1960s spy lounge, muted electric guitar playing a furtive three note minor riff over upright bass, dry brushed kit and sparse low organ answers, two bars of breathing room between phrases, steady seamless vamp under spoken comedy, no solos, {MIX}'),
 'after': (96, 'E minor', 80, 0, I, f'Late night after hours funk, instrumental, warm Rhodes piano, round electric bass, dusty laid back drums, congas, wah guitar, smoky flute melody, analog synth sparkle, curious and cosy, {MIX}'),
 'credits': (92, 'Bb Major', 70, 0, I, f'Warm end credits soul, instrumental, gospel piano, Hammond organ, gentle brushed groove, flugelhorn melody full of heart, upright bass, hand claps, happy tired smile at the end of a long day, {MIX}'),
 'hoedown': (128, 'G Major', 30, 1, HOE, 'Fast funny bluegrass hoedown sung by a rowdy trio of vegetables in close barbershop harmony, banjo, fiddle, washboard, upright bass, foot stomps, yee-haw shouts, live barn recording, joyful'),
}
def post(p, d):
    return json.load(urllib.request.urlopen(urllib.request.Request(API + p, json.dumps(d).encode(), {'Content-Type': 'application/json'}), timeout=60))
names = list(S) if len(sys.argv) < 2 or sys.argv[1] == 'all' else sys.argv[1].split(',')
seeds = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '11,12').split(',')]
T = {}
for s in seeds:
    for n in names:
        if os.path.exists(f'{OUT}/{n}-{s}.wav'): continue
        bpm, key, sec, sung, ly, cap = S[n]
        r = post('/release_task', dict(prompt=cap, lyrics=ly, thinking=True, use_cot_caption=False, use_cot_language=False, vocal_language='en' if sung else 'unknown', bpm=bpm, key_scale=key, time_signature='4', audio_duration=sec, inference_steps=8, use_random_seed=False, seed=s, batch_size=1, audio_format='wav', task_type='text2music'))
        T[r['data']['task_id']] = f'{n}-{s}'
t0 = time.time()
while T:
    time.sleep(2)
    for d in post('/query_result', dict(task_id_list=list(T)))['data']:
        if d['status'] == 0: continue
        n = T.pop(d['task_id'])
        try: r = json.loads(d['result'])[0]
        except Exception: r = {}
        if d['status'] == 1 and r.get('file'):
            open(f'{OUT}/{n}.wav', 'wb').write(urllib.request.urlopen(API + r['file'], timeout=120).read()); print(n, 'ok', round(time.time() - t0), 's', flush=True)
        else: print(n, 'FAILED', str(d)[:200], flush=True)
