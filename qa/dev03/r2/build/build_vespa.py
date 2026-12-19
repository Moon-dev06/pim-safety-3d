# dev03 r2: เตรียมโมเดล "Vespa / scooter" (henriid, CC BY-NC 4.0) สำหรับเกม
# - หมุนให้หน้ารถชี้ -Z ของ glTF (Blender +Y), ย่อเป็นความยาว 1.80 ม., ล้อแตะพื้น y=0, กึ่งกลางล้ออยู่ x=0
# - แยกล้อหน้า/หลังเป็น node "wheel_front"/"wheel_rear" (จุดหมุน = กลางเพลา) ให้ splitWheels/ระบบหมุนล้อของเกมใช้ได้
# - แยกผิวกระจกมองหลัง -> "mirror_glass_L/R" (วัสดุ MirrorGlass + UV วงกลม 0..1 ให้เกมใส่ภาพด้านหลัง)
# - แยกหน้าปัดเรือนไมล์ -> "gauge_face" (เกมซ่อนแล้ววางหน้าปัด+เข็มของเกมแทน)
# - empty อ้างอิง: grip_L/R (กลางปลอกแฮนด์), seat_top, floor_L/R (พื้นวางเท้า)
# - เปลี่ยน texture เป็นชุดที่ลบตัวหนังสือ/ตรา/ทะเบียนแล้ว (tex_clean.py) ; ลังท้ายคงไว้ตามที่โอห์มสั่ง
# usage: python3 -I build_vespa.py -- <src.glb> <cleaned tex dir> <out.glb>
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
SRC, TEX, OUT = a
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
sc = bpy.context.scene
meshes = [o for o in sc.objects if o.type == 'MESH']
for o in meshes:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in [o for o in sc.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o)
for o in meshes:
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
# ---- แปลงพิกัด: ต้นฉบับหน้ารถ +X, ข้าง Y (กึ่งกลางล้อ y=0.097), ขึ้น Z
L0 = 2.0171; S = 1.80 / L0
YC = 0.097; XC = (1.0436 + -0.9735) / 2
def M_of():
    T = Matrix.Translation((-XC, -YC, 0))
    R = Matrix.Rotation(math.radians(90), 4, 'Z')  # +X -> +Y
    return Matrix.Scale(S, 4) @ R @ T
M = M_of()
for o in meshes: o.data.transform(M)
zmin = min((v.co.z for o in meshes for v in o.data.vertices))
for o in meshes: o.data.transform(Matrix.Translation((0, 0, -zmin)))
def P(x, y, z): return (M @ Vector((x, y, z, 1))).to_3d() + Vector((0, 0, -zmin))
main = next(o for o in meshes if 'MainMat' in o.name)
# ---- จัดกลุ่มเกาะสามเหลี่ยม
AX = {'wheel_front': P(0.7665, 0.0955, 0.2225), 'wheel_rear': P(-0.5815, 0.0985, 0.2215)}
RT = 0.2265 * S
bm = bmesh.new(); bm.from_mesh(main.data); bm.faces.ensure_lookup_table()
uvl = bm.loops.layers.uv.active
cat = {}
seen = set()
GAUGE_UV = (0.773, 0.547, 0.801, 0.575)
for f0 in bm.faces:
    if f0.index in seen: continue
    st = [f0]; seen.add(f0.index); fs = []
    while st:
        f = st.pop(); fs.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen: seen.add(g.index); st.append(g)
    vs = {v for f in fs for v in f.verts}
    cs = [v.co for v in vs]
    mn = Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs)))
    mx = Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)))
    c = (mn + mx) / 2
    n = sum((f.normal * f.calc_area() for f in fs), Vector()).normalized()
    us = [l[uvl].uv for f in fs for l in f.loops]
    ub = (min(u.x for u in us), min(u.y for u in us), max(u.x for u in us), max(u.y for u in us))
    k = None
    for name, ax in AX.items():
        if all(math.hypot(p.y - ax.y, p.z - ax.z) <= RT * 1.04 and abs(p.x - ax.x) <= 0.085 * S for p in cs) and math.hypot(c.y - ax.y, c.z - ax.z) < 0.05 * S:
            k = name
    if k is None and n.y < -0.95 and mn.z > 1.15 * S and abs(c.x) > 0.2 * S and (mx - mn).length < 0.16 * S:
        k = 'mirror_glass_L' if c.x < 0 else 'mirror_glass_R'
    # หัวกระจก+ก้าน (ทั้งเกาะอยู่สูงกว่าปลอกแฮนด์ และอยู่ด้านข้าง) -> แยกเป็น mirror_body_L/R ให้เกมซ่อนตอนหน้าเลือก (R-63)
    if k is None and mn.z > 1.02 * S - zmin and abs(c.x) > 0.2 * S and c.z > 1.04 * S - zmin and -0.25 < c.y < 0.45:
        k = 'mirror_body_L' if c.x < 0 else 'mirror_body_R'
    if k is None and ub[0] >= GAUGE_UV[0] - 0.002 and ub[1] >= GAUGE_UV[1] - 0.002 and ub[2] <= GAUGE_UV[2] + 0.002 and ub[3] <= GAUGE_UV[3] + 0.002:
        k = 'gauge_face'
    if k:
        for f in fs: cat[f.index] = k
from collections import Counter
print('CATS', Counter(cat.values()))
bm.free()
def split(name):
    ob = main.copy(); ob.data = main.data.copy(); ob.name = name; ob.data.name = name
    sc.collection.objects.link(ob)
    b = bmesh.new(); b.from_mesh(ob.data); b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[f for f in b.faces if cat.get(f.index) != name], context='FACES')
    b.to_mesh(ob.data); b.free()
    return ob
parts = {k: split(k) for k in sorted(set(cat.values()))}
b = bmesh.new(); b.from_mesh(main.data); b.faces.ensure_lookup_table()
bmesh.ops.delete(b, geom=[f for f in b.faces if f.index in cat], context='FACES')
b.to_mesh(main.data); b.free()
main.name = 'body'
# ล้อ: จุดหมุนกลางเพลา
for k in ('wheel_front', 'wheel_rear'):
    ob = parts[k]; ax = AX[k].copy()
    vs = ob.data.vertices
    ax.x = (min(v.co.x for v in vs) + max(v.co.x for v in vs)) / 2
    ob.data.transform(Matrix.Translation(-ax)); ob.location = ax
    print('WHEEL', k, 'center', tuple(round(x, 4) for x in ax), 'r', round(RT, 4), 'faces', len(ob.data.polygons))
# กระจก: วัสดุใหม่ + UV วงกลม
gm = bpy.data.materials.new('MirrorGlass'); gm.use_nodes = True
bs = gm.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (0.62, 0.66, 0.7, 1); bs.inputs['Metallic'].default_value = 1; bs.inputs['Roughness'].default_value = 0.05
for k in ('mirror_glass_L', 'mirror_glass_R'):
    ob = parts.get(k)
    if not ob: print('NO', k); continue
    me = ob.data; me.materials.clear(); me.materials.append(gm)
    cs = [v.co for v in me.vertices]; c = sum(cs, Vector()) / len(cs)
    n = sum((p.normal * p.area for p in me.polygons), Vector()).normalized()
    e1 = Vector((0, 0, 1)).cross(n).normalized(); e2 = n.cross(e1).normalized()
    r = max((p - c).length for p in cs)
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co - c
            uv[li].uv = (0.5 + p.dot(e1) / (2 * r), 0.5 + p.dot(e2) / (2 * r))
    # ย้ายจุดกำเนิดไปกลางกระจก (ให้เกมหาตำแหน่ง/ทิศได้ง่าย)
    me.transform(Matrix.Translation(-c)); ob.location = c
    print('MIRROR', k, 'center', tuple(round(x, 4) for x in c), 'normal', tuple(round(x, 3) for x in n), 'r', round(r, 4), 'faces', len(me.polygons))
ob = parts.get('gauge_face')
if ob:
    me = ob.data; cs = [v.co for v in me.vertices]; c = sum(cs, Vector()) / len(cs)
    n = sum((p.normal * p.area for p in me.polygons), Vector()).normalized()
    r = max((p - c).length for p in cs)
    me.transform(Matrix.Translation(-c)); ob.location = c
    ob['gauge_r'] = r; ob['gauge_n'] = list(n)
    print('GAUGE center', tuple(round(x, 4) for x in c), 'normal', tuple(round(x, 3) for x in n), 'r', round(r, 4))
# ---- empty อ้างอิง
def empty(name, loc):
    e = bpy.data.objects.new(name, None); e.location = loc; sc.collection.objects.link(e); print('EMPTY', name, tuple(round(x, 4) for x in loc))
for s, y in (('R', -0.245), ('L', 0.4465)):
    empty('grip_' + s, P(0.267, y, 1.012))
dg = bpy.context.evaluated_depsgraph_get()
def down(x, y):
    hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, 3)), Vector((0, 0, -1)))
    return loc if hit else None
seat = None
for yy in [P(-0.45, YC, 0).y, P(-0.35, YC, 0).y, P(-0.55, YC, 0).y]:
    h = down(0, yy)
    print('SEAT probe y', round(yy, 3), '->', h)
    if h and (seat is None or h.z > seat.z): seat = h
empty('seat_top', seat)
for s, xx in (('L', -0.12), ('R', 0.12)):
    best = None
    for yy in [P(0.05, YC, 0).y, P(0.15, YC, 0).y, P(-0.05, YC, 0).y]:
        h = down(xx * S / 0.9, yy)
        print('FLOOR', s, round(yy, 3), h)
        if h and h.z < 0.5 and (best is None or yy > best.y): best = h
    empty('floor_' + s, best)
# ---- texture ที่ลบตัวหนังสือแล้ว
import os
for img in bpy.data.images:
    print('IMG', img.name, img.size[:])
mm = main.data.materials[0]
for node in mm.node_tree.nodes:
    if node.type == 'TEX_IMAGE' and node.image:
        nm = node.image.name
        key = {'Image_0': 'base', 'Image_1': 'orm', 'Image_2': 'normal'}.get(nm)
        if key:
            # ภาพใน glb ถูก pack ไว้ การเปลี่ยน filepath แล้ว reload ยังได้ภาพเดิม -> โหลดภาพใหม่เป็น datablock แยก
            old = node.image
            new = bpy.data.images.load(os.path.join(TEX, key + '_4k.png'), check_existing=True)
            new.colorspace_settings.name = old.colorspace_settings.name
            new.pack()
            node.image = new
            print('RELINK', nm, '->', new.name, new.size[:], 'packed', new.packed_file is not None)
# ขนาด
allv = [o.matrix_world @ v.co for o in sc.objects if o.type == 'MESH' for v in o.data.vertices]
mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv))); mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
print('BBOX', tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx), 'size', tuple(round(x, 3) for x in (mx - mn)))
print('TRIS', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH'))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_yup=True, export_apply=False,
                          export_image_format='AUTO', export_tangents=False)
