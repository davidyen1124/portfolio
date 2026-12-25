"""worlds/<id>.py -> build/<id>/scene.blend + meta.json.  w.sh <id> build
The world script has LIGHT and any of: strips(), kits(), plates() (called first), dress() -> [(kit piece, (x, y, z), ry)] for previews and reflections."""
import sys, os, time, importlib; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'worlds')]
from kit import *
import kit as K, light
t = time.time(); A = args(); random.seed(7); np.random.seed(7); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W = importlib.import_module(WORLD)
def dry(fn):       # dry=1: every statement by itself, all the errors in one go, nothing saved
    import ast, inspect, textwrap, traceback; ns = dict(fn.__globals__)
    for st in ast.parse(textwrap.dedent(inspect.getsource(fn))).body[0].body:
        try: exec(compile(ast.Module([st], []), fn.__module__ + '.' + fn.__name__, 'exec'), ns)
        except Exception as e: tb = traceback.extract_tb(e.__traceback__)[1:]; print('ERR', fn.__name__, st.lineno, type(e).__name__, e, '|', ' < '.join(f'{os.path.basename(x.filename)}:{x.lineno} {x.name}' for x in tb[::-1][:4]), '|', (tb[-1].line or '')[:0], flush=True)
        fn.__globals__.update({k: v for k, v in ns.items() if k.isupper() and k not in fn.__globals__})
only = A.get('only', 'plates,strips,kits').split(',')
for f in ('plates', 'strips', 'kits'):
    if hasattr(W, f) and f in only: dry(getattr(W, f)) if A.get('dry') else getattr(W, f)(); print('TIME', f, round(time.time() - t, 1), flush=True)
if A.get('dry'): print('DRY done', len(KIT), 'kit pieces', sorted(KIT)); sys.exit(0)
for P in Plates.ALL.values(): P.finish()
light.rig(W.LIGHT)
for n, o in KIT.items():       # the ground under each kit piece
    if o['hang'] < 0 or o['hang'] > 0:
        me = bpy.data.meshes.new('patch'); r = 14; h = -max(0, o['hang']); me.from_pydata([(-r, -r, h), (r, -r, h), (r, r, h), (-r, r, h)], [], [(0, 1, 2, 3)]); q = bpy.data.objects.new('patch_' + n, me); sc.collection.objects.link(q); q.location = o.location; q['grp'] = 'patch'; m = MATS.get('patch') or surf('patch', 1, 1, col=W.LIGHT.get('patch', (.22, .21, .19))); me.materials.append(m)
# neighbours, so that the light at the seams is right: B before A, A after B, and everything heavy near the ends again
bpy.context.view_layer.update()
for o in list(sc.objects):
    g = o.get('grp')
    if o.type != 'MESH' and g != 'lamp': continue
    if g not in ('strip', 'cast', 'cards', 'lamp') or o.parent: continue
    xs = [(o.matrix_world @ Vector(c)).x for c in o.bound_box] if o.type == 'MESH' else [o.location.x]; m = (min(xs) + max(xs)) / 2
    for d in (-80, 80):
        if -45 < m + d < 125 and (m + d < 4 or m + d > 76):
            q = o.copy(); sc.collection.objects.link(q); q.location.x += d; q['grp'] = {'strip': 'near', 'cast': 'cast', 'cards': 'nearcards', 'lamp': 'lamp'}[g]
if hasattr(W, 'dress'):
    META['dress'] = [(n, list(p), ry) for n, p, ry in W.dress()]
    for i, (n, p, ry) in enumerate(W.dress()):
        if n not in KIT: continue
        for o in [KIT[n], *KIT[n].children_recursive]:
            if o.type == 'EMPTY': continue
            q = o.copy(); sc.collection.objects.link(q); q['grp'] = 'dress' if o.type == 'MESH' else 'dresslamp'; q['of'] = n; M = o.matrix_world.copy(); M.translation -= KIT[n].location; q.parent = None; q.matrix_basis = Matrix.Translation(V(p)) @ Matrix.Rotation(math.radians(ry), 4, 'Z') @ M; q.hide_render = o.hide_render
# checks
bpy.context.view_layer.update(); T = {}; tris = 0
for o in sc.objects:
    if o.type != 'MESH' or o.get('grp') not in ('strip', 'kit', 'part', 'cards'): continue
    n = ntri(o); r = o
    while r.parent: r = r.parent
    k = f"strip_{o['strip']}" if o.get('strip') else r.name; T[k] = T.get(k, 0) + n; tris += n
    if o.get('grp') == 'strip' and not o.get('ground'):
        for v in o.data.vertices:
            p = three(o.matrix_world @ v.co)
            if -1.4 < p[2] < 1.4 and .03 < p[1] < 6: print('IN THE LANE', o.name, p); break
def size(o):
    P = [three(M @ Vector(c)) for x in (o, *o.children_recursive) if x.type == 'MESH' for M in [o.matrix_world.inverted() @ x.matrix_world] for c in x.bound_box]; a = [min(p[i] for p in P) for i in range(3)]; b = [max(p[i] for p in P) for i in range(3)]; return [round(b[i] - a[i], 3) for i in range(3)], [round(v, 3) for v in a]
for n, o in KIT.items():
    s, lo = size(o); META['kit'][n].update(size=s, min=lo, parts=[c.name for c in o.children_recursive if c.type == 'MESH'], tris=T.get(n, 0)); print('KIT', n, 'size', s, 'min', lo, 'tris', T.get(n, 0), flush=True)
mats = {m.name for o in sc.objects if o.type == 'MESH' and o.get('grp') in ('strip', 'cards') for m in o.data.materials if m}; km = {m.name for o in sc.objects if o.type == 'MESH' and o.get('grp') in ('kit', 'part') for m in o.data.materials if m}
print('STRIP mats', len(mats), sorted(mats)); print('KIT mats', len(km), sorted(km)); print('TRIS', {k: v for k, v in T.items() if k.startswith('strip')}, 'all', tris)
META.update(plates={n: P.meta() for n, P in Plates.ALL.items()}, px={m.name: list(m['px']) for m in bpy.data.materials if m.get('px')}, light={k: v for k, v in W.LIGHT.items()}, points=META['points']); json.dump(META, open(f'{BUILD}/meta.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=f'{BUILD}/scene.blend', compress=False); print('BUILT', WORLD, round(time.time() - t, 1), 's')
