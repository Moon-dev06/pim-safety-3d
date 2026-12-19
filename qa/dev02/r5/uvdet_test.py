# ทดสอบว่า smart_project + pack_islands ให้ UV เหมือนกันทุกบิตหรือไม่ (mesh เดียวกัน คนละ process)
import bpy, bmesh, math, random, hashlib, sys, array
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(1)
bm = bmesh.new()
for i in range(400):
    x, y = random.uniform(-20, 20), random.uniform(0, 40); w, d, h = random.uniform(0.2, 6), random.uniform(0.2, 6), random.uniform(0.1, 9)
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']: v.co = (x + v.co.x * w, y + v.co.y * d, h / 2 + v.co.z * h)
for i in range(30):
    r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=random.uniform(0.5, 2))
    c = (random.uniform(-20, 20), random.uniform(0, 40), random.uniform(0, 3))
    for v in r['verts']: v.co = (v.co.x + c[0], v.co.y + c[1], v.co.z + c[2])
me = bpy.data.meshes.new('t'); bm.to_mesh(me); ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
mode = sys.argv[-1]
def unwrap():
    lm = me.uv_layers.new(name='lm'); me.uv_layers.active = lm
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    kw = dict(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
    if 'spaxis' in mode: kw['rotate_method'] = 'AXIS_ALIGNED'
    bpy.ops.uv.smart_project(**kw)
    if 'old' in mode:
        bpy.ops.uv.pack_islands(rotate=True, margin=0.002)
    if 'aabb' in mode:
        bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', shape_method='AABB', margin=0.002)
    if 'concax' in mode:
        bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', shape_method='CONCAVE', margin=0.002)
    bpy.ops.object.mode_set(mode='OBJECT')
    lm = me.uv_layers['lm']
    a = array.array('f', [0.0]) * (len(me.loops) * 2); lm.data.foreach_get('uv', a)
    return hashlib.sha1(a.tobytes()).hexdigest()[:16]
print('UVHASH', mode, [unwrap()])
