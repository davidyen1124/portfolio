"""The far picture and the reflections.  w.sh <id> sky [what=back,env]  -> out/back.png, out/<id>_env.hdr"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import light, importlib; sys.path.insert(0, f'{ROOT}/blender/worlds')
A = args(); bpy.ops.wm.open_mainfile(filepath=f'{BUILD}/scene.blend'); sc = bpy.context.scene; M = json.load(open(f'{BUILD}/meta.json')); O = f'{BUILD}/out'; os.makedirs(O, exist_ok=True); r = sc.render; what = A.get('what', 'back,env').split(','); W = importlib.import_module(WORLD); L = W.LIGHT
if 'back' in what and L.get('back_img'):      # a painted sky (sRGB of light / range): build/<id>/tex/<file>
    import shutil; shutil.copy(f"{TEX}/{L['back_img']}", f'{O}/back.png'); print('BACK copied', L['back'][1])
elif 'back' in what:
    gpu(sc, 32, .02); hid = [o for o in sc.objects if o.type in ('MESH', 'LIGHT')]; st = [o.hide_render for o in hid]
    for o in hid: o.hide_render = True
    if hasattr(W, 'back'): W.back()            # a world may add things to its far picture (a moon, hills)
    rg = L.get('back', (1, 1.5))[1]; light.look(sc, -math.log2(rg), 'Standard'); c = bpy.data.cameras.new('b'); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 18 / math.tan(math.radians(50)); c.clip_end = 5000; o = bpy.data.objects.new('b', c); sc.collection.objects.link(o); o.matrix_basis = Matrix.Translation(V(0, 3.2, 13.5)) @ Matrix.Rotation(math.radians(90), 4, 'X'); sc.camera = o
    r.resolution_x, r.resolution_y = 3072, 1550; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'; r.image_settings.color_mode = 'RGB'; r.filepath = f'{O}/back.png'; bpy.ops.render.render(write_still=True); print('BACK range', rg, flush=True)
    for o, h in zip(hid, st): o.hide_render = h
if 'env' in what:
    gpu(sc, 256, .02)
    for o in sc.objects:
        if o.type in ('MESH', 'LIGHT'): o.hide_render = o.get('grp') not in ('strip', 'near', 'cast', 'lamp', 'dress', 'dresslamp', 'key', 'fill')
    e = L.get('env', (20, 1.6, 0)); c = bpy.data.cameras.new('e'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o = bpy.data.objects.new('e', c); sc.collection.objects.link(o); sc.camera = o; o.matrix_basis = Matrix.Translation(V(e)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X')
    light.look(sc); r.resolution_x, r.resolution_y = 512, 256; r.image_settings.file_format = 'HDR'; r.filepath = f'{O}/{WORLD}_env.hdr'; bpy.ops.render.render(write_still=True); r.image_settings.file_format = 'JPEG'; bpy.data.images['Render Result'].save_render(f'{BUILD}/shot/env.jpg'); print('ENV')
