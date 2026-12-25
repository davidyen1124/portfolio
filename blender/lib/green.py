"""Leaves and blossoms for plates: heavy meshes made of thousands of small bent leaves (free in the game, they end up as pictures)."""
from kit import *
def leafmat(name, cols, trans=.45, rough=.45, spots=0.):
    """leaf colour varies from leaf to leaf (vertex colour 'r'), light goes through"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; o = nt.nodes['Material Output']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'r'; r = nt.nodes.new('ShaderNodeValToRGB'); el = r.color_ramp.elements
    while len(el) < len(cols): el.new(.5)
    for i, c in enumerate(cols): el[i].position = i / max(1, len(cols) - 1); el[i].color = (*[((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 3294.6 for v in c], 1)
    t = nt.nodes.new('ShaderNodeBsdfTranslucent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = trans; b.inputs['Roughness'].default_value = rough; nt.links.new(a.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); g = nt.nodes.new('ShaderNodeVectorMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = (1.25, 1.2, .5) if trans > .4 else (1, 1, 1); nt.links.new(r.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], t.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def leaves(name, P, D, mat, l=.05, w=.028, var=.35, bend=.25, seed=1, up=.2, val=None, wild=1.):
    """one bent leaf (4 triangles) at each point P (n×3, Blender axes), pointing along D + noise"""
    r = np.random.default_rng(seed); n = len(P); D = D / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6); a = D + r.normal(0, .55 * wild, (n, 3)) + np.array([0, 0, up]); a /= np.linalg.norm(a, axis=1, keepdims=True); s = np.cross(a, D + r.normal(0, .7, (n, 3))); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6); u = np.cross(s, a); L = l * (1 + var * r.uniform(-1, 1, (n, 1))); k = w / l
    v = np.stack([P, P + a * L * .45 + s * L * k * .5 + u * L * bend * .25, P + a * L + u * L * -bend * .2, P + a * L * .45 - s * L * k * .5 + u * L * bend * .25, P + a * L * .5 - u * L * .04], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 5; f = np.stack([i + 0, i + 1, i + 4, i + 1, i + 2, i + 4, i + 2, i + 3, i + 4, i + 3, i + 0, i + 4], 1).reshape(-1, 3)
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.loops.add(len(f) * 3); me.loops.foreach_set('vertex_index', f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype='i4') * 3); me.update(calc_edges=True); c = me.attributes.new('r', 'FLOAT', 'POINT'); c.data.foreach_set('value', np.repeat(np.clip(r.beta(2, 2, n) if val is None else val, 0, 1), 5).astype('f4')); me.materials.append(mat); o = bpy.data.objects.new(name, me); return o
def shell(n, fn, seed=1): return fn(np.random.default_rng(seed), n)
def hedge(name, w, h, d, mat, n=60000, lump=.05, seed=1, l=.05):
    """clipped box hedge: x −w/2…w/2, y 0…h (Blender: z), depth d; leaves fill a thin shell and a sparser inside"""
    r = np.random.default_rng(seed); P = r.uniform(-1, 1, (n, 3)); f = r.integers(0, 4, n); sg = np.where(r.random(n) < .5, -1., 1.); D = np.zeros((n, 3))
    for i, ax in ((0, 1), (1, 2), (2, 1), (3, 0)): m = f == i; s = np.where(ax == 2, 1., np.where(i == 2, -1. if r.random() < .3 else -1., sg)); s = np.broadcast_to(s, n); P[m, ax] = s[m]; D[m, ax] = s[m]
    P *= np.array([w / 2, d / 2, h / 2]); P[:, 2] += h / 2; q = P * 2.2; bump = np.array([noise.noise(Vector(v)) for v in q]) + .5 * np.array([noise.noise(Vector(v * 2.7)) for v in q]); P += D * (bump[:, None] * lump - np.abs(r.normal(0, .05, (n, 1)))); P[:, 2] = np.maximum(P[:, 2], .02)
    o = leaves(name, P, D, mat, l, l * .55, seed=seed, val=np.clip(.5 + bump * .5 + r.normal(0, .18, n), 0, 1)); core = bmesh.new(); bmesh.ops.create_cube(core, size=1); [setattr(v, 'co', Vector((v.co.x * (w - .16), v.co.y * (d - .16), (v.co.z + .5) * (h - .1)))) for v in core.verts]; me = bpy.data.meshes.new(name + '_core'); core.to_mesh(me); core.free(); me.materials.append(leafmat('dark_in', [(20, 30, 12), (24, 34, 14)], 0, .9)); return [o, bpy.data.objects.new(name + '_core', me)]
def bush(name, r_, mat, n=16000, seed=1, l=.07, w=.04, sq=.8, holes=.35):
    """round loose shrub of radius r_, sitting on the ground"""
    r = np.random.default_rng(seed); D = r.normal(0, 1, (n, 3)); D[:, 2] = np.abs(D[:, 2]) * 1. - .35; D /= np.linalg.norm(D, axis=1, keepdims=True); b = np.array([noise.noise(Vector(v * 2.3) + Vector((seed * 7.1, 0, 0))) for v in D]); q = r_ * (1 + holes * b) * r.uniform(.45, 1, n) ** .35; P = D * q[:, None]; P[:, 2] = P[:, 2] * sq + r_ * sq * .42; P[:, 2] = np.maximum(P[:, 2], .02); return leaves(name, P, D, mat, l, w, seed=seed, val=np.clip(.45 + b * .7 + r.normal(0, .2, n), 0, 1))
def blossoms(name, P, D, mat, size=.13, petals=90, seed=1, pl=.03):
    """balls of small petals (hydrangea) at P"""
    r = np.random.default_rng(seed); n = len(P); d = r.normal(0, 1, (n * petals, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); c = np.repeat(P + D * size * .3, petals, 0); s = np.repeat(size * r.uniform(.7, 1.15, n), petals)[:, None]; v = np.repeat(r.uniform(.1, .9, n), petals) + r.normal(0, .12, n * petals); t = np.cross(d, r.normal(0, 1, d.shape)); return leaves(name, c + d * s * .5 * np.array([1, 1, .85]), t + d * .35, mat, pl, pl * .95, var=.2, bend=.1, seed=seed, up=0, val=v)
def link(o, grp='cast'):
    for q in (o if isinstance(o, list) else [o]):
        if q.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(q)
        q['grp'] = grp
    return o if isinstance(o, list) else [o]
def grass(kinds, w, d, n, s=1., seed=1, y=0., grp='src', name='grass', gain=3.2, sat=1.05, tint=(.95, 1, .7)):
    """tufts scattered over w × d around the origin, made into ONE mesh"""
    r = random.Random(seed); G = []; vs, fs, uv, k = [], [], [], 0; src = [o.data for o in kinds]
    for i in range(n):
        me = src[r.randrange(len(src))]; M = Matrix.Translation((r.uniform(-w / 2, w / 2), r.uniform(-d / 2, d / 2), y)) @ Matrix.Rotation(r.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(r.gauss(0, .15), 4, 'X') @ Matrix.Scale(s * r.uniform(.7, 1.25), 4); vs += [M @ v.co for v in me.vertices]; fs += [[k + v for v in p.vertices] for p in me.polygons]; l = me.uv_layers[0].data; uv += [tuple(l[li].uv) for p in me.polygons for li in p.loop_indices]; k += len(me.vertices)
    m = bpy.data.meshes.new(name); m.from_pydata(vs, [], fs); u = m.uv_layers.new(name='UVMap').data; u.foreach_set('uv', [c for t in uv for c in t]); m.materials.append(brighter(src[0].materials[0], gain, sat, tint)); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); o['grp'] = grp; return o
