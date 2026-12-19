import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1])
for o in bpy.data.objects:
    if o.name.startswith(('os_shutter','os_interior')):
        xs=[ (o.matrix_world@v.co) for v in o.data.vertices]
        y0=min(v.y for v in xs); 
        if -114<y0<-104: print(o.name.split('.')[0], 'x %.3f..%.3f y %.2f..%.2f z %.2f..%.2f'%(min(v.x for v in xs),max(v.x for v in xs),y0,max(v.y for v in xs),min(v.z for v in xs),max(v.z for v in xs)))
