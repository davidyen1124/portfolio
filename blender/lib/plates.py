"""Renders the plate atlases: build/<id>/tex/<atlas>_diff.png (RGBA: the light already in it).  w.sh <id> plates [only=atlas/key,…] [spp=96] [ss=2]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import light
A = args(); t = time.time(); bpy.ops.wm.open_mainfile(filepath=f'{BUILD}/scene.blend'); sc = bpy.context.scene; gpu(sc, int(A.get('spp', 96)), .03); sc.render.use_persistent_data = False; light.look(sc, view='Standard'); sc.render.film_transparent = True; sc.cycles.film_transparent_glass = True; M = json.load(open(f'{BUILD}/meta.json')); ss = float(A.get('ss', 2)); r = sc.render; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; O = f'{BUILD}/plates'; os.makedirs(O, exist_ok=True); r.filter_size = 1.2
for im in bpy.data.images:
    if im.source == 'FILE' and im.filepath.endswith('.hdr') and im.size[0] > 2048: im.scale(2048, 1024)
sc.cycles.transparent_max_bounces = 64      # sunlight has to get through many leaf cards
me = bpy.data.meshes.new('gp'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); gp = bpy.data.objects.new('gp', me); sc.collection.objects.link(gp); me.materials.append(surf('gp', 1, 1, col=tuple(M['light'].get('plate_ground', M['light'].get('patch', (.2, .2, .2)))))); gp.visible_camera = False
for a, P in M['plates'].items():
    for k, it in P['items'].items():
        if A.get('only') and f'{a}/{k}' not in A['only'].split(',') and a not in A['only'].split(','): continue
        mine = set(it['objs'] + it.get('lamps', []))
        for o in sc.objects:
            if o.type in ('MESH', 'LIGHT') and o.get('grp') not in ('key', 'fill'): o.hide_render = not (o.name in mine or o is gp)
        for i, c in enumerate(it['cards']):
            b = c['box']; T = math.radians(c['tilt']); w, h = c['rect'][2:]; cam = bpy.data.cameras.new('o'); cam.type = 'ORTHO'; cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = b[1] - b[0]; o = bpy.data.objects.new('o', cam); sc.collection.objects.link(o); sc.camera = o; d = Vector((0, -math.sin(T), -math.cos(T))); ctr = Vector(((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, c['zc'])); D = 60.; p = ctr - d * D; o.matrix_basis = Matrix.Translation(V(p)) @ V(d).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
            n = len(it['cards']); cam.clip_start, cam.clip_end = (1, 200) if n == 1 else ((D + (c['zc'] - c['z'][1]) * math.cos(T) if i else 1), (D + (c['zc'] - c['z'][0]) * math.cos(T) if i < n - 1 else 200))
            r.resolution_x, r.resolution_y = int(w * ss), max(1, round(h * ss * math.cos(T))); r.pixel_aspect_x = r.pixel_aspect_y = 1; r.filepath = f'{O}/{a}__{k}__{i}.png'; bpy.ops.render.render(write_still=True); print('PLATE', a, k, i, r.resolution_x, r.resolution_y, round(time.time() - t, 1), flush=True)
