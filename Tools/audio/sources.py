"""Who made the noises: python3 Tools/audio/sources.py -> public/audio/SOURCES.md (from Tools/audio/used.json, which sfx.py writes).
Every page is asked for its author and its licence again."""
import concurrent.futures as cf, html, json, re, time, urllib.parse, urllib.request
U = {int(k): v for k, v in json.load(open('Tools/audio/used.json')).items()}
def get(i):
    user = U[i]['file'].split('_')[-1]
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(f'https://freesound.org/s/{i}/', headers={'User-Agent': 'Mozilla/5.0'}), timeout=40); h = r.read().decode('utf8', 'ignore')
            who = re.search(r'/people/([^/]+)/sounds/', r.geturl()) or re.search(rf'/people/([^/"]+)/sounds/{i}/', h); t = re.search(r'<title>([^<]*)</title>', h)
            return i, urllib.parse.unquote(who[1]), html.unescape(re.sub(r'^Freesound - ', '', t[1]).strip()), 'publicdomain/zero' in h or 'Creative Commons 0' in h
        except Exception as e: err = e; time.sleep(3 * (k + 1))
    return i, '?', str(err)[:60], False
with cf.ThreadPoolExecutor(2) as ex: R = sorted(ex.map(get, U))
bad = [r for r in R if not r[3]]
open('public/audio/SOURCES.md', 'w').write('# Where the sounds come from\n\nEvery noise is cut from a recording on [Freesound](https://freesound.org) released under Creative Commons 0 (`Tools/audio/sfx.py`). Credit is not required. They get it anyway. The two-note join chime and the notification blip are sine waves made in the same script.\n\n| Noise | Recording | By |\n|---|---|---|\n' + ''.join(f'| {", ".join(U[i]["names"])} | [{t.replace("|", "/")}](https://freesound.org/s/{i}/) | {w} |\n' for i, w, t, _ in R) + '''
**Music:** made for this page with [ACE-Step 1.5](https://github.com/ace-step/ACE-Step-1.5) (MIT), running on a laptop. One tune written here (`Tools/audio/tune.py`), re-played by each band with the model's cover mode (`Tools/audio/music.py`); the toy piano at the end of the page is plain synthesis.

**Voices:** fifteen people and animals who don't exist, spoken by [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) (Apache 2.0) on the same laptop from the script in `src/script.ts`: `Tools/audio/voices.py`. No real person was recorded or copied.
''')
print(len(R), 'recordings, not CC0 or not found:', bad)
