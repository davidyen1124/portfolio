"""The plates behind the strip.  w.sh <id> mid [only=0,1] [spp=96] [s=1]
worlds/<id>.py: def mids(): return [near, far], each a function that puts heavy things around x 0…w (x wraps round) and returns
dict(z=-22, w=50, y0=-2, h=16, ppm=80, haze=((r, g, b), 0…1), tilt=2) -> out/mid<i>.png (sRGB of light / range, with alpha)"""
import sys, os, time, importlib; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'worlds')]
from kit import *
import kit as K, light
A = args(); t = time.time(); W = importlib.import_module(WORLD); R = {}; O = f'{BUILD}/out'; os.makedirs(O, exist_ok=True); rng = W.LIGHT.get('mid_range', 1.); S = float(A.get('s', 1))
for i, f in enumerate(W.mids()):
    if A.get('only') and str(i) not in A['only'].split(','): continue
    random.seed(11 + i); bpy.ops.wm.read_factory_settings(use_empty=True); K.MATS.clear(); sc = bpy.context.scene; d = f(); light.rig(W.LIGHT); bpy.context.view_layer.update()
    for o in list(sc.objects):       # wrap round
        if o.type != 'MESH' or o.get('nowrap'): continue
        for k in (-1, 1): q = o.copy(); sc.collection.objects.link(q); q.location.x += k * d['w']
    gpu(sc, int(A.get('spp', 96)), .03); light.look(sc, -math.log2(rng), 'Standard'); r = sc.render; r.film_transparent = True; T = math.radians(d.get('tilt', 2)); c = bpy.data.cameras.new('m'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = d['w']; c.clip_end = 1000; o = bpy.data.objects.new('m', c); sc.collection.objects.link(o); sc.camera = o; D = Vector((0, -math.sin(T), -math.cos(T))); o.matrix_basis = Matrix.Translation(V(Vector((d['w'] / 2, d['y0'] + d['h'] / 2, d['z'])) - D * 200)) @ V(D).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    r.resolution_x, r.resolution_y = int(d['w'] * d['ppm'] * S), int(d['h'] * d['ppm'] * S * math.cos(T)); r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.filepath = f'{O}/mid{i}.png'
    if d.get('mist'):       # haze that grows with depth: mist=(z near, z far)
        w = sc.world; sc.view_layers[0].use_pass_mist = True; w.mist_settings.start = 200 + d['z'] - d['mist'][0]; w.mist_settings.depth = d['mist'][0] - d['mist'][1]; w.mist_settings.falloff = 'LINEAR'; nt = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = nt; nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); out = nt.nodes.new('NodeGroupOutput'); rl = nt.nodes.new('CompositorNodeRLayers'); f2 = nt.nodes.new('CompositorNodeOutputFile'); r.use_compositing = True
        nt.links.new(rl.outputs['Image'], out.inputs[0])
        try:
            f2.directory = O; f2.file_name = f'mist{i}'
            if hasattr(f2.format, 'media_type'): f2.format.media_type = 'IMAGE'
            f2.format.file_format = 'OPEN_EXR'; f2.file_output_items.new('FLOAT', 'Mist'); nt.links.new(rl.outputs['Mist'], f2.inputs[0])
        except Exception as e: print('mist', e)
    bpy.ops.render.render(write_still=True); d['haze'] = [list(d['haze'][0]), d['haze'][1]] if d.get('haze') else None; R[i] = {k: v for k, v in d.items()}; json.dump(R[i], open(f'{O}/mid{i}.json', 'w')); print('MID', i, r.resolution_x, r.resolution_y, round(time.time() - t, 1), 's', flush=True)
