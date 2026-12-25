"""lm.blend -> bake/<atlas>_all.exr, _key.exr, _mask.npy.  w.sh <id> bake [atlas=strip,kit] [spp=192] [n=2048]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
A = args(); N = int(A.get('n', 2048)); O = f'{BUILD}/bake'; os.makedirs(O, exist_ok=True); t0 = time.time()
def run(at):
    bpy.ops.wm.open_mainfile(filepath=f'{BUILD}/lm.blend'); sc = bpy.context.scene; spp = int(A.get('spp', 192)); gpu(sc, spp, .01, False); sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 3; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 24; sc.cycles.sample_clamp_indirect = 4
    for im in bpy.data.images:          # the sky at 8k is only for the picture behind
        if im.source == 'FILE' and im.filepath.endswith('.hdr') and im.size[0] > 2048: im.scale(2048, 1024)
    want = ('strip',) if at == 'strip' else ('kit', 'part'); L = []; light = []
    for o in bpy.data.objects:
        g = o.get('grp')
        if o.type == 'LIGHT':
            top = o.parent is None
            if g not in ('key', 'fill'): o.hide_render = not (g == 'lamp' and (top == (at == 'strip'))); 
            if not o.hide_render: light.append(o)
        elif o.type == 'MESH':
            vis = g in (('strip', 'near', 'cast') if at == 'strip' else ('kit', 'part', 'patch')) and not o.get('cards'); o.hide_render = not vis
            if vis and g in want and 'LM' in o.data.uv_layers: L.append(o)
    if not L: print('nothing for', at); return
    bpy.ops.object.select_all(action='DESELECT')      # one mesh: Blender renders the whole atlas again for every single object
    for o in L:
        M_ = o.matrix_world.copy(); o.parent = None; o.matrix_world = M_
        if o.data.users > 1: o.data = o.data.copy()
        for n in [u.name for u in o.data.uv_layers]:
            if n not in ('UVMap', 'LM'): o.data.uv_layers.remove(o.data.uv_layers[n])
    L = [join(L)]
    mats = {m for o in L for m in o.data.materials if m}
    for m in mats:        # plain diffuse light: no metal, coat, glass; the colour never fully black (the bake divides by it)
        if m.library: continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        if not b: continue
        for k in ('Metallic', 'Transmission Weight', 'Subsurface Weight', 'Coat Weight', 'Sheen Weight') + (() if m.get('lights') else ('Emission Strength',)):
            if k in b.inputs: [nt.links.remove(l) for l in list(b.inputs[k].links)]; b.inputs[k].default_value = 0
        [nt.links.remove(l) for l in list(b.inputs['Normal'].links)]; c = b.inputs['Base Color']
        if m.name.startswith('glass'):
            for l in list(b.inputs['Alpha'].links): nt.links.remove(l)
            b.inputs['Alpha'].default_value = .12
        if c.links: x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'MAXIMUM'; x.inputs[1].default_value = (.03,) * 3; nt.links.new(c.links[0].from_socket, x.inputs[0]); nt.links.new(x.outputs[0], c)
        else: c.default_value = [max(v, .03) for v in c.default_value]
    im = bpy.data.images.new('bk', N, N, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
    for o in L:
        me = o.data; me.uv_layers.active = me.uv_layers['LM']
        for m in me.materials:
            if m and not m.library: n = m.node_tree.nodes.get('BK') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'BK'; n.image = im; m.node_tree.nodes.active = n
    sel(L); sc.render.bake.margin_type = 'EXTEND'
    def save(n): im.filepath_raw = f'{O}/{at}_{n}.exr'; im.file_format = 'OPEN_EXR'; im.save(); print('BAKED', at, n, len(L), 'objects', round(time.time() - t0, 1), 's', flush=True)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True); save('all')
    for o in light: o.hide_render = o.get('grp') != 'key'
    if any(o.get('grp') == 'key' for o in light):
        w = sc.world
        for nd in w.node_tree.nodes:
            if nd.type == 'BACKGROUND': [w.node_tree.links.remove(l) for l in list(nd.inputs[1].links)]; nd.inputs[1].default_value = 0
        sc.cycles.samples = max(48, spp // 3); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'}, margin=0, use_clear=True); save('key')
    e = bpy.data.materials.new('w'); e.use_nodes = True; nt = e.node_tree; nt.nodes.clear(); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 1, 1, 1); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], ou.inputs[0]); n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n
    for o in L:
        for i in range(len(o.data.materials)): o.data.materials[i] = e
    sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT', margin=0, use_clear=True); a = np.empty(N * N * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(N, N, 4)[::-1, :, 0] > .5; np.save(f'{O}/{at}_mask.npy', a); print('MASK', at, round(float(a.mean()), 3), round(time.time() - t0, 1), 's', flush=True)
for at in A.get('atlas', 'strip,kit').split(','): run(at)
