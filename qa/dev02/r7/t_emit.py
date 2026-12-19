import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.device='CPU'
bpy.ops.mesh.primitive_plane_add(size=2); o=bpy.context.object
m=bpy.data.materials.new('EMIT_t'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.8,0.8,0.8,1)
lp=nt.nodes.new('ShaderNodeLightPath'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=5.0
nt.links.new(lp.outputs['Is Camera Ray'],mu.inputs[0]); nt.links.new(mu.outputs[0],b.inputs['Emission Strength'])
b.inputs['Emission Color'].default_value=(1,0.8,0.5,1)
o.data.materials.append(m)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
img=bpy.data.images.new('x',16,16,float_buffer=True); tn=nt.nodes.new('ShaderNodeTexImage'); tn.image=img; nt.nodes.active=tn
o.select_set(True); bpy.context.view_layer.objects.active=o
for typ in ('EMIT',):
    bpy.ops.object.bake(type=typ, margin=2)
    a=np.array(img.pixels[:]).reshape(-1,4); print('BAKE',typ,a[:,:3].max(0), a[100,:3])
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT','INDIRECT','COLOR'})
a=np.array(img.pixels[:]).reshape(-1,4); print('BAKE DIFF',a[100,:3])
