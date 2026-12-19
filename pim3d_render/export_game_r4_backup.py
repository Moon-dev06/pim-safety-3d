# ใช้ใน Blender (โหมด background):
#   blender -b --factory-startup -P export_game.py -- build=build_junction_v5e.py samples=128 tex=2048 out=game_export
# ขั้นตอน: สร้างฉากจากสคริปต์ build -> ลบรถวิ่ง -> รวมวัตถุเป็นก้อนตามพื้นที่ -> อบแสง (Cycles) ลง lightmap
#          -> เปลี่ยนวัสดุเป็นภาพที่อบแล้ว -> export level.glb (ฉากอบแสง) + props.glb (ต้นไม้/รถจอด ใช้วัสดุเดิม)
import bpy, bmesh, os, sys, json, time, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OPT = dict(a.split('=', 1) for a in ARGS if '=' in a)
BUILD = os.path.join(HERE, OPT.get('build', 'build_junction_v5e.py'))
SAMPLES = int(OPT.get('samples', '128'))
TEX = int(OPT.get('tex', '2048'))
OUT = os.path.join(HERE, OPT.get('out', 'game_export'))
TILE_Y = float(OPT.get('tile', '40'))
os.makedirs(os.path.join(OUT, 'lm'), exist_ok=True)
LOG = open(os.path.join(OUT, 'log_export.txt'), 'w')
def log(*a):
    s = ' '.join(str(x) for x in a); print(s); LOG.write(s + '\n'); LOG.flush()

# ---- 1) สร้างฉาก (ไม่เรนเดอร์ ไม่เซฟ) ----
pass_args = ['shots=none', 'save=0'] + [a for a in ARGS if a.split('=')[0] in ('env', 'tex_dir')]
sys.argv = [sys.argv[0], '--'] + pass_args
g = {'__name__': '__main__', '__file__': BUILD}
exec(compile(open(BUILD, encoding='utf-8').read(), BUILD, 'exec'), g)
sc = bpy.context.scene
t0 = time.time()

# ---- 2) แยกของที่ import มาจาก glb (ต้นไม้ รถ ฯลฯ) ----
def root_of(o):
    while o.parent is not None:
        o = o.parent
    return o
roots = {}
for o in bpy.data.objects:
    r = root_of(o)
    if r.type == 'EMPTY' and '.glb' in r.name:
        lst = roots.setdefault(r, [])
        if o is not r: lst.append(o)

# รถที่วิ่งอยู่บนเลน (เกมจะสร้างรถเอง) -> ลบ ; เหลือเฉพาะรถจอดใต้สะพาน (เกาะกลาง X 5..14)
ROAD_L, MED_L, MED_R, ROAD_R = g['ROAD_L'], g['MED_L'], g['MED_R'], g['ROAD_R']
removed = 0
for r, kids in list(roots.items()):
    base = r.name.split('.glb')[0]
    if base in ('city', 'dmax', 'hiace'):
        x = r.location.x
        if not (MED_L + 0.5 < x < MED_R - 0.5):
            del roots[r]
            for k in kids + [r]:
                try: bpy.data.objects.remove(k, do_unlink=True)
                except Exception: pass
            removed += 1
log('removed traffic cars:', removed)
prop_objs = set()
for r, kids in roots.items():
    prop_objs.add(r); prop_objs.update(kids)

# ดวงไฟจราจร: ไม่อบแสง ให้เกมสร้างเองเพื่อสลับสีได้
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o not in prop_objs and len(o.data.materials) == 1 and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('sig_off', 'sig_green', 'sig_red'):
        bpy.data.objects.remove(o, do_unlink=True)
manifest_signals = g.get('SIGNALS', [])
# ---- 3) วัตถุสถิต: apply modifier + แบ่งก้อนตามพื้นที่ ----
for o in list(bpy.data.objects):
    if o.type == 'CAMERA' or (o.type == 'MESH' and o.hide_render):
        if o not in prop_objs:
            bpy.data.objects.remove(o, do_unlink=True)
# แผ่นป้ายภาพ (SIGN_) ไม่รวมเข้า lightmap: ภาพอบแสงความละเอียดไม่พอให้อ่านตัวหนังสือ -> ส่งออกเป็นแผ่นภาพแยก (ยังอยู่ในฉากตอนอบ จึงยังบังแสง/ทอดเงาตามจริง)
sign_objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('SIGN_') and o not in prop_objs]
log('sign planes:', len(sign_objs), sorted({o.name.split('.')[0] for o in sign_objs}))
static = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and o not in prop_objs and o not in sign_objs]
log('static objects:', len(static))
bpy.ops.object.select_all(action='DESELECT')
for o in static:
    o.select_set(True)
bpy.context.view_layer.objects.active = static[0]
bpy.ops.object.convert(target='MESH')
static = [o for o in bpy.context.selected_objects if o.type == 'MESH']

def band(x):
    if x < ROAD_L - 0.3: return 'L'
    if x > ROAD_R + 0.3: return 'R'
    return 'C'
# รวมทุกชิ้นเป็นก้อนเดียว -> ตัดตามเส้นแบ่งพื้นที่ (bisect) -> แยกหน้าตามพื้นที่ จะได้ lightmap ความละเอียดสม่ำเสมอ
bpy.ops.object.select_all(action='DESELECT')
for o in static: o.select_set(True)
bpy.context.view_layer.objects.active = static[0]
bpy.ops.object.join()
big = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(big.data)
Y0, Y1 = g['Y0'], g['Y1']
planes = [((0, k * TILE_Y, 0), (0, 1, 0)) for k in range(int(math.floor(Y0 / TILE_Y)), int(math.ceil(Y1 / TILE_Y)) + 1)]
planes += [((ROAD_L - 0.3, 0, 0), (1, 0, 0)), ((ROAD_R + 0.3, 0, 0), (1, 0, 0))]
for co, no in planes:
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-4)
bm.faces.ensure_lookup_table()
keys = {}
for f in bm.faces:
    c = f.calc_center_median()
    keys.setdefault(band(c.x) + str(int(math.floor(c.y / TILE_Y))), []).append(f.index)
log('faces', len(bm.faces), 'keys', len(keys))
joined = []
for key, idx in sorted(keys.items()):
    keep = set(idx)
    b2 = bm.copy(); b2.faces.ensure_lookup_table()
    bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in keep], context='FACES')
    bmesh.ops.delete(b2, geom=[v for v in b2.verts if not v.link_faces], context='VERTS')
    me = big.data.copy(); b2.to_mesh(me); b2.free()
    ob = bpy.data.objects.new('chunk_' + key, me); sc.collection.objects.link(ob)
    joined.append(ob)
bm.free(); bpy.data.objects.remove(big, do_unlink=True)
log('chunks:', len(joined), [j.name for j in joined])

# ---- 4) UV สำหรับ lightmap + อบแสง ----
sc.render.engine = 'CYCLES'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
sc.render.bake.margin = 4
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = dt; prefs.get_devices()
            if any(d.type == dt for d in prefs.devices):
                for d in prefs.devices: d.use = d.type == dt
                sc.cycles.device = 'GPU'; break
        except Exception:
            pass
except Exception as e:
    log('gpu?', e)
log('device', sc.cycles.device)

def area_of(o):
    return sum(p.area for p in o.data.polygons) * max(o.scale) ** 2

manifest = {'chunks': [], 'sun': None, 'signals': manifest_signals}
for j in joined:
    me = j.data
    if not me.polygons:
        continue
    lm = me.uv_layers.new(name='lm')
    me.uv_layers.active = lm
    bpy.ops.object.select_all(action='DESELECT'); j.select_set(True); bpy.context.view_layer.objects.active = j
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(rotate=True, margin=0.002)
    bpy.ops.object.mode_set(mode='OBJECT')
    a = area_of(j)
    res = TEX if a > 600 else max(512, TEX // 2)
    img = bpy.data.images.new('lm_' + j.name, res, res, alpha=False, float_buffer=True)
    for m in j.data.materials:
        if m is None or not m.use_nodes: continue
        nt = m.node_tree
        n = nt.nodes.get('__bake__') or nt.nodes.new('ShaderNodeTexImage'); n.name = '__bake__'
        n.image = img; nt.nodes.active = n
    t = time.time()
    path = os.path.join(OUT, 'lm', j.name + '.png')
    # resume=1: ชิ้นที่อบเสร็จแล้วจากรอบก่อน (UV smart_project ได้ผลเดิมทุกครั้ง) ใช้ภาพเดิม ไม่ต้องอบซ้ำ
    if OPT.get('resume') == '1' and os.path.exists(path) and os.path.getsize(path) > 1000:
        log('reuse', j.name, res)
    else:
        try:
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT', 'COLOR'}, use_clear=True, margin=4)
        except Exception as e:
            log('bake fail', j.name, e); continue
        # เซฟแบบผ่าน color management ของฉาก (AgX + exposure) ให้เหมือนภาพเรนเดอร์
        img.save_render(filepath=path, scene=sc)
        log('baked', j.name, res, f'{a:.0f}m2', f'{time.time() - t:.1f}s')
    # วัสดุใหม่: ภาพอบแสง (ชื่อขึ้นต้น BAKED_ ให้เกมแปลงเป็น MeshBasicMaterial)
    bm_img = bpy.data.images.load(path)
    mat = bpy.data.materials.new('BAKED_' + j.name); mat.use_nodes = True
    nt = mat.node_tree; b = nt.nodes['Principled BSDF']
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bm_img
    uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'
    nt.links.new(uvn.outputs[0], tn.inputs[0]); nt.links.new(tn.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0
    me.materials.clear(); me.materials.append(mat)
    for l in [l for l in me.uv_layers if l.name != 'lm']:
        me.uv_layers.remove(l)
    manifest['chunks'].append({'name': j.name, 'res': res, 'area': round(a)})

# ---- 5) export ----
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        d = o.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        manifest['sun'] = [round(d.x, 4), round(d.y, 4), round(d.z, 4)]
        manifest['sun_strength'] = o.data.energy
bpy.ops.object.select_all(action='DESELECT')
for j in joined:
    if j.name in bpy.data.objects: j.select_set(True)
for o in sign_objs:
    if o.name in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'level.glb'), export_format='GLB', use_selection=True,
                          export_yup=True, export_apply=True, export_image_format='JPEG', export_image_quality=85,
                          export_draco_mesh_compression_enable=False)
manifest['props'] = []
for r in roots:
    if r.name not in bpy.data.objects: continue
    f = r.name.split('.glb')[0] + '.glb'
    m = r.matrix_world
    loc, rot, scl = m.decompose()
    # ปิดชิ้นที่ซ่อน (เช่น ฐานแผงกั้น) ไว้ให้เกมรู้
    hidden = sorted({k.name.split('.')[0] for k in roots[r] if k.type == 'MESH' and k.hide_render})
    manifest['props'].append({'file': f, 'pos': [round(loc.x, 3), round(loc.y, 3), round(loc.z, 3)],
                              'quat': [round(rot.w, 5), round(rot.x, 5), round(rot.y, 5), round(rot.z, 5)],
                              'scale': round(scl.x, 5), 'hide': hidden})
# ข้อมูลผังถนนให้เกมใช้ (พิกัด Blender: X ขวา, Y ไปข้างหน้า, Z บน -> three: x=X, y=Z, z=-Y)
for k in ('ROAD_L', 'MED_L', 'MED_R', 'ROAD_R', 'SOI_L', 'SOI_R', 'UTURN', 'STOP_R', 'NARROW_Y', 'NAR_X', 'Y0', 'Y1', 'DECK_X0', 'DECK_X1', 'DECK_Z', 'PIER_X'):
    if k in g: manifest[k] = g[k]
json.dump(manifest, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
log('EXPORT DONE', f'{time.time() - t0:.0f}s')
