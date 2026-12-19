# dev02 r5: เรนเดอร์กล้องชุดเดียวกันจากสคริปต์ฉากใดก็ได้ (v9/v10) เพื่อเทียบภาพ
# ใช้:  python3 rcam.py -- build=<script> blend=<save.blend>          (สร้างฉากแล้วบันทึก .blend)
#       python3 rcam.py -- load=<x.blend> out=<dir> cams=a,b res=480 samples=8
import bpy, sys, os, math, time
from mathutils import Vector
ARGS = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(a.split('=', 1) for a in ARGS if '=' in a)
CAMS = {   # name: (pos, look, hfov, aspect)  — ตรงกับกล้องของ tester02/03
 'sv_uturn': ((-2.5, 25.5, 2.5), (17.5, 27.5, 2.2), 90, '4:3'),
 'sv_uturn_fit': ((-7.0, 15.0, 2.5), (12.0, 22.0, 2.3), 90, '4:3'),
 'police_v': ((2.0, 24.0, 1.8), (6.3, 34.4, 2.0), 90, '4:3'),
 'nose_far': ((1.0, 16.5, 1.6), (8.0, 9.0, 0.5), 90, '4:3'),
 'sv150_sign': ((-3.0, -150.0, 2.4), (-10.0, -161.0, 3.0), 60, '4:3'),
 'tp_line': ((30.0, 8.0, 3.0), (36.0, 3.0, 0.0), 90, '4:3'),
 'sv_65': ((-4.2, -65.0, 2.4), (-7.0, -85.0, 3.4), 90, '4:3'),
 'sv_65r': ((-4.2, -65.0, 2.4), (15.4, -68.5, 2.8), 90, '4:3'),
 'sv_150': ((-3.0, -150.0, 2.4), (-2.0, -170.0, 2.3), 90, '4:3'),
 'sv_tyreplus': ((28.7, 1.3, 2.5), (47.2, 8.8, 4.0), 90, '4:3'),
 'sv_forward': ((-4.2, -4.0, 2.4), (-9.38, 15.32, 2.4), 90, '4:3'),
 'sv_left': ((-4.2, -4.0, 2.4), (-23.52, 1.18, 2.6), 90, '4:3'),
 'sv_back': ((-4.2, -4.0, 2.4), (-17.06, -19.32, 3.4), 90, '4:3'),
 'tp_close': ((36.0, 4.0, 5.0), (60.0, 9.0, 5.5), 90, '4:3'),
 'police_close': ((-1.0, 14.0, 2.0), (6.0, 22.0, 1.8), 90, '4:3'),
 'uturn_nose': ((0.5, 16.0, 3.2), (9.2, 22.0, 0.2), 90, '4:3'),
 'pier_ring': ((3.0, 17.5, 1.5), (7.6, 20.7, 0.1), 90, '4:3'),
 'uturn_top': ((9.2, 6.0, 16.0), (9.2, 22.0, 0.0), 90, '4:3'),
 'uturn_from_far': ((20.5, 34.0, 2.2), (6.0, 14.0, 0.6), 90, '4:3'),
 'r_y180': ((20.0, 180.0, 2.4), (40.0, 192.0, 3.0), 90, '4:3'),
 'r_y220': ((20.0, 220.0, 2.4), (40.0, 232.0, 3.0), 90, '4:3'),
 'r_air': ((20.0, 60.0, 30.0), (24.0, 300.0, 0.0), 90, '4:3'),
 'l_air': ((-10.0, 0.0, 30.0), (-14.0, 200.0, 0.0), 90, '4:3'),
 'jump_air150': ((-3.0, -150.0, 25.0), (-3.0, -60.0, 8.0), 104.6, '16:9'),
 'pov_112L': ((-2.4, -112.0, 1.45), (-12.0, -98.0, 2.0), 104.6, '16:9'),
 'pov_124': ((-2.4, -124.0, 1.45), (-2.0, -60.0, 1.6), 104.6, '16:9'),
 'pov_stop': ((1.5, -2.0, 1.45), (4.0, 30.0, 1.2), 104.6, '16:9'),          # มุมผู้ขับตอนจอดที่เส้นหยุด (เกม fov 72 แนวตั้ง)
 'pov_m40': ((-2.4, -40.0, 1.45), (0.0, 20.0, 1.2), 104.6, '16:9'),
 'chase': ((4.7, -5.0, 3.4), (2.8, 5.0, 0.7), 104.6, '16:9'),              # กล้องคลิป A/B (stopPos + (3.2,-4,3.4) มอง chaseMid)
 'clipC': ((19.0, 10.0, 3.2), (8.0, 22.0, 0.8), 104.6, '16:9'),           # กล้องคลิป C (chasePin)
 'top_shadow': ((6.0, 10.0, 60.0), (6.0, 10.1, 0.0), 90, '4:3'),          # มุมบนดูขอบเงา
}
for spec in OPT.get('extra', '').split(';'):      # extra=name:px,py,pz,lx,ly,lz,fov
    if spec.strip():
        n, v = spec.split(':'); v = [float(t) for t in v.split(',')]
        CAMS[n] = (tuple(v[0:3]), tuple(v[3:6]), v[6] if len(v) > 6 else 90, '4:3')
if 'build' in OPT:
    B = OPT['build']
    sys.argv = [sys.argv[0], '--', 'shots=none', 'save=0', 'env=/home/claude/render/env', 'osm=/mnt/user-data/outputs/pim3d_render/osm_v11.json'] + [a for a in ARGS if a.startswith('b_')]
    sys.argv = [a.replace('b_', '', 1) if a.startswith('b_') else a for a in sys.argv]
    g = {'__name__': '__main__', '__file__': B}
    exec(compile(open(B, encoding='utf-8').read(), B, 'exec'), g)
    if 'blend' in OPT:
        bpy.ops.wm.save_as_mainfile(filepath=OPT['blend'])
        print('SAVED', OPT['blend'])
if 'load' in OPT:
    bpy.ops.wm.open_mainfile(filepath=OPT['load'])
if 'out' in OPT:
    sc = bpy.context.scene
    try:
        sc.cycles.device = 'CPU'
    except Exception: pass
    sc.cycles.samples = int(OPT.get('samples', 8)); sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(OPT.get('threads', 2))
    cam = sc.camera or bpy.data.objects.get('Cam')
    if cam is None:
        cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens_unit = 'FOV'; cam.data.clip_end = 1500; cam.data.sensor_fit = 'HORIZONTAL'
    os.makedirs(OPT['out'], exist_ok=True)
    R = int(OPT.get('res', 480))
    for n in OPT['cams'].split(','):
        pos, look, fov, asp = CAMS[n]
        sc.render.resolution_x = R; sc.render.resolution_y = int(R * (3 / 4 if asp == '4:3' else 9 / 16))
        cam.data.angle = math.radians(fov)
        cam.location = pos; d = Vector(look) - Vector(pos); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.view_settings.exposure = float(OPT.get('ev', 0.0))
        sc.render.filepath = os.path.join(OPT['out'], n + '.png')
        t = time.time(); bpy.ops.render.render(write_still=True); print('SHOT', n, '%.1fs' % (time.time() - t), flush=True)
