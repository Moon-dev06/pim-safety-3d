import bpy, sys, bmesh
from collections import Counter
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
bad = Counter(); area = Counter()
for o in bpy.data.objects:
    if o.type != 'MESH' or o.parent is not None: continue
    me = o.data
    if len(me.polygons) != 6 and len(me.polygons) != 5: continue
    bm = bmesh.new(); bm.from_mesh(me)
    # สำหรับกล่อง: ใช้ทิศ normal เทียบกับจุดศูนย์กลาง
    c = sum((v.co for v in bm.verts), bm.verts[0].co * 0) / len(bm.verts)
    s = sum((f.calc_center_median() - c).dot(f.normal) * f.calc_area() for f in bm.faces)
    if s < 0:
        bad[o.name.split('.')[0]] += 1; area[o.name.split('.')[0]] += sum(f.calc_area() for f in bm.faces)
    bm.free()
for k, v in bad.most_common(): print('INV', k, v, round(area[k]))
