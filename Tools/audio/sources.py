"""Who made the noises: python3 Tools/audio/sources.py -> public/audio/SOURCES.md. Every page is asked for its author and its licence again."""
import concurrent.futures as cf, re, sys, time, urllib.request
B = open('Tools/audio/sfx.py').read(); B = B[B.index('S = dict('):B.index('TXT =')]; use = {}
for n, ps in re.findall(r"(\w+)=\[((?:P\([^)]*\)(?:, )?)+)\]", B):
    for i in re.findall(r'P\((\d+)', ps): use.setdefault(int(i), []).append(n)
def get(i):
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(f'https://freesound.org/s/{i}/', headers={'User-Agent': 'Mozilla/5.0'}), timeout=40); h = r.read().decode('utf8', 'ignore')
            who = re.search(r'/people/([^/]+)/sounds/', r.geturl()) or re.search(rf'/people/([^/"]+)/sounds/{i}/', h); t = re.search(r'<title>([^<]*)</title>', h)
            return i, urllib.request.unquote(who[1]), re.sub(r'^Freesound - ', '', t[1]).strip().replace('&quot;', '"').replace('&#x27;', "'").replace('&amp;', '&'), 'publicdomain/zero' in h or 'Creative Commons 0' in h
        except Exception as e: err = e; time.sleep(2 * (k + 1))
    return i, '?', str(err)[:60], False
with cf.ThreadPoolExecutor(4) as ex: R = sorted(ex.map(get, use))
bad = [r for r in R if not r[3]]
open('public/audio/SOURCES.md', 'w').write('# Where the sounds come from\n\nEvery noise is cut from a recording on [Freesound](https://freesound.org) released under Creative Commons 0. Credit is not required. They get it anyway.\n\n| Noise | Recording | By |\n|---|---|---|\n' + ''.join(f'| {", ".join(use[i])} | [{t.replace("|", "/")}](https://freesound.org/s/{i}/) | {w} |\n' for i, w, t, _ in R) + '''
**Music:** made for this page with [ACE-Step 1.5](https://github.com/ace-step/ACE-Step-1.5) (MIT), running on a laptop: `Tools/audio/music.py`.

**Voices:** one kid who doesn't exist, spoken by [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) (Apache 2.0) on the same laptop from the script in `src/script.ts`: `Tools/audio/kid.py`. No real child was recorded or copied.
''')
print(len(R), 'recordings, not CC0 or not found:', bad)
