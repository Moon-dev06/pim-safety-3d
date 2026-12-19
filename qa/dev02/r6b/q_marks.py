import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1])
o=bpy.data.objects['markings_white']; mw=o.matrix_world
for p in o.data.polygons:
    c=mw@p.center
    if -7.5<c.x<-6.8 and 150<c.y<210 or (abs(c.x+7.15)<0.2 and abs(c.y-180)<30):
        vs=[mw@o.data.vertices[i].co for i in p.vertices]
        print('x %.2f..%.2f y %.2f..%.2f z %.4f'%(min(v.x for v in vs),max(v.x for v in vs),min(v.y for v in vs),max(v.y for v in vs),vs[0].z))
