import bpy, sys, math
ARGS = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(a.split('=', 1) for a in ARGS)
bpy.ops.wm.open_mainfile(filepath=OPT['load'])
sc = bpy.context.scene; sc.cycles.device = 'CPU'; sc.cycles.samples = 4; sc.cycles.use_denoising = True
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
if OPT.get('hidedeck') == '1':
    for o in bpy.data.objects:
        if o.name.startswith(('expressway', 'pier', 'deck_ramp', 'ramp_parapet', 'pink_', 'st_', 'wire', 'FILL')): o.hide_render = True
cx, cy, S, R = float(OPT['cx']), float(OPT['cy']), float(OPT['S']), int(OPT['res'])
cam = bpy.data.objects.new('TopCam', bpy.data.cameras.new('TopCam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = S; cam.data.clip_end = 2000
cam.location = (cx, cy, 500); cam.rotation_euler = (0, 0, 0)
sc.render.resolution_x = sc.render.resolution_y = R; sc.view_settings.exposure = 0
sc.render.filepath = OPT['out']; bpy.ops.render.render(write_still=True)
