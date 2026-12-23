"""Shared kit for the shelf objects (docs/3D.md): modelling helpers, procedural + photo materials, atlas bake, export, check, preview.

    from kit import *
    k = Kit('boba', 1024)
    cup = k.part('cup')                          # empty at its pivot; k.part('cap', (0, 0, .5))
    k.add(cup, obj, steel)                       # baked into the atlas; material = function of N returning dict(color, rough, metal, bump, ...)
    k.add(cup, low, wood, high=[hi1, hi2])       # low gets the look of the high ones (each high object carries its own material via k.hi)
    k.special(cup, obj, 'glass')                 # glass / screen / print / print_x / glow : not baked
    k.add(cap, obj, plastic, final='tint')       # baked, but material named tint
    k.finish(view=(-25, 12))
Pieces keep their local coordinates as attribute P0 (textures follow the piece); P0 is shifted per piece so nothing repeats.
"""
import bpy, bmesh, math, os, sys, random, time
import numpy as np
from math import pi, sin, cos, radians, sqrt, hypot, atan2, tau
from mathutils import Vector, Matrix, Euler, Quaternion, noise as mn
HERE = os.path.dirname(os.path.abspath(__file__)); BL = os.path.dirname(HERE); ROOT = os.path.dirname(BL); BUILD = BL + '/build'
sys.path.insert(0, BL)
import util
from util import args, deselect, activate, tris, gpu
PHT = BUILD + '/pht'; GR = BUILD + '/grunge'; RAW = ROOT + '/assets/raw'; PREV = BUILD + '/previews'
A = args(); T0 = time.time()
def log(*a): print(f'[{time.time() - T0:5.1f}s]', *a, flush=True)

# ───────────────────────────────────────────────────────── shader nodes with operators
class S:
    def __init__(s, n, k): s.n, s.k = n, k
    def __add__(a, b): return a.n.m('ADD', a, b)
    __radd__ = __add__
    def __sub__(a, b): return a.n.m('SUBTRACT', a, b)
    def __rsub__(a, b): return a.n.m('SUBTRACT', b, a)
    def __mul__(a, b): return a.n.m('MULTIPLY', a, b)
    __rmul__ = __mul__
    def __truediv__(a, b): return a.n.m('DIVIDE', a, b)
    def __rtruediv__(a, b): return a.n.m('DIVIDE', b, a)
    def __pow__(a, b): return a.n.m('POWER', a, b)
    def __neg__(a): return a.n.m('MULTIPLY', a, -1)
    def __gt__(a, b): return a.n.m('GREATER_THAN', a, b)
    def __lt__(a, b): return a.n.m('LESS_THAN', a, b)
def rgb(h):
    """'#rrggbb' (sRGB) -> linear"""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def col(c): return rgb(c) if isinstance(c, str) else (c if isinstance(c, S) else tuple(c) + (1,) * (4 - len(c)))
class N:
    def __init__(s, tree): s.t = tree; s.c = {}
    def new(s, typ, **pr):
        n = s.t.nodes.new(typ)
        for a, v in pr.items(): setattr(n, a, v)
        return n
    def put(s, sock, v):
        if v is None: return
        if isinstance(v, S): s.t.links.new(v.k, sock)
        elif isinstance(v, str): sock.default_value = rgb(v)
        else:
            try: sock.default_value = v
            except Exception: sock.default_value = tuple(v)[:3] if sock.type == 'VECTOR' else tuple(v) + (1,) * (4 - len(tuple(v)))
    def m(s, op, a, b=None, c=None, clamp=False):
        n = s.new('ShaderNodeMath', operation=op, use_clamp=clamp); s.put(n.inputs[0], a); s.put(n.inputs[1], b)
        if c is not None: s.put(n.inputs[2], c)
        return S(s, n.outputs[0])
    def vm(s, op, a, b=None, scale=None):
        n = s.new('ShaderNodeVectorMath', operation=op); s.put(n.inputs[0], a); s.put(n.inputs[1], b)
        if scale is not None: s.put(n.inputs['Scale'], scale)
        return S(s, n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs[0])
    def min(s, a, b): return s.m('MINIMUM', a, b)
    def max(s, a, b): return s.m('MAXIMUM', a, b)
    def clamp(s, a): return s.m('ADD', a, 0, clamp=True)
    def abs(s, a): return s.m('ABSOLUTE', a)
    def sin(s, a): return s.m('SINE', a)
    def once(s, key, f):
        if key not in s.c: s.c[key] = f()
        return s.c[key]
    def attr(s, name, out='Vector'): return s.once(('a', name, out), lambda: S(s, s.new('ShaderNodeAttribute', attribute_name=name).outputs[out]))
    def P(s): return s.attr('P0')
    def rnd(s): return s.attr('rnd', 'Fac')
    def geo(s, out='Position'): return s.once(('g', out), lambda: S(s, s.new('ShaderNodeNewGeometry').outputs[out]))
    def sep(s, v):
        n = s.new('ShaderNodeSeparateXYZ'); s.put(n.inputs[0], v); return [S(s, o) for o in n.outputs]
    def xyz(s, x, y, z):
        n = s.new('ShaderNodeCombineXYZ'); [s.put(i, v) for i, v in zip(n.inputs, (x, y, z))]; return S(s, n.outputs[0])
    def W(s): return s.once('W', lambda: s.sep(s.geo()))          # world x, y, z
    def L(s): return s.once('L', lambda: s.sep(s.attr('P1')))     # local x, y, z without the random shift
    def up(s): return s.once('up', lambda: s.sep(s.geo('Normal'))[2])
    def scaled(s, v, sc): return s.vm('MULTIPLY', v, (sc if hasattr(sc, '__len__') else (sc,) * 3))
    def noise(s, sc, detail=4, rough=.5, dist=0, v=None, color=False, typ=None):
        n = s.new('ShaderNodeTexNoise'); v = v or s.P()
        if typ: n.noise_type = typ
        if hasattr(sc, '__len__'): v = s.scaled(v, sc); sc = 1
        s.put(n.inputs['Vector'], v); s.put(n.inputs['Scale'], sc); s.put(n.inputs['Detail'], detail); s.put(n.inputs['Roughness'], rough); s.put(n.inputs['Distortion'], dist)
        return S(s, n.outputs[1 if color else 0])
    def voro(s, sc, feature='F1', v=None, rand=1, out='Distance', smooth=None):
        n = s.new('ShaderNodeTexVoronoi', feature=feature); v = v or s.P()
        if hasattr(sc, '__len__'): v = s.scaled(v, sc); sc = 1
        s.put(n.inputs['Vector'], v); s.put(n.inputs['Scale'], sc); s.put(n.inputs['Randomness'], rand)
        if smooth is not None: s.put(n.inputs['Smoothness'], smooth)
        return S(s, n.outputs[out])
    def wave(s, sc, v=None, dist=0, axis='X', prof='SIN', detail=2, dscale=1):
        n = s.new('ShaderNodeTexWave', bands_direction=axis, wave_profile=prof); s.put(n.inputs['Vector'], v or s.P()); s.put(n.inputs['Scale'], sc)
        s.put(n.inputs['Distortion'], dist); s.put(n.inputs['Detail'], detail); s.put(n.inputs['Detail Scale'], dscale); return S(s, n.outputs[1])
    def ss(s, x, lo, hi, a=0., b=1., smooth=True):
        n = s.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR', clamp=True)
        for i, v in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (x, lo, hi, a, b)): s.put(n.inputs[i], v)
        return S(s, n.outputs[0])
    def ramp(s, x, stops, interp='LINEAR'):
        n = s.new('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = interp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = col(c)
        s.put(n.inputs[0], x); return S(s, n.outputs[0])
    def _mix(s, typ, f, a, b, mode='MIX'):
        n = s.new('ShaderNodeMix', data_type=typ, clamp_factor=True)
        if typ == 'RGBA': n.blend_type = mode
        i = [q for q in n.inputs if q.enabled]; s.put(i[0], f); s.put(i[1], a); s.put(i[2], b); return S(s, [o for o in n.outputs if o.enabled][0])
    def mix(s, f, a, b, mode='MIX'): return s._mix('RGBA', f, col(a), col(b), mode)
    def mf(s, f, a, b): return s._mix('FLOAT', f, a, b)
    def img(s, path, sc=1., v=None, data=False, box=True, rot=(0, 0, 0), blend=.25, ext='REPEAT', out=0):
        """sc = repeats per unit. box projection by default"""
        k = 'Non-Color' if data else 'sRGB'; im = bpy.data.images.load(path, check_existing=True)
        if im.colorspace_settings.name != k:
            if im.users: im = im.copy()
            im.colorspace_settings.name = k
        n = s.new('ShaderNodeTexImage', image=im, extension=ext)
        if box: n.projection = 'BOX'; n.projection_blend = blend
        mp = s.new('ShaderNodeMapping'); s.put(mp.inputs['Vector'], v or s.P()); mp.inputs['Rotation'].default_value = rot; mp.inputs['Scale'].default_value = sc if hasattr(sc, '__len__') else (sc,) * 3
        s.t.links.new(mp.outputs[0], n.inputs[0]); return S(s, n.outputs[out])
    def pht(s, a, what='diff', sc=.5, rot=(0, 0, 0), v=None, blend=.25):
        """Poly Haven texture: diff colour, or disp / rough / ao / metal as float"""
        if what == 'diff': return s.img(f'{PHT}/{a}/2k/diff.jpg', sc, v, rot=rot, blend=blend)
        if what == 'disp': return s.bw(s.img(f'{PHT}/{a}/2k/disp.jpg', sc, v, True, rot=rot, blend=blend))
        n = s.new('ShaderNodeSeparateColor'); s.put(n.inputs[0], s.img(f'{PHT}/{a}/2k/arm.jpg', sc, v, True, rot=rot, blend=blend)); return S(s, n.outputs[{'ao': 0, 'rough': 1, 'metal': 2}[what]])
    def gr(s, name, sc=.5, v=None, rot=(0, 0, 0), blend=.3): return s.bw(s.img(f'{GR}/{name}.png', sc, v, True, rot=rot, blend=blend))
    def bw(s, c):
        n = s.new('ShaderNodeRGBToBW'); s.put(n.inputs[0], c); return S(s, n.outputs[0])
    def hsv(s, c, h=.5, sat=1., v=1.):
        n = s.new('ShaderNodeHueSaturation'); s.put(n.inputs['Color'], col(c)); s.put(n.inputs['Hue'], h); s.put(n.inputs['Saturation'], sat); s.put(n.inputs['Value'], v); return S(s, n.outputs[0])
    def ao(s, d=.1, inside=False, samples=8, local=False):
        def f():
            n = s.new('ShaderNodeAmbientOcclusion', inside=inside, samples=samples, only_local=local); n.inputs['Distance'].default_value = d; return S(s, n.outputs['AO'])
        return s.once(('ao', d, inside, local), f)
    def bevn(s, r):
        def f():
            n = s.new('ShaderNodeBevel', samples=8); n.inputs[0].default_value = r; return S(s, n.outputs[0])
        return s.once(('bv', r), f)
    def edge(s, r=.03, lo=.0, hi=.45):
        """convex edges 0..1 (thick parts): rays into the body meet another face. lo..hi: how occluded"""
        return s.ss(1 - s.ao(r, True, 8, True), lo, hi)
    def thinedge(s, r=.02, hi=.25):
        d = 1 - s.vm('DOT_PRODUCT', s.bevn(r), s.geo('Normal')); return s.ss(d, .01, hi) * s.ss(s.ao(r * 2, False, 8), .55, .9)
    def cav(s, d=.12, lo=.12, hi=.75):
        """recesses and joints 0..1"""
        return s.ss(1 - s.ao(d), lo, hi)

# ───────────────────────────────────────────────────────── materials (all return colour, rough, metal, bump height in u)
def out(color, rough=.5, metal=0., bump=None, bev=.008, bstr=1.): return dict(color=color, rough=rough, metal=metal, bump=bump, bev=bev, bstr=bstr)
def dirt(n, c, amt=.7, tone='#2a2119', d=.12, grime=6.):
    """cavity dirt with uneven edge"""
    f = n.cav(d) * n.ss(n.noise(grime, 5, .65), .25, .7); return n.mix(f * amt, c, tone), f
def grubby(n, r, amt=.18, sc=.5):
    """fingerprints and wipes in the roughness"""
    return n.clamp(r + n.gr('smudge', sc) * amt - amt * .25)
def paint(color, under='#6d6a66', chip=.5, rough=.38, scr=.5, dirty=.7, orange=.002, um=.9, rust=.35, er=.045, tone='#2a2119', prime=None):
    """enamel on metal: chipped edges with a primer or rust line, scratches, dirt in the joints"""
    def f(n):
        b = n.noise(9, 6, .7); e = n.edge(er) + n.gr('scratch', .5) * scr * .35 + n.gr('pits', .37) * .12 * chip
        ch = n.ss(e * (.45 + b * 1.1) , 1.02 - chip * .75, 1.1 - chip * .75); rim = n.ss(e * (.45 + b * 1.1), .92 - chip * .8, 1.02 - chip * .75) * (1 - ch)
        c = n.mix(n.noise(1.3, 4, .6) * .5, n.hsv(color, .5, 1.04, 1.06), n.hsv(color, .5, .96, .86))
        c = n.mix(n.gr('scratch', .61, rot=(0, 0, 1)) * scr * .5, c, n.hsv(color, .5, .7, 1.5)); c = n.mix(rim * .55, c, prime or n.hsv(color, .5, .8, .45))
        rs = n.ss(n.noise(14, 6, .75), .48, .62) * rust; met = n.mix(rs, n.mix(b, under, n.hsv(under, .5, 1, .55)), '#5a2c14'); c = n.mix(ch, c, met); c, dd = dirt(n, c, dirty, tone)
        r = n.mf(ch, grubby(n, rough, .2), n.mf(rs, .38, .85)); r = n.mf(dd * dirty, r, .85)
        return out(c, r, ch * um * (1 - rs), n.noise(38, 2) * orange - ch * .006 - n.gr('scratch', .5) * scr * .0015)
    return f
def metal(color='#a9a7a2', rough=.32, brush=0., scr=.6, dirty=.6, tarn=0., tarnc='#3c2f22', dents=.0, spot=.2, tone='#1c1712', rot=(0, 0, 0), smudge=.16):
    """bare metal; tarn = tarnish that stays in recesses and spreads in clouds"""
    def f(n):
        c = n.mix(n.noise(2.1, 5, .6), n.hsv(color, .5, 1.05, .9), n.hsv(color, .5, .95, 1.08)); r = grubby(n, rough, smudge); s = n.gr('scratch', .5); b = s * scr * -.0012
        if brush: w = n.gr('brush', 1., rot=rot); c = n.mix(brush * .35, c, n.mix(w, n.hsv(color, .5, 1, .55), n.hsv(color, .5, 1, 1.4)), 'MIX'); r = r + (w - .5) * brush * .4; b = b + w * brush * .0012
        r = r + s * scr * .2; e = n.edge(.04); c = n.mix(e * .35, c, n.hsv(color, .5, .85, 1.35)); r = r - e * .06
        if tarn:
            t = n.clamp((n.cav(.16, .08, .6) * 1.1 + n.ss(n.noise(1.7, 6, .68), .42, .72) * .75 + n.ss(n.noise(11, 5, .7), .5, .75) * .3) * (1 - e * .8)) * tarn
            c = n.mix(t * .8, c, tarnc); r = r + t * .35
        if spot: q = n.ss(n.gr('pits', .43), .3, .9) * spot; c = n.mix(q, c, tone); r = r + q * .4
        if dents: b = b + n.noise(2.6, 2, .4) * dents
        c, dd = dirt(n, c, dirty, tone); r = r + dd * dirty * .45
        return out(c, n.clamp(r), 1 - dd * dirty * .7, b)
    return f
def plastic(color, rough=.4, grain=.0015, scr=.4, dirty=.5, wear=.3, smudge=.2, dust=.25, tone='#2b2620', gs=70, er=.04):
    """moulded plastic: fine grain, rubbed edges, fingerprints, dust on top"""
    def f(n):
        c = n.mix(n.noise(1.6, 4, .6) * .6, n.hsv(color, .5, 1.02, 1.05), n.hsv(color, .5, .98, .88)); s = n.gr('scratch', .5); e = n.edge(er) * n.ss(n.noise(8, 5, .7), .3, .65)
        c = n.mix(e * wear, c, n.hsv(color, .5, .85, 1.45)); c = n.mix(s * scr * .35, c, n.hsv(color, .5, .7, 1.7)); r = grubby(n, rough, smudge) - e * wear * .25 + s * scr * .15
        c, dd = dirt(n, c, dirty, tone); r = r + dd * dirty * .3
        d = n.clamp(n.ss(n.up(), .4, .95) * n.ss(n.noise(5, 6, .7), .4, .8) * dust + n.gr('dust', .5) * dust * 1.2); c = n.mix(d * .6, c, '#a79c8c'); r = r + d * .3
        return out(c, n.clamp(r), 0., n.noise(gs, 2, .6) * grain - s * scr * .001)
    return f
def rubber(color='#16161a', rough=.62, dust=.5, bump=.0015): return plastic(color, rough, bump, .15, .35, .15, .12, dust, '#6b6055', 120)
def wood(tex='american_walnut_veneer', sc=.35, rot=(0, 0, 0), tint=None, tfac=.6, rough=.36, bump=.004, wear=.45, dirty=.6, sat=1., val=1., varnish=True, tone='#1a100a', worn='#b08a5e', dust=.12, ramp=None):
    """varnished wood from a Poly Haven veneer; tint = stain colour"""
    def f(n):
        c = n.hsv(n.pht(tex, 'diff', sc, rot), .5, sat, val)
        if tint: c = n.mix(tfac, c, n.mix(1., n.hsv(c, .5, .2, 1.5), tint, 'MULTIPLY'))
        if ramp: c = n.mix(n.ss(n.bw(n.pht(tex, 'diff', sc, rot)), ramp[0], ramp[1]), ramp[2], ramp[3])       # deep contrast between the dark and light grain
        e = n.edge(.05) * n.ss(n.noise(7, 6, .72), .36, .62); c = n.mix(e * wear, c, worn); s = n.gr('scratch', .5)
        c = n.mix(s * .3 * wear, c, worn); r = grubby(n, rough, .2) + e * wear * .25 + (n.pht(tex, 'rough', sc, rot) - .5) * .25; c, dd = dirt(n, c, dirty, tone); r = r + dd * .3
        d = n.clamp(n.gr('dust', .5) * dust * 2 + n.ss(n.up(), .5, 1) * n.ss(n.noise(4, 6, .7), .45, .8) * dust); c = n.mix(d * .6, c, '#a79c8c'); r = r + d * .3
        return out(c, n.clamp(r), 0., n.pht(tex, 'disp', sc, rot) * bump - s * .001)
    return f
def paper(color='#e9e2d2', rough=.86, fibre=.5, crease=.0, dirty=.5, spots=.4, tone='#7a6a50', bump=.0012):
    def f(n):
        c = n.mix(n.noise(2, 5, .6), n.hsv(color, .5, 1.1, .93), n.hsv(color, .5, .95, 1.03)); fb = n.noise((60, 14, 60), 4, .7); c = n.mix(n.ss(fb, .55, .8) * fibre * .25, c, n.hsv(color, .5, 1.3, .72))
        c = n.mix(n.ss(n.gr('dust', .8), .2, .8) * spots * .5, c, n.hsv(color, .5, 1.3, .5)); c = n.mix(n.edge(.03) * .35, c, n.hsv(color, .5, 1.05, .8)); c, dd = dirt(n, c, dirty, tone)
        return out(c, n.clamp(rough + (fb - .5) * .1), 0., n.noise(45, 4, .7) * bump + (n.noise(3, 3, .5, 2) * crease if crease else 0.), .004)
    return f
def leather(tex='brown_leather', sc=.6, tint=None, tfac=.8, rough=.5, bump=.012, wear=.35, dirty=.5, val=1., sat=1.):
    def f(n):
        c = n.hsv(n.pht(tex, 'diff', sc), .5, sat, val)
        if tint: c = n.mix(tfac, c, n.mix(1., n.hsv(c, .5, 0, 1.9), tint, 'MULTIPLY'))
        e = n.edge(.05) * n.ss(n.noise(9, 5, .7), .35, .65); c = n.mix(e * wear, c, n.hsv(c, .5, .8, 1.7)); c, dd = dirt(n, c, dirty, '#120b07')
        return out(c, n.clamp(grubby(n, rough, .15) + (n.pht(tex, 'rough', sc) - .5) * .3 + dd * .25), 0., n.pht(tex, 'disp', sc) * bump)
    return f
def flat(color, rough=.5, metal_=0.): return lambda n: out(col(color) if not isinstance(color, S) else color, rough, metal_)

# ───────────────────────────────────────────────────────── modelling
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mk(name, verts, faces, uvs=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs is not None:
        u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.asarray(uvs, 'f').ravel())
    me.validate(); me.update(); o = link(bpy.data.objects.new(name, me))
    if smooth: me.shade_smooth()
    if uvs is not None: o['uv'] = 1
    return o
def bm_do(o, f):
    b = bmesh.new(); b.from_mesh(o.data); r = f(b); b.to_mesh(o.data); b.free(); o.data.update(); return r
def outward(o): bm_do(o, lambda b: bmesh.ops.recalc_face_normals(b, faces=b.faces)); return o
def flip(o): bm_do(o, lambda b: bmesh.ops.reverse_faces(b, faces=b.faces)); return o
def dup(o, loc=None, rot=None):
    q = o.copy(); q.data = o.data.copy(); link(q)
    if loc is not None: q.location = loc
    if rot is not None: q.rotation_euler = rot
    return q
def at(o, loc=(0, 0, 0), rot=(0, 0, 0), sc=None):
    """place a piece: textures stay glued to its local frame"""
    o.location = loc; o.rotation_euler = rot
    if sc is not None: o.scale = (sc,) * 3 if not hasattr(sc, '__len__') else sc
    return o
def bake_xf(o):
    """apply the object transform to the mesh"""
    bpy.context.view_layer.update(); o.data.transform(o.matrix_world); m = o.matrix_world.determinant() < 0; o.parent = None; o.matrix_world = Matrix(); 
    if m: flip(o)
    bpy.context.view_layer.update(); return o
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); o.modifiers.clear(); old = o.data; o.data = me
    if o.type != 'MESH': raise RuntimeError('not a mesh')
    return o
def mod(o, typ, do=True, **pr):
    m = o.modifiers.new(typ, typ)
    for a, v in pr.items(): setattr(m, a, v)
    return apply(o) if do else m
def bev(o, w=.02, seg=2, ang=35, clamp=True): return mod(o, 'BEVEL', width=w, segments=seg, limit_method='ANGLE', angle_limit=radians(ang), use_clamp_overlap=clamp, harden_normals=False)
def sub(o, n=1, simple=False): return mod(o, 'SUBSURF', levels=n, render_levels=n, subdivision_type='SIMPLE' if simple else 'CATMULL_CLARK')
def dec(o, ntri):
    t = tris(o); return mod(o, 'DECIMATE', ratio=min(1, ntri / t), use_collapse_triangulate=True) if t > ntri else o
def remesh(o, vox): return mod(o, 'REMESH', mode='VOXEL', voxel_size=vox, use_smooth_shade=True)
def boo(a, b, op='DIFFERENCE', keep=False, solver='EXACT'):
    r = mod(a, 'BOOLEAN', object=b, operation=op, solver=solver)
    if not keep: bpy.data.objects.remove(b)
    return r
def join(objs, name=None):
    """one object in world space; keeps attributes"""
    objs = [o for o in objs if o]; deselect(); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    uv = all(o.get('uv') for o in objs)
    if len(objs) > 1: bpy.ops.object.join()
    o = objs[0]; bake_xf(o)
    if name: o.name = name
    if uv: o['uv'] = 1
    elif 'uv' in o: del o['uv']
    return o
LOD = dict(seg=1., rn=3)
def lod(seg=1., rn=3): LOD.update(seg=seg, rn=rn)      # coarser lathes / corner roundings from here on
def rp(pts, r=0., n=None):
    """round a profile / polyline's inner corners: pts (x, y[, r[, n]])"""
    n = n or LOD['rn']; P = [(p[0], p[1], p[2] if len(p) > 2 else r, min(p[3], n + 1) if len(p) > 3 else n) for p in pts]; o = [P[0][:2]]
    for a, b, c in zip(P, P[1:], P[2:]): o += _corner(a, b, c)
    return o + [P[-1][:2]]
def _corner(a, b, c):
    r, n = b[2], b[3]; B = Vector(b[:2]); u = Vector(a[:2]) - B; v = Vector(c[:2]) - B; lu, lv = u.length, v.length
    if r <= 0 or lu < 1e-6 or lv < 1e-6: return [b[:2]]
    u /= lu; v /= lv; t = u.angle(v, pi)
    if abs(t - pi) < .02 or t < .02: return [b[:2]]
    d = min(r / math.tan(t / 2), lu * .49, lv * .49); r = d * math.tan(t / 2); p, q = B + u * d, B + v * d; ce = B + (u + v).normalized() * (r / sin(t / 2)); s, e = p - ce, q - ce; w = s.angle_signed(e) if hasattr(s, 'angle_signed') else 0
    o = []
    for i in range(n + 1): k = Matrix.Rotation(-w * i / n, 2) @ s; o.append(tuple(ce + k))
    if (Vector(o[-1]) - q).length > d * .2:
        o = [tuple(ce + Matrix.Rotation(w * i / n, 2) @ s) for i in range(n + 1)]
    return o
def rpoly(pts, r=.05, n=4):
    """closed polygon with rounded corners"""
    P = [(p[0], p[1], p[2] if len(p) > 2 else r, p[3] if len(p) > 3 else n) for p in pts]; o = []
    for i in range(len(P)): o += _corner(P[i - 1], P[i], P[(i + 1) % len(P)])
    return o
def rrect(w, h, r=.05, n=4, cx=0, cy=0): return rpoly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], r, n)
def circ(r, n=24, cx=0, cy=0, a0=0): return [(cx + r * cos(a0 + tau * i / n), cy + r * sin(a0 + tau * i / n)) for i in range(n)]
def lathe(pr, seg=32, name='lathe', a0=0., close=False, out_=True):
    """turn a profile [(r, z)…] about z. UVs in real units, one island per smooth run (flat rings planar). close: profile is a loop (ring)"""
    seg = max(8, round(seg * LOD['seg'])) if seg > 8 else seg
    if close: pr = list(pr) + [pr[0]]
    V, idx = [], []
    for i, (r, z) in enumerate(pr):
        if close and i == len(pr) - 1: idx.append(idx[0]); continue
        if r < 1e-5: idx.append([len(V)] * (seg + 1)); V.append((0, 0, z))
        else: b = len(V); idx.append([b + j % seg for j in range(seg + 1)]); V += [(r * cos(a0 + tau * j / seg), r * sin(a0 + tau * j / seg), z) for j in range(seg)]
    runs, cur, last = [], 0, None; flatr = []
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
        t = atan2(z1 - z0, r1 - r0); fl = abs(sin(t)) < .55
        if last is not None and (abs((t - last + pi) % tau - pi) > radians(50) or fl != flatr[-1]): cur += 1
        runs.append(cur); flatr.append(fl); last = t
    F, U = [], []; ln = 0
    for i in range(len(pr) - 1):
        (r0, z0), (r1, z1) = pr[i], pr[i + 1]; d = hypot(r1 - r0, z1 - z0)
        if i and runs[i] != runs[i - 1]: ln = 0
        rr = [max(pr[q][0], pr[q + 1][0]) for q in range(len(runs)) if runs[q] == runs[i]]; ra = sum(rr) / len(rr)
        for j in range(seg):
            q = [(idx[i][j], 0, j), (idx[i][j + 1], 0, j + 1), (idx[i + 1][j + 1], 1, j + 1), (idx[i + 1][j], 1, j)]
            if r0 < 1e-5: q = [q[0], q[2], q[3]]
            elif r1 < 1e-5: q = [q[0], q[1], q[2]]
            F.append([a[0] for a in q])
            for _, k, jj in q:
                if flatr[i]: rk = (r0, r1)[k]; an = a0 + tau * jj / seg; U.append((rk * cos(an) + runs[i] * 50, rk * sin(an)))
                else: U.append((ra * tau * jj / seg + runs[i] * 50, ln + d * k))
        ln += d
    o = mk(name, V, F, U); return outward(o) if out_ else o
def sweep(path, sec, name='sweep', closed=False, scale=None, up=(0, 0, 1), cap=True, twist=None):
    """sweep a closed 2D section (list of (x, y)) along a path, parallel transport. UVs in units"""
    P = [Vector(p) for p in path]; n = len(P); m = len(sec); T = []
    for i in range(n):
        a = P[i - 1] if (i or closed) else P[i]; b = P[(i + 1) % n] if (i < n - 1 or closed) else P[i]; T.append((b - a).normalized())
    u = Vector(up); 
    if abs(u.dot(T[0])) > .95: u = Vector((1, 0, 0)) if abs(T[0].x) < .9 else Vector((0, 1, 0))
    X = u.cross(T[0]).normalized(); V = []; fr = []
    for i in range(n):
        if i: X = (T[i - 1].rotation_difference(T[i]) @ X).normalized()
        fr.append((X.copy(), T[i].cross(X).normalized()))
    if closed:      # spread the closing twist
        X2 = (T[-1].rotation_difference(T[0]) @ fr[-1][0]); a = atan2(X2.dot(fr[0][1]), X2.dot(fr[0][0])); fr = [((Matrix.Rotation(-a * i / n, 3, T[i]) @ x), (Matrix.Rotation(-a * i / n, 3, T[i]) @ y)) for i, (x, y) in enumerate(fr)]
    for i in range(n):
        s = scale[i] if scale is not None else 1; sx, sy = s if hasattr(s, '__len__') else (s, s); x, y = fr[i]
        if twist: q = Matrix.Rotation(twist[i], 3, T[i]); x, y = q @ x, q @ y
        V += [P[i] + x * (a * sx) + y * (b * sy) for a, b in sec]
    F, U = [], []; per = [0]; sc0 = sum((s if not hasattr(s, '__len__') else (s[0] + s[1]) / 2) for s in scale) / n if scale is not None else 1
    for j in range(m): per.append(per[-1] + hypot(sec[(j + 1) % m][0] - sec[j][0], sec[(j + 1) % m][1] - sec[j][1]) * sc0)
    L = 0
    for i in range(n if closed else n - 1):
        i2 = (i + 1) % n; d = (P[i2] - P[i]).length
        for j in range(m):
            F.append((i * m + j, i * m + (j + 1) % m, i2 * m + (j + 1) % m, i2 * m + j)); U += [(per[j], L), (per[j + 1], L), (per[j + 1], L + d), (per[j], L + d)]
        L += d
    if cap and not closed:
        F.append(tuple(range(m))[::-1]); U += [(a + 90, b) for a, b in sec[::-1]]; F.append(tuple((n - 1) * m + j for j in range(m))); U += [(a + 120, b) for a, b in sec]
    return outward(mk(name, V, F, U))
def tube(path, r=.05, seg=8, closed=False, name='tube', cap=True, up=(0, 0, 1)):
    if hasattr(r, '__len__'): return sweep(path, circ(1, seg), name, closed, r, up, cap)
    return sweep(path, circ(r, seg), name, closed, None, up, cap)
def smoothpath(pts, n=8, closed=False):
    """Catmull-Rom through the points"""
    P = [Vector(p) for p in pts]; m = len(P); o = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (P[(i + q) % m] if closed else P[min(max(i + q, 0), m - 1)] for q in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: o.append(P[-1])
    return o
def box(x, y, z, b=.02, seg=2, name='box', c=(0, 0, 0)):
    """bevelled box, centred on c"""
    h = (x / 2, y / 2, z / 2); V = [(c[0] + sx * h[0], c[1] + sy * h[1], c[2] + sz * h[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; o = outward(mk(name, V, F)); return bev(o, b, seg) if b else o
def prism(poly, h, b=.02, seg=2, name='prism', z=0, ang=50, holes=()):
    """extrude a 2D polygon (x, y) up by h; rim edges bevelled by b (bevel=side only where the angle is sharp)"""
    n = len(poly); V = [(x, y, z) for x, y in poly] + [(x, y, z + h) for x, y in poly]; F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = outward(mk(name, V, F))
    for q in holes: boo(o, prism(q, h * 3, 0, z=z - h))
    return bev(o, b, seg, ang) if b else o
def cyl(r, h, b=.01, seg=24, name='cyl', z=0, n=2): return lathe(rp([(0, z), (r, z, b, n), (r, z + h, b, n), (0, z + h)]), seg, name)
def ball(r, seg=16, rings=10, name='ball', c=(0, 0, 0)):
    o = lathe([(r * sin(pi * i / rings) if 0 < i < rings else 0, -r * cos(pi * i / rings)) for i in range(rings + 1)], seg, name)
    if any(c): o.data.transform(Matrix.Translation(c))
    return o
def ico(r, s=3, name='ico', c=(0, 0, 0)):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=s, radius=r); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.shade_smooth(); me.transform(Matrix.Translation(c)); return link(bpy.data.objects.new(name, me))
def plane(w, h, face='-Y', name='plane', sx=1, sy=1, c=(0, 0, 0), poly=None):
    """flat card with UV 0-1 upright. face: which way it looks (-Y front, +Y, +Z lying with its top away from the viewer, -Z, +X, -X). poly: outline (x, y) inside w × h instead of the full rectangle"""
    if poly: V = [(x, y) for x, y in poly]; F = [tuple(range(len(V)))]
    else: V = [((i / sx - .5) * w, (j / sy - .5) * h) for j in range(sy + 1) for i in range(sx + 1)]; F = [(j * (sx + 1) + i, j * (sx + 1) + i + 1, (j + 1) * (sx + 1) + i + 1, (j + 1) * (sx + 1) + i) for j in range(sy) for i in range(sx)]
    U = [(V[i][0] / w + .5, V[i][1] / h + .5) for f in F for i in f]
    fn = {'-Y': lambda x, y: (x, 0, y), '+Y': lambda x, y: (-x, 0, y), '+Z': lambda x, y: (x, y, 0), '-Z': lambda x, y: (x, -y, 0), '+X': lambda x, y: (0, x, y), '-X': lambda x, y: (0, -x, y)}[face]
    return mk(name, [Vector(fn(*v)) + Vector(c) for v in V], F, U)
def deform(o, f):
    """move every vertex: f(Vector) -> Vector (local space)"""
    me = o.data; co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    me.vertices.foreach_set('co', np.asarray([tuple(f(Vector(c))) for c in co], 'f').ravel()); me.update(); return o
def rough_up(o, amp=.01, sc=3., seed=0):
    """nothing real is perfectly true"""
    return deform(o, lambda v: v + Vector(mn.noise_vector(v * sc + Vector((seed, seed * 2.3, 1)))) * amp)
def screwhead(r=.05, h=.02, slot='cross', name='screw'):
    o = lathe(rp([(0, 0), (r, 0), (r, h * .6, h * .4, 2), (r * .3, h, 0), (0, h)]), 14, name); s = r * 1.3
    if slot == 'hex': c = prism(circ(r * .55, 6), h * 4, 0, z=h * .3); boo(o, c)
    else:
        w = r * .28; boo(o, box(s, w, h * 2, 0, c=(0, 0, h * 1.35)))
        if slot == 'cross': boo(o, box(w, s, h * 2, 0, c=(0, 0, h * 1.35)))
    if 'uv' in o: del o['uv']
    return o
# fast numpy noise for sculpting: P = (n, 3)
def _h(i, j, k, s):
    h = (i.astype('int64') * 374761393 + j.astype('int64') * 668265263 + k.astype('int64') * 1274126177 + s * 144269504) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return h ^ (h >> 16)
def pn(P, seed=0):
    """gradient noise, about -1..1"""
    P = np.asarray(P, 'f'); I = np.floor(P).astype('int64'); F = P - I; U = F * F * F * (F * (F * 6 - 15) + 10); r = np.zeros(len(P), 'f')
    for c in range(8):
        d = np.array([c & 1, c >> 1 & 1, c >> 2]); J = I + d; h = _h(J[:, 0], J[:, 1], J[:, 2], seed); a = (h % 1021) / 1021 * tau; z = (h // 1021 % 1021) / 1021 * 2 - 1; q = np.sqrt(1 - z * z); G = np.c_[np.cos(a) * q, np.sin(a) * q, z]
        r += (G * (F - d)).sum(1) * np.prod(np.where(d, U, 1 - U), 1)
    return r * 1.6
def fbm(P, sc=1., oct=4, gain=.5, seed=0, ridged=False):
    r = 0; a = 1; P = np.asarray(P, 'f') * sc; n = 0
    for o in range(oct): v = pn(P + o * 17.3, seed + o); r = r + a * ((1 - 2 * np.abs(v)) if ridged else v); n += a; a *= gain; P = P * 2.03
    return r / n
def cells(P, sc=1., seed=0, jit=1.):
    """Voronoi: nearest and second distance (in cells), random 0..1 per cell"""
    P = np.asarray(P, 'f') * sc; I = np.floor(P).astype('int64'); f1 = np.full(len(P), 9., 'f'); f2 = f1.copy(); cid = np.zeros(len(P), 'f')
    for c in range(27):
        J = I + np.array([c % 3 - 1, c // 3 % 3 - 1, c // 9 - 1]); o = np.stack([(_h(J[:, 0], J[:, 1], J[:, 2], seed + q) % 4093) / 4093 for q in range(3)], 1); d = np.sqrt(((J + .5 + (o - .5) * jit - P) ** 2).sum(1)); n = d < f1; f2 = np.where(n, f1, np.minimum(f2, d)); cid = np.where(n, o[:, 0], cid); f1 = np.where(n, d, f1)
    return f1, f2, cid
def smst(x, a, b): t = np.clip((np.asarray(x) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def verts(o): c = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', c); return c.reshape(-1, 3)
def normals(o): c = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertex_normals.foreach_get('vector', c); return c.reshape(-1, 3)
def setverts(o, c): o.data.vertices.foreach_set('co', np.asarray(c, 'f').ravel()); o.data.update(); return o
def sculpt(o, f):
    """push vertices along their normals: f(P, N) -> height (n,) or offsets (n, 3)"""
    P, Nn = verts(o), normals(o); h = f(P, Nn); return setverts(o, P + (Nn * h[:, None] if h.ndim == 1 else h))
def convex(o, it=12, name='cvx'):
    """dense sculpted meshes: vertex attribute, about 1 on the exposed edges, 0 on flats, below 0 in hollows (it = how many smoothing steps wide)"""
    me = o.data; n = len(me.vertices); e = np.empty(len(me.edges) * 2, 'i'); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); P = verts(o).astype('d'); S = P.copy(); d = np.bincount(e.ravel(), minlength=n).clip(1)
    for i in range(it): S = np.stack([(np.bincount(e[:, 0], S[e[:, 1], a], n) + np.bincount(e[:, 1], S[e[:, 0], a], n)) / d for a in range(3)], 1)
    c = ((P - S) * normals(o)).sum(1); c = c / max(np.percentile(np.abs(c), 97), 1e-9); attrf(o, name, np.clip(c, -1.5, 1.5)); return c
def uvtop(o, low=.35, cut=112, zc=None):
    """flat round things: polar map from the top down past the rim (never folds back), and a small bottom island"""
    me = o.data; u = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UV'); P = verts(o); c = (P[:, :2].max(0) + P[:, :2].min(0)) / 2; X = P[:, :2] - c; r = np.hypot(X[:, 0], X[:, 1]) + 1e-6; R = r.max(); zt, zb = P[:, 2].max(), P[:, 2].min(); zc = (zt + zb) / 2 if zc is None else zc; H = (zt - zb) / 2
    ph = np.arctan2(r / R, (P[:, 2] - zc) / H * .9); e = ph / (pi / 2); rad = np.where(e < 1, np.minimum(r, R * .9999) * .0 + R * np.sin(ph) ** 1.0 * .55 + r * .45, R + (e - 1) * (pi / 2) * H * 1.5 + 0 * r); rad = np.where(e < 1, rad + H * 1.1 * smst(e, .55, 1), rad + H * 1.1); T = X / r[:, None] * rad[:, None]
    for p in me.polygons:
        top = np.degrees(ph[list(p.vertices)]).mean() < cut
        for l, v in zip(p.loop_indices, p.vertices): u.data[l].uv = T[v] if top else (X[v, 0] * low + 40, -X[v, 1] * low)
    o['uv'] = 1; return o
def stud(r=.05, h=.02, seg=12):
    """cheap screw or rivet head (~50 tris); the slot comes from drive()"""
    return lathe([(r, 0), (r, h * .45), (r * .72, h * .9), (0, h)], seg, 'stud')
def drive(f, r, kind='cross'):
    """material f with a baked screwdriver slot in local xy (cross, slot, hex)"""
    def g(n):
        d = f(n); x, y, z = n.L(); w = r * .15; ax, ay = n.abs(x), n.abs(y)
        if kind == 'cross': m = n.max(n.ss(ax, w * 1.15, w * .85) * n.ss(ay, r * .62, r * .55), n.ss(ay, w * 1.15, w * .85) * n.ss(ax, r * .62, r * .55))
        elif kind == 'slot': m = n.ss(ax, w * 1.15, w * .85) * n.ss(ay, r * 1.2, r * .95)
        else: m = n.ss(n.max(ay, n.max(n.abs(x * .866 + y * .5), n.abs(x * .866 - y * .5))), r * .52, r * .46)
        d['color'] = n.mix(m * .92, d['color'], '#0d0b09'); d['rough'] = n.mf(m, d['rough'], .9); d['metal'] = d['metal'] * (1 - m); b = m * -.012; d['bump'] = b if d['bump'] is None else d['bump'] + b; return d
    return g
def tag(o, seed=None, shift=True):
    """write P0 / P1 / rnd"""
    if o.get('tag'): return o
    bpy.context.view_layer.update(); me = o.data; n = len(me.vertices); co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) * np.array(o.matrix_world.to_scale(), 'f'); r = random.Random(seed if seed is not None else hash_(o.name) + len(TAGS)); TAGS.append(1)
    if 'P0' in me.attributes and 'P1' in me.attributes and o.get('keepP'): return o
    for nm, d in (('P1', co), ('P0', co + (np.array([r.uniform(-9, 9) for _ in range(3)], 'f') if shift else 0))):
        a = me.attributes.get(nm) or me.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', d.astype('f').ravel())
    a = me.attributes.get('rnd') or me.attributes.new('rnd', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(n, r.random(), 'f')); o['tag'] = 1; return o
TAGS = []
def grainx(o, a='x'):
    """wood grain (vertical in the veneer photos) along local x (or y) on every face of a box-like thing"""
    tag(o); q = o.data.attributes['P0']; n = len(o.data.vertices); c = np.empty(n * 3, 'f'); q.data.foreach_get('vector', c); x, y, z = c.reshape(-1, 3).T
    q.data.foreach_set('vector', (np.c_[y + z, x + z, x + y] if a == 'x' else np.c_[x + z, y, y + x * .0 + z * .0]).astype('f').ravel()); return o
def hash_(s): return sum(ord(c) * 31 ** i for i, c in enumerate(s)) % 100003
def attrf(o, name, vals):
    a = o.data.attributes.get(name) or o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(vals, 'f')); return o

# ───────────────────────────────────────────────────────── the object
SPECIAL = ('glass', 'screen', 'print', 'glow')
class Kit:
    def __init__(s, name, size=1024, ss=2, seed=1):
        LOD.update(seg=1., rn=3); bpy.ops.wm.read_factory_settings(use_empty=True); s.name, s.size, s.ss = name, size, ss; s.parts, s.low, s.spec, s.mats = {}, [], [], {}; random.seed(seed); TAGS.clear(); s.sc = bpy.context.scene; s.keys = None
    def part(s, name, pivot=(0, 0, 0), parent=None): s.parts[name] = dict(p=Vector(pivot), up=parent); return name
    def mat(s, f):
        if f in s.mats: return s.mats[f]
        m = bpy.data.materials.new(f'm{len(s.mats)}'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = N(t); d = f(n); o = n.new('ShaderNodeOutputMaterial'); tgt = n.new('ShaderNodeTexImage')
        eb = n.new('ShaderNodeEmission'); n.put(eb.inputs[0], col(d['color'])); eo = n.new('ShaderNodeEmission'); c = n.new('ShaderNodeCombineColor'); n.put(c.inputs[0], n.ao(.5, samples=16)); n.put(c.inputs[1], d['rough']); n.put(c.inputs[2], d['metal']); t.links.new(c.outputs[0], eo.inputs[0])
        df = n.new('ShaderNodeBsdfDiffuse'); nb = n.bevn(d['bev']) if d['bev'] else None
        if d['bump'] is not None:
            b = n.new('ShaderNodeBump'); n.put(b.inputs['Height'], d['bump']); b.inputs['Distance'].default_value = 1.; b.inputs['Strength'].default_value = d['bstr']
            if nb: n.put(b.inputs['Normal'], nb)
            nb = S(n, b.outputs[0])
        if nb: n.put(df.inputs['Normal'], nb)
        s.mats[f] = m; m['x'] = 1; s.__dict__.setdefault('sh', {})[m.name] = (t, o, dict(base=eb, orm=eo, nrm=df), tgt); return m
    glue = False
    def turn(s, o):
        """k.glue = True: texture coordinates turn with a rotated part, so box projection never streaks on it (off by default: changes grain directions)"""
        if not s.glue or 'P0' not in o.data.attributes: return
        bpy.context.view_layer.update(); R = np.array(o.matrix_world.to_3x3().normalized()); q = o.data.attributes['P0']; c = np.empty(len(q.data) * 3, 'f'); q.data.foreach_get('vector', c); q.data.foreach_set('vector', (c.reshape(-1, 3) @ R.T).astype('f').ravel())
    def hi(s, o, f):
        """high-poly source object with its own material"""
        apply(o) if o.modifiers else None; tag(o); o.data.materials.clear(); o.data.materials.append(s.mat(f)); s.turn(o); bake_xf(o); o['hi'] = 1; return o
    def add(s, part, objs, f=None, final=None, dens=1., high=None, smart=60, sharp=38, wn=True, dist=None, cage=.03, hp=('base', 'orm', 'nrm'), same=None):
        """same = an identical mesh added before (alone in its part): shares its map instead of taking room for its own"""
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
            apply(o) if o.modifiers else None; tag(o); o.data.materials.clear()
            if not o.get('uv'): s.smart(o, smart)      # before the material is on: its picture's shape would stretch the islands
            if f: o.data.materials.append(s.mat(f))
            if dens != 1: u = o.data.uv_layers[0]; a = np.empty(len(u.data) * 2, 'f'); u.data.foreach_get('uv', a); u.data.foreach_set('uv', a * sqrt(dens))
            s.turn(o); bake_xf(o)
            if sharp: o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=radians(sharp))
            if wn: mod(o, 'WEIGHTED_NORMAL', keep_sharp=True, weight=50)
            s.low.append(dict(o=o, part=part, final=final, high=high, cage=cage, dist=dist, hp=hp, same=same))
        return objs
    def smart(s, o, ang=60):
        """smart project, scaled back to real units"""
        for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
        o.data.uv_layers.new(name='UV'); activate(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(ang), island_margin=.01, scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); me = o.data; sc = o.matrix_world.to_scale()
        u = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); me.calc_loop_triangles(); lt = np.array([t.loops for t in me.loop_triangles]); a, b, c = u[lt[:, 0]], u[lt[:, 1]], u[lt[:, 2]]
        ua = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])).sum() / 2; ar = sum(p.area for p in me.polygons) * abs(sc.x * sc.y * sc.z) ** (2 / 3); me.uv_layers[0].data.foreach_set('uv', (u * sqrt(ar / max(ua, 1e-9))).ravel()); o['uv'] = 1
    def special(s, part, o, name, sharp=38):
        apply(o) if o.modifiers else None; assert name.split('_')[0] in SPECIAL + ('mirror',), name
        if not o.data.uv_layers and name.split('_')[0] in ('print', 'screen'): raise RuntimeError(name + ' needs uv')
        bake_xf(o); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=radians(sharp)) if sharp else None; o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name)); s.spec.append(dict(o=o, part=part, mat=name)); return o
    def swap(s, which):
        for t, o, sh, tgt in s.sh.values(): t.links.new(sh[which].outputs[0], o.inputs[0]); t.nodes.active = tgt
    def pack(s, objs, margin):
        keep = [(o, list(o.data.materials)) for o in objs]      # Blender stretches islands to the shape of the picture in their material: pack without materials
        for o, ms in keep:
            for i in range(len(ms)): o.data.materials[i] = None
        deselect(); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE', merge_overlap=False); bpy.ops.object.mode_set(mode='OBJECT')
        for o, ms in keep:
            for i, m in enumerate(ms): o.data.materials[i] = m
    def finish(s, spp=6, margin=.004, view=None, export=True, preview=True, check=True, zero=(), **pv):
        tt = sorted(((tris(l['o']), l['o'].name) for l in s.low + s.spec), reverse=True); log('model', len(s.low), 'pieces', sum(t for t, _ in tt), 'tris; most:', ' '.join(f'{b}:{a}' for a, b in tt[:14])); hl = [l for l in s.low if l['high']]; sm = [l for l in s.low if l.get('same')]; pl = [l for l in s.low if not l['high'] and not l.get('same')]; g = {}
        for l in pl: g.setdefault((l['part'], l['final']), []).append(l['o'])
        for l in hl: l['high'] = [join([h for h in l['high']])]      # Blender bakes the whole picture once per source object
        B = [dict(o=join(v), part=p, final=f, high=None) for (p, f), v in g.items()] + hl; s.pack([b['o'] for b in B], margin)
        for l in sm: a = np.empty(len(l['same'].data.loops) * 2, 'f'); l['same'].data.uv_layers[0].data.foreach_get('uv', a); l['o'].data.uv_layers[0].data.foreach_set('uv', a)
        log('packed', sum(tris(b['o']) for b in B), 'tris')
        R = s.size * s.ss; sc = s.sc; gpu(sc, spp, 0); sc.render.bake.margin = 0; sc.render.bake.use_clear = False; im = {}
        dummy = bpy.data.materials.new('dummy'); dummy.use_nodes = True; dt = dummy.node_tree.nodes.new('ShaderNodeTexImage'); dummy.node_tree.nodes.active = dt
        for b in B:
            if b['high']: b['o'].visible_shadow = False
        for l in s.spec:
            if l['mat'].startswith('print'): l['o'].hide_render = True      # a print floats just above its face: it must not darken what is under it
        for ps, bg in (('base', (.5, .5, .5, 0)), ('orm', (1, .6, 0, 0)), ('nrm', (.5, .5, 1, 0))):
            i = im[ps] = bpy.data.images.new(f'{s.name}_{ps}', R, R, alpha=True, float_buffer=True, is_data=True); i.generated_color = bg; dt.image = i; s.swap(ps)
            for v in s.sh.values(): v[3].image = i
            for b in B:
                deselect(); o = b['o']; o.select_set(True); bpy.context.view_layer.objects.active = o; kw = {}
                if b['high'] and ps in b['hp']:
                    if not len(o.data.materials): o.data.materials.append(dummy)
                    [h.select_set(True) for h in b['high']]; kw = dict(use_selected_to_active=True, cage_extrusion=b['cage'], max_ray_distance=b['dist'] or b['cage'] * 2.5)
                bpy.ops.object.bake(type='NORMAL' if ps == 'nrm' else 'EMIT', use_clear=False, margin=0, **kw)
            log('baked', ps)
        tex = {}; hit = None
        for ps, i in im.items():
            a = np.empty(R * R * 4, 'f'); i.pixels.foreach_get(a); a = a.reshape(R, R, 4); w = a[..., 3:].copy()
            if hit is None: hit = a[..., :3].sum(2, keepdims=True) > 1e-6; ms = ((w > 0) & ~hit).sum() / max((w > 0).sum(), 1); ms > .0005 and log(f'rays that missed the high mesh: {ms:.2%} (filled from their neighbours)')      # a miss is baked as pure black
            w = w * hit
            if ps == 'nrm': w = w * (a[..., 2:3] > .56)      # normals that look into the surface (rays that slipped past a rim) would shade black: take the neighbours' instead
            a = (a * w).reshape(s.size, s.ss, s.size, s.ss, 4).sum((1, 3)); w = w.reshape(s.size, s.ss, s.size, s.ss).sum((1, 3))[..., None]; a = a / np.maximum(w, 1e-6); k = w > .01
            def fill(a, k):      # push-pull: empty texels take the colour of their nearest baked neighbours, so mips stay clean
                if k.all() or a.shape[0] == 1: return a
                h = a.shape[0] // 2; w = k.reshape(h, 2, h, 2).sum((1, 3)).astype('f'); q = (a * k).reshape(h, 2, h, 2, -1).sum((1, 3)) / np.maximum(w, 1)[..., None]; q = fill(q, (w > 0)[..., None]); return np.where(k, a, q.repeat(2, 0).repeat(2, 1))
            for _ in range(3):
                sa = sum(np.roll(a * k, d, ax) for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))); sk = sum(np.roll(k * 1., d, ax) for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))); new = ~k & (sk > 0); a = np.where(new, sa / np.maximum(sk, 1), a); k = k | new
            a = fill(a, k)[..., :3]
            if ps == 'base': a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
            if ps == 'nrm': v = a * 2 - 1; v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6); a = v * .5 + .5
            o = bpy.data.images.new(f'{s.name}_{ps}_t', s.size, s.size, alpha=False, is_data=True); o.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones(a.shape[:2])]).astype('f').ravel()); p = f'{BUILD}/tex/{s.name}_{ps}.png'; os.makedirs(os.path.dirname(p), exist_ok=True)
            o.filepath_raw = p; o.file_format = 'PNG'; o.save(); q = bpy.data.images.load(p); q.name = f'{s.name}_{ps}'; q.colorspace_settings.name = 'sRGB' if ps == 'base' else 'Non-Color'; tex[ps] = q; bpy.data.images.remove(i); bpy.data.images.remove(o); q.name = f'{s.name}_{ps}'
        for l in s.spec: l['o'].hide_render = False
        for l in s.low:
            if l['high']: [bpy.data.objects.remove(h) for h in l['high'] if h.name in bpy.data.objects]; l['o'].visible_shadow = True
        s.assemble(B + sm, tex)
        for z in zero: s.em[z].location = (0, 0, 0)
        if s.keys: s.keys(s)
        if export: s.export()
        if check or preview: show(s.name, view=view, render=preview, **pv)
    def final(s, name, tex):
        m = bpy.data.materials.new(name); m.name = name; m.use_nodes = True; t = m.node_tree; n = N(t); b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
        def im(i): x = n.new('ShaderNodeTexImage', image=i); return S(n, x.outputs[0])
        n.put(b.inputs['Base Color'], im(tex['base'])); c = n.new('ShaderNodeSeparateColor'); n.put(c.inputs[0], im(tex['orm'])); t.links.new(c.outputs[1], b.inputs['Roughness']); t.links.new(c.outputs[2], b.inputs['Metallic'])
        nm = n.new('ShaderNodeNormalMap'); n.put(nm.inputs['Color'], im(tex['nrm'])); t.links.new(nm.outputs[0], b.inputs['Normal'])
        g = bpy.data.node_groups.get('glTF Material Output')
        if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        x = n.new('ShaderNodeGroup', node_tree=g); t.links.new(c.outputs[0], x.inputs[0]); return m
    def assemble(s, B, tex):
        for m in list(bpy.data.materials):
            if m.name in (s.name, 'tint'): m.name = 'zz_' + m.name
        fm = {}; em = {}
        for o in bpy.data.objects: o.name = 'zz_' + o.name
        for nm, p in s.parts.items(): e = em[nm] = link(bpy.data.objects.new(nm, None)); e.name = nm; assert e.name == nm, nm; e.location = p['p']
        bpy.context.view_layer.update()
        for nm, p in s.parts.items():
            if p['up']: e = em[nm]; w = e.matrix_world.copy(); e.parent = em[p['up']]; e.matrix_parent_inverse = Matrix(); e.matrix_world = w; bpy.context.view_layer.update()
        g = {}
        for b in B:
            f = b['final'] or s.name
            if f not in fm: fm[f] = s.final(f, tex)
            b['o'].data.materials.clear(); b['o'].data.materials.append(fm[f]); g.setdefault((b['part'], '_mesh' if f == s.name else '_' + f), []).append(b['o'])
        for l in s.spec: g.setdefault((l['part'], '_' + l['mat']), []).append(l['o'])
        s.nodes = []
        for (pt, sf), v in g.items():
            o = join(v); p = s.parts[pt]['p']; o.data.transform(Matrix.Translation(-p)); o.name = pt + sf; o.data.name = pt + sf; o.parent = em[pt]; o.matrix_parent_inverse = Matrix(); o.location = (0, 0, 0)
            for a in ('P0', 'P1', 'rnd'):
                if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
            for u in o.data.uv_layers: u.name = 'UVMap'
            s.nodes.append(o)
        s.em = em
    def export(s, name=None):
        deselect(); [o.select_set(True) for o in list(s.em.values()) + s.nodes]; os.makedirs(RAW, exist_ok=True); p = f'{RAW}/{name or s.name}.glb'
        bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_morph=True, export_skins=False, export_image_format='AUTO', export_tangents=False, export_cameras=False, export_lights=False, export_extras=False)
        log('wrote', p, f'{os.path.getsize(p) / 1e6:.1f} MB')

# ───────────────────────────────────────────────────────── check + preview: the exported GLB beside the scan
def _pmat(m, f):
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = N(t); o = n.new('ShaderNodeOutputMaterial'); t.links.new(f(n), o.inputs[0]); return m
def _prin(n, color=None, rough=.5, metal=0, **k):
    b = n.new('ShaderNodeBsdfPrincipled'); n.put(b.inputs['Base Color'], col(color) if color is not None else None); n.put(b.inputs['Roughness'], rough); n.put(b.inputs['Metallic'], metal)
    for a, v in k.items(): n.put(b.inputs[a.replace('_', ' ')], v)
    return b.outputs[0]
def _glass(n):
    tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.965, .98, .975, 1); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; f = n.new('ShaderNodeLayerWeight'); m = n.new('ShaderNodeMixShader')
    n.put(m.inputs[0], S(n, f.outputs[1]) ** 5. * .9 + .045); n.t.links.new(tr.outputs[0], m.inputs[1]); n.t.links.new(g.outputs[0], m.inputs[2]); return m.outputs[0]
def _card(n, dark):
    im = bpy.data.images.load(f'{BUILD}/tmp/card_{"dark" if dark else "light"}.png', check_existing=True); x = n.new('ShaderNodeTexImage', image=im); u = n.new('ShaderNodeUVMap'); n.t.links.new(u.outputs[0], x.inputs[0])
    return _prin(n, S(n, x.outputs[0]), .08 if dark else .8, Emission_Color=S(n, x.outputs[0]), Emission_Strength=.8 if dark else 0.)
def stage(size, floor=True):
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = N(t); e = n.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{BUILD}/hdri/lythwood_room.hdr'); mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, radians(200)); tc = n.new('ShaderNodeTexCoord')
    t.links.new(tc.outputs['Generated'], mp.inputs['Vector']); t.links.new(mp.outputs[0], e.inputs[0]); b = n.new('ShaderNodeBackground'); b.inputs[1].default_value = .85; hs = n.hsv(S(n, e.outputs[0]), .5, .35, 1.); n.put(b.inputs[0], n.mix(1., hs, (.93, .98, 1.12, 1), 'MULTIPLY')); o = n.new('ShaderNodeOutputWorld'); t.links.new(b.outputs[0], o.inputs[0])
    L = bpy.data.lights.new('win', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = size * .9, size * 1.2; L.energy = 21 * (size * 1.5) ** 2; L.color = (1, .985, .96); l = link(bpy.data.objects.new('win', L)); l.location = (-size * 1.2, -size * .75, size * 1.35); l.rotation_euler = (Vector((0, 0, size * .15)) - l.location).to_track_quat('-Z', 'Y').to_euler()
    if floor:
        f = box(size * 9, size * 4.4, .4, .03, c=(0, size * .3, -.2)); tag(f); f.data.materials.append(_pmat(bpy.data.materials.new('oak'), lambda n: _prin(n, n.pht('oak_veneer_01', 'diff', .16, rot=(0, 0, pi / 2)), n.pht('oak_veneer_01', 'rough', .16, rot=(0, 0, pi / 2)) * .7 + .1)))
        g = plane(size * 12, size * 8, c=(0, size * 2.4, size * 3)); g.data.materials.append(_pmat(bpy.data.materials.new('wall'), lambda n: _prin(n, '#b9b2a6', .9)))
    sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .3; return l
def show(name, view=None, render=True, duck=True, files=None, close=None, res=(900, 700), spp=40, tint='#c8202a', pose=None, glow='#fff0c8', extra=True, zoom=1., duckat=None, close2=None, back=(158, 14), dim=1.):
    """re-import what was written; print names, pivots, size, checks; render it on oak next to the Poly Haven duck"""
    bpy.ops.wm.read_factory_settings(use_empty=True); objs = []; x0 = 0; TAGS.clear()
    for f in (files or [name]):
        bpy.ops.import_scene.gltf(filepath=f'{RAW}/{f}.glb'); new = [o for o in bpy.context.selected_objects]
        if files and objs: bb = bounds([o for o in new if o.type == 'MESH']); mv = x0 - bb[0].x + .25; [setattr(o, 'location', o.location + Vector((mv, 0, 0))) for o in new if not o.parent]; bpy.context.view_layer.update()
        objs += new; x0 = bounds([o for o in objs if o.type == 'MESH'])[1].x
    bpy.context.view_layer.update(); ms = [o for o in objs if o.type == 'MESH']; lo, hi = bounds(ms); log(f'CHECK {name}: size {hi.x - lo.x:.2f} × {hi.y - lo.y:.2f} × {hi.z - lo.z:.2f}, z0 {lo.z:.3f}, centre {(lo.x + hi.x) / 2:.2f} {(lo.y + hi.y) / 2:.2f}, {sum(tris(o) for o in ms)} tris')
    for o in objs:
        w = o.matrix_world.translation; s = f'  {(o.parent.name + "/") if o.parent else ""}{o.name}  @({w.x:.2f} {w.y:.2f} {w.z:.2f})'
        if o.type == 'MESH':
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bd = sum(e.is_boundary for e in b.edges); vol = b.calc_volume(signed=True); b.free(); m = o.data.materials[0]; s += f'  {tris(o)} tris  mat {m.name}  tex {sum(1 for n in m.node_tree.nodes if n.type == "TEX_IMAGE")}  vol {vol:.3f}  open edges {bd}' + (f'  keys {[q.name for q in o.data.shape_keys.key_blocks]}' if o.data.shape_keys else '')
        print(s, flush=True)
    if not render: return
    for m in bpy.data.materials:
        r = m.name.split('_')[0]
        if r == 'glass': _pmat(m, _glass)
        elif r == 'screen': _pmat(m, lambda n: _card(n, True))
        elif r == 'print': _pmat(m, lambda n: _card(n, False))
        elif r == 'glow': _pmat(m, lambda n: _prin(n, glow, .3, Emission_Color=col(glow), Emission_Strength=3.))
        elif r == 'tint':
            t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); n = N(t); s = b.inputs['Base Color']; q = S(n, s.links[0].from_socket); n.put(s, n.mix(1., q, tint, 'MULTIPLY'))
    if pose: pose({o.name: o for o in objs}); bpy.context.view_layer.update(); lo, hi = bounds(ms)
    S0 = max(hi.x - lo.x, hi.z - lo.z, (hi.y - lo.y) * .8)
    if duck:
        bpy.ops.import_scene.gltf(filepath=f'{BUILD}/phm/rubber_duck_toy/rubber_duck_toy.gltf'); d = [o for o in bpy.context.selected_objects if o.type == 'MESH']; bpy.context.view_layer.update(); a, b = bounds(d); k = 1.15 / (b.z - a.z); r = d[0]; p = r.parent or r
        root = link(bpy.data.objects.new('duck', None)); [setattr(o, 'parent', root) for o in bpy.context.selected_objects if o.parent is None]; root.scale = (k,) * 3; root.rotation_euler = (0, 0, radians(-35)); bpy.context.view_layer.update(); a, b = bounds(d); dx = duckat or (hi.x + .28 + (b.x - a.x) / 2, (lo.y + hi.y) / 2 * .5 + .05); root.location = (dx[0] - (a.x + b.x) / 2, dx[1], -a.z); bpy.context.view_layer.update(); a, b = bounds(d); full = (Vector(map(min, lo, a)), Vector(map(max, hi, b)))
    else: full = (lo, hi)
    win = stage(max(2.6, S0 * 1.25)); win.data.energy *= dim; sc = bpy.context.scene; gpu(sc, spp, .02, True); sc.cycles.transparent_max_bounces = 16; c = bpy.data.cameras.new('c'); c.lens = 85; cam = link(bpy.data.objects.new('c', c)); sc.camera = cam
    def shot(path, box_, az, el, w, h, zm=1.):
        ce = (box_[0] + box_[1]) / 2; q = Euler((radians(90 - el), 0, radians(az))).to_quaternion(); f = q @ Vector((0, 0, -1)); r = q @ Vector((1, 0, 0)); u = q @ Vector((0, 1, 0)); need = 0; tx = 18 / 85; ty = tx * h / w
        for i in range(8): p = Vector((box_[i & 1].x, box_[i >> 1 & 1].y, box_[i >> 2].z)) - ce; need = max(need, abs(p.dot(r)) / tx - p.dot(f), abs(p.dot(u)) / ty - p.dot(f))
        cam.location = ce - f * need * 1.08 / zm; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q; c.clip_end = 500; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    v = view or (-22, 11); os.makedirs(PREV, exist_ok=True); shot(f'{PREV}/{name}.jpg', full, v[0], v[1], *res, zoom); log('preview')
    if extra:
        sc.cycles.samples = 24; cl = close or ((lo + hi) / 2 + Vector((0, 0, (hi.z - lo.z) * .2)), S0 * .22)
        def cube(cn, r): cn = Vector(cn); return (cn - Vector((r,) * 3), cn + Vector((r,) * 3))
        T = [((lo, hi), back[0], back[1]), ((lo, hi), 20, 48), (cube(*cl), -8, 12)] + ([(cube(*close2), 12, 18)] if close2 else []); fs = []
        w = sc.objects.get('wall')
        for i, (b, az, el) in enumerate(T): p = f'{BUILD}/tmp/{name}_{i}.jpg'; [setattr(o, 'hide_render', i == 0) for o in sc.objects if o.name.startswith('plane')]; shot(p, b, az, el, 460, 460); fs.append(p)
        a = [np.empty(460 * 460 * 4, 'f') for _ in fs]
        for f, q in zip(fs, a): bpy.data.images.load(f).pixels.foreach_get(q)
        z = np.concatenate([q.reshape(460, 460, 4) for q in a], 1); o = bpy.data.images.new('t', 460 * len(fs), 460); o.pixels.foreach_set(z.ravel()); o.filepath_raw = f'{PREV}/{name}_b.jpg'; o.file_format = 'JPEG'; o.save(); log('tiles')
def bounds(ms):
    p = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]; return Vector(min(q[i] for q in p) for i in range(3)), Vector(max(q[i] for q in p) for i in range(3))
