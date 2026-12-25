"""scene.blend -> lm.blend (second UV set LM: atlas 'strip' and atlas 'kit') + lm.json.  w.sh <id> lm"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
t0 = time.time(); A = args(); NX = int(A.get('n', 2048)); bpy.ops.wm.open_mainfile(filepath=f'{BUILD}/scene.blend'); sc = bpy.context.scene; WHITE = {}
def lite(me, mats, want=90000):
    """a light stand-in for the shadow of a plant: every k-th leaf, larger, so that it covers as much; the trunk is thinned out"""
    n = len(me.vertices); co = np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); me.calc_loop_triangles(); T = len(me.loop_triangles); f = np.empty(T * 3, 'i4'); me.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3); mi = np.empty(T, 'i4'); me.loop_triangles.foreach_get('material_index', mi); fl = np.empty(T * 3, 'i4'); me.loop_triangles.foreach_get('loops', fl); uv = np.zeros((len(me.loops), 2), 'f4')
    if me.uv_layers: u = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', u); uv = u.reshape(-1, 2)
    uv = uv[fl].reshape(-1, 3, 2)
    h = np.round((co - co.min(0)) * 2e4).astype('i8'); _, w = np.unique(h[:, 0] | h[:, 1] << 21 | h[:, 2] << 42, return_inverse=True); w = w.ravel(); lab = np.arange(w.max() + 1); g = w[f]      # islands: the smallest number wins
    for _ in range(400):
        m = lab[g].min(1); new = lab.copy()
        for i in range(3): np.minimum.at(new, g[:, i], m)
        new = new[new]
        if (new == lab).all(): break
        lab = new
    c = lab[g[:, 0]]; _, c = np.unique(c, return_inverse=True); N = np.bincount(c); small = N < 600; ts = int(N[small].sum()); k = max(1, math.ceil(ts / want)); r = np.random.default_rng(1); q = np.zeros(len(N), bool); q[small] = r.random(int(small.sum())) < 1 / k; keep = q[c]; P = co[f]; cen = np.stack([np.bincount(c, P[..., a].mean(1)) / N for a in range(3)], -1)
    A = P[keep]; A = cen[c[keep]][:, None] + (A - cen[c[keep]][:, None]) * math.sqrt(k); out = [(A, uv[keep], mi[keep])]; big = ~small[c]; tb = int(big.sum()); L = []
    def mesh(nm, A, U, I): z = bpy.data.meshes.new(nm); z.vertices.add(len(A) * 3); z.vertices.foreach_set('co', A.astype('f4').ravel()); z.loops.add(len(A) * 3); z.loops.foreach_set('vertex_index', np.arange(len(A) * 3, dtype='i4')); z.polygons.add(len(A)); z.polygons.foreach_set('loop_start', np.arange(len(A), dtype='i4') * 3); z.update(calc_edges=True); z.uv_layers.new(name='UVMap').data.foreach_set('uv', U.astype('f4').ravel()); [z.materials.append(m) for m in mats]; z.polygons.foreach_set('material_index', I.astype('i4')); return z
    if len(A): L.append(bpy.data.objects.new('l', mesh('leaves', *out[0])))
    if tb:
        o = bpy.data.objects.new('t', mesh('trunk', P[big], uv[big], mi[big])); sc.collection.objects.link(o); weld(o); decimate(o, 25000); L.append(o)
    for o in L:
        if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    o = join(L); z = o.data; z.name = 'lite_' + me.name; bpy.data.objects.remove(o); print('LITE', me.name, T, '->', len(z.polygons), 'leaf ×', round(math.sqrt(k), 2), flush=True); return z
def nolm(m): return m.name.startswith(('glow', 'screen', 'glass')) or bool(m.get('plate'))
def islands(me):
    l = me.uv_layers['LM'].data; u = np.empty(len(l) * 2, 'f4'); l.foreach_get('uv', u); u = u.reshape(-1, 2); ed = {}; P = list(range(len(me.polygons)))
    def f(i):
        while P[i] != i: P[i] = P[P[i]]; i = P[i]
        return i
    q = np.round(u * 65536).astype('i8').tolist()
    for p in me.polygons:
        li = list(p.loop_indices); vi = list(p.vertices)
        for i in range(len(li)):
            j = (i + 1) % len(li); x, y = (vi[i], *q[li[i]]), (vi[j], *q[li[j]]); k = (x, y) if x < y else (y, x); o = ed.setdefault(k, p.index)
            if o != p.index: P[f(p.index)] = f(o)
    return np.array([f(i) for i in range(len(P))]), u
def pack(L, margin, shape='AABB'):
    sel(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.reveal(); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin, shape_method=shape); bpy.ops.object.mode_set(mode='OBJECT')
def atlas(name, L, margin):
    # faces that carry their own light (lamps, screens, glass, plates) are parked on one white cell and take no room
    for o in L:
        me = o.data
        if me.users > 1: o.data = me = me.copy()
        if 'LM' in me.uv_layers: me.uv_layers.remove(me.uv_layers['LM'])
        if not me.uv_layers: me.uv_layers.new(name='UVMap')
        me.uv_layers.active = me.uv_layers[0]; me.uv_layers.new(name='LM'); me.uv_layers.active = me.uv_layers['LM']
        off = [m is not None and nolm(m) for m in me.materials]; own = [m is not None and m.name.startswith('ph_') and not o.get('unwrap') for m in me.materials]; n = np.zeros(len(me.loops) * 2, 'f4'); me.uv_layers['LM'].data.foreach_get('uv', n); n = n.reshape(-1, 2)
        for p in me.polygons:
            p.select = not own[p.material_index] and not off[p.material_index]
            if own[p.material_index]: q = n[list(p.loop_indices)]; p.select = bool(q.min() < -.02 or q.max() > 1.02)     # a scan's own unwrap is good unless it tiles
    cw = bpy.data.meshes.new('cell'); cw.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)]); cw.uv_layers.new(name='UVMap'); cw.uv_layers.new(name='LM'); cw.uv_layers.active = cw.uv_layers['LM']; cell = bpy.data.objects.new('cell', cw); sc.collection.objects.link(cell)
    # the parked faces leave the mesh for the packing: they are hidden, and their UVs set at the end
    for o in L:
        off = [m is not None and nolm(m) for m in o.data.materials]
        for p in o.data.polygons: p.hide = off[p.material_index]
    sel(L); bpy.context.tool_settings.mesh_select_mode = (False, False, True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); area = 0
    for o in L:
        me = o.data; l = me.uv_layers['LM'].data; n = len(l); u = np.empty(n * 2, 'f4'); l.foreach_get('uv', u); u = u.reshape(-1, 2); k = np.full(n, o.get('dens', 1.), 'f4'); at = me.attributes.get('dens')
        if at:
            for p in me.polygons: k[list(p.loop_indices)] *= at.data[p.index].value
        u *= k[:, None]; l.foreach_set('uv', u.ravel())
        for p in me.polygons:
            if not p.hide: q = u[list(p.loop_indices)]; area += abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1))) / 2
    e = .010 * math.sqrt(area / .7); cw.uv_layers['LM'].data.foreach_set('uv', [0, 0, e, 0, e, e, 0, e]); LL = L + [cell]
    def hide_parked(back=False):
        for o in L:
            off = [m is not None and nolm(m) for m in o.data.materials]
            if any(off):
                for p in o.data.polygons: p.hide = off[p.material_index] and not back
    # pack_islands works on what edit mode shows: parked faces go to a tiny point first
    park = {}
    for o in L:
        off = [m is not None and nolm(m) for m in o.data.materials]
        if any(off): park[o.name] = [li for p in o.data.polygons if off[p.material_index] for li in p.loop_indices]
    def pack2():
        for o in L:
            for li in park.get(o.name, ()): o.data.uv_layers['LM'].data[li].uv = (1e-4, 1e-4)
        pack(LL, margin)
    pack2(); px = 1 / NX; thin = tot = 0
    for o in L:         # slivers thinner than a texel would show their neighbour's light: at least 3 texels each way
        me = o.data; I, u = islands(me); li = np.empty(len(me.loops), 'i8')
        for p in me.polygons: li[list(p.loop_indices)] = I[p.index]
        _, c = np.unique(li, return_inverse=True); n = c.max() + 1; tot += n; N = np.bincount(c, minlength=n)[:, None]; mid = np.stack([np.bincount(c, u[:, i], n) for i in (0, 1)], -1) / N; w = u - mid[c]
        th = .5 * np.arctan2(2 * np.bincount(c, w[:, 0] * w[:, 1], n), np.bincount(c, w[:, 0] ** 2, n) - np.bincount(c, w[:, 1] ** 2, n)); cs, sn = np.cos(th)[c], np.sin(th)[c]; r = np.stack([w[:, 0] * cs + w[:, 1] * sn, -w[:, 0] * sn + w[:, 1] * cs], -1); mn = np.full((n, 2), 9.); mx = np.full((n, 2), -9.); np.minimum.at(mn, c, r); np.maximum.at(mx, c, r); d = mx - mn; g = np.maximum(1, 3.4 * px / np.maximum(d, px * .02)); thin += int((g > 1).any(1).sum()); r *= g[c]; u = mid[c] + np.stack([r[:, 0] * cs - r[:, 1] * sn, r[:, 0] * sn + r[:, 1] * cs], -1); me.uv_layers['LM'].data.foreach_set('uv', u.astype('f4').ravel())
    pack2(); hide_parked(True); q = [0] * 8; cw.uv_layers['LM'].data.foreach_get('uv', q); q = np.array(q).reshape(4, 2); c = q.mean(0); WHITE[name] = dict(uv=[float(v) for v in c], half=float((q.max(0) - q.min(0)).min() / 2)); ar = 0
    for o in L:
        for li in park.get(o.name, ()): o.data.uv_layers['LM'].data[li].uv = tuple(c)
        me = o.data; me.uv_layers.active = me.uv_layers[0]; l = me.uv_layers['LM'].data; u = np.empty(len(l) * 2, 'f4'); l.foreach_get('uv', u); u = u.reshape(-1, 2); m = 0
        for p in me.polygons: z = u[list(p.loop_indices)]; a = abs(np.sum(z[:, 0] * np.roll(z[:, 1], -1) - z[:, 1] * np.roll(z[:, 0], -1))) / 2; ar += a; m = max(m, a / max(p.area, 1e-9))
        o['texpm'] = math.sqrt(m) * NX
    bpy.data.objects.remove(cell, do_unlink=True); s = sorted((o['texpm'], o.name) for o in L); print('ATLAS', name, len(L), 'objects', tot, 'islands, thin', thin, 'filled', round(float(ar), 3), 'texels per metre', [f'{n} {round(v)}' for v, n in (s[:3] + s[len(s) // 2:len(s) // 2 + 1] + s[-3:])], round(time.time() - t0, 1), 's', flush=True)
for o in [o for o in bpy.data.objects if o.get('grp') == 'src']: bpy.data.objects.remove(o, do_unlink=True)
LT = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.get('grp') == 'cast']:      # millions of leaves: 20 GB in the baker
    ms = [s.material for s in o.material_slots]; k = (o.data.name, o.data.library and o.data.library.filepath, *[m and m.name for m in ms])
    if k not in LT: LT[k] = lite(o.data, ms)
    o.data = LT[k]
    for s_ in o.material_slots: s_.link = 'DATA'
bpy.ops.outliner.orphans_purge(do_recursive=True); print('LITE done', round(time.time() - t0, 1), 's', flush=True)
obs = [o for o in bpy.data.objects if o.type == 'MESH']
for at, g in (('strip', ('strip',)), ('kit', ('kit', 'part'))):
    L = [o for o in obs if o.get('grp') in g and not o.get('cards') and any(m and not nolm(m) for m in o.data.materials) and len(o.data.polygons)]
    if L: atlas(at, L, .0010)
json.dump(dict(white=WHITE), open(f'{BUILD}/lm.json', 'w'))
# the neighbours of the strips and the dressing show the old meshes (no LM needed)
bpy.ops.wm.save_as_mainfile(filepath=f'{BUILD}/lm.blend', compress=False); print('LM', round(time.time() - t0, 1), 's')
