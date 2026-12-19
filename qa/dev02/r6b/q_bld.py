import bpy,sys
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=A[0]); X,Y=float(A[1]),float(A[2])
for o in bpy.data.objects:
    if not o.name.startswith('bld11') or o.type!='MESH': continue
    me=o.data
    for p in me.polygons:
        c=p.center
        if abs(c.x-X)<6 and abs(c.y-Y)<6 and abs(p.normal.z)<0.1:
            vs=[me.vertices[i].co for i in p.vertices]
            print(o.name,p.index,'n %.3f %.3f'%(p.normal.x,p.normal.y),'d %.4f'%p.normal.dot(vs[0]),'pts',[(round(v.x,3),round(v.y,3)) for v in vs if v.z<1])
