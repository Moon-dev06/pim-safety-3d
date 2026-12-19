import bpy, math, time, sys, os
from mathutils import Vector, Euler
import os
P=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else r'C:\Users\dusad\Downloads\pim3d_render'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX'; prefs.refresh_devices()
    for d in prefs.devices: d.use = d.type=='OPTIX'
    sc.cycles.device='GPU'
except Exception as e: print('GPU fail',e)
sc.cycles.samples=int(os.environ.get('SAMPLES','48')); sc.cycles.use_denoising=True
sc.render.resolution_x=1280; sc.render.resolution_y=720; sc.render.film_transparent=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
# world HDRI
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear()
env=nt.nodes.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(P+'/sky_2k.hdr')
bg=nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value=1.0
out=nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(env.outputs[0],bg.inputs[0]); nt.links.new(bg.outputs[0],out.inputs[0])
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun)
sun.data.energy=4.0; sun.data.angle=math.radians(1.5); sun.rotation_euler=Euler((math.radians(50),0,math.radians(-140)))
def pbrmat(name,kind,scale=(1,1),tint=(1,1,1,1)):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale[0],scale[1],1); l.new(tc.outputs['UV'],mp.inputs[0])
    d=n.new('ShaderNodeTexImage'); d.image=bpy.data.images.load(f'{P}/tex/{kind}_diff.webp'); l.new(mp.outputs[0],d.inputs[0])
    mix=n.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1; l.new(d.outputs[0],mix.inputs[6]); mix.inputs[7].default_value=tint; l.new(mix.outputs[2],b.inputs['Base Color'])
    r=n.new('ShaderNodeTexImage'); r.image=bpy.data.images.load(f'{P}/tex/{kind}_rough.webp'); r.image.colorspace_settings.name='Non-Color'; l.new(mp.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Roughness'])
    nm=n.new('ShaderNodeTexImage'); nm.image=bpy.data.images.load(f'{P}/tex/{kind}_nor.webp'); nm.image.colorspace_settings.name='Non-Color'; l.new(mp.outputs[0],nm.inputs[0])
    nmap=n.new('ShaderNodeNormalMap'); l.new(nm.outputs[0],nmap.inputs[1]); l.new(nmap.outputs[0],b.inputs['Normal'])
    return m
def flat(name,col,rough=0.5,metal=0.0,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=col; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    return m
def box(name,size,loc,mat,uvscale=1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.scale=size
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cube_project(cube_size=uvscale); bpy.ops.object.mode_set(mode='OBJECT')
    o.data.materials.append(mat); return o
# Blender: -Y forward (we use camera looking +Y). road along +Y
asph=pbrmat('asph','clean_asphalt',(6,60),(0.75,0.75,0.75,1))
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,100,0)); g=bpy.context.object; g.scale=(12,240,1); bpy.ops.object.transform_apply(scale=True); g.data.materials.append(asph)
white=flat('white',(0.85,0.85,0.82,1),0.6)
for x in (-1.75,1.75):
    for k in range(40):
        box('dash',(0.15,3,0.01),(x,2+k*9,0.005),white)
box('edgeL',(0.12,240,0.01),(-5.1,100,0.005),white); 
yellow=flat('yel',(0.9,0.7,0.1,1),0.6); box('edgeR',(0.12,240,0.01),(5.1,100,0.005),yellow)
pave=pbrmat('pave','concrete_pavement',(1,1)); conc=pbrmat('conc','concrete_wall_008',(1,1)); plaster=pbrmat('plaster','painted_plaster_wall',(1,1),(0.95,0.92,0.85,1))
box('swL',(4,240,0.18),(-7.3,100,0.09),pave,2); box('curbL',(0.25,240,0.2),(-5.35,100,0.1),conc)
box('median',(1.2,240,0.25),(6.0,100,0.12),conc)
# elevated expressway over right side
box('deck',(16,240,1.2),(9,100,10.5),conc,4)
for k in range(8):
    box('pil',(1.6,1.6,10),(9,8+k*30,5),conc,2); box('cap',(9,2,1.4),(9,8+k*30,9.4),conc,2)
# shophouses left
import random; random.seed(3)
for k in range(20):
    h=random.choice([9,11,13]); c=random.choice([(0.95,0.9,0.8,1),(0.85,0.88,0.9,1),(0.95,0.85,0.75,1),(0.8,0.85,0.8,1)])
    m=pbrmat(f'sh{k}','painted_plaster_wall',(1,1),c)
    box(f'shop{k}',(8,4.2,h),(-13.5,4+k*4.4,h/2),m,3)
    box(f'aw{k}',(1.6,4.0,0.12),(-8.9,4+k*4.4,3.2),flat(f'awm{k}',random.choice([(0.8,0.2,0.15,1),(0.15,0.35,0.7,1),(0.9,0.75,0.2,1)]),0.6))
    box(f'shut{k}',(0.05,3.6,2.8),(-9.45,4+k*4.4,1.4),pbrmat(f'ir{k}','corrugated_iron_02',(1,1)),1)
    for fl in range(1,int(h/3.3)):
        box(f'win{k}_{fl}',(0.05,2.6,1.4),(-9.48,4+k*4.4,fl*3.3+1.6),flat(f'gl{k}{fl}',(0.15,0.2,0.25,1),0.08,0.0))
def imp(path,loc,rotz,length):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new=[o for o in bpy.data.objects if o not in before]
    roots=[o for o in new if o.parent is None]
    emp=bpy.data.objects.new('grp',None); sc.collection.objects.link(emp)
    for r in roots: r.parent=emp
    bpy.context.view_layer.update()
    mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3)
    for o in new:
        if o.type=='MESH' and not o.hide_render:
            for v in o.bound_box:
                p=o.matrix_world@Vector(v); mn=Vector(map(min,mn,p)); mx=Vector(map(max,mx,p))
    size=mx-mn; k=length/max(size.x,size.y); emp.scale=(k,k,k); bpy.context.view_layer.update()
    c=(mn+mx)/2*k; emp.location=Vector(loc)-Vector((c.x,c.y,mn.z*k)); emp.rotation_euler.z=rotz
    for o in new:
        if 'shadow' in o.name.lower() or (o.active_material and 'shadow' in o.active_material.name.lower()): o.hide_render=True
    return emp,new
cars=[('models/city.glb',(1.75*0+0,18,0),0,4.44),('models/dmax.glb',(-3.5,30,0),0,5.27),('models/hiace.glb',(3.5,42,0),0,4.84)]
for f,loc,rz,L in cars:
    try: imp(P+'/'+f,loc,rz,L)
    except Exception as e: print('ERR',f,e)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.lens_unit='FOV'; cam.data.angle=math.radians(88)
cam.location=(0,-2,1.38); cam.rotation_euler=Euler((math.radians(85),0,0))
t=time.time(); sc.render.filepath=P+'/test_gpu.png'; bpy.ops.render.render(write_still=True); open(P+'/test_gpu_time.txt','w').write('render s %.1f samples %d device %s'%(time.time()-t, sc.cycles.samples, sc.cycles.device)); print('render s',time.time()-t)
