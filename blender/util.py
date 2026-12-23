"""Small helpers shared by the scripts (from TaipeiWalk/art/people/blender/util.py)."""
import sys, bpy
def args():
    return dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a) if '--' in sys.argv else {}
def deselect(): bpy.ops.object.select_all(action='DESELECT')
def activate(o):
    deselect(); o.select_set(True); bpy.context.view_layer.objects.active = o
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def gpu(sc, samples=64, adaptive=.02, denoise=False):
    """Cycles on the Metal GPU"""
    sc.render.engine = 'CYCLES'; cy = sc.cycles
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    cy.device = 'GPU'; cy.samples = samples; cy.use_adaptive_sampling = adaptive > 0; cy.adaptive_threshold = max(adaptive, .001)
    cy.use_denoising = denoise; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.caustics_reflective = False; cy.caustics_refractive = False
