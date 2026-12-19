# probe: วางเสาทดสอบ (สีแดง = พื้นเกาะกลาง X 1.5 สูง 10 ม., สีน้ำเงิน = บนราวสะพาน X 2.7 สูง 9 ม. เหนือพื้นสะพาน) แล้วเรนเดอร์ workbench เทียบภาพจริง
import bpy, sys, math
from mathutils import Vector
A = dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=A['load'])
sc = bpy.context.scene
def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = c; return m
R = mat('pr_red', (1, 0, 0, 1)); B = mat('pr_blue', (0, 0.3, 1, 1)); Y_ = mat('pr_y', (1, 1, 0, 1))
def pole(x, y, z0, h, m, arm):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=h, location=(x, y, z0 + h / 2)); bpy.context.object.data.materials.append(m)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + arm / 2, y, z0 + h)); o = bpy.context.object; o.scale = (abs(arm), 0.15, 0.15); o.data.materials.append(m)
for y in range(-230, 60, 10):
    pole(1.5, y, 0.25, 10.0, R, -1.8)
    pole(2.7, y, 9.45, 9.0, B, 1.8)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-6, y, 0.5)); o = bpy.context.object; o.scale = (0.3, 0.3, 1); o.data.materials.append(Y_)
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.light = 'STUDIO'
cam = sc.camera or bpy.data.objects.get('Cam'); cam.data.lens_unit = 'FOV'; cam.data.sensor_fit = 'HORIZONTAL'
sc.render.resolution_x = 480; sc.render.resolution_y = 360; sc.view_settings.view_transform = 'Standard'
CAMS = {'sv_65': ((-4.2, -65.0, 2.4), (-7.0, -85.0, 3.4)), 'sv_back': ((-4.2, -4.0, 2.4), (-17.06, -19.32, 3.4)), 'sv_150': ((-3.0, -150.0, 2.4), (-2.0, -170.0, 2.3))}
for n, (p, l) in CAMS.items():
    cam.data.angle = math.radians(float(A.get('fov', 90)))
    cam.location = p; cam.rotation_euler = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = A['out'] + '/' + n + '.png'; bpy.ops.render.render(write_still=True)
