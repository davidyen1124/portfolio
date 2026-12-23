"""Freesound, CC0 only: python3 Tools/audio/find.py "query" … -> id, seconds, downloads, title, author (best rated first)."""
import html, re, sys, time, urllib.error, urllib.parse, urllib.request   # one request at a time: Freesound limits them
def one(q):
    q, _, mx = q.partition('|'); u = 'https://freesound.org/search/?' + urllib.parse.urlencode({'q': q, 'f': f'license:"Creative Commons 0" duration:[0.05 TO {mx or 25}]', 's': 'Downloads (most first)'})
    for i in range(5):
        try: p = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read().decode(); break
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == 4: raise
            time.sleep(6 + 6 * i)
    R = []
    for b in re.split(r'(?=<div[^>]*class="bw-player")|(?=data-sound-id=)', p):
        g = lambda k: (re.search(k + r'="([^"]*)"', b) or [0, ''])[1]
        if g('data-mp3'): R.append((g('data-sound-id'), g('data-duration')[:5], html.unescape(g('data-title'))[:60], g('data-mp3').replace('-lq', '-hq')))
    seen, o = set(), []
    for r in R:
        if r[0] and r[0] not in seen: seen.add(r[0]); o.append(r)
    return q, o[:9]
for q in sys.argv[1:]:
    q, R = one(q); print('##', q); [print('  ', *r[:3], r[3].split('/')[-1]) for r in R]; sys.stdout.flush(); time.sleep(1.1)
