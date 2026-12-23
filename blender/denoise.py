"""OIDN over EXRs with Blender's compositor (copied from CoinPier/blender/denoise.py): ./blender.sh -P denoise.py -- in=a.exr,b.exr   -> a_dn.exr"""
import bpy, sys, os
A = dict(s.split('=', 1) for s in sys.argv[sys.argv.index('--') + 1:] if '=' in s)
for p in A['in'].split(','):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    im = bpy.data.images.load(os.path.abspath(p)); im.colorspace_settings.name = 'Non-Color'; W, H = im.size
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.view_settings.view_transform = 'Raw'; sc.render.use_compositing = True; sc.render.use_sequencer = False
    if hasattr(sc, 'compositing_node_group'):
        nt = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = nt; nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); out = nt.nodes.new('NodeGroupOutput')
    else:
        sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); out = nt.nodes.new('CompositorNodeComposite')
    i = nt.nodes.new('CompositorNodeImage'); i.image = im; d = nt.nodes.new('CompositorNodeDenoise')
    try: d.use_hdr = True
    except Exception: pass
    nt.links.new(i.outputs['Image'], d.inputs['Image']); nt.links.new(d.outputs['Image'], out.inputs[0])
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.render.threads_mode = 'AUTO'
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for dv in pr.devices: dv.use = dv.type == 'METAL'
    sc.cycles.device = 'GPU'
    try: sc.render.compositor_device = 'GPU'
    except Exception: pass
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = os.path.abspath(p)[:-4] + '_dn.exr'; bpy.ops.render.render(write_still=True); print('denoised', p, flush=True)
