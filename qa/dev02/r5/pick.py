import bpy, sys, math
from mathutils import Vector
from bpy_extras.view3d_utils import region_2d_to_vector_3d
A = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0])
pos = Vector(eval(A[1])); look = Vector(eval(A[2])); fov = math.radians(float(A[3])); W, H = (960, 540) if float(A[3]) > 100 else (960, 720)
d = look - pos; q = d.to_track_quat('-Z', 'Y')
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
f = (W / 2) / math.tan(fov / 2)
for spec in A[4:]:
    px, py = [float(t) for t in spec.split(',')]
    v = q @ Vector(((px - W / 2) / f, -(py - H / 2) / f, -1)).normalized()
    hit, loc, nor, idx, ob, mat = sc.ray_cast(dg, pos, v)
    mname = ob.data.materials[ob.data.polygons[idx].material_index].name if hit and ob.type == 'MESH' and ob.data.materials else None
    print('PICK', spec, ob.name if hit else None, mname, tuple(round(c, 2) for c in loc) if hit else None, tuple(round(c, 2) for c in nor) if hit else None)
