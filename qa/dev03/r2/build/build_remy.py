# dev03 r2: แปลง Remy (Mixamo, T-pose, มี skin) -> glb สำหรับเกม
# - ลบผม/ขนตา (สวมหมวกกันน็อกเต็มใบ ผมไม่โผล่ และไม่ต้องใช้วัสดุโปร่งใส), ลดโพลีรองเท้า
# - ตั้งชื่อกระดูกใหม่ไม่มี "mixamorig:" (three.js ตัดเครื่องหมาย : ทิ้งอยู่แล้ว)
# - มือ (น้ำหนักกระดูกมือ/นิ้ว > 0.5) -> วัสดุ Glove สีดำ (ถุงมือตามที่โอห์มเลือก)
# - วัสดุใหม่: สี + normal เท่านั้น (Mixamo ใช้ spec/gloss ซึ่ง glTF ไม่รองรับ) ค่าความด้านคงที่
# - ไม่มีแอนิเมชัน: ท่านั่งขี่ตั้งในโค้ดของเกม (src/world/rider2.js)
# usage: python3 -I build_remy.py -- <Remy.fbx> <recolored tex dir> <orig tex dir> <out.glb>
import bpy, bmesh, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
SRC, RTEX, OTEX, OUT = a
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC)
sc = bpy.context.scene
for n in ('Hair', 'Eyelashes'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o)
for act in list(bpy.data.actions): bpy.data.actions.remove(act)
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
arm.animation_data_clear()
for b in arm.data.bones: b.name = b.name.replace('mixamorig:', '')
for o in sc.objects:
    if o.type == 'MESH':
        for vg in o.vertex_groups: vg.name = vg.name.replace('mixamorig:', '')
def img(name, d):
    p = os.path.join(d, name + '.png')
    return bpy.data.images.load(p) if os.path.exists(p) else None
def mat(name, base, normal, rough, color=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = 0
    if color: bs.inputs['Base Color'].default_value = color
    if base:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = base; nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = normal; normal.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    return m
M = {
  'Body': mat('Skin', img('Remy_Body_Diffuse', OTEX), img('Remy_Body_Normal', OTEX), 0.62),
  'Tops': mat('Shirt', img('Remy_Top_Diffuse', RTEX), img('Remy_Top_Normal', OTEX), 0.9),
  'Bottoms': mat('Pants', img('Remy_Bottom_Diffuse', RTEX), img('Remy_Bottom_Normal', OTEX), 0.88),
  'Shoes': mat('Shoes', img('Remy_Shoes_Diffuse', OTEX), img('Remy_Shoes_Normal', OTEX), 0.7),
}
M['Eyes'] = M['Body']
glove = mat('Glove', None, None, 0.55, (0.035, 0.035, 0.038, 1))
HANDS = lambda n: ('Hand' in n)
for o in [o for o in sc.objects if o.type == 'MESH']:
    me = o.data
    me.materials.clear(); me.materials.append(M[o.name])
    if o.name == 'Body':
        me.materials.append(glove)
        hand_idx = {vg.index for vg in o.vertex_groups if HANDS(vg.name)}
        hv = set()
        for v in me.vertices:
            w = sum(g.weight for g in v.groups if g.group in hand_idx)
            tot = sum(g.weight for g in v.groups) or 1
            if w / tot > 0.5: hv.add(v.index)
        n = 0
        for p in me.polygons:
            if sum(1 for vi in p.vertices if vi in hv) >= len(p.vertices) - 0: p.material_index = 1; n += 1
        print('glove faces', n)
    if o.name == 'Shoes':
        md = o.modifiers.new('dec', 'DECIMATE'); md.ratio = 0.4
        bpy.context.view_layer.objects.active = o
        # ต้องให้ decimate อยู่ก่อน armature
        while o.modifiers[0].name != 'dec': bpy.ops.object.modifier_move_up(modifier='dec')
        bpy.ops.object.modifier_apply(modifier='dec')
    print('MESH', o.name, 'tris', sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_skins=True, export_animations=False, export_morph=False,
                          export_yup=True, export_image_format='AUTO', export_tangents=False)
