"""The office, out of focus, as the surroundings of the desk: assets/ph/hdri/office_pano_4k.hdr.   WORLD=office blender/blender.sh -P worlds/desk_pano.py    (after w.sh office build)"""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'), os.path.dirname(os.path.abspath(__file__))]
from kit import *
import light, office
bpy.ops.wm.open_mainfile(filepath=f'{BUILD}/scene.blend'); sc = bpy.context.scene; gpu(sc, 128, .03)
for n in ('glow_bulb', 'moonmat'): MATS.pop(n, None)
eye = Vector((.4, 1.75, 2.6)); d = Vector((4.45, 2.75, -3.4)) - eye; m = office.back(); m.data.transform(Matrix.Translation(V(eye + d * 6) - sum((v.co for v in m.data.vertices), Vector()) / 4))
for o in sc.objects:
    if o.type in ('MESH', 'LIGHT') and o != m: o.hide_render = o.get('grp') not in ('strip', 'lamp', 'dress', 'dresslamp', 'key') or 'chair' in o.name or 'seat' in o.name
c = bpy.data.cameras.new('e'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o = bpy.data.objects.new('e', c); sc.collection.objects.link(o); sc.camera = o; o.matrix_basis = Matrix.Translation(V(eye)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X')
light.look(sc); r = sc.render; r.resolution_x, r.resolution_y = 2048, 1024; r.resolution_percentage = 100; r.image_settings.file_format = 'HDR'; r.filepath = f'{BUILD}/pano_raw.hdr'; bpy.ops.render.render(write_still=True); print('PANO')
