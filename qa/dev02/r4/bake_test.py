# เทียบเวลาอบ lightmap ชิ้นช่วงแยก (Y -40..40, แถบ C) ระหว่าง v7 กับ v8 แบบเดียวกับ export_game.py (DIFFUSE direct+indirect+color)
import bpy, bmesh, sys, os, time, math
ARGS = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(a.split('=', 1) for a in ARGS)
BUILD = OPT['build']; RES = int(OPT.get('res', 512)); SPP = int(OPT.get('spp', 16))
sys.argv = [sys.argv[0], '--', 'shots=none', 'save=0', 'env=/home/claude/render/env'] + [a for a in ARGS if a.startswith('bounce=')]
g = {'__name__': '__main__', '__file__': BUILD}
exec(compile(open(BUILD, encoding='utf-8').read(), BUILD, 'exec'), g)
sc = bpy.context.scene
props = set()
for o in bpy.data.objects:
    r = o
    while r.parent: r = r.parent
    if r.type == 'EMPTY' and '.glb' in r.name: props.add(o)
cand = []
for o in bpy.data.objects:
    if o.type != 'MESH' or o in props or o.hide_render or o.name.startswith('SIGN_'): continue
    bb = [o.matrix_world @ __import__('mathutils').Vector(v) for v in o.bound_box]
    cx = sum(v.x for v in bb) / 8; cy = sum(v.y for v in bb) / 8
    if -7.8 < cx < 26.3 and -40 < cy < 40 and max(v.y for v in bb) - min(v.y for v in bb) < 100: cand.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in cand: o.select_set(True)
bpy.context.view_layer.objects.active = cand[0]
bpy.ops.object.convert(target='MESH'); bpy.ops.object.join()
j = bpy.context.view_layer.objects.active
me = j.data; lm = me.uv_layers.new(name='lm'); me.uv_layers.active = lm
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'
img = bpy.data.images.new('lm', RES, RES, float_buffer=True)
for m in j.data.materials:
    if m and m.use_nodes:
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
nl = sum(1 for o in bpy.data.objects if o.type == 'LIGHT')
t = time.time()
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT', 'COLOR'}, use_clear=True, margin=4)
img.filepath_raw = OPT.get("save", "/tmp/lm.png"); img.file_format = "PNG"; img.save_render(filepath=img.filepath_raw, scene=sc)
print("BAKETIME", os.path.basename(BUILD), 'objs', len(cand), 'faces', len(me.polygons), 'lights', nl, f'{time.time() - t:.1f}s')
