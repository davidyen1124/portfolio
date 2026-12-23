"""Download Poly Haven CC0 texture sets (copied from ShopCat): python3 Tools/fetch_pht.py res id ...
-> blender/build/pht/<id>/<res>/{diff,nor,arm,disp}.jpg (ignored by git; Tools/tex.py makes the maps Blender reads)"""
import json, os, sys, urllib.request, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'blender', 'build', 'pht')
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch'}), timeout=180).read()
def one(a, res):
    d = os.path.join(D, a, res); os.makedirs(d, exist_ok=True)
    if os.path.exists(os.path.join(d, 'ok')): return a + ' have'
    f = json.loads(get(f'https://api.polyhaven.com/files/{a}'))
    n = []
    for key, out in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm'), ('Displacement', 'disp')):
        e = f.get(key) or f.get({'Diffuse': 'diff_png', 'arm': 'ARM'}.get(key, key))
        if not e or res not in e or 'jpg' not in e[res]: n.append('no ' + key); continue
        if key == 'Displacement' and res not in ('1k', '2k'): continue
        open(os.path.join(d, out + '.jpg'), 'wb').write(get(e[res]['jpg']['url']))
    open(os.path.join(d, 'ok'), 'w').write('')
    return a + ' ok ' + ' '.join(n)
def safe(a, r):
    try: return one(a, r)
    except Exception as e: return f'{a} FAILED {e!r}'
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(lambda a: safe(a, sys.argv[1]), sys.argv[2:]): print(r, flush=True)
