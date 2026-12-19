# PIM Safety Challenge — ฉากด่าน 1: ถนนแจ้งวัฒนะ จุดกลับรถหน้าป้อมตำรวจ (แยกซอย 32 / ทางเข้าเมืองทอง)
# สร้างฉากทั้งหมดด้วยสคริปต์ แล้วเรนเดอร์ภาพตัวอย่างจากมุมคนขี่
# พิกัด Blender: X = ขวา, Y = ไปข้างหน้า (ทิศที่ผู้เล่นขับ), Z = ขึ้น   เส้นหยุดรถฝั่งเรา = Y 0
import bpy, bmesh, math, os, random, sys, time
from mathutils import Vector, Euler, Matrix

HERE = '/mnt/user-data/outputs/pim3d_render'
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OPT = dict(a.split('=', 1) for a in ARGS if '=' in a)
SAMPLES = int(OPT.get('samples', 128))
SHOTS = OPT.get('shots', 'all')
RES = int(OPT.get('res', 1280))
random.seed(7)
_T0 = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'

# ---------------- render ----------------
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception as e:
    print('GPU not available', e)
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 12
sc.cycles.diffuse_bounces = 8
sc.cycles.glossy_bounces = 4
sc.render.resolution_x = RES
sc.render.resolution_y = int(RES * 9 / 16)
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Base Contrast'
sc.view_settings.exposure = 0.0

# ---------------- world / sun ----------------
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(110))
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(HERE, 'sky_2k.hdr'))
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 0.9
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0])
nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4.2; sun.data.angle = math.radians(1.2); sun.data.color = (1.0, 0.95, 0.88)
# แดดช่วงสาย มาจากด้านหน้าซ้าย เงาทอดเข้าหาผู้ขับ (ตามภาพ Storyboard)
sun.rotation_euler = Euler((math.radians(30), 0, math.radians(110)))

# ---------------- materials ----------------
TEX = OPT.get('tex', os.path.dirname(HERE))  # texture ph_*_2k.jpg อยู่ในโฟลเดอร์ Downloads
_img_cache = {}
def img(path, noncolor=False):
    key = (path, noncolor)
    if key not in _img_cache:
        im = bpy.data.images.load(path, check_existing=True)
        if noncolor:
            im.colorspace_settings.name = 'Non-Color'
        _img_cache[key] = im
    return _img_cache[key]

def pbr(name, tex, scale=1.0, tint=(1, 1, 1, 1), rough_mul=1.0, bump=1.0, box=True, var=0.0):
    """วัสดุ PBR จาก Poly Haven (box projection ตามพิกัดโลก ไม่ต้องคลี่ UV) scale = เมตรต่อ 1 รอบลาย"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    b = n['Principled BSDF']
    co = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / scale, 1 / scale, 1 / scale)
    l.new(co.outputs['Object' if not box else 'Object'], mp.inputs[0])
    def t(kind, noncolor):
        p = os.path.join(TEX, f'ph_{tex}_{kind}_2k.jpg')
        if not os.path.exists(p):
            return None
        tn = n.new('ShaderNodeTexImage'); tn.image = img(p, noncolor)
        if box:
            tn.projection = 'BOX'; tn.projection_blend = 0.25
        l.new(mp.outputs[0], tn.inputs[0])
        return tn
    d = t('diff', False); r = t('rough', True); nn = t('nor', True)
    col = d.outputs[0] if d else None
    if col is not None:
        mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1.0; l.new(col, mix.inputs[6]); mix.inputs[7].default_value = tint
        col = mix.outputs[2]
        if var > 0:  # ความต่างของสีแบบสุ่มตามตำแหน่ง (กันลายซ้ำ)
            no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 0.08; l.new(co.outputs['Object'], no.inputs[0])
            mx2 = n.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; mx2.blend_type = 'OVERLAY'
            mx2.inputs[0].default_value = var; l.new(col, mx2.inputs[6]); l.new(no.outputs['Color'], mx2.inputs[7]); col = mx2.outputs[2]
        l.new(col, b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = tint
    if r:
        mr = n.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = rough_mul
        l.new(r.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs['Roughness'])
    if nn:
        nm = n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
        l.new(nn.outputs[0], nm.inputs['Color']); l.new(nm.outputs[0], b.inputs['Normal'])
    return m

def flat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = emit
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    return m

M = {
    'asphalt': pbr('asphalt', 'asphalt_02', 4.0, (1.0, 1.0, 1.0, 1), 1.0, 0.6, var=0.25),
    'conc': pbr('conc', 'concrete_wall_004', 3.0, (0.95, 0.94, 0.92, 1), 1.0, 0.8, var=0.3),
    'deckc': pbr('deckc', 'concrete_wall_004', 3.0, (1.25, 1.24, 1.2, 1), 1.0, 0.6, var=0.15),
    'pave': pbr('pave', 'patterned_paving', 1.6, (0.9, 0.86, 0.8, 1), 1.0, 1.0),
    'plaster': pbr('plaster', 'plastered_wall_02', 3.0, (1, 1, 1, 1), 1.0, 0.6),
    'whitepl': pbr('whitepl', 'white_plaster_02', 3.0, (1, 1, 1, 1), 1.0, 0.6),
    'bconc': pbr('bconc', 'brushed_concrete', 2.0, (0.9, 0.9, 0.9, 1), 1.0, 0.6),
    'yard': pbr('yard', 'concrete_floor_02', 4.0, (0.85, 0.85, 0.85, 1), 1.0, 0.5),
    'iron': pbr('iron', 'corrugated_iron_02', 2.0, (1, 1, 1, 1), 1.0, 1.0),
    'rust': pbr('rust', 'rusty_metal_02', 2.0, (1, 1, 1, 1), 1.0, 1.0),
    'white': flat('paint_white', (0.86, 0.86, 0.83, 1), 0.55),
    'yellow': flat('paint_yellow', (0.86, 0.62, 0.08, 1), 0.55),
    'red': flat('paint_red', (0.62, 0.06, 0.05, 1), 0.5),
    'black': flat('paint_black', (0.03, 0.03, 0.03, 1), 0.5),
    'glass': flat('glass', (0.06, 0.08, 0.1, 1), 0.05, 0.0),
    'glass2': flat('glass_light', (0.35, 0.45, 0.5, 1), 0.08, 0.0),
    'steel': flat('steel', (0.55, 0.56, 0.58, 1), 0.35, 1.0),
    'dark': flat('dark', (0.06, 0.06, 0.065, 1), 0.6),
    'leaf': flat('leaf', (0.09, 0.22, 0.06, 1), 0.75),
    'wire': flat('wire', (0.02, 0.02, 0.02, 1), 0.6),
    'blue': flat('blue_band', (0.05, 0.18, 0.55, 1), 0.4),
    'green_shop': flat('green_shop', (0.08, 0.45, 0.22, 1), 0.5),
    'sig_off': flat('sig_off', (0.05, 0.05, 0.05, 1), 0.3),
    'sig_green': flat('sig_green', (0.1, 1.0, 0.45, 1), 0.2, emit=12.0),
    'sig_red': flat('sig_red', (1.0, 0.08, 0.05, 1), 0.2, emit=12.0),
}
for k, v in list(M.items()):
    pass

def obj_from_bm(name, bm, mat):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if mat is not None:
        o.data.materials.append(mat)
    return o

def box(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1
        v.co.y = y0 if v.co.y < 0 else y1
        v.co.z = z0 if v.co.z < 0 else z1
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES')
    return obj_from_bm(name, bm, mat)

def plane(name, x0, x1, y0, y1, z, mat):
    bm = bmesh.new()
    vs = [bm.verts.new((x0, y0, z)), bm.verts.new((x1, y0, z)), bm.verts.new((x1, y1, z)), bm.verts.new((x0, y1, z))]
    bm.faces.new(vs)
    return obj_from_bm(name, bm, mat)

def join(objs, name):
    if not objs:
        return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]

REAL = os.path.join(HERE, 'real')
_real_mats = {}
def img_face(x, y0, y1, z0, z1, face, fname):
    """แผ่นภาพป้ายตั้งฉากกับแกน X ที่ตำแหน่ง x หันไปทาง face (+1 = +X)"""
    if fname not in _real_mats:
        m = bpy.data.materials.new('real_' + fname); m.use_nodes = True
        n = m.node_tree.nodes; b = n['Principled BSDF']
        t = n.new('ShaderNodeTexImage'); p = os.path.join(REAL, fname)
        if os.path.exists(p):
            t.image = bpy.data.images.load(p); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.35
        _real_mats[fname] = m
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    if face < 0:
        vs = [bm.verts.new((x, y1, z0)), bm.verts.new((x, y0, z0)), bm.verts.new((x, y0, z1)), bm.verts.new((x, y1, z1))]
    else:
        vs = [bm.verts.new((x, y0, z0)), bm.verts.new((x, y1, z0)), bm.verts.new((x, y1, z1)), bm.verts.new((x, y0, z1))]
    f = bm.faces.new(vs)
    for loop, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = (u, v)
    return obj_from_bm('realsign', bm, _real_mats[fname])

# ---------------- layout ----------------
Y0, Y1 = -210.0, 150.0
NARROW_Y = (-100.0, -80.0)          # ช่วงที่เกาะกลางเรียวเข้า (ต้นทางเหลือ 2 เลน)
NAR_X = 0.9            # ช่วงถนนที่สร้าง
# ผังตามสถานที่จริง (อ้างอิง Street View ต.ค./ธ.ค. 2025 และภาพดาวเทียม ใช้ดูเป็นแบบเท่านั้น)
# ฝั่งเรา 3 เลน | เกาะกลางกว้างใต้ทางยกระดับ (มีช่องกลับรถ + ป้อมตำรวจจราจรปากเกร็ด) | ฝั่งตรงข้าม 3 เลน
ROAD_L, MED_L, MED_R, ROAD_R = -7.5, 4.5, 14.0, 26.0
SW = 4.0
SW_L = 2.6                         # ทางเท้าฝั่งซ้ายแคบ (ตาม Street View)
SOI_L = (-35.0, -27.0)               # ซอยแจ้งวัฒนะ-ปากเกร็ด 32 (ยืนยันจาก Street View: ~30 ม. ก่อนแยก)              # ซอยแจ้งวัฒนะ-ปากเกร็ด 32 (ซ้าย หลังจุดหยุดเล็กน้อย)
SOI_R = (12.0, 24.0)               # ซอยฝั่งตรงข้าม ข้างร้านยาง (ไปเมืองทอง)
UTURN = (12.0, 31.0)               # ช่องเปิดเกาะกลางสำหรับกลับรถ
STOP_R = 34.0                      # เส้นหยุดฝั่งตรงข้าม

# ถนนหลัก + ปากซอย
plane('road', ROAD_L, ROAD_R, Y0, Y1, 0.0, M['asphalt'])
plane('soi_l', -60, ROAD_L, SOI_L[0], SOI_L[1], 0.0, M['asphalt'])
plane('soi_r', ROAD_R, 70, SOI_R[0], SOI_R[1], 0.0, M['asphalt'])

# ทางเท้า + ขอบทางแดงขาว (ซ้าย) / ขาวดำ (เกาะกลาง)
def tile_mat(name='sw_tiles', size=0.4):
    """ทางเท้ากระเบื้องปูนสี่เหลี่ยม 40 ซม. สีเทา มีร่องยาแนว + คราบสกปรกเล็กน้อย"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    co = n.new('ShaderNodeTexCoord')
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.0; br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0 / size
    br.inputs['Brick Width'].default_value = 1.0
    br.inputs['Row Height'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Color1'].default_value = (0.50, 0.50, 0.47, 1)
    br.inputs['Color2'].default_value = (0.56, 0.55, 0.52, 1)
    br.inputs['Mortar'].default_value = (0.30, 0.29, 0.27, 1)
    l.new(co.outputs['Object'], br.inputs['Vector'])
    noi = n.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 0.7; noi.inputs['Detail'].default_value = 6
    l.new(co.outputs['Object'], noi.inputs['Vector'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 0.35
    l.new(br.outputs['Color'], mix.inputs[6]); l.new(noi.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
    l.new(br.outputs['Fac'], bump.inputs['Height']); l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m
M['tiles'] = tile_mat()

def sidewalk(x0, x1, y0, y1):
    box('sidewalk', x0, x1, y0, y1, 0.0, 0.16, M['tiles'])

def striped_curb(x0, x1, y0, y1, h, c1, c2, seg=1.0):
    objs1, objs2 = [], []
    y = y0; i = 0
    while y < y1 - 1e-3:
        ye = min(y1, y + seg)
        (objs1 if i % 2 == 0 else objs2).append(box('curb', x0, x1, y, ye, 0.0, h, c1 if i % 2 == 0 else c2, bevel=0.015))
        y = ye; i += 1
    join(objs1, 'curb_a'); join(objs2, 'curb_b')

for (a, b) in [(Y0, SOI_L[0]), (SOI_L[1], Y1)]:
    sidewalk(ROAD_L - SW_L, ROAD_L - 0.25, a, b)
    striped_curb(ROAD_L - 0.25, ROAD_L, a, b, 0.2, M['red'], M['white'])
for (a, b) in [(Y0, SOI_R[0]), (SOI_R[1], Y1)]:
    sidewalk(ROAD_R + 0.25, ROAD_R + SW, a, b)
    striped_curb(ROAD_R, ROAD_R + 0.25, a, b, 0.2, M['red'], M['white'])
box('median_wide', NAR_X + 0.25, MED_L + 0.3, Y0, NARROW_Y[0], 0.0, 0.25, M['bconc'])
striped_curb(NAR_X, NAR_X + 0.25, Y0, NARROW_Y[0], 0.25, M['black'], M['white'])
for k in range(8):
    t0 = NARROW_Y[0] + k * 2.5; xk = NAR_X + (MED_L - NAR_X) * (k + 1) / 8
    box('median_taper', xk, MED_L + 0.3, t0, t0 + 2.5, 0.0, 0.25, M['bconc'])
    striped_curb(xk - 0.25, xk, t0, t0 + 2.5, 0.25, M['black'], M['white'])
# เกาะกลาง (เว้นช่องกลับรถ) + กระถางต้นไม้
for (a, b) in [(Y0, UTURN[0]), (UTURN[1], Y1)]:
    box('median', MED_L + 0.25, MED_R - 0.25, a, b, 0.0, 0.25, M['bconc'])
    striped_curb(MED_L, MED_L + 0.25, a, b, 0.25, M['black'], M['white'])
    striped_curb(MED_R - 0.25, MED_R, a, b, 0.25, M['black'], M['white'])
    pass

# พุ่มไม้ในกระถาง
def shrub(cx, cy, cz, r):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=r, location=(cx, cy, cz))
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    tex = bpy.data.textures.new('shrubn', 'CLOUDS'); tex.noise_scale = 0.35
    dm = o.modifiers.new('d', 'DISPLACE'); dm.texture = tex; dm.strength = r * 0.6
    o.scale = (1, 1, 0.7)
    o.data.materials.append(M['leaf'])
    return o
for (a, b) in [(Y0, UTURN[0]), (UTURN[1], Y1)]:
    pass

print('TT', '# ---------------- เส้นจราจร', round(time.time()-_T0,1))
# ---------------- เส้นจราจร ----------------
marks_w, marks_y = [], []
def dash_line(x, y0, y1, dash=3.0, gap=6.0, wdt=0.15, mat='w'):
    y = y0
    while y < y1:
        o = plane('mark', x - wdt / 2, x + wdt / 2, y, min(y + dash, y1), 0.006, None)
        (marks_w if mat == 'w' else marks_y).append(o)
        y += dash + gap
# ฝั่งเรา (ซ้าย): เลนกว้าง 3.5 ม.
# ช่วงต้นทาง (~150 ม. ก่อนแยก) ฝั่งเรามี 2 เลน เกาะกลางกว้างขึ้น ขอบเส้นสีส้ม (ตาม Street View)
dash_line((ROAD_L + NAR_X) / 2, Y0, NARROW_Y[0] + 8, 3, 6)
dash_line(NAR_X - 0.35, Y0, NARROW_Y[0], 400, 0, 0.14, 'y')
for x in (-4.1, -0.7):
    dash_line(x, NARROW_Y[1], -30, 3, 6)
    dash_line(x, -30, -0.5, 30, 0)          # เส้นทึบก่อนถึงแยก
for x in (17.8, 21.9):
    dash_line(x, STOP_R + 0.5, STOP_R + 30, 30, 0)
    dash_line(x, STOP_R + 30, Y1, 3, 6)
dash_line(ROAD_L + 0.35, Y0, Y1, 400, 0, 0.12)           # ขอบทางขาว
dash_line(ROAD_R - 0.35, Y0, Y1, 400, 0, 0.12)
for x in (MED_L - 0.25, MED_R + 0.25):                    # เส้นเหลืองข้างเกาะกลาง
    dash_line(x, NARROW_Y[1] if x < 5 else Y0, UTURN[0], 400, 0, 0.12, 'y'); dash_line(x, UTURN[1], Y1, 400, 0, 0.12, 'y')
marks_w.append(plane('stop', ROAD_L + 0.3, MED_L - 0.3, -0.4, 0.0, 0.006, None))
marks_w.append(plane('stop_r', MED_R + 0.3, ROAD_R - 0.3, STOP_R, STOP_R + 0.4, 0.006, None))
for (ya, x0, x1) in [(1.2, ROAD_L + 0.4, MED_L - 0.4), (STOP_R - 4.6, MED_R + 0.4, ROAD_R - 0.4)]:
    x = x0
    while x < x1 - 0.4:                                   # ทางม้าลาย
        marks_w.append(plane('zebra', x, x + 0.5, ya, ya + 3.6, 0.006, None)); x += 1.0
# ลูกศรตรง/กลับรถบนพื้น (แบบง่าย)
def arrow(cx, cy, uturn=False):
    bm = bmesh.new()
    pts = [(-0.18, 0), (0.18, 0), (0.18, 4.4), (0.6, 4.4), (0, 6.4), (-0.6, 4.4), (-0.18, 4.4)]
    vs = [bm.verts.new((cx + px, cy + py, 0.007)) for px, py in pts]
    bm.faces.new(vs)
    return obj_from_bm('arrow', bm, None)
for x in (-5.8, -2.4, 1.2):
    marks_w.append(arrow(x, -14)); marks_w.append(arrow(x, -40))
mw = join(marks_w, 'markings_white'); mw.data.materials.append(M['white'])
my = join(marks_y, 'markings_yellow'); my.data.materials.append(M['yellow'])

print('TT', '# ---------------- ทางยกระดับ', round(time.time()-_T0,1))
# ---------------- ทางยกระดับ ----------------
DECK_X0, DECK_X1, DECK_Z = 2.5, 22.0, 8.2
deck_parts = []
deck_parts.append(box('deck_slab', DECK_X0, DECK_X1, Y0, Y1, DECK_Z + 0.9, DECK_Z + 1.25, M['deckc']))
for gx in [DECK_X0 + 1.2 + 2.3 * k for k in range(int((DECK_X1 - DECK_X0 - 1.2) / 2.3) + 1)]:                       # คานใต้ทาง (ทรงตัว I แบบง่าย)
    deck_parts.append(box('girder', gx - 0.35, gx + 0.35, Y0, Y1, DECK_Z, DECK_Z + 0.9, M['deckc']))
    deck_parts.append(box('girder_f', gx - 0.55, gx + 0.55, Y0, Y1, DECK_Z - 0.12, DECK_Z + 0.08, M['deckc']))
for x0, x1 in ((DECK_X0 - 0.2, DECK_X0 + 0.25), (DECK_X1 - 0.25, DECK_X1 + 0.2)):  # กำแพงกันตก
    deck_parts.append(box('parapet', x0, x1, Y0, Y1, DECK_Z + 1.25, DECK_Z + 2.35, M['conc'], bevel=0.04))
    deck_parts.append(box('parapet_lip', x0 - 0.1, x1 + 0.1, Y0, Y1, DECK_Z + 0.55, DECK_Z + 1.25, M['conc']))
join(deck_parts, 'expressway')
# เสาตอม่อทรง T (เว้นช่วงกลับรถ)
# ของจริง: เสากลมต้นเดียวกลางเกาะ หัวเสารูปตัว T กว้าง (Street View ช่วง 65 ม. และใต้สะพาน)
PIER_X = 9.2
for py in range(-205, 150, 30):
    if UTURN[0] - 2 < py < UTURN[1] + 2:
        continue
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1.1, depth=DECK_Z - 2.4 - 0.25, location=(PIER_X, py, 0.25 + (DECK_Z - 2.65) / 2))
    o = bpy.context.object; o.name = 'pier'; o.data.materials.append(M['deckc'])
    bpy.ops.object.shade_smooth()
    box('pier_cap', DECK_X0 + 0.5, DECK_X1 - 0.5, py - 1.0, py + 1.0, DECK_Z - 1.4, DECK_Z - 0.12, M['deckc'], bevel=0.08)
    # หัวเสาเรียวลง
    box('pier_haunch', 3.0, 15.4, py - 1.1, py + 1.1, DECK_Z - 2.4, DECK_Z - 1.4, M['deckc'], bevel=0.1)

# ---------------- ป้อมตำรวจใต้ทางยกระดับ (ช่องกลับรถ) ----------------
def police_booth(cx, cy):
    """ป้อมตำรวจจราจรปากเกร็ด: อาคารปูนขาวชั้นเดียว แถบกระจกสีเข้มรอบ ป้ายแถบน้ำเงิน"""
    hx, hy = 2.3, 2.8
    box('booth_base', cx - hx - 0.2, cx + hx + 0.2, cy - hy - 0.2, cy + hy + 0.2, 0.0, 0.3, M['bconc'])
    box('booth_body', cx - hx, cx + hx, cy - hy, cy + hy, 0.3, 3.4, M['whitepl'])
    box('booth_glass', cx - hx - 0.03, cx + hx + 0.03, cy - hy - 0.03, cy + hy + 0.03, 1.4, 2.6, M['glass'])
    box('booth_band', cx - hx - 0.06, cx + hx + 0.06, cy - hy - 0.06, cy + hy + 0.06, 2.75, 3.15, M['blue'])
    img_face(cx - hx - 0.08, cy - hy + 0.1, cy + hy - 0.1, 2.77, 3.13, -1, 'police_band.jpg')
    box('booth_roof', cx - hx - 0.35, cx + hx + 0.35, cy - hy - 0.35, cy + hy + 0.35, 3.4, 3.65, M['whitepl'], bevel=0.04)
police_booth(7.4, UTURN[1] + 3.6)

# ---------------- เสาไฟจราจรแขนยื่น ----------------
SIGNALS = []
def signal(px, py, arm_to, face):  # face = +1 หันไป +Y, -1 หันไป -Y
    SIGNALS.append({'px': px, 'py': py, 'arm_to': arm_to, 'face': face})
    box('sig_pole', px - 0.13, px + 0.13, py - 0.13, py + 0.13, 0.0, 6.4, M['steel'], bevel=0.05)
    x0, x1 = sorted((px, arm_to))
    box('sig_arm', x0, x1, py - 0.08, py + 0.08, 6.0, 6.18, M['steel'])
    for hx in (arm_to + (1.8 if arm_to < px else -1.8), (px + arm_to) / 2):
        box('sig_head', hx - 0.22, hx + 0.22, py - 0.15, py + 0.15, 4.95, 5.95, M['dark'], bevel=0.03)
        for k, mat in enumerate(('sig_off', 'sig_off', 'sig_green')):
            z = 5.75 - k * 0.32
            bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.04, location=(hx, py - face * 0.16, z), rotation=(math.pi / 2, 0, 0))
            bpy.context.object.data.materials.append(M[mat])
# เสาไฟจราจรแขนยื่นอยู่เลยทางม้าลาย ฝั่งซ้าย (ตามภาพจริง)
signal(ROAD_L - 0.8, 7.0, 3.0, -1)
box('xsign_pole', ROAD_L - 1.3, ROAD_L - 1.22, 6.2, 6.28, 0, 2.6, M['steel'])
box('xsign', ROAD_L - 1.3, ROAD_L - 1.24, 5.8, 6.7, 2.0, 2.9, flat('sign_blue', (0.05, 0.25, 0.65, 1), 0.4))
signal(ROAD_R + 0.8, STOP_R + 1.0, MED_R + 1.0, 1)

print('TT', '# ---------------- เสาไฟฟ้า + ', round(time.time()-_T0,1))
# ---------------- เสาไฟฟ้า + สายไฟ ----------------
def concrete_pole(x, y, h=9.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.17, depth=h, location=(x, y, h / 2))
    o = bpy.context.object; o.data.materials.append(M['conc'])
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.object.mode_set(mode='OBJECT')
    o.scale = (1, 1, 1)
    # คอนสายไฟ
    for z in (h - 0.4, h - 1.4):
        box('xarm', x - 0.9, x + 0.9, y - 0.06, y + 0.06, z - 0.06, z + 0.06, M['conc'])
    box('transformer', x + 0.2, x + 0.75, y - 0.3, y + 0.3, h - 3.4, h - 2.4, M['steel']) if random.random() < 0.3 else None
    return [(x - 0.8, y, h - 0.35), (x - 0.3, y, h - 0.35), (x + 0.3, y, h - 0.35), (x + 0.8, y, h - 0.35),
            (x - 0.7, y, h - 1.35), (x + 0.7, y, h - 1.35)]
def wire(p0, p1, sag=0.6):
    cu = bpy.data.curves.new('wire', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012; cu.bevel_resolution = 1
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    a, b = Vector(p0), Vector(p1); m = (a + b) / 2 - Vector((0, 0, sag * 2))
    for bp, co in zip(sp.bezier_points, (a, m, b)):
        bp.co = co; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('wire', cu); sc.collection.objects.link(o); o.data.materials.append(M['wire'])
pole_y = list(range(-204, 150, 26))
for side_x in (ROAD_L - 0.7, ROAD_R + 0.7):
    prev = None
    for py in pole_y:
        if SOI_L[0] - 1 < py < SOI_L[1] + 1 and side_x < 0:
            continue
        if SOI_R[0] - 1 < py < SOI_R[1] + 1 and side_x > 0:
            continue
        pts = concrete_pole(side_x, py + random.uniform(-1, 1))
        if prev:
            for a, b in zip(prev, pts):
                wire(a, b, random.uniform(0.35, 0.8))
            for k in range(10 if side_x < 0 else 3):  # สายสื่อสารเพิ่มเติม (ระโยงระยาง)
                a = Vector(prev[4]) + Vector((random.uniform(-0.35, 0.35), 0, -0.8 - k * 0.12))
                b = Vector(pts[4]) + Vector((random.uniform(-0.35, 0.35), 0, -0.8 - k * 0.12))
                wire(a, b, random.uniform(0.6, 1.2))
        prev = pts

# ก้อนสายไฟพันที่เสาฝั่งซ้าย (ช่วงตึกแถว)
for py in pole_y:
    if -115 < py < -20:
        for k in range(3):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=random.uniform(0.35, 0.6),
                location=(ROAD_L - 0.7 + random.uniform(-0.2, 0.2), py + random.uniform(-0.8, 0.8), random.uniform(5.2, 7.2)))
            o = bpy.context.object; o.scale = (0.6, 1.6, 0.7); o.data.materials.append(M['wire'])
print('TT', '# ---------------- อาคาร', round(time.time()-_T0,1))
# ---------------- อาคาร ----------------
def facade_material(name, color):
    m = pbr(name, 'plastered_wall_02', 2.5, color, 1.0, 0.5, var=0.15)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    if not b.inputs['Base Color'].links:
        return m
    src = b.inputs['Base Color'].links[0].from_socket
    # คราบน้ำฝนไหลเป็นทางยาวแนวตั้ง + มุมอับแสงหมองลง
    co = n.new('ShaderNodeTexCoord'); mpp = n.new('ShaderNodeMapping'); mpp.inputs['Scale'].default_value = (1.6, 1.6, 0.08)
    l.new(co.outputs['Object'], mpp.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
    l.new(mpp.outputs[0], nz.inputs[0])
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[0].color = (0.55, 0.52, 0.48, 1); ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    l.new(nz.outputs['Fac'], ramp.inputs[0])
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 0.85
    l.new(src, mul.inputs[6]); l.new(ramp.outputs[0], mul.inputs[7])
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.6
    mul2 = n.new('ShaderNodeMix'); mul2.data_type = 'RGBA'; mul2.blend_type = 'MULTIPLY'; mul2.inputs[0].default_value = 0.6
    l.new(mul.outputs[2], mul2.inputs[6]); l.new(ao.outputs['AO'], mul2.inputs[7])
    l.new(mul2.outputs[2], b.inputs['Base Color'])
    return m
COLORS = [(0.93, 0.89, 0.80, 1), (0.86, 0.87, 0.86, 1), (0.92, 0.86, 0.75, 1), (0.80, 0.84, 0.86, 1),
          (0.95, 0.93, 0.88, 1), (0.88, 0.80, 0.72, 1), (0.78, 0.82, 0.76, 1)]
FAC = [facade_material(f'fac{i}', c) for i, c in enumerate(COLORS)]
SIGN_COLS = [(0.8, 0.05, 0.05, 1), (0.05, 0.25, 0.7, 1), (0.95, 0.75, 0.05, 1), (0.1, 0.5, 0.2, 1), (0.95, 0.95, 0.95, 1), (0.9, 0.35, 0.05, 1)]
SIGNS = [flat(f'sign{i}', c, 0.45) for i, c in enumerate(SIGN_COLS)]
SIGN_DIR = os.path.join(HERE, 'signs')
SIGN_IMG = []
if os.path.isdir(SIGN_DIR):
    for f in sorted(os.listdir(SIGN_DIR)):
        m = bpy.data.materials.new('signimg_' + f); m.use_nodes = True
        n = m.node_tree.nodes; b = n['Principled BSDF']
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(SIGN_DIR, f))
        m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.4
        SIGN_IMG.append(m)

def sign_face(fx, y0, y1, z0, z1, face, mat):
    """แผ่นป้ายหันเข้าถนน พร้อม UV ให้ภาพตัวหนังสืออ่านจากถนนได้"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    x = fx + face * 0.145
    if face < 0:
        vs = [bm.verts.new((x, y1, z0)), bm.verts.new((x, y0, z0)), bm.verts.new((x, y0, z1)), bm.verts.new((x, y1, z1))]
    else:
        vs = [bm.verts.new((x, y0, z0)), bm.verts.new((x, y1, z0)), bm.verts.new((x, y1, z1)), bm.verts.new((x, y0, z1))]
    f = bm.faces.new(vs)
    for loop, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = (u, v)
    return obj_from_bm('signface', bm, mat)


AWN = [flat(f'awn{i}', c, 0.6) for i, c in enumerate([(0.65, 0.08, 0.06, 1), (0.1, 0.3, 0.6, 1), (0.85, 0.65, 0.1, 1), (0.25, 0.45, 0.25, 1)])]

def ac_unit(x, y, z, face):
    box('ac', x - 0.12 * face if face > 0 else x, x if face > 0 else x + 0.12, y - 0.42, y + 0.42, z, z + 0.55, M['whitepl'])
    # ช่องลม
    box('ac_fan', x + 0.005 * face, x + 0.01 * face if face > 0 else x - 0.005, y - 0.25, y + 0.15, z + 0.08, z + 0.47, M['dark'])

def shophouse_unit(fx, y0, y1, floors, face, mat, depth=14.0):
    """ตึกแถว 1 คูหา: fx = แนวหน้าตึก, face = +1 หันไป +X (ฝั่งซ้ายของถนน)"""
    fh = 3.4
    h = 3.8 + (floors - 1) * fh
    back = fx - face * depth
    x0, x1 = sorted((back, fx))
    box('shop_body', x0, x1, y0, y1, 0.0, h, mat)
    box('shop_parapet', x0, x1, y0 - 0.02, y1 + 0.02, h, h + 0.9, mat)
    # ชั้นล่าง: ประตูเหล็กม้วน/หน้าร้าน
    ins = 0.25 * face
    gx0, gx1 = sorted((fx - ins, fx + 0.01 * face))
    box('shop_front', gx0, gx1, y0 + 0.3, y1 - 0.3, 0.0, 3.2, M['iron'] if random.random() < 0.45 else M['glass'])
    # กันสาด + ป้ายร้าน
    ax0, ax1 = sorted((fx, fx + face * 1.3))
    box('awning', ax0, ax1, y0 + 0.1, y1 - 0.1, 3.3, 3.45, random.choice(AWN))
    sx0, sx1 = sorted((fx + face * 0.02, fx + face * 0.14))
    box('signboard', sx0, sx1, y0 + 0.2, y1 - 0.2, 3.55, 4.4, random.choice(SIGNS))
    if SIGN_IMG and random.random() < 0.85:
        sign_face(fx, y0 + 0.22, y1 - 0.22, 3.58, 4.37, face, random.choice(SIGN_IMG))
    # ชั้นบน: หน้าต่าง + กรอบ + แอร์
    for f in range(1, floors):
        z = 3.8 + (f - 1) * fh
        for wy0, wy1 in ((y0 + 0.5, (y0 + y1) / 2 - 0.25), ((y0 + y1) / 2 + 0.25, y1 - 0.5)):
            wx0, wx1 = sorted((fx - face * 0.12, fx + face * 0.005))
            box('window', wx0, wx1, wy0, wy1, z + 0.9, z + 2.5, M['glass'])
            fx0, fx1 = sorted((fx, fx + face * 0.08))
            box('win_sill', fx0, fx1, wy0 - 0.05, wy1 + 0.05, z + 0.82, z + 0.9, mat)
            box('win_head', fx0, fx1, wy0 - 0.05, wy1 + 0.05, z + 2.5, z + 2.62, mat)
            # เหล็กดัด
            for k in range(5):
                gy = wy0 + (wy1 - wy0) * (k + 0.5) / 5
                bx0, bx1 = sorted((fx + face * 0.03, fx + face * 0.06))
                box('grille', bx0, bx1, gy - 0.012, gy + 0.012, z + 0.9, z + 2.5, M['dark'])
        if random.random() < 0.7:
            ac_unit(fx + face * 0.12, y0 + random.uniform(0.6, 1.0), z + 0.1, face)
        # คิ้วแบ่งชั้น
        cx0, cx1 = sorted((fx, fx + face * 0.18))
        box('floor_band', cx0, cx1, y0, y1, z - 0.15, z + 0.05, mat)
    # ถังน้ำ/เสาอากาศบนหลังคา
    if random.random() < 0.35:
        cxr = fx - face * random.uniform(3, 8); cyr = (y0 + y1) / 2
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.55, depth=1.3, location=(cxr, cyr, h + 0.9 + 0.65))
        bpy.context.object.data.materials.append(M['whitepl' if random.random() < 0.5 else 'steel'])
    # เสาแบ่งคูหา
    px0, px1 = sorted((fx, fx + face * 0.1))
    box('pilaster', px0, px1, y0, y0 + 0.25, 0, h + 0.9, mat)

def shophouse_row(fx, y0, y1, face, floors=(4, 5)):
    y = y0
    while y < y1 - 3.5:
        n = random.randint(2, 5)
        mat = random.choice(FAC)
        fl = random.choice(floors)
        for k in range(n):
            if y + 4.2 > y1:
                break
            shophouse_unit(fx, y, y + 4.2, fl, face, mat)
            y += 4.2
        y += random.choice((0.0, 0.0, 0.3))

FRONT_L = ROAD_L - SW_L
FRONT_R = ROAD_R + SW
shophouse_row(FRONT_L, -114.0, SOI_L[0] - 0.5, +1, floors=(3, 4))
# ป้ายโฆษณาบนหลังคาตึกแถวใกล้แยก
box('bb_post', FRONT_L - 6, FRONT_L - 5.7, -45, -44.7, 14.0, 18.0, M['steel'])
box('bb_post2', FRONT_L - 6, FRONT_L - 5.7, -38.3, -38.0, 14.0, 18.0, M['steel'])
box('billboard', FRONT_L - 5.6, FRONT_L - 5.4, -46.5, -36.5, 16.0, 20.5, flat('bb_face', (0.85, 0.85, 0.82, 1), 0.5))
shophouse_row(FRONT_L, 44.0, Y1, +1)
shophouse_row(FRONT_R + 6, Y0, -30, -1, floors=(1, 2))
shophouse_row(FRONT_R, -30, -20, -1)
# ฝั่งตรงข้ามเลยช่องกลับรถ: ของจริงโล่ง เห็นท้องฟ้า อาคารเตี้ย 1-2 ชั้นตั้งลึกเข้าไป + ต้นไม้
shophouse_row(FRONT_R + 22, SOI_R[1] + 12, 70, -1, floors=(1, 2))
shophouse_row(FRONT_R, 70, Y1, -1)

print('TT', '# โกดัง/โชว์รูมให้เช่า', round(time.time()-_T0,1))
# โกดัง/โชว์รูมให้เช่า หัวมุมซ้ายก่อนเข้าซอย
def gable(name, x0, x1, y0, y1, ze, zr, mat, t=0.12):
    """หลังคาจั่ว สันตามแกน Y"""
    xm = (x0 + x1) / 2; bm = bmesh.new()
    for (xa, xb) in ((x0 - 0.4, xm), (xm, x1 + 0.4)):
        za = ze if xa < xm else zr; zb = zr if xa < xm else ze
        vs = [bm.verts.new(c) for c in ((xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za),
                                        (xa, y0, za + t), (xb, y0, zb + t), (xb, y1, zb + t), (xa, y1, za + t))]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([vs[k] for k in f])
    return obj_from_bm(name, bm, mat)

ROOF_L = flat('roof_light', (0.62, 0.64, 0.66, 1), 0.35, 0.6)
SKY_L = flat('skylight', (0.95, 0.96, 0.97, 1), 0.2, 0.0, 0.0, 0.12, 0.0)
def open_shed(fx, y0, y1):
    """โรงเรือนโครงเหล็กโล่ง หลังคาจั่ว 2 ช่วง ลานปูนหน้า รั้วเหล็กบนกำแพงเตี้ย ป้ายผ้าแดง 'ให้เช่า' (ตาม Street View)"""
    box('shed_yard', fx - 44, fx, y0, y1, 0.0, 0.06, M['yard'])
    sx0, sx1 = fx - 40, fx - 10                       # ตัวโรงเรือน (ถอยจากรั้ว ~10 ม.)
    for py in [y0 + 1 + k * 8.0 for k in range(int((y1 - y0 - 2) / 8) + 1)]:
        for px in (sx0, (sx0 + sx1) / 2, sx1):
            box('shed_col', px - 0.18, px + 0.18, py - 0.18, py + 0.18, 0, 7.0, M['steel'])
    box('shed_beam', sx1 - 0.2, sx1 + 0.2, y0 + 0.8, y1 - 0.8, 6.6, 7.0, M['steel'])
    for (a, b) in ((sx0, (sx0 + sx1) / 2), ((sx0 + sx1) / 2, sx1)):
        for ky0, ky1 in zip([y0 + 0.5] + [k + 1.6 for k in range(int(y0) + 4, int(y1) - 2, 6)], [k for k in range(int(y0) + 4, int(y1) - 2, 6)] + [y1 - 0.5]):
            gable('shed_roof', a, b, ky0, ky1, 7.0, 8.6, ROOF_L)
        for ky in range(int(y0) + 4, int(y1) - 2, 6):
            box('skylight', a + 1.0, b - 1.0, ky, ky + 1.6, 7.2, 8.5, SKY_L)
    box('shed_back', sx0 - 0.3, sx0, y0 + 0.5, y1 - 0.5, 0, 7.0, M['iron'])
    box('shed_floor', sx0, sx1, y0 + 0.5, y1 - 0.5, 0.06, 0.12, M['yard'])
    # อาคารสำนักงานขาวท้ายโรงเรือน (ฝั่งใกล้แยก)
    box('shed_office', sx0 + 2, sx1 + 2, y1 - 9, y1 + 0.5, 0, 6.5, M['whitepl'])
    # รั้ว: กำแพงเตี้ย + ราวเหล็ก + ประตูเปิดกว้างตรงกลาง
    gate0, gate1 = (y0 + y1) / 2 - 7, (y0 + y1) / 2 + 7
    for gy in (gate0, gate1):
        box('gate_post', fx - 0.5, fx - 0.2, gy - 0.15, gy + 0.15, 0, 1.9, M['red'])
    for (a, b) in ((y0, gate0), (gate1, y1)):
        box('fence_wall', fx - 0.45, fx - 0.2, a, b, 0, 0.7, M['whitepl'])
        box('fence_rail', fx - 0.36, fx - 0.3, a, b, 1.55, 1.62, M['steel'])
        for py in [a + 0.15 * k for k in range(int((b - a) / 0.15))]:
            box('fence_bar', fx - 0.35, fx - 0.31, py - 0.012, py + 0.012, 0.7, 1.6, M['steel'])
    # ป้ายผ้าแดง 'ให้เช่า' ที่รั้วและหน้าโรงเรือน
    for (yy, zz, xx) in ((gate0 - 6, 1.7, fx - 0.5), (gate1 + 4, 1.7, fx - 0.5), (y0 + 10, 5.0, sx1 + 0.25), (y1 - 14, 5.0, sx1 + 0.25)):
        box('banner_bg', xx - 0.03, xx, yy - 1.2, yy + 1.2, zz, zz + 0.9, M['red'])
        img_face(xx + 0.01, yy - 1.18, yy + 1.18, zz + 0.02, zz + 0.88, +1, 'for_rent_red.jpg')
    # ศาลพระภูมิหัวมุมลาน
    box('shrine_base', fx - 3.0, fx - 2.5, y0 + 1.5, y0 + 2.0, 0.06, 1.4, M['whitepl'])
    box('shrine', fx - 3.15, fx - 2.35, y0 + 1.35, y0 + 2.15, 1.4, 2.2, M['yellow'], bevel=0.04)
# หัวมุมซอยฝั่งแยก: ตึกแถวร้านจักรยาน/อะไหล่ (Street View) แล้วจึงเป็นโรงเรือน
shophouse_row(FRONT_L, SOI_L[1] + 0.5, SOI_L[1] + 7.0, +1)
open_shed(FRONT_L, SOI_L[1] + 7.5, 42.0)
# อาคารเรียงสองฝั่งซอย 32
for side in (-1, +1):
    yb = SOI_L[0] - 0.5 if side < 0 else SOI_L[1] + 0.5
    x = FRONT_L - 12
    while x > FRONT_L - 70:
        w_ = random.uniform(4, 8); h_ = random.choice((7.5, 10.9, 14.3))
        y_a, y_b = (yb - 12, yb) if side < 0 else (yb, yb + 12)
        box('soi_bldg', x - w_, x, y_a, y_b, 0, h_, random.choice((M['whitepl'], M['facade'] if 'facade' in M else M['whitepl'])))
        for z in [2.0 + 3.4 * k for k in range(int(h_ / 3.4))]:
            yf = y_b + 0.02 if side < 0 else y_a - 0.02
            box('soi_win', x - w_ + 0.8, x - 0.8, min(yf, yf + 0.05 * side), max(yf, yf + 0.05 * side), z + 1.2, z + 2.6, M['glass'])
        x -= w_ + random.uniform(0, 0.6)

print('TT', '# ที่ดินว่าง', round(time.time()-_T0,1))
# ที่ดินว่าง ล้อมรั้ว ช่วงต้นทาง (~150 ม. ก่อนแยก)
grass = flat('grass', (0.18, 0.26, 0.08, 1), 0.9)
box('lot_grass', FRONT_L - 40, FRONT_L, Y0, -116.0, 0.0, 0.08, grass)
for py in [Y0 + 2.5 * k for k in range(int((-116 - Y0) / 2.5) + 1)]:
    box('lot_post', FRONT_L - 0.25, FRONT_L - 0.1, py - 0.06, py + 0.06, 0, 1.8, M['conc'])
LOT_TREES = [(FRONT_L - random.uniform(3, 14), random.uniform(-205, -122)) for _ in range(10)]
condo_x = FRONT_L - 38
box('condo', condo_x - 14, condo_x + 14, -215, -185, 0, 78, M['whitepl'])
for z in range(4, 76, 3):
    box('condo_win', condo_x + 14, condo_x + 14.05, -214, -186, z, z + 1.7, M['glass'])
    box('condo_balc', condo_x + 14, condo_x + 14.8, -214, -186, z - 0.2, z, M['whitepl'])
    box('condo_winN', condo_x - 13, condo_x + 13, -185, -184.95, z, z + 1.7, M['glass'])
signal(ROAD_L - 0.8, -196.0, NAR_X - 1.0, +1)
for zz in (0.5, 1.0, 1.5):
    box('lot_wire', FRONT_L - 0.2, FRONT_L - 0.17, Y0, -116.0, zz, zz + 0.02, M['steel'])
# ร้านยางอาคารสีเขียว หัวมุมซอย 33 (ตรงข้ามจุดกลับรถ)
def tyre_shop(fx, y0, y1):
    """ร้านยางหัวมุม: อาคารชั้นเดียวสูง ป้ายแผงสีเขียวใหญ่ด้านบน อู่เปิดโล่งด้านขวา"""
    gr = flat('tp_green', (0.04, 0.42, 0.13, 1), 0.45)
    box('tp_body', fx, fx + 16, y0, y1, 0, 8.4, M['whitepl'])
    box('tp_fascia', fx - 0.6, fx + 1.0, y0 - 0.3, y1 + 0.3, 3.4, 8.8, gr, bevel=0.03)
    img_face(fx - 0.61, y0 - 0.2, y1 + 0.2, 4.6, 8.7, -1, 'tyreplus_fascia.jpg')
    img_face(fx - 0.61, y0 - 0.2, y1 + 0.2, 3.5, 4.5, -1, 'tyreplus_band.jpg')
    # หน้าร้านกระจกครึ่งซ้าย อู่ซ่อมเปิดโล่งครึ่งขวา
    mid = y0 + (y1 - y0) * 0.6
    box('tp_glass', fx + 0.3, fx + 0.4, y0 + 0.4, mid, 0, 3.4, M['glass2'])
    box('tp_bay', fx + 0.5, fx + 15.5, mid + 0.3, y1 - 0.3, 0.05, 3.4, M['dark'])
    box('tp_floor', fx - 4, fx + 15, y0, y1, 0.0, 0.17, M['yard'])
    # ป้ายตั้งพื้นสีเขียว + ศาลพระภูมิ
    box('tp_stand', fx - 3.2, fx - 3.0, y1 - 1.4, y1 + 0.2, 0.17, 2.2, gr)
    box('shrine_base', fx - 2.6, fx - 2.0, y1 + 0.6, y1 + 1.2, 0.17, 1.4, M['whitepl'])
    box('shrine', fx - 2.75, fx - 1.85, y1 + 0.45, y1 + 1.35, 1.4, 2.2, M['yellow'], bevel=0.04)
box('tp_apron', FRONT_R, 46.0, -10.0, 26.0, 0.0, 0.06, M['asphalt'])
tyre_shop(46.0, -1.0, 21.0)
for k in range(14):
    a = math.radians(-90 + k * 7)
    cxx, cyy = 31.5 + 6.0 * math.cos(a) * 0.0 + 6.0 * (1 - math.cos(a)) * 0.0, 0
    x = 30.5 + k * 0.9; y = 4.2 + 0.02 * k * k
    box('cornercurb', x, x + 0.85, y, y + 0.3, 0, 0.25, M['red'] if k % 2 else M['whitepl'])
# ตึกสีขาว 5 ชั้นข้างร้านยาง และอาคารให้เช่าด้านซ้าย
box('white5', 46.5, 62, -19.0, -1.6, 0, 17.5, M['whitepl'])
for z in range(4, 17, 3):
    box('w5win', 46.45, 46.5, -18, -2.5, z, z + 1.6, M['glass'])
box('rent2', 46.5, 60, 21.6, 33.0, 0, 7.0, M['whitepl'])
for z in (1.0, 5.0):
    box('r2win', 46.45, 46.5, 22.5, 32, z, z + 2.4, M['glass'])
img_face(46.4, 24.0, 30.5, 5.2, 6.6, -1, 'for_rent_red.jpg')
# อาคารสูงด้านหลัง
for i in range(14):
    side = random.choice((-1, 1))
    bx = side * random.uniform(65, 110); by = random.uniform(Y0 + 30, Y1 + 80)
    w_ = random.uniform(14, 26); d_ = random.uniform(14, 26); h_ = random.uniform(8, 16)
    box('bg_bld', bx - w_ / 2, bx + w_ / 2, by - d_ / 2, by + d_ / 2, 0, h_, random.choice(FAC))
    for z in range(4, int(h_) - 2, 3):
        box('bg_win', bx - w_ / 2 - 0.02 if side > 0 else bx + w_ / 2 - 0.01, bx - w_ / 2 + 0.01 if side > 0 else bx + w_ / 2 + 0.02,
            by - d_ / 2 + 1, by + d_ / 2 - 1, z, z + 1.3, M['glass'])

print('TT', '# ---------------- ต้นไม้', round(time.time()-_T0,1))
# ---------------- ต้นไม้ / ของประกอบ (โมเดล CC BY) ----------------
ENV = OPT.get('env', os.path.dirname(HERE))  # โมเดล env_*.glb อยู่ในโฟลเดอร์ Downloads
def import_glb(fname, loc, rotz=0.0, target_h=None, target_len=None, hide_pat=None):
    path = os.path.join(ENV, fname)
    if not os.path.exists(path):
        print('missing', fname); return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    emp = bpy.data.objects.new(fname, None); sc.collection.objects.link(emp)
    for o in new:
        if o.parent is None:
            o.parent = emp
        if hide_pat and hide_pat(o):
            o.hide_render = True
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in new:
        if o.type == 'MESH' and not o.hide_render:
            for v in o.bound_box:
                p = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
    size = mx - mn
    k = 1.0
    if target_h:
        k = target_h / max(size.z, 1e-6)
    elif target_len:
        k = target_len / max(size.x, size.y)
    emp.scale = (k, k, k)
    c = (mn + mx) / 2
    emp.rotation_euler.z = rotz
    bpy.context.view_layer.update()
    # วางให้ฐานติดพื้นที่ตำแหน่ง loc
    off = Matrix.Rotation(rotz, 4, 'Z') @ (Vector((c.x, c.y, mn.z)) * k)
    emp.location = Vector(loc) - off
    return emp

for (tx, ty) in LOT_TREES:
    import_glb('env_tree44.glb', (tx, ty, 0.08), random.uniform(0, 6.28), target_h=random.uniform(8, 12))
for ty in range(-200, -40, 18):
    import_glb('env_tree44.glb', (FRONT_R + random.uniform(1, 5), ty + random.uniform(-4, 4), 0.1), random.uniform(0, 6.28), target_h=random.uniform(7, 10))
for ty in (50, 72, 104, 136):
    import_glb('env_tree44.glb', (ROAD_L - 2.2, ty, 0.16), random.uniform(0, 6.28), target_h=random.uniform(8, 10.5))
for ty in (-140, -96, -60, 52, 90, 128):
    import_glb('env_tree44.glb', (ROAD_R + 2.2, ty, 0.16), random.uniform(0, 6.28), target_h=random.uniform(8, 10.5))
for ty in (36, 44, 52, 61):
    import_glb('env_tree44.glb', (FRONT_R + random.uniform(4, 14), ty, 0.1), random.uniform(0, 6.28), target_h=random.uniform(7, 9.5))
for jy in (UTURN[0] - 1.4, UTURN[1] + 1.4):
    import_glb('env_jersey55.glb', (MED_L + 1.2, jy, 0.25), math.pi / 2, target_len=2.0, hide_pat=lambda o: 'Plane' in o.name or 'ground' in o.name.lower())

print('TT', '# ---------------- รถจอดประกอบ', round(time.time()-_T0,1))
# ---------------- รถจอดประกอบฉาก ----------------
MODELS = os.path.join(HERE, 'models')
def car(fname, loc, rotz, length):
    path = os.path.join(MODELS, fname)
    if not os.path.exists(path):
        return
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    emp = bpy.data.objects.new(fname, None); sc.collection.objects.link(emp)
    for o in new:
        if o.parent is None:
            o.parent = emp
        if 'shadow' in o.name.lower() or (o.active_material and 'shadow' in o.active_material.name.lower()):
            o.hide_render = True
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in new:
        if o.type == 'MESH' and not o.hide_render:
            for v in o.bound_box:
                p = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
    size = mx - mn; k = length / max(size.x, size.y)
    emp.scale = (k, k, k); emp.rotation_euler.z = rotz; bpy.context.view_layer.update()
    c = (mn + mx) / 2
    emp.location = Vector(loc) - Matrix.Rotation(rotz, 4, 'Z') @ (Vector((c.x, c.y, mn.z)) * k)
# มอเตอร์ไซค์จอดหน้าร้าน
for k in range(14):
    yy = random.uniform(-110, SOI_L[0] - 3)
    car('dio.glb', (FRONT_L + 1.2, yy, 0.16), math.radians(random.choice((0, 180)) + random.uniform(-25, 25)), 1.78)
# รถในฉากตัวอย่าง (ในเกมจริงเป็นรถที่วิ่งได้)
car('dmax.glb', (-2.4, -14.0, 0), math.radians(90), 5.27)
car('city.glb', (-2.4, 55.0, 0), math.radians(90), 4.44)
car('hiace.glb', (20.0, 45.0, 0), math.radians(-90), 4.84)
for (cx_, cy_, mdl, ln) in ((6.8, -62, 'dmax.glb', 5.27), (6.8, -55.5, 'city.glb', 4.44), (11.8, -60, 'city.glb', 4.44), (11.8, -48, 'dmax.glb', 5.27), (6.8, -40, 'hiace.glb', 4.84)):
    car(mdl, (cx_, cy_, 0.25), math.radians(90 if cx_ < 9 else -90), ln)
car('city.glb', (17.8, 6.0, 0), math.radians(-90), 4.44)

print('TT', '# ---------------- กล้อง', round(time.time()-_T0,1))
# ---------------- กล้อง + เรนเดอร์ ----------------
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens_unit = 'FOV'; cam.data.angle = math.radians(float(OPT.get('fov', 90))); cam.data.clip_end = 1500
SHOTLIST = {
    # เทียบกับ Street View จุดด่าน 1 (หันตามถนน 302°) และมองข้ามไปช่องกลับรถ/ร้านยาง
    'sv_forward': ((-4.2, -4.0, 2.4), (-9.38, 15.32, 2.4)),
    'sv_left': ((-4.2, -4.0, 2.4), (-23.52, 1.18, 2.6)),
    'sv_65r': ((-4.2, -65.0, 2.4), (15.4, -68.5, 2.8)),
    'sv_soi32': ((-4.2, -30.0, 2.4), (-23.0, -36.5, 2.8)),
    'sv_150': ((-3.0, -150.0, 2.4), (-2.0, -170.0, 2.3)),
    'sv_65': ((-4.2, -65.0, 2.4), (-7.0, -85.0, 3.4)),
    'sv_back': ((-4.2, -4.0, 2.4), (-17.06, -19.32, 3.4)),
    'sv_right': ((1.2, -4.0, 2.4), (31, 8, 3.0)),
    'sv_tyreplus': ((28.7, 1.3, 2.5), (47.2, 8.8, 4.0)),
    'sv_uturn': ((-2.5, 25.5, 2.5), (17.5, 27.5, 2.2)),
    'pov_stop': ((1.2, -1.0, 1.38), (8, 20, 1.2)),
}
SHOT_EV = {'sv_uturn': 0.8, 'sv_forward': 0.2, 'pov_stop': 0.2}
outdir = OPT.get('out', os.path.join(HERE, 'shots')); os.makedirs(outdir, exist_ok=True)
times = []
for name, (pos, look) in SHOTLIST.items():
    if SHOTS != 'all' and name not in SHOTS.split(','):
        continue
    cam.location = pos
    d = Vector(look) - Vector(pos); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    # ปรับรับแสงแบบกล้องจริง (auto exposure) : มุมที่อยู่ใต้สะพานเปิดรับแสงมากขึ้น เหมือน Street View
    sc.view_settings.exposure = float(OPT.get('ev_' + name, SHOT_EV.get(name, 0.0)))
    sc.render.filepath = os.path.join(outdir, f'{name}.png')
    t = time.time(); bpy.ops.render.render(write_still=True); times.append(f'{name} {time.time() - t:.1f}s')
open(os.path.join(outdir, 'times.txt'), 'w').write('\n'.join(times))
if OPT.get('save', '1') == '1':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'junction.blend'))
print('DONE', times)
