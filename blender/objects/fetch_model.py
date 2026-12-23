"""Poly Haven CC0 models / HDRIs (never shipped, or as starting material): python3 blender/objects/fetch_model.py [res] id ... ; ids that start
with hdri: are HDRIs. -> blender/build/phm/<id>/<id>.gltf + textures, blender/build/hdri/<id>.hdr"""
import json, os, sys, urllib.request, concurrent.futures as cf
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build')
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch'}), timeout=180).read()
def put(p, b): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
def one(a, res):
    if a.startswith('hdri:'):
        a = a[5:]; f = json.loads(get(f'https://api.polyhaven.com/files/{a}')); put(f'{B}/hdri/{a}.hdr', get(f['hdri'][res]['hdr']['url'])); return a + ' hdri'
    d = f'{B}/phm/{a}'
    if os.path.exists(f'{d}/{a}.gltf'): return a + ' have'
    e = json.loads(get(f'https://api.polyhaven.com/files/{a}'))['gltf'][res]['gltf']
    for p, i in e['include'].items(): put(f'{d}/{p}', get(i['url']))
    put(f'{d}/{a}.gltf', get(e['url'])); return a + ' ok'
res = sys.argv[1]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(lambda a: one(a, res), sys.argv[2:]): print(r, flush=True)
