"""A world's light. LIGHT (a dict in the world script), units: outgoing light of a white wall, so everything is in the page's numbers:
key=(x, y, z) towards the light · k = what the key gives a surface facing it · col = its colour · angle = how soft (degrees across) ·
hdri, res, rot (degrees about y), sky = what the sky gives an open floor · sky_col = tint · clamp = cuts the sun out of the picture (× median) ·
back = (gain, range) of the picture behind · patch = colour of the ground under the kit · lamps come from lamp()/kit(lamps=)"""
from kit import *
def normcol(c): l = max(1e-6, .2126 * c[0] + .7152 * c[1] + .0722 * c[2]); return [v / l for v in c]
def pixels(path, clampx):
    im = bpy.data.images.load(path, check_existing=True); w, h = im.size; a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::max(1, h // 512), ::max(1, w // 1024), :3]; m = float(np.median(a.max(-1))); lim = m * clampx; return im, np.minimum(a, lim), lim
def world(L, cam_gain=None, camrot=0.):
    """HDRI without its sun, scaled so that an open floor gets L['sky']; the camera sees the picture itself × back gain"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputWorld'); bg, cb, mx, lp = [nt.nodes.new('ShaderNode' + k) for k in ('Background', 'Background', 'MixShader', 'LightPath')]
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(cb.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    if not L.get('hdri'):
        c = L.get('sky_col', (.5, .7, 1)); bg.inputs[0].default_value = (*c, 1); bg.inputs[1].default_value = L['sky'] / max(1e-6, .2126 * c[0] + .7152 * c[1] + .0722 * c[2]); cb.inputs[0].default_value = (*c, 1); cb.inputs[1].default_value = bg.inputs[1].default_value; return
    im, a, lim = pixels(f"{PH}/hdri/{L['hdri']}_{L.get('res', '8k')}.hdr", L.get('clamp', 6.)); h = a.shape[0]; el = (np.arange(h) + .5) / h * math.pi - math.pi / 2; up = np.maximum(np.sin(el), 0) * np.cos(el); e = (a * up[:, None, None]).sum((0, 1)) * (math.pi / h) * (2 * math.pi / a.shape[1]) / math.pi; tint = L.get('sky_col', (1, 1, 1)); lum = float((e * tint) @ np.array([.2126, .7152, .0722])); k = L['sky'] / lum
    tc, mp, en = [nt.nodes.new('ShaderNode' + n) for n in ('TexCoord', 'Mapping', 'TexEnvironment')]; en.image = im; en.interpolation = 'Cubic'; mp.inputs['Rotation'].default_value = (0, 0, math.radians(L.get('rot', 0))); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], en.inputs[0])
    mn = nt.nodes.new('ShaderNodeVectorMath'); mn.operation = 'MINIMUM'; mn.inputs[1].default_value = (lim,) * 3; mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = tint; nt.links.new(en.outputs[0], mn.inputs[0]); nt.links.new(mn.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = k
    bt = nt.nodes.new('ShaderNodeVectorMath'); bt.operation = 'MULTIPLY'; bt.inputs[1].default_value = L.get('back_col', (1, 1, 1)); nt.links.new(en.outputs[0], bt.inputs[0]); nt.links.new(bt.outputs[0], cb.inputs[0]); cb.inputs[1].default_value = L.get('back', (k, 1.5))[0]
    print('SKY gain', round(k, 3), 'floor', [round(float(x * k * t), 3) for x, t in zip(e, tint)], 'clamp at', round(lim, 2), flush=True); META['sky'] = [round(float(x * k * t), 4) for x, t in zip(e, tint)]
def key(L):
    if not L.get('k'): return None
    l = bpy.data.lights.new('KEY', 'SUN'); l.energy = L['k'] * math.pi; c = normcol(L.get('col', (1, .94, .84))); m = max(c); l.color = [v / m for v in c]; l.energy *= m; l.angle = math.radians(L.get('angle', .6)); o = bpy.data.objects.new('KEY', l); bpy.context.scene.collection.objects.link(o); d = V(L['key']).normalized(); o.matrix_basis = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); o['grp'] = 'key'; return o
def fill(L):
    """LIGHT['fill'] = dict(dir=(x, y, z), k, col, angle): a second, soft light from far away; baked, not part of the key share"""
    f = L.get('fill')
    if f: o = key(dict(key=f['dir'], k=f['k'], col=f.get('col', (1, 1, 1)), angle=f.get('angle', 60))); o.name = 'FILL'; o['grp'] = 'fill'
def rig(L): world(L); key(L); fill(L); META['sky'] = META.get('sky') or [L['sky']] * 3
def look(sc, ev=0., view='Khronos PBR Neutral'):
    sc.view_settings.view_transform = view; sc.view_settings.look = 'None'; sc.view_settings.exposure = ev; sc.view_settings.gamma = 1; sc.render.film_transparent = False
