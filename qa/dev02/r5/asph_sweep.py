import bpy, sys, math
from mathutils import Vector
import numpy as np
bpy.ops.wm.open_mainfile(filepath='/home/claude/pim-3d/qa/dev02/r5/v9.blend')
sc = bpy.context.scene; sc.cycles.device = 'CPU'; sc.cycles.samples = 8
sc.render.resolution_x = 480; sc.render.resolution_y = 360
cam = sc.camera; cam.data.angle = math.radians(90)
pos, look = Vector((-4.2, -65.0, 2.4)), Vector((-7.0, -85.0, 3.4))
cam.location = pos; cam.rotation_euler = (look - pos).to_track_quat('-Z', 'Y').to_euler()
m = bpy.data.materials['asphalt_v9']
ramps = [n for n in m.node_tree.nodes if n.type == 'VALTORGB']
fine = [r for r in ramps if r.color_ramp.elements[0].color[0] < 0.2][0]
for b in [float(x) for x in sys.argv[-1].split(',')]:
    fine.color_ramp.elements[0].color = (b * 0.82,) * 3 + (1,); fine.color_ramp.elements[1].color = (b * 1.18,) * 3 + (1,)
    sc.render.filepath = f'/tmp/asph_{b}.png'; bpy.ops.render.render(write_still=True)
    from PIL import Image
    l = np.asarray(Image.open(sc.render.filepath).convert('RGB')).astype(float)
    print('ASPH', b, [l[y0:y1, x0:x1].mean().round() for (x0, y0, x1, y1) in [(150,300,200,340),(200,260,240,280),(250,330,300,350)]], flush=True)
