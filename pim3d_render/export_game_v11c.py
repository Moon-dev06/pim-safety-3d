# ใช้ใน Blender (โหมด background):
#   blender -b --factory-startup -P export_game.py -- build=build_junction_v5e.py samples=128 tex=2048 out=game_export
# ขั้นตอน: สร้างฉากจากสคริปต์ build -> ลบรถวิ่ง -> รวมวัตถุเป็นก้อนตามพื้นที่ -> อบแสง (Cycles) ลง lightmap
#          -> เปลี่ยนวัสดุเป็นภาพที่อบแล้ว -> export level.glb (ฉากอบแสง) + props.glb (ต้นไม้/รถจอด ใช้วัสดุเดิม)
import bpy, bmesh, os, sys, json, time, math, hashlib, array
# v10 (dev02 r5): UV lightmap ทำซ้ำได้ทุกบิต + resume ปลอดภัย + เขียน PNG แบบไฟล์ชั่วคราวแล้ว rename
#   - pack_islands หมุนเฉพาะ 90° (rotate_method=CARDINAL, เดิม ANY หมุนมุมใดก็ได้ -> ขอบ/ลายแนวนอนเป็นขั้นบันได/ลายตาราง) ; uvrot=any = แบบเดิม
#   - UV ของแต่ละ chunk บันทึกไว้ที่ <out>/uv/<chunk>.uv + .json (คีย์ = sha1 ของเรขาคณิต) รอบถัดไปถ้าเรขาคณิตเหมือนเดิม โหลด UV เดิม (uvcache=0 = คลี่ใหม่เสมอ)
#   - PNG แต่ละ chunk มีไฟล์ <chunk>.png.json เก็บ sha1 ของ UV + ลายนิ้วมือ build/export/samples ; resume=1 ใช้ภาพเดิมเฉพาะเมื่อตรงกันทุกค่า
#   - canon (ค่าเริ่มต้น): เรียงลำดับ mesh ทุก chunk ตามพิกัดก่อนคลี่ UV = ต้นเหตุจริงที่ UV ต่างกันระหว่างรัน (ดูหัวข้อ canon_mesh)
#   - อบเสร็จเขียน <chunk>.tmp.png -> ตรวจขนาด -> os.replace เป็น <chunk>.png (GPU crash ระหว่างเขียน = ไม่มีไฟล์เสียค้าง)
#   - only=chunk_C-1,chunk_L-1 อบ/ส่งออกเฉพาะชิ้นที่ระบุ (ใช้ทดสอบ)
from mathutils import Vector
# v11c (dev02 r7, 10 ธ.ค. 2026) — สำเนาของ export_game.py (รอบ 6b) + 3 อย่าง (build ที่ไม่มีของเหล่านี้ = ผลเหมือน export_game.py ทุกอย่าง ยกเว้นลายนิ้วมือ):
#   1) วัสดุชื่อขึ้นต้น EMIT_ (ดวงไฟ): หลังอบ DIFFUSE ของ chunk ที่มีหน้าใช้วัสดุนี้ อบ EMIT อีกรอบแล้วบวกเข้า lightmap (ตัวหลอดจึงดูสว่างในภาพอบ)
#   2) manifest.lights = LIGHTS_OUT ของ build (จุดไฟให้เกมวางสไปรต์เรืองแสง)
#   3) ลายนิ้วมือ resume รวมไฟล์ osm (osm=... หรือ osm_v11.json ข้าง build) ; ส่ง option v10lights / light_cap ให้ build
import numpy as np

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
pass_args = ['shots=none', 'save=0'] + [a for a in ARGS if a.split('=')[0] in ('env', 'tex_dir', 'light', 'sun_el', 'sun_az', 'sun_e', 'sun_col', 'sky_s', 'sky_clamp', 'sky_tint', 'asph_sun', 'pier_mode', 'nose_h', 'nose_len', 'booth_glass_z', 'far_ground', 'osm', 'pink', 'uturn2', 'v10lights', 'light_cap')]   # v10: ส่ง option แสง/ฉากให้ build ด้วย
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
CHUNK_R = g.get('CHUNK_R', ROAD_R)   # v11 6b: เส้นแบ่ง chunk ฝั่งขวา (v11 = 26 เดิม แม้ขอบทางย้ายเป็น 22) ; build เก่าไม่มีค่า = ROAD_R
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

# v11 (dev02 r6): ถ้า build กำหนด EXPORT_FAR_X ไว้ (ฉากที่มีอาคารจาก Overture ไกลถึง 400 ม.) แบ่งแถบไกล LL/RR ทุก EXPORT_TILE_FAR ม.
#   ที่ความละเอียด tex/2 และรวมส่วนต่อปลายถนน (นอก Y0..Y1) เป็นก้อนเดียวต่อแถบต่อปลาย (S/N) — build เก่า (v10) ไม่มีค่านี้ = แบ่งแบบเดิมทุกอย่าง
FAR_X = g.get('EXPORT_FAR_X'); TILE_FAR = float(g.get('EXPORT_TILE_FAR', 120.0))
def band(x):
    if FAR_X and x < ROAD_L - 0.3 - FAR_X: return 'LL'
    if FAR_X and x > CHUNK_R + 0.3 + FAR_X: return 'RR'
    if x < ROAD_L - 0.3: return 'L'
    if x > CHUNK_R + 0.3: return 'R'
    return 'C'
def chunk_key(c):
    b = band(c.x)
    if FAR_X and (c.y < g['Y0'] or c.y > g['Y1']): return b + ('S' if c.y < g['Y0'] else 'N')
    if b in ('LL', 'RR'): return b + str(int(math.floor(c.y / TILE_FAR)))
    return b + str(int(math.floor(c.y / TILE_Y)))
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
planes += [((ROAD_L - 0.3, 0, 0), (1, 0, 0)), ((CHUNK_R + 0.3, 0, 0), (1, 0, 0))]
if FAR_X:
    planes += [((ROAD_L - 0.3 - FAR_X, 0, 0), (1, 0, 0)), ((CHUNK_R + 0.3 + FAR_X, 0, 0), (1, 0, 0))]
for co, no in planes:
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-4)
bm.faces.ensure_lookup_table()
keys = {}
for f in bm.faces:
    c = f.calc_center_median()
    keys.setdefault(chunk_key(c), []).append(f.index)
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

ONLY = [x for x in OPT.get('only', '').split(',') if x]
# v10: เรียงลำดับจุดยอด/ขอบ/หน้าของทุก chunk ตามพิกัด (canonical) ก่อนคลี่ UV
#   สาเหตุที่ UV ต่างกันระหว่างรัน (dev01_r3 รอบ 3f): ไม่ใช่ smart_project/pack_islands (ทดสอบแล้วให้ผลเหมือนกันทุกบิตเมื่อ mesh เหมือนกัน)
#   แต่ "ลำดับ" จุดยอดของบางวัตถุในฉากต่างกันระหว่างรัน (พบ: ก้อนสายไฟ Sphere 12 ก้อนบนเสาฝั่งซ้าย ตำแหน่งเหมือนกันแต่ลำดับ/ลูปต่างกัน)
#   -> chunk L-1, L-2, L-3, C-2 ได้ mesh ลำดับต่างกัน -> UV ต่างกัน ; เรียงตามพิกัดแล้ว ลำดับไม่ขึ้นกับว่าวัตถุถูกสร้างอย่างไร
#   canon=0 = ปิด (แบบเดิม)
def canon_mesh(me):
    bm = bmesh.new(); bm.from_mesh(me)
    def vkey(v):
        c = v.co
        return (c.x, c.y, c.z, tuple(sorted((o.x, o.y, o.z) for o in (e.other_vert(v).co for e in v.link_edges))))
    def ssort(seq, kf):     # BMElemSeq.sort รับเฉพาะ key ที่เป็นตัวเลข -> เรียงด้วย Python แล้วส่งลำดับ (rank)
        seq.index_update()
        order = sorted(range(len(seq)), key=lambda i, L=list(seq): kf(L[i]))
        rank = [0] * len(order)
        for r, i in enumerate(order): rank[i] = r
        seq.sort(key=lambda e: rank[e.index]); seq.index_update()
    ssort(bm.verts, vkey)
    ssort(bm.edges, lambda e: tuple(sorted(v.index for v in e.verts)))
    ssort(bm.faces, lambda f: (tuple(sorted(v.index for v in f.verts)), f.material_index))
    # จุดเริ่มลูปในแต่ละหน้า: หมุนให้เริ่มที่จุดยอดเลขน้อยสุด (คงทิศการวน) — สร้างหน้าใหม่แล้วคัดลอกข้อมูลลูป (UV เดิม ฯลฯ)
    lay_uv = list(bm.loops.layers.uv.values())
    fix = []
    for f in bm.faces:
        ls = list(f.loops); k = min(range(len(ls)), key=lambda i: ls[i].vert.index)
        if k: fix.append(f)
    for f in fix:
        ls = list(f.loops); k = min(range(len(ls)), key=lambda i: ls[i].vert.index); ls = ls[k:] + ls[:k]
        vs = [l.vert for l in ls]; uvs = [[tuple(l[u].uv) for u in lay_uv] for l in ls]
        mi, sm = f.material_index, f.smooth
        g_ = bm.faces.get(vs)
        if g_ is not None and g_ is not f: continue          # มีหน้าซ้ำจุดยอดชุดเดียวกัน (หายาก) ข้าม
        bm.faces.remove(f)
        nf = bm.faces.new(vs); nf.material_index = mi; nf.smooth = sm
        for l, uv in zip(nf.loops, uvs):
            for u, val in zip(lay_uv, uv): l[u].uv = val
    if fix:   # หน้าที่สร้างใหม่ไปอยู่ท้าย -> เรียงหน้าอีกรอบ
        ssort(bm.faces, lambda f: (tuple(sorted(v.index for v in f.verts)), f.material_index))
    bm.to_mesh(me); bm.free()
    return len(fix)
if OPT.get('canon', '1') == '1':
    _tc = time.time(); _nf = 0
    for j in joined: _nf += canon_mesh(j.data)
    log('canon: เรียง mesh ทุก chunk', f'{time.time() - _tc:.1f}s', 'หน้าที่หมุนจุดเริ่มลูป', _nf)
UVROT ='ANY' if OPT.get('uvrot', 'cardinal') == 'any' else 'CARDINAL'
def geom_hash(me):
    co = array.array('f', [0.0]) * (len(me.vertices) * 3); me.vertices.foreach_get('co', co)
    lv = array.array('i', [0]) * len(me.loops); me.loops.foreach_get('vertex_index', lv)
    ls = array.array('i', [0]) * len(me.polygons); me.polygons.foreach_get('loop_start', ls)
    h = hashlib.sha1(co.tobytes()); h.update(lv.tobytes()); h.update(ls.tobytes()); h.update(UVROT.encode())
    return h.hexdigest()
# v10: sha1 เรขาคณิตของทุก chunk (ก่อนคลี่ UV) -> <out>/geom_hashes.json ใช้เทียบว่าสองรันสร้างฉากได้เหมือนกันทุกบิต
json.dump({j.name: geom_hash(j.data) for j in joined}, open(os.path.join(OUT, 'geom_hashes.json'), 'w'), indent=0, sort_keys=True)
if ONLY:
    for j in list(joined):
        if j.name not in ONLY:
            joined.remove(j); bpy.data.objects.remove(j, do_unlink=True)
    log('only', [j.name for j in joined])
UVDIR = os.path.join(OUT, 'uv'); os.makedirs(UVDIR, exist_ok=True)
def uv_bytes(me):
    a = array.array('f', [0.0]) * (len(me.loops) * 2); me.uv_layers['lm'].data.foreach_get('uv', a); return a
# v10: ลายนิ้วมือของ "สิ่งที่มีผลต่อภาพอบ" = ไฟล์ build + ไฟล์ export นี้ + samples + ขนาด — resume ใช้ภาพเดิมเฉพาะเมื่อตรงกันหมด
#      (แก้แสง/วัสดุใน build แล้วสั่ง resume=1 จะอบใหม่ทั้งหมดเอง ไม่ใช้ภาพเก่าผิดแสง)
_OSMF = OPT.get('osm', os.path.join(os.path.dirname(BUILD), 'osm_v11.json'))   # v11c
_OSMB = open(_OSMF, 'rb').read() if os.path.exists(_OSMF) else b''
BAKE_FP = hashlib.sha1(open(BUILD, 'rb').read() + open(os.path.abspath(__file__), 'rb').read() + _OSMB + f'{SAMPLES}|{TEX}|{OPT.get("env", "")}|{OPT.get("tex_dir", "")}|{OPT.get("v10lights", "1")}|{OPT.get("light_cap", "")}'.encode()).hexdigest()
log('bake fingerprint', BAKE_FP[:12])
manifest = {'chunks': [], 'sun': None, 'signals': manifest_signals, 'bake_fp': BAKE_FP}
for j in joined:
    me = j.data
    if not me.polygons:
        continue
    gh = geom_hash(me)
    lm = me.uv_layers.new(name='lm')
    me.uv_layers.active = lm
    uvf = os.path.join(UVDIR, j.name + '.uv'); uvj = uvf + '.json'
    cached = None
    if OPT.get('uvcache', '1') == '1' and os.path.exists(uvf) and os.path.exists(uvj):
        try:
            meta = json.load(open(uvj))
            if meta.get('geom') == gh:
                a = array.array('f'); a.frombytes(open(uvf, 'rb').read())
                if len(a) == len(me.loops) * 2: cached = a
        except Exception as e:
            log('uv cache read fail', j.name, e)
    if cached is not None:
        me.uv_layers['lm'].data.foreach_set('uv', cached); log('uv from cache', j.name)
    else:
        bpy.ops.object.select_all(action='DESELECT'); j.select_set(True); bpy.context.view_layer.objects.active = j
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(rotate=True, rotate_method=UVROT, margin=0.002)
        bpy.ops.object.mode_set(mode='OBJECT')
        a = uv_bytes(me)
        open(uvf + '.tmp', 'wb').write(a.tobytes()); os.replace(uvf + '.tmp', uvf)
        json.dump({'geom': gh, 'uv': hashlib.sha1(a.tobytes()).hexdigest(), 'loops': len(me.loops)}, open(uvj, 'w'))
    uvh = hashlib.sha1(uv_bytes(me).tobytes()).hexdigest()
    a = area_of(j)
    res = TEX if a > 600 else max(512, TEX // 2)
    if j.name.startswith(('chunk_LL', 'chunk_RR')): res = max(512, TEX // 2)   # v11: ตึกไกล
    img = bpy.data.images.new('lm_' + j.name, res, res, alpha=False, float_buffer=True)
    for m in j.data.materials:
        if m is None or not m.use_nodes: continue
        nt = m.node_tree
        n = nt.nodes.get('__bake__') or nt.nodes.new('ShaderNodeTexImage'); n.name = '__bake__'
        n.image = img; nt.nodes.active = n
    t = time.time()
    path = os.path.join(OUT, 'lm', j.name + '.png'); side = path + '.json'
    # resume=1: ใช้ภาพเดิมเฉพาะเมื่อภาพนั้นอบด้วย UV ชุดเดียวกันทุกบิต (sha1 ใน <chunk>.png.json) และขนาดภาพถูก
    reuse = False
    if OPT.get('resume') == '1' and os.path.exists(path) and os.path.exists(side):
        try:
            meta = json.load(open(side))
            reuse = meta.get('uv') == uvh and meta.get('res') == res and meta.get('fp') == BAKE_FP
        except Exception:
            reuse = False
        if not reuse: log('resume: UV/ขนาด/ไฟล์ build ไม่ตรง อบใหม่', j.name)
    if reuse:
        log('reuse', j.name, res)
    else:
        try:
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT', 'COLOR'}, use_clear=True, margin=4)
        except Exception as e:
            log('bake fail', j.name, e); continue
        # v11c: ดวงไฟ (วัสดุ EMIT_) -> อบ EMIT แล้วบวกเข้าภาพ (linear float ก่อนผ่าน color management)
        _used = {p.material_index for p in me.polygons}
        if any(i < len(me.materials) and me.materials[i] is not None and me.materials[i].name.startswith('EMIT_') for i in _used):
            _a = np.empty(res * res * 4, dtype=np.float32); img.pixels.foreach_get(_a)
            _s0 = sc.cycles.samples; sc.cycles.samples = min(SAMPLES, 16)
            try:
                bpy.ops.object.bake(type='EMIT', use_clear=True, margin=4)
                _e = np.empty(res * res * 4, dtype=np.float32); img.pixels.foreach_get(_e)
                _a[0::4] += _e[0::4]; _a[1::4] += _e[1::4]; _a[2::4] += _e[2::4]
                log('emit added', j.name, f'max {float(_e[0::4].max()):.2f}')
            except Exception as e:
                log('emit bake fail', j.name, e)
            sc.cycles.samples = _s0
            img.pixels.foreach_set(_a); img.update()
        # เซฟแบบผ่าน color management ของฉาก (AgX + exposure) ให้เหมือนภาพเรนเดอร์ — เขียนไฟล์ชั่วคราว ตรวจ แล้วค่อย rename
        tmp = os.path.join(OUT, 'lm', j.name + '.tmp.png')
        if os.path.exists(side): os.remove(side)
        img.save_render(filepath=tmp, scene=sc)
        chk = bpy.data.images.load(tmp, check_existing=False)
        ok = tuple(chk.size) == (res, res); bpy.data.images.remove(chk)
        if not ok:
            log('bake write fail (size)', j.name); continue
        os.replace(tmp, path)
        json.dump({'uv': uvh, 'geom': gh, 'res': res, 'samples': SAMPLES, 'fp': BAKE_FP}, open(side + '.tmp', 'w')); os.replace(side + '.tmp', side)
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
    manifest['chunks'].append({'name': j.name, 'res': res, 'area': round(a), 'uv_sha1': uvh})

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
for k in ('ROAD_L', 'MED_L', 'MED_R', 'ROAD_R', 'SOI_L', 'SOI_R', 'UTURN', 'STOP_R', 'NARROW_Y', 'NAR_X', 'Y0', 'Y1', 'DECK_X0', 'DECK_X1', 'DECK_Z', 'PIER_X', 'ROAD_R3', 'OPP3_Y', 'OPP_TAPER'):
    if k in g: manifest[k] = g[k]
if 'LIGHTS_OUT' in g:   # v11c: จุดไฟ (พิกัด Blender เหมือน props.pos: three = (x, z, -y))
    manifest['lights'] = g['LIGHTS_OUT']
    manifest['lights_info'] = {'coords': 'blender (x right, y forward, z up); three = (x, z, -y)', 'count': len(g['LIGHTS_OUT']), 'total_in_scene': len(g.get('LIGHTS', [])),
                               'cap': g.get('LIGHT_CAP'), 'sort': 'distance to RIDE_PATH ascending', 'ride_path': g.get('RIDE_PATH')}
json.dump(manifest, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
log('EXPORT DONE', f'{time.time() - t0:.0f}s')
