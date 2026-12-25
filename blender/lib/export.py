"""lm.blend -> raw.glb (one mesh per strip, one node per kit piece, parts as children).  w.sh <id> pack calls it, then Tools/packworld.mjs"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
bpy.ops.wm.open_mainfile(filepath=f'{BUILD}/lm.blend'); sc = bpy.context.scene; J = json.load(open(f'{BUILD}/lm.json'))
for m in bpy.data.materials:
    if m.get('plate'):      # its picture was rendered after the scene was built
        p = f'{TEX}/{m.name}_diff.png'; nt = m.node_tree; b = nt.nodes['Principled BSDF']; n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p) if os.path.exists(p) else bpy.data.images.new(m.name, 8, 8, alpha=True); nt.links.new(n.outputs[0], b.inputs['Base Color']); nt.links.new(n.outputs[1], b.inputs['Alpha'])
keep = []
def cardlm(o, at):
    me = o.data; u = me.uv_layers.get('LM') or me.uv_layers.new(name='LM'); w = J['white'].get(at, dict(uv=[0, 0]))['uv']
    if o.get('cards'): u.data.foreach_set('uv', w * len(me.loops))
for s in 'ab':
    L = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('strip') == s and o.get('grp') in ('strip', 'cards')]
    if not L: continue
    for o in L:
        cardlm(o, 'strip')
        if o.data.users > 1: o.data = o.data.copy()
        for n in [u.name for u in o.data.uv_layers]:
            if n not in ('UVMap', 'LM'): o.data.uv_layers.remove(o.data.uv_layers[n])
        o['cards'] = 0
    o = join(L); o.name = f'strip_{s}'; o.data.name = o.name; o.data.transform(o.matrix_world); o.matrix_basis = Matrix.Identity(4); o.data.transform(Matrix.Translation(Vector((-40. * (s == 'b'), 0, 0)))); keep.append(o)
for o in list(bpy.data.objects):
    if o.get('grp') == 'kit':
        for c in (o, *o.children_recursive):
            if c.get('cards'): cardlm(c, 'kit')
        o.location = (0, 0, 0); keep += [o, *[c for c in o.children_recursive if c.type == 'MESH']]
for o in keep:
    for a in [a.name for a in o.data.attributes if a.name in ('dens', 'part')]: o.data.attributes.remove(o.data.attributes[a])
    for a in [a.name for a in o.data.color_attributes]: o.data.color_attributes.remove(o.data.color_attributes[a])
# all plain colours share ONE material: a small palette (colour + roughness, metal), each face sits on its cell
CELL = {}; enc = lambda v: v * 12.92 if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055
def plain(m):
    if not m or m.get('plate') or m.get('own') or m.name.startswith(('glow', 'glass', 'screen', 'print', 'ph_')): return None
    b = m.node_tree.nodes.get('Principled BSDF'); f = lambda k: b.inputs[k]
    if not b or any(f(k).is_linked for k in ('Base Color', 'Roughness', 'Metallic', 'Alpha', 'Normal')): return None
    return tuple(round(enc(v), 3) for v in f('Base Color').default_value[:3]) + (round(f('Roughness').default_value, 2), round(f('Metallic').default_value, 2))
for o in keep:            # the same scan imported twice: one material
    for i, m in enumerate(o.data.materials):
        b = m and re.match(r'(ph_.+)\.\d{3}$', m.name)
        if b and b[1] in bpy.data.materials: o.data.materials[i] = bpy.data.materials[b[1]]
pal = bpy.data.materials.new('plain'); pal.use_nodes = True
for o in keep:
    me = o.data; ks = [plain(m) for m in me.materials]
    if not any(ks): continue
    if me.users > 1: o.data = me = me.copy()
    for k in ks: k and CELL.setdefault(k, len(CELL))
    if 'plain' in [m.name for m in me.materials]: pi = [m.name for m in me.materials].index('plain')
    else: me.materials.append(pal); pi = len(me.materials) - 1
    l = me.uv_layers['UVMap'].data
    for q in me.polygons:
        k = ks[q.material_index] if q.material_index < len(ks) else None
        if k:
            c = CELL[k]; q.material_index = pi
            for li in q.loop_indices: l[li].uv = ((c % 16 + .5) / 16, (c // 16 + .5) / 16)
    used = sorted({q.material_index for q in me.polygons}); ms = [me.materials[i] for i in used]; ix = [used.index(q.material_index) for q in me.polygons]; me.materials.clear(); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index', ix)
if CELL:
    assert len(CELL) <= 256; C = np.zeros((16, 16, 4), 'f4'); X = np.ones((16, 16, 4), 'f4')
    for k, c in CELL.items(): C[c // 16, c % 16] = (*k[:3], 1); X[c // 16, c % 16] = (1, k[3], k[4], 1)
    nt = pal.node_tree; b = nt.nodes['Principled BSDF']
    for a, n in ((C, 'plain_col'), (X, 'plain_orm')):
        im = bpy.data.images.new(n, 128, 128); im.colorspace_settings.name = 'sRGB' if a is C else 'Non-Color'; im.pixels.foreach_set(np.repeat(np.repeat(a, 8, 0), 8, 1).ravel()); im.filepath_raw = f'{BUILD}/{n}.png'; im.file_format = 'PNG'; im.save(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im
        if a is C: nt.links.new(t.outputs[0], b.inputs['Base Color'])
        else: z = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], z.inputs[0]); nt.links.new(z.outputs[1], b.inputs['Roughness']); nt.links.new(z.outputs[2], b.inputs['Metallic'])
    print('PLAIN colours', len(CELL), flush=True)
bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
for o in keep: o.hide_set(False); o.hide_render = False; o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{BUILD}/raw.glb', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_texcoords=True, export_normals=True, export_extras=False, export_materials='EXPORT', export_image_format='AUTO', export_vertex_color='NONE', export_cameras=False, export_lights=False)
print('EXPORTED', len(keep), 'nodes', sum(ntri(o) for o in keep), 'tris', os.path.getsize(f'{BUILD}/raw.glb') >> 20, 'MB')
