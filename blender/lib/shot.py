"""Photos of scene.blend with the game's camera.  w.sh <id> shot [at=10,30,50,70] [fmt=wide,tall] [spp=32] [s=.6] [ev=0] [cam=x,y,z,tx,ty,tz,fov (one free camera)] [hide=dress]
kit sheet: w.sh <id> kit [only=a,b] [spp=32] [side=1]   -> build/<id>/shot/*.jpg"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import light
A = args(); t = time.time(); bpy.ops.wm.open_mainfile(filepath=f'{BUILD}/scene.blend'); sc = bpy.context.scene; gpu(sc, int(A.get('spp', 32)), .04); sc.render.use_persistent_data = True; light.look(sc, float(A.get('ev', 0))); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; O = f'{BUILD}/shot'; os.makedirs(O, exist_ok=True); S = float(A.get('s', .6)); KM = 'what' in A
def camera(p, tgt, fov, w, h, clip=.05):
    c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.sensor_width = c.sensor_height = 36; c.lens = 18 / math.tan(math.radians(fov / 2)); c.clip_start = clip; c.clip_end = 2000; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); d = V(tgt) - V(p); o.matrix_basis = Matrix.Translation(V(p)) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = int(w * S), int(h * S)
def shoot(n): sc.render.filepath = f'{O}/{n}.jpg'; bpy.ops.render.render(write_still=True); print('SHOT', f'{O}/{n}.jpg', round(time.time() - t, 1), flush=True)
def show(f):
    for o in sc.objects:
        if o.type in ('MESH', 'LIGHT') and o.get('grp') not in ('key', 'fill'): o.hide_render = not f(o)
if A.get('what') == 'kit':
    M = json.load(open(f'{BUILD}/meta.json'))['kit']; ks = [k for k in M if not A.get('only') or k in A['only'].split(',')]
    for n in ks:
        r = bpy.data.objects[n]; mine = {r, *r.children_recursive, bpy.data.objects.get('patch_' + n)}; show(lambda o: o in mine); s, lo = M[n]['size'], M[n]['min']; c = [lo[i] + s[i] / 2 for i in range(3)]; b = r.location; B = [b.x, 0, -b.y]; C = [B[i] + c[i] for i in range(3)]; d = max(s[1], s[0] * .72) * 2.6 + s[2] / 2 + .4; e = A.get('side'); a = math.radians(float(e) if e else 14)
        camera((C[0] + math.sin(a) * d, C[1] + d * .16, C[2] + math.cos(a) * d), C, 26, 800, 600); shoot(f'kit_{n}')
    sys.exit(0)
show(lambda o: o.get('grp') in ('strip', 'near', 'cast', 'lamp', 'patch0', 'midheavy') + (() if A.get('hide') == 'dress' else ('dress', 'dresslamp')))
for o in sc.objects:
    if o.get('grp') == 'cast' and -o.matrix_world.translation.y > 4: o.visible_camera = False      # trees behind the camera only give shade
if A.get('cam'): v = [float(x) for x in A['cam'].split(',')]; camera(v[:3], v[3:6], v[6], 1280, 720); shoot(A.get('name', 'free')); sys.exit(0)
for f in A.get('fmt', 'wide').split(','):
    for x in A.get('at', '10,30,50,70').split(','):
        x = float(x); camera((x, 3.2, 13.5), (x, 3.2, 0), 28 if f == 'wide' else 50, *((1280, 720) if f == 'wide' else (720, 1280))); shoot(f'{f}_{int(x)}')
