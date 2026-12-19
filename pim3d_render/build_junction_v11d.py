# v11d (dev02 r8, 12 ธ.ค. 2026): = v11c + แก้ tester02 r7 (โคมไฟถนน/พื้นรอบนอก/สีตึก/ไฟจราจรท้ายฉาก/เกาะกลาง) — สร้างจาก v11c ด้วย qa/dev02/r8/make_v11d.py
#     ผังถนน เลน ช่องกลับรถ เส้นหยุด ไฟจราจรด่าน 1 สายสีชมพู เท่า v11c ทุกค่า ; เปลี่ยน manifest.signals[2].py −196 -> −170 (sig150=v10 = เดิม)
#     ไม่มีภาพถ่าย/ตัวหนังสือ/โลโก้ใหม่ ; ภาพพื้นรอบนอกสร้างด้วย numpy ในสคริปต์นี้ (real/ground_far_v11d.png)
# v11c (dev02 r7, 10 ธ.ค. 2026): = v11 (รอบ 6b) + หน้าตึก procedural สีอิ่ม/คราบ + จุดไฟเรืองแสง (manifest.lights) — สร้างจาก v11 ด้วย qa/dev02/r7/make_v11c.py
#     ผัง/เส้นทาง/ถนนเท่า v11 ทุกค่า ; ตึก v10 รัศมี ~60 ม. คงสี/ผัง (เพิ่มคราบจาง + หลอดไฟหน้าร้าน ปิดได้ด้วย v10lights=0)
#     ไม่มีไฟล์ภาพใหม่ ไม่มีภาพถ่าย ไม่มีตัวหนังสือ/โลโก้ (ป้ายร้านยังเป็นแผ่นสีเปล่า)
# v11 (dev02 r6, 5 ธ.ค. 2026): ฉากทั้งช่วง Y -420..420 ตามสถานที่จริง — OpenStreetMap (แนว/จำนวนเลนถนน ปากซอย ทางยกระดับ รถไฟฟ้าสายสีชมพู)
#     + Overture Maps (รูปทรงอาคาร 1,299 หลัง ความสูงตามประเภท/ขนาด) + หน้าตึก procedural ; ของรอบยูเทิร์น (รัศมี ~60 ม.) ที่เทียบ Street View แล้วคงเดิม
#     ข้อมูล: osm_v11.json (qa/dev02/r6/prep_osm.py) ; ค่าแปลงพิกัดโลก<->เกม: qa/reports/dev02_r6.md ; ห้ามใช้ภาพจริงเป็นผิว (ไม่มี)
# v10 (dev02 r5, 4 ธ.ค. 2026): ป้อมตำรวจด้านหัว (-X) ผนังขาวทึบ+วงกลมฟ้า ด้าน -Y กระจกเหนือผนังขาว 1/3 / ตอม่อช่องกลับรถย้ายไปอยู่บนหัวเกาะฝั่ง -Y
#     (ตาม sv_forward + sv_uturn; pier_mode=v9 = ตำแหน่งเดิม) หัวเกาะยกสูงขอบขาวดำ / box() กล่องพิกัดกลับด้าน normal ไม่กลับแล้ว (แถบดำบนหลังคา ext_trees) /
#     ถนนส่วนโดนแดดสว่างขึ้น ใต้เงาสะพานคงเดิม / เส้นขาว TYREPLUS ชัดขึ้น / ป้ายโครงเหล็กเทา sv_150 / ประตูม้วนลอนห่างขึ้น / พื้นรอบนอก (SIGN_ ไม่อบ) /
#     ตึกส่วนต่อปลายถนนเป็นหลังๆ ไม่เป็นกำแพงยาว
# v7 (dev02 r2): ใต้สะพานสว่างขึ้น (ไฟเติมแทนแสงสะท้อนพื้น) / เสาตอม่อตาม Street View หัวบานโค้ง / TYREPLUS หน้าร้านเปิด+ป้ายตัวหนังสือ /
#     ป้อมตำรวจขาว / คันหินโค้งเรียบ / ลานโกดังหลังคาโค้ง / ถนนยาวพ้นสายตา / ผนังไม่เป็นลายไม้ — ทุกแผ่นป้ายภาพชื่อขึ้นต้น SIGN_
# v6 (dev02): ปรับรายละเอียดรอง ตึกแถวฝั่งซ้าย / ฝั่งตรงข้ามใต้สะพาน / ทางเท้า ตาม Street View — ผังถนนและไฟจราจรเท่า v5g
# PIM Safety Challenge — ฉากด่าน 1: ถนนแจ้งวัฒนะ จุดกลับรถหน้าป้อมตำรวจ (แยกซอย 32 / ทางเข้าเมืองทอง)
# สร้างฉากทั้งหมดด้วยสคริปต์ แล้วเรนเดอร์ภาพตัวอย่างจากมุมคนขี่
# พิกัด Blender: X = ขวา, Y = ไปข้างหน้า (ทิศที่ผู้เล่นขับ), Z = ขึ้น   เส้นหยุดรถฝั่งเรา = Y 0
import bpy, bmesh, math, os, random, sys, time
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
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
sc.render.resolution_y = int(RES * (3 / 4 if OPT.get('aspect', '16:9') == '4:3' else 9 / 16))
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Base Contrast'
sc.view_settings.exposure = 0.0

# ---------------- world / sun ----------------
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(110))
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(HERE, 'sky_2k.hdr'))
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0])
# v10 แสงบ่าย (โอห์มเลือก "A+B" เหมือนจริงแต่สีสวยแบบเกม): light=v9 = แสงสายแบบเดิมทุกค่า
LIGHT = OPT.get('light', 'pm')
if LIGHT == 'v9':
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 0.9
    nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
    SUN_EL, SUN_AZ, SUN_E, SUN_COL = 60.0, 110.0, 4.2, (1.0, 0.95, 0.88)
else:
    # ท้องฟ้า: กล้องเห็นภาพ HDR เดิมทุกพิกเซล (ความแรง 0.9 เท่าเดิม -> sky_2k.jpg ของเกมไม่ต้องทำใหม่)
    #   แต่แสงที่ส่องฉาก (รวมตอนอบ) ตัดดวงอาทิตย์ใน HDR ออก (HDR มีดวงอาทิตย์สูง ~48° = ~50% ของแสงทั้งหมด ถ้าไม่ตัดจะเกิดเงาซ้อน 2 ชุด)
    #   แล้วอุ่นขึ้นเล็กน้อย ; แดดทั้งหมดมาจากหลอด Sun ที่ต่ำลง
    # ค่าตั้งต้น 2 ชุด (เรนเดอร์เทียบใน dev02_r5.md): pm = azimuth 110 ตามที่กำหนด / pm160 = แดดอยู่หน้าผู้ขับ เงาทอดเข้าหาผู้ขับจริง
    #   pm   : เงาทางยกระดับคลุมถนนขาเข้าทั้งหมด (X -13..9.4) -> ต้องเพิ่มแสงฟ้าให้ภาพรวมไม่มืดลง (sky 2.5 / sun 9)
    #   pm160: เงาทางยกระดับอยู่ใต้สะพานเหมือน v9 (X -3.3..17.5) แดดส่องถนนเลนซ้าย เห็นเงายาวบนถนน (sky 1.7 / sun 7.5)
    _PRE = {'pm': (110.0, 9.0, 2.5), 'pm160': (160.0, 7.5, 1.7)}.get(LIGHT, (110.0, 9.0, 2.5))
    SKY_S = float(OPT.get('sky_s', _PRE[2])); SKY_CLAMP = float(OPT.get('sky_clamp', 12.0))
    SKY_TINT = tuple(float(t) for t in OPT.get('sky_tint', '1.0,0.95,0.88').split(','))
    vmin = nt.nodes.new('ShaderNodeVectorMath'); vmin.operation = 'MINIMUM'; vmin.inputs[1].default_value = (SKY_CLAMP,) * 3
    nt.links.new(env.outputs[0], vmin.inputs[0])
    tint = nt.nodes.new('ShaderNodeVectorMath'); tint.operation = 'MULTIPLY'; tint.inputs[1].default_value = SKY_TINT
    nt.links.new(vmin.outputs[0], tint.inputs[0])
    bgl = nt.nodes.new('ShaderNodeBackground'); bgl.inputs[1].default_value = SKY_S; nt.links.new(tint.outputs[0], bgl.inputs[0])
    bgc = nt.nodes.new('ShaderNodeBackground'); bgc.inputs[1].default_value = 0.9; nt.links.new(env.outputs[0], bgc.inputs[0])
    lp = nt.nodes.new('ShaderNodeLightPath'); mx_ = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx_.inputs[0]); nt.links.new(bgl.outputs[0], mx_.inputs[1]); nt.links.new(bgc.outputs[0], mx_.inputs[2])
    nt.links.new(mx_.outputs[0], out.inputs[0])
    SUN_EL = float(OPT.get('sun_el', 33.0)); SUN_AZ = float(OPT.get('sun_az', _PRE[0])); SUN_E = float(OPT.get('sun_e', _PRE[1]))
    SUN_COL = tuple(float(t) for t in OPT.get('sun_col', '1.0,0.86,0.70').split(','))
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = SUN_E; sun.data.angle = math.radians(1.2); sun.data.color = SUN_COL
# แดดมาจากด้านขวาหน้า (azimuth 110 ตาม Storyboard) เงาทอดไปทางซ้าย-เข้าหาผู้ขับ ; v10: สูงจากพื้น SUN_EL องศา (v9 = 60)
sun.rotation_euler = Euler((math.radians(90.0 - SUN_EL), 0, math.radians(SUN_AZ)))
SUN_V = sun.rotation_euler.to_matrix() @ Vector((0, 0, -1))      # ทิศทางที่แสงวิ่ง (ใช้คำนวณขอบเงาสะพานบนถนน)
print('SUN', LIGHT, 'el', SUN_EL, 'az', SUN_AZ, 'E', SUN_E, 'dir', tuple(round(c, 3) for c in SUN_V))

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

def pbr(name, tex, scale=1.0, tint=(1, 1, 1, 1), rough_mul=1.0, bump=1.0, box=True, var=0.0, fb=None):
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
    else:  # ไม่มีไฟล์ texture (เครื่องพรีวิว) ใช้สีเฉลี่ยของวัสดุจริงแทน
        b.inputs['Base Color'].default_value = fb if fb else tint
        b.inputs['Roughness'].default_value = 0.8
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
    'asphalt': pbr('asphalt', 'asphalt_02', 4.0, (1.0, 1.0, 1.0, 1), 1.0, 0.6, var=0.25, fb=(0.16, 0.16, 0.17, 1)),
    'conc': pbr('conc', 'concrete_wall_004', 3.0, (0.95, 0.94, 0.92, 1), 1.0, 0.8, var=0.3, fb=(0.42, 0.41, 0.39, 1)),
    'deckc': pbr('deckc', 'concrete_wall_004', 3.0, (1.4, 1.39, 1.35, 1), 1.0, 0.6, var=0.12, fb=(0.6, 0.59, 0.56, 1)),
    'pierc': pbr('pierc', 'concrete_wall_004', 3.0, (1.5, 1.49, 1.45, 1), 1.0, 0.6, var=0.1, fb=(0.66, 0.65, 0.62, 1)),
    'pave': pbr('pave', 'patterned_paving', 1.6, (0.9, 0.86, 0.8, 1), 1.0, 1.0, fb=(0.4, 0.38, 0.35, 1)),
    'plaster': pbr('plaster', 'plastered_wall_02', 3.0, (1, 1, 1, 1), 1.0, 0.6, fb=(0.55, 0.5, 0.44, 1)),
    'whitepl': pbr('whitepl', 'white_plaster_02', 3.0, (1, 1, 1, 1), 1.0, 0.6, fb=(0.7, 0.7, 0.68, 1)),
    'bconc': pbr('bconc', 'brushed_concrete', 2.0, (0.9, 0.9, 0.9, 1), 1.0, 0.6, fb=(0.45, 0.45, 0.43, 1)),
    'yard': pbr('yard', 'concrete_floor_02', 4.0, (0.85, 0.85, 0.85, 1), 1.0, 0.5, fb=(0.42, 0.41, 0.39, 1)),
    'iron': pbr('iron', 'corrugated_iron_02', 2.0, (1, 1, 1, 1), 1.0, 1.0, fb=(0.42, 0.44, 0.46, 1)),
    'rust': pbr('rust', 'rusty_metal_02', 2.0, (1, 1, 1, 1), 1.0, 1.0, fb=(0.35, 0.22, 0.14, 1)),
    'white': flat('paint_white', (0.86, 0.86, 0.83, 1), 0.55),
    'yellow': flat('paint_yellow', (0.86, 0.62, 0.08, 1), 0.55),
    'red': flat('paint_red', (0.55, 0.08, 0.06, 1), 0.6),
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

# ======== v11c (dev02 r7, 10 ธ.ค. 2026): จุดไฟ (light anchors) + วัสดุดวงไฟ + คราบผนัง v10 ========
# วัสดุดวงไฟเรืองแสงเฉพาะรังสีกล้อง (Light Path: Is Camera Ray): ตอนเรนเดอร์/อบ = ตัวหลอดสว่างเอง แต่ไม่ส่องแสงให้ผิวรอบข้าง
#   (ฉากเป็นแดดบ่าย แสงจากหลอดเล็กมาก และถ้าให้ส่องจริงจะเพิ่ม noise ในภาพอบ samples 128)
#   export_game_v11c.py อบ EMIT เพิ่มเฉพาะ chunk ที่มีหน้าใช้วัสดุ EMIT_ แล้วบวกเข้า lightmap
def emit_mat(name, col, strength, base=(0.85, 0.85, 0.83, 1)):
    m = bpy.data.materials.new('EMIT_' + name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = base; b.inputs['Roughness'].default_value = 0.3
    b.inputs['Emission Color'].default_value = col
    lp = nt.nodes.new('ShaderNodeLightPath'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = strength
    nt.links.new(lp.outputs['Is Camera Ray'], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength'])
    return m
# ชนิดไฟ: (สีเรืองแสงในฉาก linear, ความแรง, สีสไปรต์ในเกม sRGB hex, ขนาดสไปรต์ ม.)
LIGHT_KINDS = {
    'shop_tube':   ((1.00, 0.88, 0.68, 1), 5.0, '#fff0d2', 1.6),    # หลอดฟลูออเรสเซนต์หน้าร้าน (ขาวอุ่น)
    'sign_light':  ((1.00, 0.78, 0.50, 1), 5.0, '#ffd9a0', 1.1),    # ไฟส่องป้ายร้าน
    'street_lamp': ((1.00, 0.72, 0.42, 1), 7.0, '#ffc878', 2.2),    # โคมไฟถนนบนเสาไฟฟ้า
    'booth':       ((1.00, 0.90, 0.74, 1), 5.0, '#fff2dc', 1.4),    # ไฟใต้ชายคาป้อมตำรวจ
    'station':     ((1.00, 0.86, 0.62, 1), 5.0, '#ffe4b0', 1.8),    # ไฟใต้หลังคา/ใต้ชั้นจำหน่ายตั๋ว สถานีสายสีชมพู
}
EMIT = {k: emit_mat(k, v[0], v[1]) for k, v in LIGHT_KINDS.items()}
LAMP_HOUSING = flat('lamp_housing_v11c', (0.33, 0.34, 0.35, 1), 0.5)    # ไม่ metallic (อบ DIFFUSE แล้วไม่ดำ)
LIGHTS = []          # [{type, x, y, z, color, size, n}] พิกัด Blender (X ขวา, Y ไปข้างหน้า, Z บน) เหมือน manifest.props.pos
V10_LIGHTS = OPT.get('v10lights', '1') == '1'   # v10lights=0: ไม่ใส่หลอดในตึก v10 (รัศมียูเทิร์น)
def add_light(kind, x, y, z, nrm):
    L = math.sqrt(sum(c * c for c in nrm)) or 1.0
    LIGHTS.append({'type': kind, 'x': round(x, 3), 'y': round(y, 3), 'z': round(z, 3), 'color': LIGHT_KINDS[kind][2],
                   'size': LIGHT_KINDS[kind][3], 'n': [round(c / L, 3) for c in nrm]})
def shop_tube(fx, face, d0, d1, y0, y1, z0, z1, src='v10'):
    """หลอดฟลูออเรสเซนต์แนวนอนติดหน้าตึกแนว X = fx (ตึก v10 หันหน้า ±X)"""
    bx('tube_v11c', fx, face, d0, d1, y0, y1, z0, z1, EMIT['shop_tube'])
    add_light('shop_tube', fx + face * (d0 + d1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (face, 0, 0))
POLES = []           # (x, y, h) เสาไฟฟ้าที่สร้างแล้ว -> ติดโคมไฟถนน (ไม่ใช้ random: ลำดับสุ่มของฉากเดิมไม่เปลี่ยน)

# v11c: คราบจางบนผนังตึก v10 (ตามพิกัดโลก — box() วางจุดยอดเป็นพิกัดโลก และ chunk ตอนอบก็อยู่ที่จุดกำเนิด) — ไม่เปลี่ยนสี/ผังตึก
def _grime_v10(n, l, src):
    gp = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(gp.outputs['Position'], sp.inputs[0])
    def mth(op, a, c=None, d=None):
        t = n.new('ShaderNodeMath'); t.operation = op
        for i, v in enumerate((a, c, d)):
            if v is None: continue
            if isinstance(v, (int, float)): t.inputs[i].default_value = float(v)
            else: l.new(v, t.inputs[i])
        return t.outputs[0]
    def nz(a, b, scale, detail=3.0):
        cb = n.new('ShaderNodeCombineXYZ'); l.new(a, cb.inputs[0]); l.new(b, cb.inputs[1]) if not isinstance(b, float) else None
        if isinstance(b, float): cb.inputs[1].default_value = b
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
        l.new(cb.outputs[0], t.inputs['Vector']); return t.outputs['Fac']
    def ss(v, a, b):
        t = n.new('ShaderNodeMapRange'); t.interpolation_type = 'SMOOTHSTEP'; t.clamp = True
        for k, x in (('Value', v), ('From Min', a), ('From Max', b)):
            if isinstance(x, (int, float)): t.inputs[k].default_value = float(x)
            else: l.new(x, t.inputs[k])
        return t.outputs['Result']
    along = mth('ADD', sp.outputs['X'], sp.outputs['Y']); Zs = sp.outputs['Z']
    base = mth('SUBTRACT', 1.0, ss(Zs, 0.05, mth('MULTIPLY_ADD', nz(mth('MULTIPLY', along, 1.3), 0.0, 1.0, 2.0), 0.5, 0.3)))
    st = ss(nz(mth('MULTIPLY', along, 2.6), mth('MULTIPLY', Zs, 0.09), 1.0), 0.55, 0.68)
    bl_ = ss(nz(mth('MULTIPLY', along, 0.35), mth('MULTIPLY', Zs, 0.45), 1.0, 4.0), 0.5, 0.75)
    g = mth('ADD', mth('ADD', mth('MULTIPLY', base, 0.42), mth('MULTIPLY', st, 0.16)), mth('MULTIPLY', bl_, 0.14))
    g = mth('MINIMUM', g, 1.0)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; l.new(g, mx.inputs[0])
    l.new(src, mx.inputs[6]); mx.inputs[7].default_value = (0.55, 0.52, 0.47, 1)
    return mx.outputs[2]

# ======== v9 (dev02 r4): วัสดุ procedural (ไม่พึ่งไฟล์ texture = เครื่องนี้กับเครื่องโอห์มได้ผลเหมือนกัน, อบลง lightmap ได้สะอาด) ========
def _nodes(m):
    return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
def _noise(n, l, co, scale, detail=4.0, rough=0.5):
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    nz.inputs['Roughness'].default_value = rough; l.new(co.outputs['Object'], nz.inputs['Vector']); return nz
def _ramp(n, l, src, p0, c0, p1, c1):
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = p0; e[0].color = c0; e[1].position = p1; e[1].color = c1
    l.new(src, r.inputs[0]); return r
def _mul(n, l, a, b, fac=1.0, mode='MULTIPLY'):
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = mode; mx.inputs[0].default_value = fac
    l.new(a, mx.inputs[6]); l.new(b, mx.inputs[7]); return mx.outputs[2]
def deck_shadow_x(dx0=2.5, dx1=22.0, dz=8.2):
    """ขอบเงาทางยกระดับบนพื้น (X ซ้าย, X ขวา) ตามทิศแดด SUN_V — ค่าเดียวกับ DECK_X0/X1/Z (ตรวจซ้ำด้านล่างตอนสร้างสะพาน)
    ซ้าย = เงาของขอบบนกำแพงกันตก (x0-0.2, z+2.35) / ขวา = ขอบล่างของปีกกันตก (x1+0.1, z+0.55)  (แสงบ่าย 33°: -13.0 .. 9.4 / v9: -3.4 .. 17.4)"""
    k = SUN_V.x / -SUN_V.z
    return dx0 - 0.2 + k * (dz + 2.35), dx1 + 0.1 + k * (dz + 0.55)
print('deck shadow x', tuple(round(v, 2) for v in deck_shadow_x()))
ASPH_SUN = float(OPT.get('asph_sun', 0.12 if OPT.get('light', 'pm') != 'v9' else 0.14))   # v10 แสงบ่าย: 0.12 (0.14 ใต้แดดอุ่นออกสีเบจ)   # v10: albedo ถนนส่วนโดนแดด (v9 = 0.072 ทั้งเส้น -> ในเกม RGB 86 เทียบจริง 165, tester02 r5 #8)
def asphalt_mat(name='asphalt_v10', base=0.072, sun=None):
    """ยางมะตอยเม็ดละเอียด ไม่มีรอยต่อแผ่นปูน (v9) + v10: ส่วนที่อยู่ในเงาทางยกระดับ (X -2..17.5 ตามมุมแดดที่อบ) คงสีเข้มเดิม
    (ใต้สะพานจริงวัดได้ 78-95 ใกล้เคียงเกมแล้ว) ส่วนโดนแดดเป็นยางมะตอยซีดสีเทาอ่อนแบบของจริง ไล่สีนุ่มๆ 2 ม. ตรงขอบเงา จึงไม่เห็นรอยต่อ"""
    sun = ASPH_SUN if sun is None else sun
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l, b = _nodes(m)
    co = n.new('ShaderNodeTexCoord')
    fine = _noise(n, l, co, 45.0, 2.0)                                     # เม็ดหิน
    c_f = _ramp(n, l, fine.outputs['Fac'], 0.3, (0.82, 0.82, 0.82, 1), 0.7, (1.18, 1.18, 1.18, 1))
    big = _noise(n, l, co, 0.06, 3.0)                                      # ด่างกว้าง (ปะซ่อม/คราบ) จางๆ
    c_b = _ramp(n, l, big.outputs['Fac'], 0.35, (0.88, 0.88, 0.88, 1), 0.65, (1.08, 1.08, 1.08, 1))
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(co.outputs['Object'], sep.inputs[0])
    def _mr(a0, a1):
        r = n.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.clamp = True
        r.inputs['From Min'].default_value = a0; r.inputs['From Max'].default_value = a1
        l.new(sep.outputs['X'], r.inputs['Value']); return r.outputs['Result']
    mx = n.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    xl, xr = deck_shadow_x()
    l.new(_mr(xl + 1.0, xl - 1.0), mx.inputs[0]); l.new(_mr(xr - 1.0, xr + 1.0), mx.inputs[1])
    cb = n.new('ShaderNodeMix'); cb.data_type = 'RGBA'; l.new(mx.outputs[0], cb.inputs[0])
    cb.inputs[6].default_value = (base, base, base, 1); cb.inputs[7].default_value = (sun * 0.97, sun * 0.99, sun * 1.04, 1) if OPT.get('light', 'pm') != 'v9' else (sun, sun, sun * 0.97, 1)   # v10: เทาเย็นเล็กน้อย หักล้างแดดอุ่น
    col = _mul(n, l, _mul(n, l, c_f.outputs[0], c_b.outputs[0]), cb.outputs[2])
    l.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.92
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.02
    l.new(fine.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
def clean_concrete_mat(name='concrete_clean_v9', base=0.34, slab=3.0, tint=(1.0, 0.98, 0.94)):
    """ลานคอนกรีตเรียบสะอาดสีเทาอ่อน (ลาน TYREPLUS / ลานโกดัง) รอยต่อแผ่นจางๆ ทุก slab ม. ไม่ด่างน้ำตาล"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l, b = _nodes(m)
    co = n.new('ShaderNodeTexCoord')
    br = n.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0 / slab; br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.006
    t0, t1, t2 = tint
    br.inputs['Color1'].default_value = (base * t0, base * t1, base * t2, 1); br.inputs['Color2'].default_value = (base * 0.95 * t0, base * 0.95 * t1, base * 0.95 * t2, 1)
    br.inputs['Mortar'].default_value = (base * 0.7, base * 0.7, base * 0.69, 1)
    l.new(co.outputs['Object'], br.inputs['Vector'])
    nz = _noise(n, l, co, 0.5, 5.0)
    c_n = _ramp(n, l, nz.outputs['Fac'], 0.3, (0.9, 0.9, 0.9, 1), 0.7, (1.05, 1.05, 1.05, 1))
    l.new(_mul(n, l, br.outputs['Color'], c_n.outputs[0]), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    return m
def shutter_mat(name='shutter_v9'):
    """ประตูเหล็กม้วน: ลอนแนวนอนห่าง 0.3 ม. แบบคลื่นนุ่ม ความต่างต่ำ (เดิม corrugated_iron ลอนถี่ อบแล้วเป็นลายมัวร์ R-62)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l, b = _nodes(m)
    co = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(co.outputs['Object'], sep.inputs[0])
    # v10: ลอนห่าง 0.45 ม. (เดิม 0.3 = ราว 5 พิกเซล lightmap ต่อลอน ใกล้ขีดจำกัด -> บานใกล้สุด Y -112 เป็นลายตาราง tester02 r5 #6) ความต่างลดลง
    mz = n.new('ShaderNodeMath'); mz.operation = 'MULTIPLY'; mz.inputs[1].default_value = 2 * math.pi / float(OPT.get('shutter_pitch', 0.45))
    l.new(sep.outputs['Z'], mz.inputs[0])
    sn = n.new('ShaderNodeMath'); sn.operation = 'SINE'; l.new(mz.outputs[0], sn.inputs[0])
    c = _ramp(n, l, sn.outputs[0], 0.0, (0.415, 0.425, 0.435, 1), 1.0, (0.465, 0.475, 0.485, 1))
    sn_u = n.new('ShaderNodeMath'); sn_u.operation = 'MULTIPLY_ADD'; sn_u.inputs[1].default_value = 0.5; sn_u.inputs[2].default_value = 0.5
    l.new(sn.outputs[0], sn_u.inputs[0]); l.new(sn_u.outputs[0], c.inputs[0])
    nz = _noise(n, l, co, 1.2, 4.0)
    c_n = _ramp(n, l, nz.outputs['Fac'], 0.35, (0.85, 0.85, 0.85, 1), 0.7, (1.0, 1.0, 1.0, 1))
    l.new(_mul(n, l, c.outputs[0], c_n.outputs[0]), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.6
    return m
def sheet_roof_mat(name, base=(0.42, 0.43, 0.44), pitch=0.2, axis='X'):
    """เมทัลชีทลอน (ไม่เป็นโลหะตอนอบ: DIFFUSE ของวัสดุ metallic = ดำสนิท G-38) ลอนเป็นสีอ่อน-เข้มสลับนุ่มๆ"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l, b = _nodes(m)
    co = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(co.outputs['Object'], sep.inputs[0])
    mz = n.new('ShaderNodeMath'); mz.operation = 'MULTIPLY'; mz.inputs[1].default_value = 2 * math.pi / pitch
    l.new(sep.outputs[axis], mz.inputs[0])
    sn = n.new('ShaderNodeMath'); sn.operation = 'SINE'; l.new(mz.outputs[0], sn.inputs[0])
    sn_u = n.new('ShaderNodeMath'); sn_u.operation = 'MULTIPLY_ADD'; sn_u.inputs[1].default_value = 0.5; sn_u.inputs[2].default_value = 0.5
    l.new(sn.outputs[0], sn_u.inputs[0])
    c = _ramp(n, l, sn_u.outputs[0], 0.0, tuple(x * 0.93 for x in base) + (1,), 1.0, tuple(min(1, x * 1.05) for x in base) + (1,))
    nz = _noise(n, l, co, 0.25, 4.0)
    c_n = _ramp(n, l, nz.outputs['Fac'], 0.35, (0.82, 0.82, 0.8, 1), 0.7, (1.0, 1.0, 1.0, 1))
    l.new(_mul(n, l, c.outputs[0], c_n.outputs[0]), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.5
    return m
def galv_mat(name, base=(0.50, 0.51, 0.52), grime=0.25):
    """เหล็กชุบ/ทาสีเทา แบบไม่ metallic (อบ DIFFUSE แล้วไม่ดำ) + คราบจาง"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l, b = _nodes(m)
    co = n.new('ShaderNodeTexCoord'); nz = _noise(n, l, co, 2.5, 5.0)
    c = _ramp(n, l, nz.outputs['Fac'], 0.35, tuple(x * (1 - grime) for x in base) + (1,), 0.7, tuple(base) + (1,))
    l.new(c.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.45
    b.inputs['Specular IOR Level'].default_value = 0.6
    return m
def leaf_mat(name='shrub_leaf_v9'):
    """ใบไม้พุ่ม: จุดใบ (Voronoi) สีเขียวเข้ม-อ่อนสลับ ช่องระหว่างใบมืด + bump ใบ — ไม่เรียบเป็นหมอน"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l, b = _nodes(m)
    co = n.new('ShaderNodeTexCoord')
    vo = n.new('ShaderNodeTexVoronoi'); vo.feature = 'F1'; vo.inputs['Scale'].default_value = 9.0
    l.new(co.outputs['Object'], vo.inputs['Vector'])
    vo2 = n.new('ShaderNodeTexVoronoi'); vo2.feature = 'DISTANCE_TO_EDGE'; vo2.inputs['Scale'].default_value = 9.0
    l.new(co.outputs['Object'], vo2.inputs['Vector'])
    c_leaf = _ramp(n, l, vo.outputs['Color'], 0.2, (0.045, 0.12, 0.03, 1), 0.85, (0.16, 0.30, 0.07, 1))   # สีใบแต่ละใบต่างกัน
    gap = _ramp(n, l, vo2.outputs['Distance'], 0.0, (0.25, 0.25, 0.25, 1), 0.12, (1, 1, 1, 1))           # ขอบใบ/ช่องมืด
    big = _noise(n, l, co, 0.35, 3.0)
    c_big = _ramp(n, l, big.outputs['Fac'], 0.35, (0.7, 0.75, 0.7, 1), 0.7, (1.15, 1.1, 1.0, 1))         # ก้อนสว่าง/เงาใหญ่
    col = _mul(n, l, _mul(n, l, c_leaf.outputs[0], gap.outputs[0]), c_big.outputs[0])
    l.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.7
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.05
    l.new(vo2.outputs['Distance'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    try: b.inputs['Subsurface Weight'].default_value = 0.0
    except Exception: pass
    return m
M['asphalt'] = asphalt_mat()                       # v9: ทั้งถนน (เดิม Poly Haven asphalt_02 ในเกมดูเป็นแผ่นปูนแตก) / v10: แดดสว่าง เงาสะพานเข้มเท่าเดิม
M['yard'] = clean_concrete_mat()                   # v9: ลานปูน TYREPLUS/โกดัง เรียบสะอาด (เดิม concrete_floor_02 ด่างน้ำตาล)
M['yard_tp'] = clean_concrete_mat('concrete_tp_v10', base=0.36, tint=(1.0, 0.94, 0.82))   # v10: ลาน TYREPLUS ครีมอุ่นแบบของจริง (จริง 213,200,178 / เกม 188,186,185) เส้นขาวจึงตัดกับพื้น
M['steel'] = galv_mat('steel_v9')                  # v9: เดิม metallic 1.0 -> อบแล้วดำสนิท (กล่องบนเสา/เสาไฟจราจร G-38)
M['shutter'] = shutter_mat()
M['shrub_leaf'] = leaf_mat()
M['transformer'] = galv_mat('transformer_v9', (0.46, 0.48, 0.47), 0.3)

_GLB = {}
_TPL = bpy.data.collections.new('glb_templates')   # ต้นแบบ glb/จักรยาน ไม่ได้ลิงก์เข้าฉาก = ไม่ถูกเรนเดอร์ (ลบทิ้งก่อนจบ)

def obj_from_bm(name, bm, mat):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if mat is not None:
        o.data.materials.append(mat)
    return o

INVERTED_BOX = []   # v10: กล่องที่ส่งพิกัดกลับด้าน (x0>x1 ฯลฯ) — เดิม normal กลับเข้าด้านใน อบแล้วด้านบนดำ (ext_trees ฝั่งซ้าย, tester02 5b-2)
def box(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0):
    if x0 > x1 or y0 > y1 or z0 > z1:
        INVERTED_BOX.append(name)
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1
        v.co.y = y0 if v.co.y < 0 else y1
        v.co.z = z0 if v.co.z < 0 else z1
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES')
    elif z0 <= 1e-6 and OPT.get('keep_bottom', '0') != '1':
        # v9: ตัดหน้าล่างของกล่องที่วางบนพื้น (มองไม่เห็น) — ลดพื้นที่ lightmap ที่เสียเปล่า ภาพอบละเอียดขึ้นโดยเวลาอบเท่าเดิม (G-42)
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().z - z0) < 1e-6 and abs(f.normal.z) > 0.9], context='FACES_ONLY')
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
SIGN_OBJS = []   # v7: แผ่นป้ายภาพทั้งหมด (ชื่อขึ้นต้น SIGN_) ให้ export แยกออกจาก lightmap แล้วส่งเป็นแผ่น unlit textured
def img_face(x, y0, y1, z0, z1, face, fname, name=None):
    """แผ่นภาพป้ายตั้งฉากกับแกน X ที่ตำแหน่ง x หันไปทาง face (+1 = +X)  วัตถุแยก ชื่อ SIGN_<name>"""
    if fname not in _real_mats:
        m = bpy.data.materials.new('SIGN_' + fname); m.use_nodes = True
        n = m.node_tree.nodes; b = n['Principled BSDF']
        t = n.new('ShaderNodeTexImage'); p = os.path.join(REAL, fname)
        if os.path.exists(p):
            t.image = bpy.data.images.load(p); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
            t.interpolation = 'Cubic'; t.extension = 'EXTEND'
        else:
            print('MISSING SIGN IMAGE', p)
        b.inputs['Roughness'].default_value = 0.6
        _real_mats[fname] = m
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    if face < 0:
        vs = [bm.verts.new((x, y1, z0)), bm.verts.new((x, y0, z0)), bm.verts.new((x, y0, z1)), bm.verts.new((x, y1, z1))]
    else:
        vs = [bm.verts.new((x, y0, z0)), bm.verts.new((x, y1, z0)), bm.verts.new((x, y1, z1)), bm.verts.new((x, y0, z1))]
    f = bm.faces.new(vs)
    for loop, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = (u, v)
    o = obj_from_bm('SIGN_' + (name or os.path.splitext(fname)[0]), bm, _real_mats[fname])
    SIGN_OBJS.append(o)
    return o

# ---------------- layout ----------------
Y0, Y1 = -420.0, 420.0               # v11: ตาม OSM (v10: -210..150)
LOT_Y0 = -210.0                     # v11: ที่ดินล้อมรั้ว/พุ่มไม้ (sv_150) คงช่วงเดิม
NARROW_Y = (-100.0, -80.0)          # ช่วงที่เกาะกลางเรียวเข้า (ต้นทางเหลือ 2 เลน)
NAR_X = 0.9            # ช่วงถนนที่สร้าง
# ผังตามสถานที่จริง (อ้างอิง Street View ต.ค./ธ.ค. 2025 และภาพดาวเทียม ใช้ดูเป็นแบบเท่านั้น)
# ฝั่งเรา 3 เลน | เกาะกลางกว้างใต้ทางยกระดับ (มีช่องกลับรถ + ป้อมตำรวจจราจรปากเกร็ด) | ฝั่งตรงข้าม 3 เลน
ROAD_L, MED_L, MED_R, ROAD_R = -7.5, 4.5, 14.0, 22.0   # 6b: ROAD_R 26 -> 22 (ฝั่งตรงข้าม 2 เลนตาม OSM)
# 6b: ฝั่งตรงข้าม 2 เลนตาม OSM (way 175282256 Y -254..19, 1192377925 Y 19..138: lanes=2) ; 3 เลนเฉพาะ Y 138..165 (way 1192377924 lanes=3
#     through|through|reverse ก่อนช่องกลับรถที่ 2 Y 117-137) — Street View รอบยูเทิร์นไม่เห็นฝั่งตรงข้ามชัดพอจะขัด OSM จึงใช้ OSM ทั้งช่วง
#     MED_R คงเดิม (ช่องกลับรถ/ป้อม/หัวเกาะ/ทางรถ A B C ไม่เปลี่ยน) ; เลน 14.25-17.8 | 17.8-21.4 (กลางเลน 15.9 / 19.6) + ไหล่ทาง 0.6 ม. ; ขอบทาง 22
#     ช่วง 3 เลน: ขอบทางออกไปที่ 26 (= ROAD_R เดิม) ไล่ 20 ม. ทั้งสองปลาย ; แนวหน้าตึก/เสาไฟฟ้า/ต้นไม้/ตอม่อสายสีชมพูฝั่งขวาคงที่เดิม (ทางเท้ากว้างขึ้น)
ROAD_R3 = 26.0                      # ขอบทางช่วง 3 เลน (= ROAD_R ของ v10)
OPP3_Y = (138.0, 165.0)             # ช่วงฝั่งตรงข้าม 3 เลน (OSM)
OPP_TAPER = 20.0                    # ระยะไล่ขอบทาง 22 <-> 26
CHUNK_R = ROAD_R3                   # export_game: เส้นแบ่ง chunk C/R คงที่เดิม (26.3) ไม่ให้ chunk เปลี่ยน
_RR_PTS = [(OPP3_Y[0] - OPP_TAPER, ROAD_R), (OPP3_Y[0], ROAD_R3), (OPP3_Y[1], ROAD_R3), (OPP3_Y[1] + OPP_TAPER, ROAD_R)]
def road_r(y):
    """ขอบทางฝั่งตรงข้าม (X ของคันหิน) ที่ตำแหน่ง Y"""
    for (ya, xa), (yb, xb) in zip(_RR_PTS, _RR_PTS[1:]):
        if ya <= y <= yb: return xa + (xb - xa) * (y - ya) / (yb - ya)
    return ROAD_R
def rr_pts(a, b, dx=0.0):
    """จุดบนเส้น road_r(y)+dx จาก y=a ถึง b (รวมจุดหักมุม)"""
    return [(road_r(y) + dx, y) for y in [a] + [p[0] for p in _RR_PTS if a < p[0] < b] + [b]]
def rr_split(a, b):
    """แบ่งช่วง (a,b) ตามจุดหักมุมของขอบทาง -> [(u, v, คงที่?)]"""
    ys = [a] + [p[0] for p in _RR_PTS if a < p[0] < b] + [b]
    return [(u, v, abs(road_r(u) - road_r(v)) < 1e-6) for u, v in zip(ys, ys[1:])]
def opp_lanes(y):
    """จำนวนเลนฝั่งตรงข้ามที่ Y (ช่วงไล่ขอบทางนับ 2)"""
    return 3 if OPP3_Y[0] <= y <= OPP3_Y[1] else 2
SW = 4.0
SW_L = 2.6                         # ทางเท้าฝั่งซ้ายแคบ (ตาม Street View)
SOI_L = (-35.0, -27.0)               # ซอยแจ้งวัฒนะ-ปากเกร็ด 32 (ยืนยันจาก Street View: ~30 ม. ก่อนแยก)              # ซอยแจ้งวัฒนะ-ปากเกร็ด 32 (ซ้าย หลังจุดหยุดเล็กน้อย)
SOI_R = (12.0, 24.0)               # ซอยฝั่งตรงข้าม ข้างร้านยาง (ไปเมืองทอง)
UTURN = (12.0, 31.0)               # ช่องเปิดเกาะกลางสำหรับกลับรถ
STOP_R = 34.0                      # เส้นหยุดฝั่งตรงข้าม

# ======== v11: ข้อมูล OSM/Overture (พิกัดเกมแล้ว) + ปากซอยตาม OSM ========
import json as _json, hashlib
OSMD = _json.load(open(OPT.get('osm', os.path.join(HERE, 'osm_v11.json')), encoding='utf-8'))
print('OSM v11', OSMD['stats'])
UT_C = (9.2, 21.5)                       # กลางช่องกลับรถ
FRONT_L0, FRONT_R0 = ROAD_L - 2.6, ROAD_R3 + 4.0   # 6b: แนวหน้าตึกขวาคงเดิม (30) แม้ขอบทางย้ายเข้า
MOUTHS = []                              # (side, y0, y1) ปากซอยที่ต้องเว้นทางเท้า — นอกรัศมี 60 ม. จากยูเทิร์น และนอกช่วงตึกแถว v6 (Y -114..-12 ฝั่งซ้าย)
for _mo in OSMD['mouths']:
    _y = _mo['y']
    if math.hypot((-9 if _mo['side'] == 'L' else 28) - UT_C[0], _y - UT_C[1]) < 60.0: continue
    if _mo['side'] == 'L' and -114 < _y < -12: continue
    if not (Y0 + 5 < _y < Y1 - 5): continue
    _a, _b = _y - _mo['w'] / 2 - 1.0, _y + _mo['w'] / 2 + 1.0
    if MOUTHS and MOUTHS[-1][0] == _mo['side'] and _a < MOUTHS[-1][2] + 2.0:
        MOUTHS[-1] = (_mo['side'], MOUTHS[-1][1], _b); continue
    MOUTHS.append((_mo['side'], _a, _b))
print('MOUTHS v11', MOUTHS)

# ======== v11d (dev02 r8): ตึกแถวประมาณ (EST) เติมช่องว่างแนวหน้าตึกริมถนน + ตึกขาวรอบ TYREPLUS/หลังป้อม + landuse OSM (พื้นรอบนอก) ========
# EST = ไม่มี footprint Overture ในแนวหน้าตึก (ช่องว่าง > 10 ม. ที่ไม่ใช่ปากซอย/ปั๊ม/ลานห้าง/ที่ดินล้อมรั้ว/รัศมี 60 ม. ยูเทิร์น/สถานี)
#   OSM landuse ข้างหลังเป็น residential (ฝั่งซ้าย) หรือไม่มี landuse (ฝั่งขวา) -> ตึกแถว 3–4 ชั้น คูหาละ 4 ม. ลึก 12–16 ม. (ประมาณทั้งหมด ไม่มีภาพยืนยัน)
#   ช่องที่ไม่เติม (มีเหตุผลจากข้อมูล): ซ้าย Y 228–283 = ปั๊ม PT (OSM amenity=fuel) / ขวา Y 52–101 = landuse retail (ลานห้าง) /
#   ขวา Y −420..−157 = ไม่มีอาคารเลยลึก 25–50 ม. (สถานีศรีรัช + แนวสายสีชมพู) -> ใส่แค่รั้ว (ดูท้ายไฟล์ build ส่วน v11d walls)
EST_SEGS = [('L', 74.0, 108.0), ('L', 113.0, 150.0), ('L', 327.0, 378.0),
            ('R', 117.0, 127.0), ('R', 151.0, 168.0), ('R', 174.5, 185.0), ('R', 195.0, 205.0), ('R', 264.0, 292.0)]
def _h01(s_): return int(hashlib.md5(s_.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
_EB = [(min(p[0] for p in B_['poly']), max(p[0] for p in B_['poly']), min(p[1] for p in B_['poly']), max(p[1] for p in B_['poly'])) for B_ in OSMD['buildings']]
def _sr_clear(x0, x1, y0, y1):
    for r_ in OSMD['side_roads']:
        P_ = r_['pts']; m_ = r_['w'] / 2 + 0.8
        for a_, b_ in zip(P_, P_[1:]):
            n_ = max(2, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 0.8))
            for k_ in range(n_ + 1):
                t_ = k_ / n_; px_, py_ = a_[0] + (b_[0] - a_[0]) * t_, a_[1] + (b_[1] - a_[1]) * t_
                if x0 - m_ < px_ < x1 + m_ and y0 - m_ < py_ < y1 + m_: return False
    return True
N_EST = 0
for side_, ya_, yb_ in EST_SEGS:
    y_ = ya_
    while yb_ - y_ >= 7.9:
        key_ = f'est_{side_}{int(round(y_ * 10))}'
        nu_ = 2 + int(_h01(key_ + 'n') * 3)                          # 2–4 คูหา ต่อหลัง
        nu_ = min(nu_, int((yb_ - y_) // 4.0))
        y1_ = y_ + 4.0 * nu_
        sb_ = 0.3 + 0.4 * _h01(key_ + 's'); D_ = 12.0 + 4.0 * _h01(key_ + 'd'); nfl_ = 4 if _h01(key_ + 'f') > 0.7 else 3
        xf_ = (FRONT_L0 - sb_) if side_ == 'L' else (FRONT_R0 + sb_)
        for (bx0, bx1, by0, by1) in _EB:                              # ไม่ทับอาคาร Overture/EST ข้างหลัง (กรอบ + 0.3 ม.)
            if by1 + 0.3 <= y_ or by0 - 0.3 >= y1_: continue
            if side_ == 'L' and bx1 + 0.3 > xf_ - D_ and bx0 < xf_: D_ = min(D_, xf_ - bx1 - 0.3)
            if side_ == 'R' and bx0 - 0.3 < xf_ + D_ and bx1 > xf_: D_ = min(D_, bx0 - 0.3 - xf_)
        while D_ >= 6.0:                                              # ลดความลึกจนพ้นถนนซอย/ทางรถ (OSM) ข้างหลัง
            xb_ = xf_ - D_ if side_ == 'L' else xf_ + D_
            if _sr_clear(min(xf_, xb_), max(xf_, xb_), y_, y1_): break
            D_ -= 1.0
        if D_ >= 6.0:
            P_ = [(xf_, y_), (xf_, y1_), (xb_, y1_), (xb_, y_)] if side_ == 'L' else [(xb_, y_), (xb_, y1_), (xf_, y1_), (xf_, y_)]
            OSMD['buildings'].append({'cls': 'shop', 'dist': round(sb_, 2), 'far': False, 'fh': 3.2, 'fronts': [0 if side_ == 'L' else 2],
                                      'h': nfl_ * 3.2 + 0.8, 'id': key_, 'name': None, 'nfl': nfl_, 'poly': [[round(p[0], 3), round(p[1], 3)] for p in P_],
                                      'seed': round(_h01(key_ + 'seed'), 6), 'side': side_, 'src': 'EST'})
            N_EST += 1                                                # (EST ไม่ทับกันเองโดยการสร้าง: เรียงต่อกันตามแนวถนน)
        y_ = y1_
print('V11D EST shophouses', N_EST)
# ตึกที่ Street View เป็นสีขาว/เทาอ่อน (t02r7 #4): ซ้าย TYREPLUS ใน sv_tyreplus / หลังป้อมใน sv_uturn (Overture id)
WHITE_IDS = {'322989da-1b4', '36fb7f27-88b', '8fc08cdd-ecb', '8860489a-db5'}
for B_ in OSMD['buildings']:
    if B_['id'] in WHITE_IDS: B_['white'] = True
GROUND_LANDUSE = [('water', [(320.8, 90.6), (349.5, 20.9), (346.6, 14.5), (273.4, -11.1), (266.3, -7.6), (250.8, 62.5), (254.7, 68.7), (314.8, 93.4)]), ('water', [(295.0, 123.1), (247.9, 107.3), (241.4, 109.9), (222.2, 195.9), (224.5, 200.6), (256.8, 219.5), (265.7, 215.8), (299.1, 129.7)]), ('retail', [(27.2, 12.2), (107.7, 25.6), (233.2, 70.2), (237.3, 56.7), (213.2, 47.5), (157.7, 27.1), (112.0, 10.3), (27.3, -4.0)]), ('retail', [(231.2, 101.3), (234.4, 84.2), (107.8, 37.8), (51.0, 29.3), (49.2, 42.1), (98.3, 49.8), (104.8, 51.1), (219.8, 91.8), (218.0, 97.1)]), ('retail', [(319.8, 122.5), (417.5, 164.0), (595.5, 243.6), (588.1, 260.1), (420.1, 186.2), (405.2, 199.7), (336.7, 166.1), (325.2, 191.8), (296.1, 177.6)]), ('retail', [(557.9, 210.3), (566.2, 191.7), (394.6, 116.1), (386.5, 133.7)]), ('retail', [(653.9, 304.3), (661.9, 276.3), (599.3, 248.5), (587.7, 274.6)]), ('retail', [(668.0, 261.4), (675.3, 239.9), (572.8, 196.3), (565.3, 217.0)]), ('civic', [(-8.8, -349.5), (-61.6, -356.4), (-67.1, -286.9), (-8.6, -279.1)]), ('parking', [(-112.3, -102.5), (-109.4, -81.4), (-79.6, -81.4), (-79.7, -87.6), (-58.2, -86.8), (-58.9, -72.6), (-45.6, -72.7), (-45.3, -91.4), (-53.8, -91.7), (-53.1, -103.8), (-74.0, -103.7), (-74.6, -99.6)]), ('green', [(33.9, -467.8), (93.9, -467.7), (94.0, -516.5), (34.0, -516.6)]), ('parking', [(568.2, 214.0), (664.5, 256.0), (663.2, 258.8), (566.9, 216.9)]), ('parking', [(655.1, 281.4), (657.1, 276.8), (600.5, 252.3), (598.5, 256.8)]), ('civic', [(-5.9, 228.9), (-51.6, 228.5), (-52.1, 242.5), (-49.4, 243.0), (-51.8, 280.7), (-6.0, 282.9)])]   # OSM landuse/amenity (qa/dev02/r8/landuse.py)
MED_GAPS = [(-107.5, -99.5), (117.0, 137.0)] if OPT.get('uturn2', '1') == '1' else []   # v11: ช่องเปิดเกาะกลาง (ตอม่อ Y -98 อยู่นอกช่อง)
def ung(a, b):
    segs = [(a, b)]
    for g0, g1 in MED_GAPS:
        nxt = []
        for (u, v) in segs:
            if g1 <= u or g0 >= v: nxt.append((u, v)); continue
            if g0 > u + 0.3: nxt.append((u, g0))
            if g1 < v - 0.3: nxt.append((g1, v))
        segs = nxt
    return segs
WIDEN_Y = (55.0, 75.0)
def curb_medl(a, b, h):
    a = max(a, NARROW_Y[1]); b = min(b, WIDEN_Y[0])     # 6b ZF-2: เฉพาะช่วงที่ขอบ MED_L เป็นขอบเกาะจริง
    if b - a > 0.05: striped_curb(MED_L, MED_L + 0.25, a, b, h, M['black'], M['white'])
def cut_mouths(ranges, side):
    out = []
    for (a, b) in ranges:
        segs = [(a, b)]
        for sd, m0, m1 in MOUTHS:
            if sd != side: continue
            nxt = []
            for (u, v) in segs:
                if m1 <= u or m0 >= v: nxt.append((u, v)); continue
                if m0 > u + 0.5: nxt.append((u, m0))
                if m1 < v - 0.5: nxt.append((m1, v))
            segs = nxt
        out += segs
    return out
def in_bld(x, y, pad=1.0):
    for B in OSMD['buildings']:
        P = B['poly']
        if not (min(p[0] for p in P) - pad < x < max(p[0] for p in P) + pad and min(p[1] for p in P) - pad < y < max(p[1] for p in P) + pad): continue
        ins = False
        for i in range(len(P)):
            a, c = P[i - 1], P[i]
            if (a[1] > y) != (c[1] > y) and x < a[0] + (y - a[1]) * (c[0] - a[0]) / (c[1] - a[1]): ins = not ins
        if ins: return True
    return False

# v11d: พื้นเกาะกลาง/หัวเกาะ/ฐานป้อม (เดิม M['bconc'] = texture brushed_concrete ออกสีน้ำตาลดินในเกม t02r7 #7) -> คอนกรีตเทาแผ่น 2 ม. (procedural ไม่พึ่ง texture)
M['bconc'] = clean_concrete_mat('median_plaza_v11d', base=0.30, slab=2.0, tint=(1.0, 1.0, 0.98))
# ถนนหลัก + ปากซอย
_bm = bmesh.new()   # 6b: ขอบขวาตาม road_r (ช่วง 3 เลนกว้างออก)
_bm.faces.new([_bm.verts.new((ROAD_L, Y0, 0.0))] + [_bm.verts.new((x, y, 0.0)) for x, y in rr_pts(Y0, Y1)] + [_bm.verts.new((ROAD_L, Y1, 0.0))])
obj_from_bm('road', _bm, M['asphalt'])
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
    br.inputs['Color1'].default_value = (0.40, 0.40, 0.38, 1)
    br.inputs['Color2'].default_value = (0.46, 0.45, 0.43, 1)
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

DRIVE_L = (-6.0, 0.0)               # v6: ทางรถเข้าลานโรงเรือน (ขอบทางลดระดับ ตาม sv_left / sv_back)
for (a, b) in cut_mouths([(Y0, SOI_L[0]), (SOI_L[1], DRIVE_L[0]), (DRIVE_L[1], Y1)], 'L'):
    sidewalk(ROAD_L - SW_L, ROAD_L - 0.25, a, b)
    striped_curb(ROAD_L - 0.25, ROAD_L, a, b, 0.2, M['red'], M['white'])
# ทางลาดปูนหน้าประตูโรงเรือน
bm = bmesh.new()
vs = [bm.verts.new(c) for c in ((ROAD_L, DRIVE_L[0], 0.02), (ROAD_L, DRIVE_L[1], 0.02), (ROAD_L - SW_L, DRIVE_L[1], 0.16), (ROAD_L - SW_L, DRIVE_L[0], 0.16))]
bm.faces.new(vs); obj_from_bm('driveway', bm, M['yard'])
# ฝาท่อระบายน้ำปูนสี่เหลี่ยมบนทางเท้าซ้าย ห่างกันราว 10–12 ม. + หญ้าขึ้นตรงหัวมุมลาน (sv_back)
DRAIN = flat('drain_cover', (0.20, 0.20, 0.20, 1), 0.85)
for yy in range(-112, -14, 11):
    if SOI_L[0] - 1 < yy < SOI_L[1] + 1:
        continue
    plane('drain', ROAD_L - 1.1, ROAD_L - 0.4, yy, yy + 0.9, 0.163, DRAIN)
def weed_mat():
    """หญ้าขึ้นแซมเป็นหย่อม เขียวหม่นปนดินฝุ่น (ไม่ใช่สนามหญ้าเรียบ)"""
    m = bpy.data.materials.new('grass_weed'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    co = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.5; nz.inputs['Detail'].default_value = 10
    l.new(co.outputs['Object'], nz.inputs[0])
    rp = n.new('ShaderNodeValToRGB'); el = rp.color_ramp.elements
    el[0].position = 0.42; el[0].color = (0.30, 0.28, 0.22, 1); el[1].position = 0.58; el[1].color = (0.10, 0.17, 0.05, 1)
    l.new(nz.outputs['Fac'], rp.inputs[0]); l.new(rp.outputs[0], b.inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; l.new(nz.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.95
    return m
GRASS_T = weed_mat()
for (gx0, gx1, gy0, gy1) in ((ROAD_L - 1.4, ROAD_L - 0.3, -11.8, -8.2), (ROAD_L - 2.4, ROAD_L - 1.2, -9.0, -6.6), (ROAD_L - 0.9, ROAD_L - 0.05, -6.3, -4.6)):
    box('weeds', gx0, gx1, gy0, gy1, 0.0 if gy1 < -6.5 and gx1 > ROAD_L - 0.2 else 0.16, 0.21, GRASS_T)   # 6b: บนหญ้า != บนคันหิน (0.2) ข้างเส้นหยุด
def _slant_prism(name, pts_in, x_out, z1, mat):
    """ปริซึมจากเส้นเอียง pts_in (ขึ้นตาม Y) ถึง X = x_out สูง z1 : หน้าบน + หน้าด้านถนน (ไม่มีหน้าล่าง/หัวท้าย = ชนกล่องข้างเคียง)"""
    bm = bmesh.new()
    top = [bm.verts.new((x, y, z1)) for x, y in pts_in]
    a, b = pts_in[0][1], pts_in[-1][1]
    ring = top + [bm.verts.new((x_out, b, z1)), bm.verts.new((x_out, a, z1))]
    bm.faces.new(ring[::-1])          # ทวนเข็มจากด้านบน (normal +Z)
    bot = [bm.verts.new((x, y, 0.0)) for x, y in pts_in]
    for i in range(len(pts_in) - 1):
        bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, mat)
def _slant_curb(a, b, w, h, c1, c2, seg=1.0):
    """คันหินสลับสีตามขอบ road_r ช่วงเอียง (ผิวด้านถนนอยู่บน road_r)"""
    o1, o2 = [], []
    y = a; i = 0
    while y < b - 1e-3:
        ye = min(b, y + seg); bm = bmesh.new()
        q = [(road_r(y), y), (road_r(y) + w, y), (road_r(ye) + w, ye), (road_r(ye), ye)]
        lo = [bm.verts.new((x_, y_, 0.0)) for x_, y_ in q]; hi = [bm.verts.new((x_, y_, h)) for x_, y_ in q]
        bm.faces.new(hi)
        for k in range(4): bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        (o1 if i % 2 == 0 else o2).append(obj_from_bm('curb', bm, c1 if i % 2 == 0 else c2))
        y = ye; i += 1
    join(o1, 'curb_a'); join(o2, 'curb_b')
_FRONT_R6 = ROAD_R3 + SW            # = FRONT_R (30) คงเดิม
for (a0, b0) in cut_mouths([(Y0, SOI_R[0]), (SOI_R[1], Y1)], 'R'):
    for (a, b, const) in rr_split(a0, b0):   # 6b
        if const:
            sidewalk(road_r(a) + 0.25, _FRONT_R6, a, b)
            striped_curb(road_r(a), road_r(a) + 0.25, a, b, 0.2, M['red'], M['white'])
        else:
            _slant_prism('sidewalk', rr_pts(a, b, 0.25), _FRONT_R6, 0.16, M['tiles'])
            _slant_curb(a, b, 0.25, 0.2, M['red'], M['white'])
for (_a, _b) in ung(Y0, NARROW_Y[0]):
    box('median_wide', NAR_X + 0.25, MED_L + 0.25, _a, _b, 0.0, 0.25, M['bconc'])   # 6b ZF-2: 4.8 -> 4.75
    striped_curb(NAR_X, NAR_X + 0.25, _a, _b, 0.25, M['black'], M['white'])
for k in range(8):
    t0 = NARROW_Y[0] + k * 2.5; xk = NAR_X + (MED_L - NAR_X) * (k + 1) / 8
    if ung(t0, t0 + 2.5) != [(t0, t0 + 2.5)]: continue   # v11: ตกในช่องกลับรถ
    box('median_taper', xk, MED_L + 0.25, t0, t0 + 2.5, 0.0, 0.25, M['bconc'])
    striped_curb(xk - 0.25, xk, t0, t0 + 2.5, 0.25, M['black'], M['white'])
# เกาะกลาง (เว้นช่องกลับรถ) + กระถางต้นไม้
NOSE_R = 1.6   # v9: หัวเกาะกลางที่ช่องกลับรถเป็นมุมมน + คันหินขาวดำโค้ง (sv_uturn) ทำใน 'median_nose' หลัง swept_curb — อยู่ในพื้นที่เกาะเดิม ช่อง UTURN ไม่เปลี่ยน
# v10: หัวเกาะยกสูง (tester02 r5 #4): ขอบขาวดำฝั่งเลนเรา (MED_L, เห็นใน sv_uturn) + โค้งหัวเกาะสูง NOSE_H ยาว NOSE_LEN ม. จากหัวเกาะ
#      ฝั่ง MED_R (ฝั่งที่รถ A/B วิ่งออกจากช่องกลับรถชิดเกาะ) คงสูง 0.25 เท่าเดิม ไม่ให้ล้อรถในคลิปทับขอบที่สูงขึ้น
NOSE_H = float(OPT.get('nose_h', 0.40)); NOSE_LEN = float(OPT.get('nose_len', 18.0))
for (a, b) in ung(Y0, UTURN[0]) + ung(UTURN[1], Y1):   # v11: เว้นช่องกลับรถเพิ่ม (MED_GAPS)
    a2 = a + NOSE_R if a == UTURN[1] else a; b2 = b - NOSE_R if b == UTURN[0] else b
    box('median', MED_L + 0.25, MED_R - 0.25, a2, b2, 0.0, 0.25, M['bconc'])
    if b == UTURN[0]:   # เกาะฝั่ง -Y: ช่วงท้าย NOSE_LEN ม. ก่อนหัวเกาะสูงขึ้น
        ym = b - NOSE_LEN
        curb_medl(a2, ym, 0.25)
        curb_medl(ym, b2, NOSE_H)
    elif a != UTURN[1]:  # v11: ช่วงที่ไม่ติดช่องกลับรถหลัก = ขอบสูงปกติ
        curb_medl(a2, b2, 0.25)
    else:               # เกาะฝั่งป้อม (+Y)
        ym = a + NOSE_LEN
        curb_medl(a2, ym, NOSE_H)
        curb_medl(ym, b2, 0.25)
    striped_curb(MED_R - 0.25, MED_R, a2, b2, 0.25, M['black'], M['white'])


# v11: OSM ฝั่งเราเลยช่องกลับรถเหลือ 2 เลน (way 970646416, เลนขวาสุดคือเลนเข้าช่องกลับรถ turn:lanes through|through|right)
#      -> เกาะกลางขยายจาก MED_L เป็น NAR_X ช่วง Y 55..75 (นอกเส้นทางผู้เล่น/รถ A B C ทั้งหมด ซึ่งเลี้ยวที่ Y 12-31)
WIDEN_Y = (55.0, 75.0)
for (_a, _b) in ung(WIDEN_Y[1], Y1):
    box('median_wide_n', NAR_X + 0.25, MED_L + 0.25, _a, _b, 0.0, 0.25, M['bconc'])
    striped_curb(NAR_X, NAR_X + 0.25, _a, _b, 0.25, M['black'], M['white'])
for k in range(8):
    t0 = WIDEN_Y[1] - (k + 1) * 2.5; xk = NAR_X + (MED_L - NAR_X) * (k + 1) / 8
    box('median_taper_n', xk, MED_L + 0.25, t0, t0 + 2.5, 0.0, 0.25, M['bconc'])
    striped_curb(xk - 0.25, xk, t0, t0 + 2.5, 0.25, M['black'], M['white'])

# พุ่มไม้ในกระถาง
def shrub(cx, cy, cz, r, sub=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(cx, cy, cz))
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    tex = bpy.data.textures.new('shrubn', 'CLOUDS'); tex.noise_scale = 0.35
    dm = o.modifiers.new('d', 'DISPLACE'); dm.texture = tex; dm.strength = r * 0.6
    o.scale = (1, 1, 0.7)
    o.data.materials.append(M['leaf'])
    return o
for (a, b) in [(Y0, UTURN[0]), (UTURN[1], Y1)]:
    pass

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
[dash_line(NAR_X - 0.35, _a, _b, 400, 0, 0.14, 'y') for (_a, _b) in ung(Y0, NARROW_Y[0])]
for x in (-4.1, -0.7):
    dash_line(x, NARROW_Y[1], -30, 3, 6)
    dash_line(x, -30, -0.5, 30, 0)          # เส้นทึบก่อนถึงแยก
for x in (MED_L - 0.1, MED_R + 0.1):                      # v9: เส้นประขาวสั้นต่อแนวขอบเกาะกลางผ่านช่องกลับรถ (sv_uturn เห็นเส้นประ 2 แถวบนยางมะตอยในช่อง)
    dash_line(x, UTURN[0] + 0.8, UTURN[1] - 0.8, 1.5, 3.0, 0.15)
dash_line(17.8, STOP_R + 0.5, STOP_R + 30, 30, 0)     # 6b: ฝั่งตรงข้าม 2 เลน -> เส้นแบ่งเลนเส้นเดียว (เดิม 17.8 + 21.9)
dash_line(17.8, STOP_R + 30, Y1, 3, 6)
dash_line(17.8, Y0, -40.0, 3, 6)                     # 6b: ต่อเส้นแบ่งเลนนอกรัศมี 60 ม. ด้านใต้ (v10 ไม่มีเส้นช่วง Y < 34)
dash_line(21.9, OPP3_Y[0], OPP3_Y[1], 3, 6)          # 6b: ช่วง 3 เลนตาม OSM
dash_line(ROAD_L + 0.35, Y0, Y1, 400, 0, 0.16)           # ขอบทางขาว (v9: 0.12 -> 0.16 ม. ลดรอยหยักตอนอบ G-42)
for (_a, _b, _c) in rr_split(Y0, Y1):                # 6b: ขอบทางขาวตาม road_r (ช่วงไล่ = แถบเอียง)
    if _c: dash_line(road_r(_a) - 0.35, _a, _b, 400, 0, 0.16)
    else:
        _bm = bmesh.new(); _q = [(road_r(_a) - 0.43, _a), (road_r(_a) - 0.27, _a), (road_r(_b) - 0.27, _b), (road_r(_b) - 0.43, _b)]
        _bm.faces.new([_bm.verts.new((x, y, 0.006)) for x, y in _q]); marks_w.append(obj_from_bm('mark', _bm, None))
for x in (MED_L - 0.25, MED_R + 0.25):                    # เส้นเหลืองข้างเกาะกลาง
    [dash_line(x, _a, _b, 400, 0, 0.12, 'y') for (_a, _b) in ung(NARROW_Y[1] if x < 5 else Y0, UTURN[0]) + ung(UTURN[1], WIDEN_Y[0] if x < 5 else Y1)]
[dash_line(NAR_X - 0.35, _a, _b, 400, 0, 0.14, 'y') for (_a, _b) in ung(WIDEN_Y[1], Y1)]   # v11: ขอบเกาะหลังขยาย
dash_line((ROAD_L + NAR_X) / 2, WIDEN_Y[1] - 8, Y1, 3, 6)                    # v11: เส้นแบ่ง 2 เลน
for x in (-4.1, -0.7): dash_line(x, UTURN[1] + 2, WIDEN_Y[0] + 4, 3, 6)
marks_w.append(plane('stop', ROAD_L + 0.45, MED_L - 0.33, -0.4, 0.0, 0.006, None))   # 6b: ไม่ทับเส้นขอบทางขาว/เส้นเหลือง
marks_w.append(plane('stop_r', MED_R + 0.33, ROAD_R - 0.45, STOP_R, STOP_R + 0.4, 0.006, None))   # 6b
for (ya, x0, x1) in [(1.2, ROAD_L + 0.45, MED_L - 0.4), (STOP_R - 4.6, MED_R + 0.4, ROAD_R - 0.4)]:   # 6b: ม้าลายฝั่งเราเริ่มพ้นเส้นขอบทาง (เลื่อน 5 ซม.)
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

# ---------------- ทางยกระดับ ----------------
DECK_X0, DECK_X1, DECK_Z = 2.5, 22.0, 8.2
VY0, VY1 = -261.0, 298.0             # v11: ปลายช่วงสะพาน (OSM bridge=viaduct) ; ต่อทางลาดลง 90 ม. (ค่าประมาณ)
RAMP = 90.0
assert (DECK_X0, DECK_X1, DECK_Z) == (2.5, 22.0, 8.2), 'แก้ค่าใน deck_shadow_x() ให้ตรงด้วย'
deck_parts = []
deck_parts.append(box('deck_slab', DECK_X0, DECK_X1, VY0, VY1, DECK_Z + 0.9, DECK_Z + 1.25, M['deckc']))
for gx in [DECK_X0 + 1.2 + 2.3 * k for k in range(int((DECK_X1 - DECK_X0 - 1.2) / 2.3) + 1)]:                       # คานใต้ทาง (ทรงตัว I แบบง่าย)
    deck_parts.append(box('girder', gx - 0.35, gx + 0.35, VY0, VY1, DECK_Z, DECK_Z + 0.9, M['deckc']))
    deck_parts.append(box('girder_f', gx - 0.55, gx + 0.55, VY0 + 0.03, VY1 - 0.03, DECK_Z - 0.12, DECK_Z + 0.08, M['deckc']))
for x0, x1 in ((DECK_X0 - 0.2, DECK_X0 + 0.25), (DECK_X1 - 0.25, DECK_X1 + 0.2)):  # กำแพงกันตก
    deck_parts.append(box('parapet', x0, x1, VY0, VY1, DECK_Z + 1.25, DECK_Z + 2.35, M['conc'], bevel=0.04))
    deck_parts.append(box('parapet_lip', x0 - 0.1, x1 + 0.1, VY0 + 0.03, VY1 - 0.03, DECK_Z + 0.55, DECK_Z + 1.24, M['conc']))
join(deck_parts, 'expressway')

# v11: ทางลาด (ดินถมกำแพงกันดิน) ที่ปลายสะพานทั้งสองด้าน: ผิวลาดจาก DECK_Z+1.25 ลงถึง 0.25 (ระดับเกาะกลาง) ใน RAMP ม.
RX0, RX1 = MED_L + 0.3, MED_R - 0.3      # 6b: ทางลาดอยู่ในเกาะกลางเท่านั้น (เดิมกว้างเท่าสะพาน 2.5–22 = ทับถนนฝั่งตรงข้ามที่รถสวนวิ่ง X 15.9–23.1)
def ramp(y_top, y_bot):
    bm = bmesh.new(); zt = DECK_Z + 1.25; zb = 0.25
    pts = [(RX0, y_top, zt), (RX1, y_top, zt), (RX1, y_bot, zb), (RX0, y_bot, zb)]
    top = [bm.verts.new(p) for p in pts]; bot = [bm.verts.new((p[0], p[1], 0.25)) for p in pts]
    for k in range(4): bm.faces.new((bot[k], bot[(k + 1) % 4], top[(k + 1) % 4], top[k]))
    bm.faces.new(top); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # 6b
    o = obj_from_bm('deck_ramp', bm, M['conc'])
    for x0, x1 in ((RX0, RX0 + 0.4), (RX1 - 0.4, RX1)):   # กำแพงกันตกบนทางลาด (ลาดตาม)
        bm = bmesh.new(); vs = []
        for (yy, zz) in ((y_top, zt + 0.01), (y_bot, zb + 0.01)):
            vs.append([bm.verts.new((x, yy, z)) for x, z in ((x0, zz), (x1, zz), (x1, zz + 1.1), (x0, zz + 1.1))])
        for k in range(4): bm.faces.new((vs[0][k], vs[1][k], vs[1][(k + 1) % 4], vs[0][(k + 1) % 4]))
        bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # 6b
        obj_from_bm('ramp_parapet', bm, M['conc'])
    return o
ramp(VY0, max(Y0 + 1, VY0 - RAMP)); ramp(VY1, min(Y1 - 1, VY1 + RAMP))
# v7: เสาตอม่อวางทีละต้นตาม Street View (ตารางหลักฐานใน qa/reports/dev02_r2.md) ไม่ใช้ระยะคงที่ 30 ม. ทั้งแนว
#     'sv' = เห็นในภาพอ้างอิง / 'grid' = ไม่เห็นในภาพไหนเลย คงตามระยะ 30 ม. เดิม (รอโอห์มยืนยัน)
PIER_X = 9.2
PIERS = [(-188, 'sv_150'), (-166, 'sv_150'), (-128, 'sv_65'), (-98, 'sv_65'), (-68, 'sv_65r'), (-38, 'grid'), (-8, 'grid'),
         (34, 'sv_uturn+sv_forward'), (52, 'grid'), (82, 'sv_forward'), (112, 'sv_forward'), (142, 'grid')]
PIERS = [(-248, 'grid11'), (-218, 'grid11')] + PIERS + [(172, 'grid11'), (202, 'grid11'), (232, 'grid11'), (262, 'grid11'), (290, 'grid11')]   # v11: ช่วงสะพานยาวขึ้น ระยะ 30 ม. (ไม่ได้ยืนยัน)
CAP_X0, CAP_X1 = DECK_X0 + 0.5, DECK_X1 - 0.5
def flared_pier(px, py, r=1.1, z0=0.25, zf=DECK_Z - 4.4, ztop=DECK_Z - 1.3, hy_top=1.05, n=56, rings=14):
    """เสากลมต้นเดียว หัวบานโค้ง (trumpet) ต่อเนื่องเข้าคานหัวเสา — ตามรูปทรงใน sv_65r / sv_uturn"""
    bm = bmesh.new(); prev = None
    zs = [z0] + [zf + (ztop - zf) * k / (rings - 1) for k in range(rings)]
    for zi, z in enumerate(zs):
        t = 0.0 if zi == 0 else (z - zf) / (ztop - zf)
        f = 1.0 - math.sqrt(max(0.0, 1.0 - t ** 1.6))          # โค้งแบบวงกลม (ชันขึ้นใกล้คาน)
        hl = r + (px - CAP_X0 - r) * f; hr = r + (CAP_X1 - px - r) * f; hy = r + (hy_top - r) * t
        ex = 2.0 + 6.0 * t ** 2                                    # หน้าตัดกลม -> เหลี่ยมมนที่หัวเสา
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n; c, sn = math.cos(a), math.sin(a)
            x = math.copysign(abs(c) ** (2 / ex), c) * (hr if c > 0 else hl)
            y = math.copysign(abs(sn) ** (2 / ex), sn) * hy
            ring.append(bm.verts.new((px + x, py + y, z)))
        if prev:
            for k in range(n):
                bm.faces.new((prev[k], prev[(k + 1) % n], ring[(k + 1) % n], ring[k]))
        prev = ring
    o = obj_from_bm('pier', bm, M['pierc'])
    for pl in o.data.polygons: pl.use_smooth = True
    box('pier_cap', CAP_X0, CAP_X1, py - hy_top, py + hy_top, ztop - 0.02, DECK_Z - 0.12, M['pierc'], bevel=0.06)
    return o
for py, ev in PIERS:
    flared_pier(PIER_X, py)
# v8: เสากลางช่องกลับรถ (sv_uturn: เสาหัวบานที่ ~83% ของความกว้างภาพ "ใช้ Street View เดาให้ใกล้สุด")
#     ฉายย้อนจากกล้อง sv_uturn ได้ตำแหน่งในช่องเปิด (12..31) เลือกจุดที่พ้นเส้นทางรถ A/B/ผู้เล่นในเกม (ดู dev02_r3.md)
#     (7.6, 20.7) r 0.95 -> ภาพ 80% ; ห่างเส้นทางรถเก๋ง A >= 0.37 ม., มอไซค์ B >= 0.30 ม., ผู้เล่น (หยุดที่ X<=3.4) >= 0.27 ม.
# v10: ย้ายตอม่อไปตั้งบนหัวเกาะฝั่ง -Y ของช่องกลับรถ (pier_mode=nose, ค่าเริ่มต้น) — หลักฐาน:
#   (1) sv_forward ของจริง: ทิศที่เสา (7.6, 20.7) ควรอยู่ (x≈445/480) เห็นเป็นท้องฟ้า/เสาไฟ ไม่มีตอม่อ ส่วนเสา Y 34 ตรงกับภาพ (x≈410)
#   (2) sv_uturn ของจริง: ตอม่อด้านขวาตั้งอยู่หลังขอบขาวดำของหัวเกาะยาว หัวเกาะอยู่ซ้ายของเสา (= Y มากกว่าเสา) ช่องเปิดกลับรถอยู่ระหว่างหัวเกาะนี้กับเกาะป้อม
#   (3) ฉายย้อนจุด 5 จุดของ sv_uturn: ถ้าเสาอยู่ที่ (7.6, 20.7) หาตำแหน่งกล้องที่เข้ากันไม่ได้ ถ้าเสาอยู่บนหัวเกาะ Y ≈ 9.6 ได้กล้อง (-7.5, 12.6) หันซ้าย 24° คลาดเฉลี่ย ~12 px
#   ช่องเปิด UTURN 12–31 ไม่เปลี่ยน ทางรถ A/B/C/ผู้เล่นในช่องเปิดโล่งทั้งหมด (เดิมเฉียดเสา 0.2–0.3 ม.)  pier_mode=v9 = เสากลางช่องเปิดแบบเดิม
PIER_MODE = OPT.get('pier_mode', 'nose')
UTURN_PIER = (PIER_X, UTURN[0] - 2.4, 0.95) if PIER_MODE == 'nose' else (7.6, 20.7, 0.95)
flared_pier(UTURN_PIER[0], UTURN_PIER[1], r=UTURN_PIER[2])

# v7: ไฟเติมใต้สะพาน (แทนแสงสะท้อนจากพื้นถนน/ตึกที่ Cycles อบได้ไม่พอ) — เป็น Light ไม่ใช่ mesh จึงไม่ถูกรวมเข้า chunk
#     ส่องขึ้นอย่างเดียว ไม่โดนพื้นถนน (พื้นใต้สะพานไม่สว่างเกิน) ปรับได้ด้วย bounce=<W/m2> (0 = ปิด)
BOUNCE = float(OPT.get('bounce', 1.0))   # v8: ตัวคูณรวม (1.0 = ค่าที่ตั้งตามภาพจริง, 0 = ปิด)
# v8: แรงไฟส่องขึ้นท้องสะพาน (W/m2) ทีละช่วง Y — ช่วง sv_65r (-100..-50) ต้องสว่างขึ้น, ช่วงช่องกลับรถ (-10..45) ต้องมืดลง
#     ช่วงต่อกันไล่ระดับทีละขั้น ไม่ให้เห็นรอยต่อ
DECK_FILL = [(VY0, -100, 2.6), (-100, -50, 3.0), (-50, -35, 2.3), (-35, -20, 1.6), (-20, 50, 0.7), (50, 70, 1.2), (70, VY1, 1.8)]   # v11: เฉพาะใต้สะพานจริง
PIER_FILL = float(OPT.get('pier_fill', 2.0))
def fill_light(name, cx, cy, sx, sy, z, e, rot=(math.pi, 0, 0), spread=80):
    """v8: ไฟเติมแบบไม่ทอดเงา (ไม่ต้องยิง shadow ray ทุก sample = อบเร็วขึ้นมาก) ใช้แทนแสงสะท้อนจากพื้นที่ Cycles อบได้ไม่พอ"""
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy
    L.energy = e * sx * sy; L.color = (1.0, 0.97, 0.92)
    try: L.spread = math.radians(spread)
    except Exception: pass
    for a, v in (('use_shadow', False), ('use_soft_falloff', True)):
        if hasattr(L, a): setattr(L, a, v)
    if hasattr(L, 'cycles') and hasattr(L.cycles, 'cast_shadow'): L.cycles.cast_shadow = False
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = (cx, cy, z); o.rotation_euler = rot
    for a in ('visible_camera', 'visible_glossy', 'visible_transmission'):
        if hasattr(o, a): setattr(o, a, False)
    return o
FILLS = []
if BOUNCE > 0:
    for (ya, yb, e) in DECK_FILL:   # 7 ดวงยาว (v7 = 24 ดวงทุก 40 ม.)
        FILLS.append(fill_light('FILL_under_deck', (DECK_X0 + DECK_X1) / 2, (ya + yb) / 2, DECK_X1 - DECK_X0 - 0.5, yb - ya, 1.0, BOUNCE * e))
    # เสา: ไฟแนวนอนสองข้าง เฉพาะเสาที่อยู่ในช่วงขี่จริง (ไม่ทอดเงา)
    for (px_, py_) in [(PIER_X, py) for py, ev in PIERS if -140 <= py <= 120] + [UTURN_PIER[:2]]:
        for sx_ in (px_ - 5.5, px_ + 5.5):
            FILLS.append(fill_light('FILL_pier', sx_, py_, 2.5, 4.5, 3.6, BOUNCE * PIER_FILL, rot=(0, -math.pi / 2 if sx_ < px_ else math.pi / 2, 0), spread=60))

# ---------------- ป้อมตำรวจใต้ทางยกระดับ (ช่องกลับรถ) ----------------
def police_booth(cx, cy):
    """v8 ป้อมตำรวจจราจรปากเกร็ด (sv_uturn): ตัวป้อมปูนขาวยาวตามแนวถนน ครึ่งฝั่ง +Y (ซ้ายภาพ) เป็นผนังขาวทึบเต็มสูง
    ครึ่งฝั่งช่องกลับรถ (-Y) มีหน้าต่างกระจกเข้มช่วงบน (z 1.5-2.9) ผนังขาวด้านล่าง / วงกลมน้ำเงินเรียบที่ขอบกระจก / หลังคาลาดเข้ม
    v8: ลดความลึก (X) จาก 4.6 เป็น 3.0 ม. ไม่ให้เสา Y 34 ทะลุหลังคา (R-59)"""
    hx, hy = 1.5, 2.8
    WB = flat('booth_white', (0.86, 0.86, 0.84, 1), 0.6)
    GL = flat('booth_glass_dark', (0.03, 0.035, 0.045, 1), 0.15)
    RF = flat('booth_roof_dark', (0.11, 0.12, 0.13, 1), 0.6)
    box('booth_base', cx - hx - 0.2, cx + hx + 0.2, cy - hy - 0.2, cy + hy + 0.21, 0.0, 0.3, M['bconc'])   # 6b: ด้าน +Y != ปลายคันหิน MED_L (Y 37.6)
    box('booth_body', cx - hx, cx + hx, cy - hy, cy + hy, 0.3, 3.2, WB)
    # v10 (tester02 r5 #3 + sv_forward/sv_uturn): ด้านหัว (-X หันหาผู้ขับใน sv_uturn) = ผนังขาวทึบ มีวงกลมฟ้าที่มุมบนติดด้าน -Y
    #      ด้าน -Y (หันหาช่องกลับรถ/รถที่วิ่งมาทาง +Y, เห็นใน sv_forward) = กระจกเข้มช่วงบน ผนังขาวด้านล่างสูง ~1/3 ของตัวป้อม
    GZ0 = float(OPT.get('booth_glass_z', 1.15))   # 1.15 / 3.35 (ชายคา) = 34% (v9 = 0.78 ≈ 15% ต่ำเกิน)
    box('booth_glass_s', cx - hx + 0.12, cx + hx - 0.12, cy - hy - 0.03, cy - hy + 0.02, GZ0, 2.9, GL)  # ด้าน -Y
    box('booth_sill_s', cx - hx + 0.08, cx + hx - 0.08, cy - hy - 0.08, cy - hy + 0.0, GZ0 - 0.06, GZ0, WB)   # ขอบล่างกระจก
    box('booth_eave', cx - hx - 0.25, cx + hx + 0.1, cy - hy - 0.25, cy + hy + 0.25, 3.2, 3.35, WB)
    bm = bmesh.new(); e = 0.4; ex = 0.12; z0, z1 = 3.35, 4.05
    lo = [bm.verts.new(c) for c in ((cx - hx - e, cy - hy - e, z0), (cx + hx + ex, cy - hy - e, z0), (cx + hx + ex, cy + hy + e, z0), (cx - hx - e, cy + hy + e, z0))]
    hi = [bm.verts.new(c) for c in ((cx - 0.3, cy - hy + 1.2, z1), (cx + 0.3, cy - hy + 1.2, z1), (cx + 0.3, cy + hy - 1.2, z1), (cx - 0.3, cy + hy - 1.2, z1))]
    for k in range(4):
        bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
    bm.faces.new(hi); bm.faces.new(lo[::-1])
    obj_from_bm('booth_roof', bm, RF)
    # วงกลมฟ้าขอบขาวบนผนังขาวด้าน -X มุมบนติดด้าน -Y — ทำเป็นแผ่นกลมนูน (อบ lightmap พร้อมผนัง) ไม่ใช่แผ่นภาพสี่เหลี่ยมพื้นดำ
    #      ไม่วาดตราสัญลักษณ์ตำรวจ (โลโก้จริง) — วงกลมเรียบ
    ccy, ccz = cy - hy + 0.75, 2.45
    def _disc(r, dx, mat, nm):
        dm = bmesh.new()
        vs = [dm.verts.new((cx - hx - dx, ccy + r * math.cos(2 * math.pi * k / 40), ccz + r * math.sin(2 * math.pi * k / 40))) for k in range(40)]
        dm.faces.new(vs[::-1])                      # normal ชี้ -X
        return obj_from_bm(nm, dm, mat)
    _disc(0.55, 0.02, flat('booth_ring_white', (0.92, 0.92, 0.90, 1), 0.4), 'booth_circle_ring')
    _disc(0.46, 0.03, flat('booth_circle_blue', (0.05, 0.22, 0.62, 1), 0.35), 'booth_circle_blue')
police_booth(6.3, UTURN[1] + 3.6)   # v8: X 4.8-7.8 (เสา Y34 เริ่ม X 8.1)
_bcx, _bcy, _bhx, _bhy = 6.3, UTURN[1] + 3.6, 1.5, 2.8      # v11c: ไฟใต้ชายคา (ชายคา z 3.2) ห่างผนัง 6 ซม.
box('booth_light_s', _bcx - 0.6, _bcx + 0.6, _bcy - _bhy - 0.16, _bcy - _bhy - 0.06, 3.10, 3.18, EMIT['booth']); add_light('booth', _bcx, _bcy - _bhy - 0.11, 3.14, (0, -1, 0))
box('booth_light_w', _bcx - _bhx - 0.16, _bcx - _bhx - 0.06, _bcy + 0.2, _bcy + 1.4, 3.10, 3.18, EMIT['booth']); add_light('booth', _bcx - _bhx - 0.11, _bcy + 0.8, 3.14, (-1, 0, 0))

# ---------------- เสาไฟจราจรแขนยื่น ----------------
SIGNALS = []
def signal(px, py, arm_to, face, head=None):  # face = +1 หันไป +Y, -1 หันไป -Y
    SIGNALS.append({'px': px, 'py': py, 'arm_to': arm_to, 'face': face})
    box('sig_pole', px - 0.13, px + 0.13, py - 0.13, py + 0.13, 0.0, 6.4, M['steel'], bevel=0.05)
    x0, x1 = sorted((px, arm_to))
    box('sig_arm', x0, x1, py - 0.08, py + 0.08, 6.0, 6.18, M['steel'])
    for hx in (arm_to + (1.8 if arm_to < px else -1.8), (px + arm_to) / 2):
        box('sig_head', hx - 0.22, hx + 0.22, py - 0.15, py + 0.15, 4.95, 5.95, head or M['dark'], bevel=0.03)
        for k, mat in enumerate(('sig_off', 'sig_off', 'sig_green')):
            z = 5.75 - k * 0.32
            bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.04, location=(hx, py - face * 0.16, z), rotation=(math.pi / 2, 0, 0))
            bpy.context.object.data.materials.append(M[mat])
# เสาไฟจราจรแขนยื่นอยู่เลยทางม้าลาย ฝั่งซ้าย (ตามภาพจริง)
signal(ROAD_L - 0.8, 7.0, 3.0, -1)
# v9: ป้ายทางม้าลายย้ายไปติดเสาไฟฟ้า (XWALK_POLE_Y) ตาม sv_forward/sv_left — เอาเสาป้ายเล็กแยกเดิมออก
signal(ROAD_R + 0.8, STOP_R + 1.0, MED_R + 1.0, 1)

# ---------------- เสาไฟฟ้า + สายไฟ ----------------
def concrete_pole(x, y, h=9.0):
    POLES.append((x, y, h))   # v11c
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.17, depth=h, location=(x, y, h / 2))
    o = bpy.context.object; o.data.materials.append(M['conc'])
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.object.mode_set(mode='OBJECT')
    o.scale = (1, 1, 1)
    # คอนสายไฟ
    for z in (h - 0.4, h - 1.4):
        box('xarm', x - 0.9, x + 0.9, y - 0.06, y + 0.06, z - 0.06, z + 0.06, M['conc'])
    box('transformer', x + 0.2, x + 0.75, y - 0.3, y + 0.3, h - 3.4, h - 2.4, M['transformer']) if random.random() < 0.3 else None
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
XWALK_POLE_Y = 1.2   # v9b: โอห์มยืนยัน 3 ธ.ค. ว่าเสาอยู่ใกล้เส้นหยุดรถ (ตรงกับ sv_left 88%)
for side_x in (ROAD_L - 0.7, ROAD_R3 + 0.7):   # 6b: เสาฝั่งขวาคงที่เดิม (26.7)
    prev = None
    for py in pole_y:
        if SOI_L[0] - 1 < py < SOI_L[1] + 1 and side_x < 0:
            continue
        if SOI_R[0] - 1 < py < SOI_R[1] + 1 and side_x > 0:
            continue
        _py = py + random.uniform(-1, 1)
        if side_x < 0 and py == 4:
            _py = XWALK_POLE_Y          # v9: เสาไฟฟ้าหน้าทางม้าลาย (sv_left ~88% ของภาพ) + ป้ายทางม้าลาย + ปลอกขาวดำ
        pts = concrete_pole(side_x, _py)
        if prev:
            for a, b in zip(prev, pts):
                wire(a, b, random.uniform(0.35, 0.8))
            for k in range(10 if side_x < 0 else 3):  # สายสื่อสารเพิ่มเติม (ระโยงระยาง)
                a = Vector(prev[4]) + Vector((random.uniform(-0.35, 0.35), 0, -0.8 - k * 0.12))
                b = Vector(pts[4]) + Vector((random.uniform(-0.35, 0.35), 0, -0.8 - k * 0.12))
                wire(a, b, random.uniform(0.6, 1.2))
        prev = pts


# v11: เสาไฟฟ้า/สายไฟต่อไปตลอดช่วงใหม่ (Y -412..-204 และ 152..412) ใช้ RNG แยก — ลำดับสุ่มของของเดิมไม่เปลี่ยน
_rp11 = random.Random(1111)
def _cpole11(x, y, h=9.0):
    POLES.append((x, y, h))   # v11c
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.17, depth=h, location=(x, y, h / 2)); bpy.context.object.data.materials.append(M['conc'])
    for z in (h - 0.4, h - 1.4): box('xarm', x - 0.9, x + 0.9, y - 0.06, y + 0.06, z - 0.06, z + 0.06, M['conc'])
    return [(x - 0.8, y, h - 0.35), (x + 0.8, y, h - 0.35), (x - 0.7, y, h - 1.35), (x + 0.7, y, h - 1.35)]
for side_x in (ROAD_L - 0.7, ROAD_R3 + 0.7):   # 6b: เสาฝั่งขวาคงที่เดิม (26.7)
    for rng in ((-412, -204), (160, 413)):   # 6b: เดิมซ้ำเสาเดิมที่ Y -204
        prev = None
        for py in range(rng[0], rng[1], 26):
            if any(sd == ('L' if side_x < 0 else 'R') and a - 1 < py < b + 1 for sd, a, b in MOUTHS): prev = None; continue
            pts = _cpole11(side_x, py + _rp11.uniform(-1, 1))
            if prev:
                for a_, b_ in zip(prev, pts): wire(a_, b_, _rp11.uniform(0.35, 0.8))
            prev = pts



# v11d (dev02 r8): เอาโคมออกจากเสาไฟฟ้าทุกต้น (t02r7 #1 — เสาไฟฟ้าริมทางเท้าจริงไม่มีโคม) แล้วเพิ่ม "เสาโคมเหล็กชุบกัลวาไนซ์" แยกต่างหาก
#   ก) ช่วงที่เกาะกลางฝั่งเราอยู่นอกแนวสะพาน (เกาะแคบ X 0.9–4.75, สะพานเริ่ม X 2.3) : เสาบนเกาะกลาง X 1.6 สูง 9.5 ม. แขนเดี่ยวยื่นไปทางเลนเรา (−X) 2.0 ม.
#      — sv_150 ของจริง: เสาโคมบนเกาะกลางข้างสะพาน ติดหัวไฟจราจรด้วย (ยืนยัน Y ≈ −170 ดู dev02_r8.md §4)
#   ข) ช่วง 3 เลน (เกาะกลางกว้างอยู่ใต้สะพานทั้งหมด ไม่มีที่ตั้งเสาบนพื้น) : เสาตั้งบนราวกันตกสะพานฝั่งเรา สูง 9 ม. แขนยื่นเหนือผิวสะพาน (+X)
#      — sv_65 / sv_back ของจริง: โคนเสาโคมอยู่ที่แนวราวสะพาน หัวโคมอยู่เหนือสะพาน (ตีความจากภาพเล็ก ดูรายงาน)
#   ค) ราวกันตกฝั่งตรงข้าม (X 21.97) ตลอดสะพาน แขนยื่นเหนือผิวสะพาน (−X) — ไม่มีภาพยืนยัน (ประมาณ) ; เว้นช่วงสถานี/แนวรางสายสีชมพู
#   ระยะห่าง 35 ม. ทุกชุด ยึดเสา Y −170 (ประมาณ — ภาพจริงเห็น 2 ต้นต่อภาพ) ; ไม่ใช้ random
LAMP_POLE = galv_mat('lamp_pole_v11d', (0.56, 0.57, 0.58), 0.15)
SIG_LENS_S = flat('sig_lens_static_v11d', (0.05, 0.05, 0.05, 1), 0.3)          # เลนส์หัวไฟเกาะกลาง (ไม่ใช่ sig_off: export ไม่ตัดทิ้ง เกมไม่สร้างดวงไฟให้)
SIG_YEL_S = flat('sig_yellow_med_v11d', (0.85, 0.62, 0.05, 1), 0.5)
LAMP_SP = 35.0; LAMP_Y0 = -170.0
SIG_END_Y = -196.0 if OPT.get('sig150', 'v11d') == 'v10' else -170.0           # ไฟจราจรท้ายฉาก (sv_150) ; sig150=v10 = ตำแหน่งเดิม
_lbm = bmesh.new()
def _prism(bm, x, y, z0, z1, r0, r1, n=8):
    lo = [bm.verts.new((x + r0 * math.cos(2 * math.pi * k / n), y + r0 * math.sin(2 * math.pi * k / n), z0)) for k in range(n)]
    hi = [bm.verts.new((x + r1 * math.cos(2 * math.pi * k / n), y + r1 * math.sin(2 * math.pi * k / n), z1)) for k in range(n)]
    for k in range(n): bm.faces.new((lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]))
    bm.faces.new(hi); bm.faces.new(lo[::-1])
def _bbox(bm, x0, x1, y0, y1, z0, z1):
    v = [bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([v[i] for i in f])
N_LAMP = {'median': 0, 'deck_l': 0, 'deck_r': 0}
def lamp_pole(x, y, zb, h, s, kind):
    """เสาโคมเรียว (ฐาน r 0.11 -> ยอด 0.06) โคนจมใต้ผิว 5 ซม. ; แขนยื่นไปทาง s (+1 = +X) ยาว 2.0 ม. ยกปลาย 0.35 ม. ; หัวโคม + แผ่นเลนส์เรืองแสง"""
    _prism(_lbm, x, y, zb - 0.05, zb + h, 0.11, 0.06)
    _bbox(_lbm, x - 0.17, x + 0.17, y - 0.17, y + 0.17, zb - 0.03, zb + 0.06)                   # แผ่นฐาน (ล่างจมใต้ผิว)
    zt = zb + h
    xa, xb_ = sorted((x, x + s * 1.55))
    xa, xb_ = sorted((x + s * 0.02, x + s * 1.55))
    _bbox(_lbm, xa, xb_, y - 0.035, y + 0.035, zt - 0.32, zt - 0.25)                          # แขน (ปลายในเริ่มในตัวเสา ไม่ซ้อนระนาบกับค้ำ)
    _bbox(_lbm, min(x + s * 0.045, x + s * 0.5), max(x + s * 0.045, x + s * 0.5), y - 0.03, y + 0.03, zt - 0.27, zt - 0.05)   # ค้ำ
    hx0, hx1 = sorted((x + s * 1.45, x + s * 2.15))
    _bbox(_lbm, hx0, hx1, y - 0.15, y + 0.15, zt - 0.40, zt - 0.24)                            # หัวโคม
    lx0, lx1 = sorted((x + s * 1.55, x + s * 2.05))
    box('lamp_lens_v11d', lx0, lx1, y - 0.11, y + 0.11, zt - 0.43, zt - 0.41, EMIT['street_lamp'])
    add_light('street_lamp', x + s * 1.80, y, round(zt - 0.43, 3), (0, 0, -1))
    N_LAMP[kind] += 1
def _gap_ok(y, pad=3.0):
    return all(not (g0 - pad < y < g1 + pad) for g0, g1 in MED_GAPS) and not (UTURN[0] - pad < y < UTURN[1] + pad)
_RAILS_L = [[tuple(p) for p in r_['pts']] for r_ in OSMD['rail']]
def _rail_x_near(x, y, d=2.0):
    for R_ in _RAILS_L:
        for a_, b_ in zip(R_, R_[1:]):
            if min(a_[1], b_[1]) <= y <= max(a_[1], b_[1]) and abs(b_[1] - a_[1]) > 1e-6:
                xr = a_[0] + (y - a_[1]) * (b_[0] - a_[0]) / (b_[1] - a_[1])
                for off in (-1.8, 0.0, 1.8):
                    if abs(xr + off - x) < d: return True
    return False
_STY = (min(p[1] for p in OSMD['station']), max(p[1] for p in OSMD['station'])) if OSMD.get('station') else None
_ky = [LAMP_Y0 + LAMP_SP * k for k in range(-7, 18)]
for _y in _ky:
    if not (Y0 + 8 < _y < Y1 - 8): continue
    narrow = _y < NARROW_Y[0] - 2 or _y > WIDEN_Y[1]           # เกาะกลางฝั่งเราอยู่ที่ NAR_X (นอกแนวสะพาน)
    if narrow and _gap_ok(_y):
        lamp_pole(NAR_X + 0.7, _y, 0.25, 9.5, -1.0, 'median')
    elif not narrow and VY0 + 4 < _y < VY1 - 4:                  # บนสะพาน: ช่องเปิดเกาะกลางไม่เกี่ยว
        lamp_pole(DECK_X0 + 0.02, _y, DECK_Z + 2.35, 9.0, +1.0, 'deck_l')   # ราวกันตก X 2.3–2.75
    if VY0 + 4 < _y < VY1 - 4 and not (_STY and _STY[0] - 6 < _y < _STY[1] + 6) and not _rail_x_near(DECK_X1 - 0.03, _y, 2.2):
        lamp_pole(DECK_X1 - 0.03, _y, DECK_Z + 2.35, 9.0, -1.0, 'deck_r')  # ราวกันตก X 21.75–22.2
obj_from_bm('lamp_pole_v11d', _lbm, LAMP_POLE)
print('V11D lamps', N_LAMP, 'power-pole lamps removed', len(POLES))

# v9: ปลอกขาวดำโคนเสา + ป้ายทางม้าลาย (แผ่นน้ำเงินสี่เหลี่ยม สามเหลี่ยมขาว — ไม่มีตัวหนังสือ/ไม่ใช่ภาพจริง) หันหาผู้ขับฝั่งเรา (-Y)
for k in range(5):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.185, depth=0.4, location=(ROAD_L - 0.7, XWALK_POLE_Y, 0.2 + 0.4 * k))
    bpy.context.object.data.materials.append(M['black'] if k % 2 == 0 else M['white'])
_XB = flat('xwalk_blue_v9', (0.04, 0.20, 0.62, 1), 0.4)
box('xwalk_sign', ROAD_L - 1.0, ROAD_L - 0.4, XWALK_POLE_Y - 0.24, XWALK_POLE_Y - 0.21, 2.45, 3.05, _XB)
bm = bmesh.new()
_tri = [(ROAD_L - 0.93, 2.53), (ROAD_L - 0.47, 2.53), (ROAD_L - 0.7, 2.96)]
vs = [bm.verts.new((x, XWALK_POLE_Y - 0.245, z)) for x, z in _tri]
bm.faces.new(vs); obj_from_bm('xwalk_sign_tri', bm, M['white'])
box('xwalk_strap', ROAD_L - 0.75, ROAD_L - 0.65, XWALK_POLE_Y - 0.21, XWALK_POLE_Y - 0.17, 2.6, 2.9, M['steel'])
# ก้อนสายไฟพันที่เสาฝั่งซ้าย (ช่วงตึกแถว)
for py in pole_y:
    if -115 < py < -20:
        for k in range(3):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=random.uniform(0.35, 0.6),
                location=(ROAD_L - 0.7 + random.uniform(-0.2, 0.2), py + random.uniform(-0.8, 0.8), random.uniform(5.2, 7.2)))
            o = bpy.context.object; o.scale = (0.6, 1.6, 0.7); o.data.materials.append(M['wire'])
# ---------------- อาคาร ----------------
def facade_material(name, color):
    m = pbr(name, 'plastered_wall_02', 2.5, color, 1.0, 0.5, var=0.15, fb=tuple(c * 0.62 for c in color[:3]) + (1,))
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    if not b.inputs['Base Color'].links:
        _rgb = n.new('ShaderNodeRGB'); _rgb.outputs[0].default_value = tuple(b.inputs['Base Color'].default_value)   # v11c
        l.new(_grime_v10(n, l, _rgb.outputs[0]), b.inputs['Base Color'])
        return m
    src = b.inputs['Base Color'].links[0].from_socket
    # v7: ลด saturation ของ texture (เดิมออกน้ำตาล) ให้เป็นปูนครีม/เทา
    hs = n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.25
    l.new(src, hs.inputs['Color']); src = hs.outputs['Color']
    # คราบหมองแบบจาง (v7: เลิกยืดแนวตั้ง 0.08 ซึ่งทำให้ดูเป็นลายไม้)
    co = n.new('ShaderNodeTexCoord'); mpp = n.new('ShaderNodeMapping'); mpp.inputs['Scale'].default_value = (0.9, 0.9, 0.7)
    l.new(co.outputs['Object'], mpp.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
    l.new(mpp.outputs[0], nz.inputs[0])
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[0].color = (0.84, 0.83, 0.81, 1); ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    l.new(nz.outputs['Fac'], ramp.inputs[0])
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 0.85
    l.new(src, mul.inputs[6]); l.new(ramp.outputs[0], mul.inputs[7])
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.6
    mul2 = n.new('ShaderNodeMix'); mul2.data_type = 'RGBA'; mul2.blend_type = 'MULTIPLY'; mul2.inputs[0].default_value = 0.6
    l.new(mul.outputs[2], mul2.inputs[6]); l.new(ao.outputs['AO'], mul2.inputs[7])
    l.new(_grime_v10(n, l, mul2.outputs[2]), b.inputs['Base Color'])   # v11c
    return m
COLORS = [(0.93, 0.89, 0.80, 1), (0.86, 0.87, 0.86, 1), (0.92, 0.86, 0.75, 1), (0.80, 0.84, 0.86, 1),
          (0.95, 0.93, 0.88, 1), (0.88, 0.80, 0.72, 1), (0.78, 0.82, 0.76, 1)]
FAC = [facade_material(f'fac{i}', c) for i, c in enumerate(COLORS)]

def ext_facade_mat(name='ext_facade_v10', seg=11.0):
    """v10: หน้าตึกส่วนต่อปลายถนน (กล่องยาวชิ้นเดียว) ให้ดูเป็นตึกแถวทีละหลัง: สีต่างกันทุก ~11 ม. (สุ่มจากชุดสี COLORS)
    ผนังกั้นเข้มบางๆ ระหว่างหลัง แถบหน้าต่างชั้นบน (มีเสากั้นทุก 2.75 ม. บางหลังไม่มีหน้าต่าง) ชั้นล่างเป็นหน้าร้าน/ประตูม้วนเข้ม
    ใช้พิกัด Object (= world เพราะ box() วางจุดยอดเป็นพิกัดโลก) ไม่มีไฟล์ภาพ"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l, b = m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.85
    co = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(co.outputs['Object'], sp.inputs[0])
    def math_(op, a, v=None):
        t = n.new('ShaderNodeMath'); t.operation = op
        l.new(a, t.inputs[0]) if not isinstance(a, float) else None
        if isinstance(a, float): t.inputs[0].default_value = a
        if v is not None:
            if isinstance(v, float): t.inputs[1].default_value = v
            else: l.new(v, t.inputs[1])
        return t.outputs[0]
    ys = math_('DIVIDE', sp.outputs['Y'], seg)
    idx = math_('FLOOR', ys); fr = math_('FRACT', ys)
    wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'; l.new(idx, wn.inputs['W'])
    cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    els = cr.color_ramp.elements
    for k, c in enumerate(COLORS):
        e = els[k] if k < 2 else els.new(0.0)
        e.position = k / len(COLORS); e.color = c
    l.new(wn.outputs['Value'], cr.inputs[0])
    col = cr.outputs['Color']
    # แถบหน้าต่างชั้นบน z 3.8-5.3 เสากั้นทุก 2.75 ม. ; หลังที่ค่าสุ่ม > 0.78 ไม่มีหน้าต่าง
    zin = math_('MULTIPLY', math_('GREATER_THAN', sp.outputs['Z'], 3.8), math_('LESS_THAN', sp.outputs['Z'], 5.3))
    mull = math_('LESS_THAN', math_('FRACT', math_('DIVIDE', sp.outputs['Y'], 2.75)), 0.78)
    haswin = math_('LESS_THAN', wn.outputs['Value'], 0.78)
    win = math_('MULTIPLY', math_('MULTIPLY', zin, mull), haswin)
    c1 = n.new('ShaderNodeMix'); c1.data_type = 'RGBA'; l.new(win, c1.inputs[0]); l.new(col, c1.inputs[6]); c1.inputs[7].default_value = (0.10, 0.13, 0.16, 1)
    # ชั้นล่าง z 0.2-2.9 หน้าร้าน/ประตูม้วนเทาเข้ม เว้นขอบ 0.6 ม. ต่อหลัง
    low = math_('MULTIPLY', math_('GREATER_THAN', sp.outputs['Z'], 0.2), math_('LESS_THAN', sp.outputs['Z'], 2.9))
    inner = math_('MULTIPLY', math_('GREATER_THAN', fr, 0.06), math_('LESS_THAN', fr, 0.94))
    shop = math_('MULTIPLY', low, inner)
    c2 = n.new('ShaderNodeMix'); c2.data_type = 'RGBA'; l.new(shop, c2.inputs[0]); l.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.28, 0.29, 0.30, 1)
    # ผนังกั้นระหว่างหลัง (เข้ม กว้าง ~0.45 ม.)
    wall = math_('LESS_THAN', fr, 0.04)
    c3 = n.new('ShaderNodeMix'); c3.data_type = 'RGBA'; l.new(wall, c3.inputs[0]); l.new(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (0.45, 0.44, 0.42, 1)
    l.new(c3.outputs[2], b.inputs['Base Color'])
    return m
EXT_FAC = ext_facade_mat()
SIGN_COLS = [(0.8, 0.05, 0.05, 1), (0.05, 0.25, 0.7, 1), (0.95, 0.75, 0.05, 1), (0.1, 0.5, 0.2, 1), (0.95, 0.95, 0.95, 1), (0.9, 0.35, 0.05, 1)]
SIGNS = [flat(f'sign{i}', c, 0.45) for i, c in enumerate(SIGN_COLS)]
SIGN_DIR = os.path.join(HERE, 'signs')
SIGN_IMG = []
if os.path.isdir(SIGN_DIR) and OPT.get('gen_signs', '0') == '1':  # v6: ป้ายชื่อร้านที่แต่งขึ้นเอง ปิดไว้ (ใช้เฉพาะชื่อที่อ่านออกจาก Street View)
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
    box('shop_front', gx0, gx1, y0 + 0.3, y1 - 0.3, 0.0, 3.2, M['shutter'] if random.random() < 0.45 else M['glass'])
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
FRONT_R = ROAD_R3 + SW   # 6b: แนวหน้าตึกขวาคงเดิม (30)
# v6: ตึกฝั่งซ้ายช่วง -114..-12 ย้ายไปสร้างในส่วน 'v6: ฝั่งซ้าย' ด้านล่าง
pass  # v11: แถวตึกสมมติ -> อาคารจาก Overture (shophouse_row(FRONT_L - 5.0, 44.0, Y1, +1, floors=(1, 2)))   # v7: เดิม 4-5 ชั้นชิดทางเท้า = กล่องเทาทึบกลาง sv_forward
pass  # v11 (เดิม shophouse_row ฝั่งขวา Y0..-108)   # v6: ช่วง -124..-32 สร้างใหม่ใน 'v6: ฝั่งตรงข้าม'
# v11: shophouse_row(FRONT_R, -30, -20, -1) -> Overture
# ฝั่งตรงข้ามเลยช่องกลับรถ: ของจริงโล่ง เห็นท้องฟ้า อาคารเตี้ย 1-2 ชั้นตั้งลึกเข้าไป + ต้นไม้
# v11: shophouse_row(FRONT_R + 22, ...) -> Overture (จำกัดสูง 6.6 ม. ในรัศมี 60 ม. ตาม Street View)
# v11: shophouse_row(FRONT_R, 70, Y1, -1) -> Overture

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

ROOF_L = flat('roof_light', (0.66, 0.67, 0.68, 1), 0.6, 0.0)   # v7: เมทัลชีทสีเทาอ่อน (sv_left/sv_forward)
SHED_STEEL = flat('shed_steel', (0.50, 0.51, 0.53, 1), 0.5, 0.0)
FENCE_RED = flat('fence_red', (0.62, 0.10, 0.08, 1), 0.55)
FENCE_GREY = flat('fence_grey', (0.62, 0.63, 0.64, 1), 0.5)
def arch_roof(name, x0, x1, y0, y1, ze, zc, mat, n=20, t=0.1):
    """หลังคาโค้ง (barrel) สันตามแกน Y"""
    bm = bmesh.new(); prev = None
    for k in range(n + 1):
        u = k / n; x = x0 - 0.5 + (x1 - x0 + 1.0) * u; z = ze + (zc - ze) * math.sin(math.pi * u)
        row = [bm.verts.new((x, y0, z)), bm.verts.new((x, y1, z))]
        if prev: bm.faces.new((prev[0], prev[1], row[1], row[0]))
        prev = row
    o = obj_from_bm(name, bm, mat); o.modifiers.new('s', 'SOLIDIFY').thickness = t
    return o
V6_GREY_LIGHT = flat('rear_grey', (0.70, 0.71, 0.72, 1), 0.6)
V6_BLUE_SHEET = flat('rear_blue_sheet', (0.20, 0.42, 0.66, 1), 0.5)
SKY_L = flat('skylight', (0.95, 0.96, 0.97, 1), 0.2, 0.0, 0.0, 0.12, 0.0)
def open_shed(fx, y0, y1, gate=None, setb=10.0):
    """โรงเรือนโครงเหล็กโล่ง หลังคาจั่ว 2 ช่วง ลานปูนหน้า รั้วเหล็กบนกำแพงเตี้ย ป้ายผ้าแดง 'ให้เช่า' (ตาม Street View)"""
    box('shed_yard', fx - 44, fx, y0, y1, 0.0, 0.06, M['yard'])
    sx0, sx1 = fx - 40, fx - setb                     # ตัวโรงเรือน (ถอยจากรั้ว)
    EZ, CZ = 8.5, 10.0                                # v8: หลังคาโค้งตื้น (ชายคา 8.5 ม. สัน 10 ม.) ตาม sv_left
    for py in [y0 + 1 + k * 8.0 for k in range(int((y1 - y0 - 2) / 8) + 1)]:
        for px in (sx0, sx1):
            box('shed_col', px - 0.2, px + 0.2, py - 0.2, py + 0.2, 0, EZ, SHED_STEEL)
        # โครงโค้งเหล็ก (ซี่) ทุก 8 ม.
        arch_roof('shed_rib', sx0, sx1, py - 0.12, py + 0.12, EZ - 0.35, CZ - 0.35, SHED_STEEL, t=0.3)
    box('shed_beam', sx1 - 0.19, sx1 + 0.19, y0 + 0.81, y1 - 0.81, EZ - 0.4, EZ, SHED_STEEL)
    box('shed_beam0', sx0 - 0.19, sx0 + 0.19, y0 + 0.81, y1 - 0.81, EZ - 0.4, EZ, SHED_STEEL)
    arch_roof('shed_roof', sx0, sx1, y0 + 0.5, y1 - 0.5, EZ, CZ, ROOF_L)
    # v8: ด้านหลังเปิดโล่ง (ของจริงมองทะลุเห็นลาน/อาคารด้านหลัง ใต้หลังคาสว่าง) แทนผนังเหล็กดำทึบ
    #     อาคารเตี้ยสีเทาอ่อน ผนังเมทัลชีทฟ้า ถอยลึกหลังโรงเรือน (ซ้ายภาพ sv_left)
    box('shed_rear_bldg', sx0 - 14, sx0 - 6, y0 + 0.5, y0 + 26, 0, 6.0, V6_GREY_LIGHT)
    box('shed_rear_blue', sx0 - 6.0, sx0 - 5.98, y0 + 3, y0 + 20, 0.3, 4.2, V6_BLUE_SHEET)   # 6b ZF-5
    # v9: โครงถักเหล็กจริง (Warren truss) ทุกซี่ + แป (purlin) ถี่ใต้แผ่นหลังคา ให้ดูเป็นโครงเหล็กโปร่งแบบ sv_left
    #     ทำใน bmesh ก้อนเดียว (ไม่เพิ่มจำนวนวัตถุ) ชิ้นละ 6-8 ซม.
    tb = bmesh.new()
    def _beam(p0, p1, t=0.07):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
        if L < 1e-4: return
        q = d.to_track_quat('Z', 'Y'); h = t / 2
        cs = [Vector((sx_ * h, sy_ * h, sz_)) for sz_ in (0, L) for (sx_, sy_) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        vs = [tb.verts.new(p0 + q @ c) for c in cs]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            tb.faces.new([vs[i] for i in f])
    def _arcz(u, drop):
        return EZ + (CZ - EZ) * math.sin(math.pi * u) - drop
    NS = 22
    for py in [y0 + 1 + k * 8.0 for k in range(int((y1 - y0 - 2) / 8) + 1)]:
        for i in range(NS):
            u0, u1 = i / NS, (i + 1) / NS
            xa, xb = sx0 + (sx1 - sx0) * u0, sx0 + (sx1 - sx0) * u1
            _beam((xa, py, _arcz(u0, 0.95)), (xb, py, _arcz(u1, 0.95)), 0.08)                 # คอร์ดล่าง
            if i % 2 == 0: _beam((xa, py, _arcz(u0, 0.95)), (xb, py, _arcz(u1, 0.3)), 0.06)   # ค้ำทแยงซิกแซก
            else:          _beam((xa, py, _arcz(u0, 0.3)), (xb, py, _arcz(u1, 0.95)), 0.06)
    for k in range(1, 16):                                                                    # แป ตามแนว Y
        u = k / 16.0; xk = sx0 + (sx1 - sx0) * u
        _beam((xk, y0 + 0.6, _arcz(u, 0.12)), (xk, y1 - 0.6, _arcz(u, 0.12)), 0.07)
    for k in range(1, 6):                                                                     # คานยาวใต้โครง (เดิม)
        u = k / 6.0; xk = sx0 + (sx1 - sx0) * u
        _beam((xk, y0 + 0.8, _arcz(u, 0.95)), (xk, y1 - 0.8, _arcz(u, 0.95)), 0.1)
    obj_from_bm('shed_truss', tb, SHED_STEEL)
    # อาคารสำนักงานขาวท้ายโรงเรือน (ฝั่งใกล้แยก)
    box('shed_office', sx0 + 2, sx1 + 2, y1 - 9, y1 + 0.5, 0, 6.5, M['whitepl'])
    # รั้ว: กำแพงเตี้ย + ราวเหล็ก + ประตูเปิดกว้างตรงกลาง
    gate0, gate1 = gate if gate else ((y0 + y1) / 2 - 7, (y0 + y1) / 2 + 7)
    for gy in (gate0, gate1):
        box('gate_post', fx - 0.42, fx - 0.28, gy - 0.07, gy + 0.07, 0, 1.6, M['red'])
    # v6 (sv_left): ช่วงฝั่งร้านจักรยาน = กระบะต้นไม้ปูนขาวเตี้ย มีหญ้า ไม่มีราว / ช่วงหลังประตู = กำแพงเตี้ย + ราวเหล็ก
    box('planter_wall', fx - 1.4, fx - 0.2, y0 + 0.3, gate0 - 0.4, 0, 0.55, M['whitepl'])
    box('planter_grass', fx - 1.3, fx - 0.3, y0 + 0.4, gate0 - 0.5, 0.55, 0.62, GRASS_T)
    for (a, b) in ((gate1, y1),):
        box('fence_wall', fx - 0.45, fx - 0.2, a, b, 0, 0.7, M['whitepl'])
        box('fence_rail', fx - 0.37, fx - 0.29, a, b, 1.55, 1.63, FENCE_RED)      # v7: กรอบแดง
        box('fence_rail_lo', fx - 0.37, fx - 0.29, a, b, 0.7, 0.76, FENCE_RED)
        for py in [a + 2.4 * k for k in range(int((b - a) / 2.4) + 1)]:
            box('fence_post', fx - 0.38, fx - 0.28, py - 0.04, py + 0.04, 0.7, 1.63, FENCE_RED)
        for py in [a + 0.12 * k for k in range(int((b - a) / 0.12))]:
            box('fence_bar', fx - 0.35, fx - 0.32, py - 0.01, py + 0.01, 0.76, 1.55, FENCE_GREY)
    # ป้ายผ้าแดง 'ให้เช่า' ที่รั้วและหน้าโรงเรือน
    for (yy, zz, xx) in ((gate1 + 3.5, 1.7, fx - 0.5), (gate1 + 16, 1.7, fx - 0.5), (y0 + 12, 5.0, sx1 + 0.25), (y1 - 14, 5.0, sx1 + 0.25)):
        box('banner_bg', xx - 0.03, xx, yy - 1.2, yy + 1.2, zz, zz + 0.9, M['red'])
        img_face(xx + 0.04, yy - 1.18, yy + 1.18, zz + 0.02, zz + 0.88, +1, 'for_rent_red.jpg', name='for_rent')
    # ศาลพระภูมิหัวมุมลาน
    # ศาลพระภูมิสีทอง บนปลายกระบะต้นไม้ ติดเสาไฟหัวมุม (sv_back / sv_left)
    box('shrine_base', fx - 1.05, fx - 0.65, y0 + 0.55, y0 + 0.95, 0.55, 1.6, M['whitepl'])
    box('shrine', fx - 1.25, fx - 0.45, y0 + 0.35, y0 + 1.15, 1.6, 2.3, M['yellow'], bevel=0.04)
    box('shrine_roof', fx - 1.35, fx - 0.35, y0 + 0.25, y0 + 1.25, 2.3, 2.45, M['red'], bevel=0.03)
# ======== v6: ฝั่งซ้าย 12–114 ม. ก่อนเส้นหยุด ตาม Street View (sv_back / sv_65 / sv_left) ========
def bx(name, fx, face, d0, d1, y0, y1, z0, z1, mat, bevel=0.0):
    """กล่องในพิกัดหน้าตึก: d = ระยะจากแนวหน้าตึกออกไปทางถนน (บวก = ยื่นออก)"""
    a, b = sorted((fx + face * d0, fx + face * d1))
    return box(name, a, b, y0, y1, z0, z1, mat, bevel)

V6 = {
    'old_conc': facade_material('fac_oldconc', (0.80, 0.77, 0.70, 1)),     # ตึกแถวเก่า ปูนเทาอมเบจ คราบดำ
    'old_cream': facade_material('fac_oldcream', (0.90, 0.86, 0.76, 1)),
    'old_grey': facade_material('fac_oldgrey', (0.76, 0.77, 0.77, 1)),
    'old_blue': facade_material('fac_oldblue', (0.74, 0.80, 0.84, 1)),
    'yellow_wall': facade_material('fac_yellow', (0.95, 0.82, 0.52, 1)),
    'white_wall': facade_material('fac_white', (0.96, 0.96, 0.94, 1)),
    'louver': flat('cafe_louver', (0.50, 0.24, 0.15, 1), 0.65),           # ระแนงไม้สีอิฐ/น้ำตาลแดง ชั้นบนร้านกาแฟ
    'mint': flat('cafe_mint', (0.55, 0.80, 0.72, 1), 0.5),                # กรอบ/ขอบกันสาดสีเขียวมิ้นต์
    'timber': flat('timber', (0.40, 0.25, 0.15, 1), 0.7),
    'deck': flat('deck_wood', (0.45, 0.30, 0.19, 1), 0.75),
    'roof_tile': flat('roof_tile_brown', (0.36, 0.20, 0.14, 1), 0.7),
    'tarp_blue': flat('tarp_blue', (0.10, 0.22, 0.58, 1), 0.6),
    'tarp_pink': flat('tarp_pink', (0.80, 0.25, 0.45, 1), 0.6),
    'board_white': flat('board_white', (0.88, 0.89, 0.90, 1), 0.45),
    'board_blue': flat('board_blue', (0.08, 0.22, 0.62, 1), 0.45),
    'board_grey': flat('board_grey', (0.42, 0.44, 0.46, 1), 0.5),
    'cabinet': flat('elec_cabinet', (0.62, 0.64, 0.64, 1), 0.4, 0.3),
    'shutter': M['shutter'],   # v9: ลอนห่าง 0.3 ม. ไม่เป็นลายมัวร์
    'interior': flat('shop_interior', (0.035, 0.035, 0.04, 1), 0.8),
    'tyre': flat('tyre_black', (0.02, 0.02, 0.02, 1), 0.8),
}
# ผ้าใบกันสาดสีซีด (ของจริงตามแนวนี้เป็นสีฟ้า/น้ำเงิน/เขียวหม่น ไม่สด)
AWN6 = [flat(f'awn6_{i}', c, 0.7) for i, c in enumerate([(0.16, 0.30, 0.55, 1), (0.30, 0.45, 0.62, 1), (0.22, 0.38, 0.28, 1), (0.62, 0.58, 0.50, 1)])]
SIGN6 = [flat(f'sign6_{i}', c, 0.5) for i, c in enumerate([(0.85, 0.86, 0.86, 1), (0.10, 0.25, 0.60, 1), (0.70, 0.12, 0.10, 1), (0.90, 0.75, 0.15, 1)])]

def painting_mat():
    """ภาพวาดนามธรรมหลากสี (แผ่นภาพหน้าร้านกาแฟใน sv_65) — สร้างจาก noise ไม่ใช่ภาพจริง"""
    m = bpy.data.materials.new('cafe_painting'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    co = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8
    l.new(co.outputs['Object'], nz.inputs[0])
    rp = n.new('ShaderNodeValToRGB'); el = rp.color_ramp.elements
    el[0].position = 0.35; el[0].color = (0.35, 0.25, 0.55, 1); el[1].position = 0.65; el[1].color = (0.85, 0.80, 0.25, 1)
    e = el.new(0.5); e.color = (0.30, 0.60, 0.35, 1)
    l.new(nz.outputs['Fac'], rp.inputs[0]); l.new(rp.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.6
    return m
V6['painting'] = painting_mat()

# ---- จักรยานโชว์หน้าร้าน (sv_back: จักรยานสีแดง ชมพู น้ำเงิน เรียงหน้าร้าน) ----
_BIKE = {}
def bicycle_template(col):
    key = tuple(col)
    if key in _BIKE:
        return _BIKE[key]
    fm = flat('bike_frame', col, 0.35, 0.3)
    parts = []
    for wy in (-0.52, 0.52):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.31, minor_radius=0.025, major_segments=20, minor_segments=6,
                                         location=(0, wy, 0.33), rotation=(0, math.pi / 2, 0))
        w = bpy.context.object; w.data.materials.append(V6['tyre']); parts.append(w)
    for (a, b_, r) in (((0, -0.52, 0.33), (0, -0.05, 0.36), 0.018), ((0, -0.05, 0.36), (0, 0.42, 0.78), 0.02),
                       ((0, -0.52, 0.33), (0, -0.12, 0.78), 0.016), ((0, -0.12, 0.78), (0, 0.42, 0.78), 0.02),
                       ((0, -0.05, 0.36), (0, -0.14, 0.84), 0.018), ((0, 0.52, 0.33), (0, 0.44, 0.9), 0.018)):
        A, B = Vector(a), Vector(b_); d = B - A
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=d.length, location=(A + B) / 2)
        c = bpy.context.object; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); c.data.materials.append(fm); parts.append(c)
    parts.append(box('bike_bar', -0.26, 0.26, 0.42, 0.46, 0.9, 0.93, V6['tyre']))
    parts.append(box('bike_seat', -0.06, 0.06, -0.24, -0.06, 0.84, 0.88, V6['tyre']))
    for p in parts:
        p.select_set(False)
    o = join(parts, 'bike_tpl')
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    _TPL.objects.link(o)
    _BIKE[key] = o
    return o
def bicycle(x, y, rotz, col):
    t = bicycle_template(col)
    o = t.copy(); sc.collection.objects.link(o)
    o.location = (x, y, 0.0); o.rotation_euler = (0, 0, rotz)
    return o

def wall_lamp_ac(fx, face, y, z):
    ac_unit(fx + face * 0.12, y, z, face)

# ---- ร้านจักรยาน/อะไหล่ ตึกแถว 4 ชั้นเก่า ติดลานโรงเรือน (sv_back) ----
BS_DEPTH = 7.0   # v9: ตึกร้านจักรยานลึก 7 ม. (เดิม 14) ผนังข้างไม่เป็นกำแพงเทายาวใน sv_left/sv_back — ด้านหลังเป็นโกดังเปิดโล่ง
def bike_shop_row(y0, y1, fx, face=+1):
    n = 3; bw = (y1 - y0) / n
    gh, fh = 3.6, 3.2; h = gh + 3 * fh
    mats = (V6['old_conc'], V6['old_conc'], V6['old_grey'])
    bx('forecourt', FRONT_L, face, -(FRONT_L - fx) * face, 0.0, y0, y1, 0.0, 0.18, M['tiles'])
    for i in range(n):
        a, b = y0 + i * bw, y0 + (i + 1) * bw; mat = mats[i]
        bx('bs_body', fx, face, -BS_DEPTH, -0.35, a, b, 0.0, h, mat)
        bx('bs_upper', fx, face, -0.35, 0.0, a, b, gh, h, mat)
        bx('bs_parapet', fx, face, -BS_DEPTH, 0.05, a, b, h, h + 0.8, mat)   # 6b: เดิมเกยกัน 4 ซม. หน้าระนาบเดียวกัน
        bx('bs_pier', fx, face, -0.34, 0.06, a - 0.01, a + 0.3, 0.0, h + 0.8, mat)   # 6b ZF-6
        bx('bs_interior', fx, face, -0.6, -0.34, a + 0.3, b - 0.01, 0.0, gh, V6['interior'])   # 6b
        # ม้วนประตูเหล็กพับขึ้นอยู่ด้านบน (เปิดร้าน)
        bx('bs_shutter_box', fx, face, -0.36, -0.1, a + 0.31, b - 0.01, gh - 0.55, gh - 0.05, V6['shutter'])   # 6b
        if V10_LIGHTS: shop_tube(fx, face, 0.22, 0.27, (a + b) / 2 - 0.6, (a + b) / 2 + 0.6, gh - 0.17, gh - 0.11)   # v11c: ใต้กันสาด (ท้อง gh-0.05)
        # ชั้น 2–4: หน้าต่างบานเลื่อน + เหล็กดัด, ชั้น 3–4 มีระเบียงยื่นราวเหล็ก
        for f in range(3):
            z = gh + f * fh
            bx('bs_band', fx, face, -0.05, 0.22, a - 0.02 if i == 0 else a, b, z - 0.12, z + 0.1, mat)   # 6b: คิ้วห้องแรกยื่นพ้นผนังข้าง (Y -26.5) 2 ซม.
            bx('bs_win', fx, face, -0.12, 0.005, a + 0.6, b - 0.5, z + 0.9, z + 2.4, M['glass'])
            for k in range(7):
                gy = a + 0.6 + (b - a - 1.1) * (k + 0.5) / 7
                bx('bs_grille', fx, face, 0.02, 0.05, gy - 0.012, gy + 0.012, z + 0.9, z + 2.4, M['dark'])
            if f >= 1:
                bx('bs_balc', fx, face, 0.0, 0.85, a + 0.05, b - 0.05, z - 0.05, z + 0.11, mat)   # 6b: บนพื้นระเบียง != บนคิ้ว
                bx('bs_rail', fx, face, 0.8, 0.85, a + 0.05, b - 0.05, z + 0.95, z + 1.0, M['steel'])
                for k in range(int((b - a) / 0.25)):
                    gy = a + 0.15 + k * 0.25
                    bx('bs_baluster', fx, face, 0.81, 0.84, gy - 0.01, gy + 0.01, z + 0.1, z + 0.95, M['steel'])
            if (i + f) % 2 == 0:
                ac_unit(fx + face * 0.12, a + 0.9, z + 0.2, face)
    # หน้าต่าง/ช่องลมเล็กที่ผนังข้างตึกฝั่งลานโรงเรือน
    for f in range(3):
        z = gh + f * fh
        for dd in (-3.0, -5.6):
            bx('bs_sidewin', fx, face, dd - 1.2, dd, y1, y1 + 0.03, z + 1.0, z + 2.2, M['glass'])
    # กันสาดคอนกรีตชั้นล่างยื่นคลุมลานหน้าร้าน
    bx('bs_canopy', fx, face, 0.0, 1.7, y0, y1, gh - 0.05, gh + 0.15, V6['old_conc'])
    # ผ้าใบ/ป้ายผ้าห้อยใต้กันสาด: ชมพูห้องแรก ฟ้าห้องกลาง (สีตามจริง ไม่มีตัวหนังสือ)
    bx('bs_tarp1', fx, face, 1.55, 1.62, y0 + 0.6, y0 + bw - 0.6, gh - 1.0, gh - 0.05, V6['tarp_pink'])
    bx('bs_tarp2', fx, face, 1.55, 1.62, y0 + bw + 0.4, y0 + 2 * bw - 0.4, gh - 1.1, gh - 0.05, V6['tarp_blue'])
    # ป้ายกล่องสีเทา (ชั้น 2 ห้องกลาง) + ป้ายขาวตัวอักษรน้ำเงินอ่านไม่ออก (ชั้น 3 ห้องติดลาน) -> ทำเป็นแผ่นสีเปล่า
    bx('bs_signbox', fx, face, 0.22, 0.6, y0 + bw + 0.8, y0 + 2 * bw - 0.8, gh + 0.4, gh + 2.6, V6['board_grey'])
    bx('bs_signwhite', fx, face, 0.86, 0.92, y0 + 2 * bw + 0.3, y1 - 0.3, gh + fh + 1.1, gh + fh + 1.9, V6['board_white'])
    bx('bs_signwhite_b', fx, face, 0.92, 0.93, y0 + 2 * bw + 0.3, y1 - 0.3, gh + fh + 1.1, gh + fh + 1.3, V6['board_blue'])
    # ป้ายโฆษณาใหญ่บนดาดฟ้า พื้นขาว ขอบ/แถบน้ำเงิน (ตัวเลขในภาพอ่านไม่ครบ จึงไม่ใส่ตัวหนังสือ)
    for py in (y0 + 2.0, y1 - 2.0):
        bx('bs_bb_post', fx, face, -3.2, -2.9, py - 0.15, py + 0.15, h, h + 7.5, M['steel'])
    bx('bs_bb', fx, face, -2.9, -2.7, y0 + 0.5, y1 - 0.5, h + 3.0, h + 8.0, V6['board_white'])
    bx('bs_bb_band', fx, face, -2.7, -2.68, y0 + 0.5, y1 - 0.5, h + 3.0, h + 3.7, V6['board_blue'])
    bx('bs_bb_frame', fx, face, -2.7, -2.68, y0 + 0.5, y1 - 0.5, h + 7.7, h + 8.0, V6['board_blue'])
    # จักรยานโชว์ 2 แถว: แถวหน้าบนลาน แถวในใต้กันสาด
    cols = [(0.75, 0.05, 0.06, 1), (0.85, 0.30, 0.55, 1), (0.12, 0.25, 0.70, 1), (0.85, 0.05, 0.10, 1), (0.05, 0.05, 0.06, 1), (0.30, 0.55, 0.85, 1)]
    k = 0; yy = y0 + 0.6
    while yy < y1 - 0.5:
        bicycle(fx + face * 1.0, yy, math.pi / 2 + random.uniform(-0.12, 0.12), cols[k % len(cols)]); k += 1
        yy += random.uniform(0.5, 0.62)
    yy = y0 + 0.9
    while yy < y1 - 0.8:
        bicycle(fx - face * 0.9, yy, math.pi / 2, cols[(k * 7) % len(cols)]); k += 1
        yy += 0.65

# ---- ตึกแถวเก่า 4 ชั้น ช่วงซอย 32 – ร้านกาแฟ ----
def old_shophouse(fx, a, b, floors, mat, face=+1, shutter='open', awn=None, sign=None, balcony=False):
    gh, fh = 3.6, 3.2; h = gh + (floors - 1) * fh
    bx('os_body', fx, face, -14.0, 0.0, a, b, 0.0, h, mat)
    bx('os_parapet', fx, face, -14.0, 0.05, a, b, h, h + 0.7, mat)   # 6b
    bx('os_pier', fx, face, 0.0, 0.08, a - 0.01, a + 0.25, 0.0, h + 0.72, mat)   # 6b: ด้าน -Y ไม่ทับคิ้ว/กำแพงดาดฟ้า
    if shutter == 'closed':
        bx('os_shutter', fx, face, -0.25, 0.02, a + 0.3, b - 0.05, 0.0, gh - 0.3, V6['shutter'])   # 6b ZF-1: 5 มม. -> 2 ซม.
    else:
        lo = 1.1 if shutter == 'half' else gh - 0.6
        bx('os_interior', fx, face, -0.5, 0.02, a + 0.3, b - 0.05, 0.0, gh - 0.3, V6['interior'])   # 6b ZF-1: หน้าเดิมทับ os_body (0 มม.)
        bx('os_shutter', fx, face, -0.25, 0.04, a + 0.31, b - 0.06, lo, gh - 0.31, V6['shutter'])    # 6b ZF-1
    if shutter == 'open' and V10_LIGHTS:   # v11c: หลอดที่ขอบบนช่องร้าน ใต้ม้วนประตู (gh-0.6) ยื่นพ้นหน้าห้องมืด
        _ty = (a + b) / 2; _hl = min(0.6, (b - a) / 2 - 0.5)
        shop_tube(fx, face, 0.03, 0.08, _ty - _hl, _ty + _hl, gh - 0.78, gh - 0.72)
    if awn is not None:  # กันสาดผ้าใบลาดเอียง
        bm = bmesh.new(); x0 = fx; x1 = fx + face * 1.6
        vs = [bm.verts.new(c) for c in ((x0, a + 0.1, gh - 0.2), (x1, a + 0.1, gh - 0.75), (x1, b - 0.1, gh - 0.75), (x0, b - 0.1, gh - 0.2))]
        bm.faces.new(vs if face > 0 else vs[::-1])
        o = obj_from_bm('os_awning', bm, awn); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.03
        bx('os_awn_val', fx, face, 1.58, 1.62, a + 0.1, b - 0.1, gh - 1.0, gh - 0.75, awn)
    if sign is not None:
        bx('os_sign', fx, face, 0.02, 0.14, a + 0.25, b - 0.2, gh - 0.1, gh + 0.75, sign)
    for f in range(1, floors):
        z = gh + (f - 1) * fh
        bx('os_band', fx, face, 0.0, 0.18, a, b, z - 0.12, z + 0.08, mat)
        bx('os_win', fx, face, -0.12, 0.005, a + 0.5, b - 0.45, z + 0.9, z + 2.45, M['glass'])
        for k in range(6):
            gy = a + 0.5 + (b - a - 0.95) * (k + 0.5) / 6
            bx('os_grille', fx, face, 0.02, 0.05, gy - 0.012, gy + 0.012, z + 0.9, z + 2.45, M['dark'])
        if balcony and f == 1:
            bx('os_balc', fx, face, 0.0, 0.7, a + 0.05, b - 0.05, z - 0.05, z + 0.09, mat)   # 6b
            bx('os_balc_wall', fx, face, 0.62, 0.7, a + 0.06, b - 0.06, z + 0.09, z + 1.0, mat)   # 6b: ปลาย/ล่างผนังระเบียง != พื้นระเบียง
        if random.random() < 0.6:
            ac_unit(fx + face * 0.12, a + random.uniform(0.6, 0.9), z + 0.15, face)
    if random.random() < 0.4:
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.55, depth=1.3, location=(fx - face * random.uniform(3, 8), (a + b) / 2, h + 1.35))
        bpy.context.object.data.materials.append(M['whitepl' if random.random() < 0.5 else 'steel'])

def old_row(fx, y0, y1, floors_list, mats, face=+1):
    y = y0; i = 0
    while y + 4.0 <= y1 + 0.01:
        b = min(y + 4.2, y1)
        if y1 - b < 3.8:
            b = y1
        old_shophouse(fx, y, b, floors_list[i % len(floors_list)], mats[(i // 2) % len(mats)], face,
                      shutter=('open', 'half', 'open', 'closed', 'open')[i % 5],
                      awn=AWN6[(i // 2) % len(AWN6)] if i % 3 != 2 else None,
                      sign=SIGN6[i % len(SIGN6)] if i % 2 == 0 else None, balcony=(i % 4 == 1))
        y = b; i += 1

# ---- ร้านกาแฟ/ร้านอาหาร 3 ชั้น ระแนงไม้สีอิฐ กรอบมิ้นต์ ระเบียงไม้มีหลังคาเพอร์โกล่า (sv_65) ----
def cafe(fx, y0, y1, face=+1):
    setb = 4.2                     # ตัวอาคารถอยจากรั้ว
    bfx = fx - face * setb
    gh, fh = 3.8, 3.3; h = gh + 2 * fh
    bx('cafe_body', bfx, face, -12.0, 0.0, y0, y1, 0.0, h, V6['white_wall'])
    bx('cafe_parapet', bfx, face, -12.0, 0.1, y0, y1, h, h + 0.5, V6['mint'])
    # ชั้นล่าง: กระจกกรอบไม้
    bx('cafe_glass', bfx, face, -0.05, 0.02, y0 + 0.4, y1 - 0.4, 0.2, gh - 0.3, M['glass2'])
    for k in range(int((y1 - y0) / 1.6) + 1):
        gy = y0 + 0.4 + k * 1.6
        if gy > y1 - 0.3: break
        bx('cafe_mull', bfx, face, 0.0, 0.08, gy - 0.05, gy + 0.05, 0.2, gh - 0.3, V6['timber'])
    # ชั้น 2–3: แผงระแนงไม้แนวนอนยื่นหน้าอาคาร + เสากรอบมิ้นต์ ช่องกระจกบางช่อง
    nb = 3; bw = (y1 - y0) / nb
    for f in range(2):
        z = gh + f * fh
        bx('cafe_slab', bfx, face, 0.0, 0.49, y0, y1, z - 0.1, z + 0.12, V6['mint'])   # 6b ZF-4
        for j in range(nb):
            a, b = y0 + j * bw, y0 + (j + 1) * bw
            if (j + f) % 3 == 2:   # ช่องกระจก
                bx('cafe_upglass', bfx, face, -0.1, 0.01, a + 0.3, b - 0.3, z + 0.3, z + fh - 0.3, M['glass2'])
                continue
            for s in range(13):
                zz = z + 0.25 + s * 0.23
                bx('cafe_louver', bfx, face, 0.25, 0.4, a + 0.15, b - 0.15, zz, zz + 0.09, V6['louver'])
    for j in range(nb + 1):   # 6b ZF-4: เดิมอยู่ในลูป for f (สร้างซ้ำ 2 ชิ้น)
        yy = y0 + j * bw
        bx('cafe_fin', bfx, face, -0.02, 0.5, yy - 0.12, yy + 0.12, gh - 0.09, h, V6['mint'])   # 6b: หลังครีบฝังผนัง 2 ซม. ; ล่างครีบ != ล่างพื้นยื่น
    # ระเบียงไม้ + เพอร์โกล่า
    bx('cafe_deck', fx, face, -setb, -0.15, y0, y1, 0.0, 0.45, V6['deck'])
    for k in range(int((y1 - y0) / 3.2) + 1):
        py = min(y0 + 0.2 + k * 3.2, y1 - 0.2)
        bx('cafe_post', fx, face, -0.5, -0.3, py - 0.1, py + 0.1, 0.45, 3.5, V6['timber'])
    bx('cafe_beam', fx, face, -0.55, -0.25, y0, y1, 3.3, 3.55, V6['timber'])
    for k in range(int((y1 - y0) / 0.5)):
        py = y0 + 0.25 + k * 0.5
        bx('cafe_rafter', fx, face, -setb, -0.2, py - 0.04, py + 0.04, 3.55, 3.7, V6['timber'])
    bx('cafe_roof', fx, face, -setb, 0.1, y0 + 0.01, y1 - 0.01, 3.72, 3.78, M['glass2'])   # 6b: ปลายหลังคา != ปลายพื้นยื่น/คิ้ว (Y -66)
    bx('cafe_fascia', fx, face, 0.0, 0.12, y0, y1, 3.45, 3.85, V6['mint'])
    # รั้ว: กำแพงปูนเตี้ย + เสาเหล็กดำ + ราวบน
    bx('cafe_wall', fx, face, -0.2, 0.0, y0, y1, 0.0, 0.6, M['conc'])
    for k in range(int((y1 - y0) / 1.6) + 1):
        py = min(y0 + 0.1 + k * 1.6, y1 - 0.1)
        bx('cafe_fpost', fx, face, -0.14, -0.06, py - 0.04, py + 0.04, 0.6, 1.25, M['dark'])
    bx('cafe_frail', fx, face, -0.14, -0.06, y0, y1, 1.2, 1.25, M['dark'])
    # แผ่นภาพวาดใหญ่หลังรั้ว (ใกล้ฝั่งแยก) + กระถางต้นไม้
    py = y1 - 3.2
    bx('cafe_paint_frame', fx, face, -0.55, -0.45, py - 1.35, py + 1.35, 0.5, 2.4, M['dark'])
    bx('cafe_paint', fx, face, -0.45, -0.43, py - 1.25, py + 1.25, 0.6, 2.3, V6['painting'])
    for py in (y0 + 1.0, y0 + 5.5, y1 - 0.8):
        shrub(fx - face * 0.8, py, 0.9, 0.55)
    # ตู้ไฟฟ้าสีเทาบนเสาเตี้ย ริมทางเท้าหน้ารั้ว
    bx('cab_post', fx, face, 0.35, 0.45, y1 - 7.0, y1 - 6.9, 0.16, 0.9, M['steel'])
    bx('cab', fx, face, 0.2, 0.6, y1 - 7.25, y1 - 6.65, 0.9, 1.75, V6['cabinet'])

# ---- บ้านปูนขาว 2 ชั้นหลังคาจั่วน้ำตาล ถอยร่น + อาคารสีเหลือง (sv_65 ไกลออกไป) ----
def gable_house(fx, y0, y1, face=+1):
    setb = 4.0; bfx = fx - face * setb
    a, b = sorted((bfx, bfx - face * 10.0))
    box('gh_body', a, b, y0 + 0.5, y1 - 0.5, 0.0, 6.4, V6['white_wall'])
    # หลังคาจั่วหันหน้าจั่วเข้าถนน (สันหลังคาตามแกน X)
    bm = bmesh.new(); ym = (y0 + y1) / 2
    for (ya, yb) in ((y0 - 0.1, ym), (ym, y1 + 0.1)):
        za = 6.4 if ya < ym - 0.01 else 8.6; zb = 8.6 if ya < ym - 0.01 else 6.4
        xa, xb = a - 0.6, b + 0.6
        vs = [bm.verts.new(c) for c in ((xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb))]
        bm.faces.new(vs)
    o = obj_from_bm('gh_roof', bm, V6['roof_tile']); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.12
    bm = bmesh.new(); xg = bfx + face * 0.02
    vs = [bm.verts.new(c) for c in ((xg, y0 + 0.5, 6.4), (xg, y1 - 0.5, 6.4), (xg, ym, 8.4))]
    bm.faces.new(vs); obj_from_bm('gh_gable', bm, V6['white_wall'])
    for z in (1.0, 4.0):
        bx('gh_win', bfx, face, -0.1, 0.02, ym - 1.6, ym + 1.6, z, z + 1.6, M['glass'])
    bx('gh_wall', fx, face, -0.2, 0.0, y0, y1, 0.0, 0.8, V6['white_wall'])
    for k in range(int((y1 - y0) / 2.0) + 1):
        py = min(y0 + 0.1 + k * 2.0, y1 - 0.1)
        bx('gh_fpost', fx, face, -0.15, -0.05, py - 0.05, py + 0.05, 0.8, 1.6, M['dark'])
    bx('gh_frail', fx, face, -0.15, -0.05, y0, y1, 1.55, 1.6, M['dark'])
    box('gh_yard', min(fx - 0.01 * face, bfx), max(fx - 0.01 * face, bfx), y0, y1, 0.0, 0.1, M['yard'])   # 6b: ไม่ทับหน้ากำแพงรั้ว

def yellow_bldg(fx, y0, y1, face=+1):
    bx('yb_body', fx, face, -12.0, 0.0, y0, y1, 0.0, 6.8, V6['yellow_wall'])
    bx('yb_parapet', fx, face, -12.0, 0.05, y0, y1, 6.8, 7.3, V6['yellow_wall'])
    bx('yb_front', fx, face, -0.3, 0.01, y0 + 0.4, y1 - 0.4, 0.0, 3.0, M['glass2'])
    bx('yb_awn', fx, face, 0.0, 1.4, y0 + 0.1, y1 - 0.1, 3.1, 3.25, V6['old_cream'])
    bx('yb_win', fx, face, -0.1, 0.01, y0 + 0.8, y1 - 0.8, 4.2, 5.8, M['glass'])

# ---- วางจริง ----
BIKESHOP_FX = FRONT_L - 1.8                      # ตึกร้านจักรยานถอยจากทางเท้า มีลานหน้าร้าน
bike_shop_row(SOI_L[1] + 0.5, -12.5, BIKESHOP_FX)
open_shed(FRONT_L, -12.0, 42.0, gate=(-6.0, 0.0), setb=9.0)
old_row(FRONT_L, -66.0, SOI_L[0] - 0.5, (4, 4, 5, 4, 4, 3), (V6['old_cream'], V6['old_conc'], V6['old_blue'], V6['old_grey']))
cafe(FRONT_L, -80.0, -66.0)
gable_house(FRONT_L, -92.0, -80.0)
yellow_bldg(FRONT_L, -98.0, -92.0)
old_row(FRONT_L, -114.0, -98.0, (3, 3, 2, 3), (V6['old_cream'], V6['old_grey']))
# ป้ายโฆษณาบนหลังคาตึกแถวช่วงซอย (ใน sv_back เป็นภาพคนพื้นฟ้า-แดง: ทำเป็นบล็อกสี ไม่มีภาพคน/ตัวหนังสือ)
box('bb_post', FRONT_L - 6, FRONT_L - 5.7, -45, -44.7, 14.0, 18.0, M['steel'])
box('bb_post2', FRONT_L - 6, FRONT_L - 5.7, -38.3, -38.0, 14.0, 18.0, M['steel'])
box('billboard', FRONT_L - 5.6, FRONT_L - 5.4, -46.5, -36.5, 16.0, 20.5, V6['board_blue'])
box('billboard_blk', FRONT_L - 5.39, FRONT_L - 5.37, -44.0, -40.0, 16.4, 20.1, flat('bb_red', (0.75, 0.15, 0.12, 1), 0.5))
box('billboard_blk2', FRONT_L - 5.39, FRONT_L - 5.37, -39.5, -37.0, 16.4, 18.0, V6['board_white'])
# อาคารเรียงสองฝั่งซอย 32
for side in (-1, +1):
    yb = SOI_L[0] - 0.5 if side < 0 else SOI_L[1] + 0.5
    x = FRONT_L - 12
    while x > FRONT_L - 70:
        w_ = random.uniform(4, 8); h_ = random.choice((7.5, 10.9, 14.3))
        y_a, y_b = (yb - 12, yb - 0.05) if side < 0 else (yb, yb + 6)   # 6b: ไม่ทับผนังข้าง os_body ที่ Y -35.5   # v9: ฝั่งติดลานโรงเรือนลึก 6 ม. (เดิม 12 = ผนังเทาทึบยาว sv_back/sv_left)
        box('soi_bldg', x - w_, x, y_a, y_b, 0, h_, random.choice((M['whitepl'], M['facade'] if 'facade' in M else M['whitepl'])))
        for z in [2.0 + 3.4 * k for k in range(int(h_ / 3.4))]:
            yf = y_b + 0.02 if side < 0 else y_a - 0.02
            box('soi_win', x - w_ + 0.8, x - 0.8, min(yf, yf + 0.05 * side), max(yf, yf + 0.05 * side), z + 1.2, z + 2.6, M['glass'])
        x -= w_ + random.uniform(0, 0.6)

# ======== v9: โกดังเปิดโล่งหลังร้านจักรยาน (sv_back ขวาภาพ / sv_left ซ้ายภาพ): หลังคาเมทัลชีท เสาเหล็ก ด้านในมืด ด้าน +Y เปิดต่อกับโรงเรือน ========
def open_bay(x0, x1, y0, y1, ez=7.6):
    roof = sheet_roof_mat('bay_roof_v9', (0.30, 0.31, 0.33), 0.2, 'Y')
    box('bay_floor', x0, x1 - 0.01, y0 + 0.01, y1, 0.0, 0.06, M['yard'])   # 6b
    box('bay_roof', x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.6, ez, ez + 0.12, roof)
    box('bay_back', x0 + 0.2, x1, y0, y0 + 0.2, 0.0, ez, flat('bay_dark_v9', (0.075, 0.075, 0.08, 1), 0.8))   # ผนังในสุดมืด
    box('bay_side', x0, x0 + 0.2, y0, y1, 0.0, ez, flat('bay_dark_v9b', (0.09, 0.09, 0.095, 1), 0.8))
    x = x1 - 0.3
    while x > x0 + 1:
        box('bay_col', x - 0.15, x + 0.15, y1 - 0.45, y1 - 0.15, 0.0, ez, SHED_STEEL)
        box('bay_col_b', x - 0.15, x + 0.15, (y0 + y1) / 2 - 0.15, (y0 + y1) / 2 + 0.15, 0.0, ez, SHED_STEEL)
        x -= 6.0
    box('bay_beam', x0, x1, y1 - 0.5, y1 - 0.1, ez - 0.5, ez, SHED_STEEL)
    for k in range(int((x1 - x0) / 1.5)):
        xx = x0 + 0.75 + k * 1.5
        box('bay_purlin', xx - 0.04, xx + 0.04, y0 + 0.01, y1, ez - 0.14, ez, SHED_STEEL)   # 6b
    for (xx, yy) in ((x1 - 8, y0 + 2.5), (x1 - 15, y0 + 1.8)):                    # ของกองมืดๆ ข้างใน
        box('bay_stuff', xx - 1.5, xx + 1.5, yy - 1.0, yy + 1.0, 0.06, 1.6, flat('bay_stuff_v9', (0.12, 0.11, 0.10, 1), 0.8))
open_bay(FRONT_L - 40.0, BIKESHOP_FX - BS_DEPTH - 0.3, SOI_L[1] + 6.8, -12.2)

# ======== v6: ฝั่งตรงข้าม ช่วงใต้/หลังทางยกระดับ (sv_65r) ========
def opp_old_bldg(fx, y0, y1, face=-1):
    """ตึกปูนเก่าสีเทา 5 ชั้น หน้าต่างแนวยาว ป้ายสีชมพูชั้นล่าง (sv_65r ซ้ายภาพ)"""
    mat = V6['old_grey']; gh, fh = 3.8, 3.2; h = gh + 4 * fh
    bx('ob_body', fx, face, -16.0, 0.0, y0, y1, 0.0, h, mat)
    bx('ob_front', fx, face, -0.4, 0.01, y0 + 0.5, y1 - 0.5, 0.0, gh - 0.3, V6['interior'])
    bx('ob_sign', fx, face, 0.0, 0.12, y0 + 1.0, y0 + 7.0, gh - 0.2, gh + 1.0, flat('sign_pink', (0.85, 0.40, 0.55, 1), 0.5))
    for f in range(4):
        z = gh + f * fh
        bx('ob_slab', fx, face, 0.0, 0.6, y0, y1, z - 0.1, z + 0.15, mat)
        bx('ob_win', fx, face, -0.15, 0.01, y0 + 0.6, y1 - 0.6, z + 1.0, z + 2.5, M['glass'])
        for k in range(int((y1 - y0) / 3.0)):
            gy = y0 + 1.5 + k * 3.0
            bx('ob_col', fx, face, 0.0, 0.58, gy - 0.2, gy + 0.2, z, z + fh, mat)   # 6b: หน้าเสา != หน้าพื้นยื่น

def hut(cx, cy, w, d, h, face=-1):
    """ศาลา/เพิงหลังคาจั่วสีน้ำตาลหลังต้นไม้"""
    box('hut_body', cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, 0.0, h, V6['white_wall'])
    gable('hut_roof', cx - w / 2 - 0.4, cx + w / 2 + 0.4, cy - d / 2 - 0.4, cy + d / 2 + 0.4, h, h + 1.6, V6['roof_tile'])

def long_warehouse(fx, y0, y1, face=-1, setb=9.0):
    """โกดังยาวชั้นเดียว ผนังขาว หลังคาเมทัลชีทสีเทาเข้ม กำแพงเตี้ยสีขาวด้านหน้า (sv_65r กลางภาพ)"""
    bfx = fx - face * setb
    a, b = sorted((bfx, bfx - face * 18.0))
    box('wh_body', a, b, y0, y1, 0.0, 4.2, V6['white_wall'])
    gable('wh_roof', a, b, y0 - 0.6, y1 + 0.6, 4.2, 6.0, sheet_roof_mat('wh_roof_v9', (0.40, 0.42, 0.44), 0.2, 'X'))   # v9: เดิม metallic 0.3 สีเข้ม อบแล้วดำ (G-38)
    for k in range(int((y1 - y0) / 4.0)):
        gy = y0 + 1.0 + k * 4.0
        bx('wh_win', bfx, face, -0.05, 0.02, gy, gy + 2.2, 1.6, 2.8, M['glass'])
    box('wh_yard', min(fx - 0.01 * face, bfx), max(fx - 0.01 * face, bfx), y0, y1, 0.0, 0.08, M['yard'])   # 6b
    bx('wh_wall', fx, face, -0.25, 0.0, y0, y1, 0.0, 1.0, V6['white_wall'])

def market_stalls(fx, y0, y1, face=-1):
    """แผงร้านค้าชั้นเดียว ผ้าใบน้ำเงิน/ส้ม (sv_65r ขวาภาพ หลังเสาตอม่อ)"""
    cols = [V6['tarp_blue'], flat('tarp_orange', (0.85, 0.45, 0.10, 1), 0.6), V6['tarp_blue'], flat('tarp_red', (0.70, 0.12, 0.10, 1), 0.6)]
    y = y0; i = 0
    while y < y1 - 3:
        b = min(y + 4.0, y1)
        bx('ms_body', fx, face, -8.0, -2.5, y, b - 0.2, 0.0, 3.4, V6['old_cream'])
        bx('ms_front', fx, face, -2.55, -2.45, y + 0.3, b - 0.5, 0.0, 2.8, V6['interior'])
        bm = bmesh.new(); x0 = fx - face * 2.5; x1 = fx + face * 0.2
        vs = [bm.verts.new(c) for c in ((x0, y, 3.0), (x1, y, 2.3), (x1, b - 0.2, 2.3), (x0, b - 0.2, 3.0))]
        bm.faces.new(vs); o = obj_from_bm('ms_tarp', bm, cols[i % len(cols)]); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.03
        for py in (y + 0.1, b - 0.3):
            bx('ms_pole', fx, face, 0.1, 0.18, py, py + 0.08, 0.0, 2.3, M['steel'])
        y = b; i += 1

# ตำแหน่งตาม sv_65r (มองไป +X: ซ้ายภาพ = ฝั่งแยก)
opp_old_bldg(FRONT_R + 6.0, -50.0, -32.0)
hut(FRONT_R + 14.0, -54.5, 5.0, 4.5, 2.8)
long_warehouse(FRONT_R, -71.0, -57.0)
market_stalls(FRONT_R + 4.0, -106.0, -84.0)

# กรวยจราจรสีส้มตรงหัวเกาะช่องกลับรถข้างป้อมตำรวจ (sv_uturn)
CONE_O = flat('cone_orange', (0.95, 0.35, 0.05, 1), 0.5)
for (cx_, cy_) in ((5.3, UTURN[1] + 0.55), (6.1, UTURN[1] + 0.45), (6.9, UTURN[1] + 0.4)):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.17, radius2=0.03, depth=0.7, location=(cx_, cy_, 0.25 + 0.38))
    bpy.context.object.data.materials.append(CONE_O)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.12, depth=0.1, location=(cx_, cy_, 0.25 + 0.42))
    bpy.context.object.data.materials.append(M['white'])
    box('cone_base', cx_ - 0.22, cx_ + 0.22, cy_ - 0.22, cy_ + 0.22, 0.25, 0.29, CONE_O)

# ที่ดินว่าง ล้อมรั้ว ช่วงต้นทาง (~150 ม. ก่อนแยก)
grass = flat('grass', (0.18, 0.26, 0.08, 1), 0.9)
box('lot_grass', FRONT_L - 40, FRONT_L, LOT_Y0, -116.0, 0.0, 0.08, grass)
# v8: รั้วเสาปูนสีเทาเตี้ย ห่างทุก 3 ม. (ไม่ใช่รั้วไม้) + แนวพุ่มไม้ทึบด้านหลังรั้ว (กล่องเดียวยาวต่อเนื่อง พื้นที่อบน้อย)
for py in [LOT_Y0 + 3.0 * k for k in range(int((-116 - LOT_Y0) / 3.0) + 1)]:
    box('lot_post', FRONT_L - 0.22, FRONT_L - 0.1, py - 0.06, py + 0.06, 0, 1.5, M['conc'])   # v8b: เสาปูนเทา (bconc ออกน้ำตาลเหมือนไม้)
# v8b: แนวพุ่มไม้เป็นก้อนๆ สูงต่ำไม่เท่ากัน มีช่องให้เห็นรั้ว (เดิมกล่องเขียวเรียบ 3 ม. ดูเป็นกำแพงทาสี — tester02 r3 #4)
# v9: แต่ละพุ่ม = กลุ่มก้อนเล็ก 4-7 ก้อน ผิวขรุขระถี่ (displace 2 ชั้น) + วัสดุใบไม้ (จุดใบ/ช่องมืด/bump) แทนก้อนเรียบเดียว (tester02 r4 #4)
from mathutils import noise as _mnoise
def leafy_clump(cx, cy, r, h):
    """กลุ่มก้อนใบ 4-7 ก้อน สร้างด้วย bmesh โดยตรง (เร็ว ไม่ใช้ bpy.ops) ผิวขรุขระ 2 ชั้น: ก้อนใหญ่ + กระจุกใบถี่"""
    bm = bmesh.new()
    for k in range(random.randint(4, 7)):
        rr = r * random.uniform(0.38, 0.62)
        px = cx + random.uniform(-0.55, 0.55) * r; py = cy + random.uniform(-0.7, 0.7) * r
        pz = random.uniform(0.35, 1.0) * h * 0.75 + rr * 0.4; sz = random.uniform(0.75, 0.95)
        res = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rr)
        for v in res['verts']:
            d = v.co.normalized(); w = Vector((px, py, pz)) + Vector((v.co.x, v.co.y, v.co.z * sz))
            n1 = _mnoise.noise(w * 2.2) ; n2 = _mnoise.noise(w * 7.5)
            v.co = Vector((px, py, pz)) + Vector((d.x, d.y, d.z * sz)) * rr * (1.0 + 0.32 * n1 + 0.16 * n2)
    for f in bm.faces: f.smooth = False
    return obj_from_bm('shrub_clump', bm, M['shrub_leaf'])
random.seed(8151)
_hy = LOT_Y0 + 1.0
while _hy < -119.0:
    _r = random.uniform(0.9, 1.5)
    leafy_clump(FRONT_L - random.uniform(1.4, 2.6), _hy, _r, random.uniform(1.2, 2.2))
    _hy += _r * random.uniform(1.2, 1.9)
# ต้นไม้ใหญ่ (โมเดล glb = props ไม่อบ lightmap) 3 แถว เรือนยอดชนกัน
random.seed(8150)
LOT_TREES = []
for row, (xa, xb, step, hh) in enumerate(((1.0, 2.6, 4.0, (5.5, 8)), (1.5, 4.0, 5.0, (9, 13)), (5.5, 9.0, 6.0, (11, 15)), (10.0, 15.0, 7.0, (12, 16)))):
    y = LOT_Y0 + random.uniform(0, step)
    while y < -120:
        LOT_TREES.append((FRONT_L - random.uniform(xa, xb), y, random.uniform(*hh)))
        y += step * random.uniform(0.8, 1.15)
condo_x = FRONT_L - 38
# v11: คอนโด 78 ม. สมมติ -> The Key แจ้งวัฒนะ อาคาร A/B ตามรูปทรง OSM (Overture class=apartments)
for z in ():
    box('condo_win', condo_x + 14, condo_x + 14.05, -213, -187, z + 0.3, z + 1.5, M['glass'])
    box('condo_balc', condo_x + 14, condo_x + 14.8, -214, -186, z - 0.2, z, M['whitepl'])
    box('condo_winN', condo_x - 12, condo_x + 12, -185, -184.95, z + 0.3, z + 1.5, M['glass'])
signal(ROAD_L - 0.8, SIG_END_Y, NAR_X - 1.0, +1, head=flat('sig_yellow', (0.85, 0.62, 0.05, 1), 0.5))   # v7: ตู้ไฟเหลือง (sv_150) ; v11d: Y −196 -> −170 (dev02_r8 §4)
# หัวไฟจราจรบนเกาะกลาง (sv_150: หัวไฟติดเสาโคมบนเกาะกลาง หันหาผู้ขับฝั่งเรา) + ปลอกขาวดำโคนเสา + หลักขาวดำเกาะพักคนข้าม (ประมาณจำนวน/ตำแหน่ง)
_sx = NAR_X + 0.7
for _k in range(2):                                         # 2 หัวซ้อน (ภาพจริงเห็นตู้เหลืองหลายตู้บนเกาะกลาง)
    _hz = 2.55 + _k * 1.15
    box('sig_med_head', _sx - 0.62, _sx - 0.18, SIG_END_Y - 0.30, SIG_END_Y - 0.02, _hz, _hz + 1.0, SIG_YEL_S, bevel=0.03)
    box('sig_med_brk', _sx - 0.18, _sx - 0.09, SIG_END_Y - 0.06, SIG_END_Y + 0.06, _hz + 0.4, _hz + 0.55, LAMP_POLE)
    for _j in range(3):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.11, depth=0.04, location=(_sx - 0.40, SIG_END_Y - 0.33, _hz + 0.80 - _j * 0.32), rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(SIG_LENS_S)
for _k in range(4):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.135, depth=0.4, location=(_sx, SIG_END_Y, 0.23 + 0.2 + 0.4 * _k))
    bpy.context.object.data.materials.append(M['black'] if _k % 2 == 0 else M['white'])
for _py in (SIG_END_Y - 3.0, SIG_END_Y - 1.5, SIG_END_Y + 1.5, SIG_END_Y + 3.0):   # หลักขาวดำเตี้ยบนเกาะพักคนข้าม
    for _k in range(3):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.075, depth=0.36, location=(NAR_X + 0.45, _py, 0.23 + 0.18 + 0.36 * _k))
        bpy.context.object.data.materials.append(M['black'] if _k % 2 == 0 else M['white'])
print('V11D median signal head + refuge bollards at Y', SIG_END_Y)
for zz in (0.4, 0.9, 1.4):
    box('lot_wire', FRONT_L - 0.18, FRONT_L - 0.16, LOT_Y0, -116.0, zz, zz + 0.02, M['steel'])
# v10: ป้ายโครงเหล็กสีเทาบนเสาคู่ ริมทางเท้าซ้าย (sv_150 ของจริง x 78–88% ของภาพ — tester02 r5 #9) ฉายย้อน: โคนเสาต่ำกว่าเส้นขอบฟ้า ~105 px
#      ที่ 960 px = ห่างกล้อง ~11 ม. -> Y ≈ -161, กึ่งกลาง X ≈ -10 ; แผ่นใหญ่ z 2.75–4.45 ม. กว้าง ~2.4 ม. + แผ่นเล็กด้านล่าง ไม่มีตัวหนังสือ (อ่านไม่ออก)
#      แผ่นหันหน้าไปทาง +Y (หาผู้ขับที่วิ่งมาทาง -Y ฝั่งตรงข้าม = กล้อง sv_150 มองย้อน)
_SG = galv_mat('sign150_grey_v10', (0.58, 0.59, 0.60), 0.2); _SGD = galv_mat('sign150_frame_v10', (0.40, 0.41, 0.42), 0.2)
for _px in (-9.15, -10.95):
    box('sign150_post', _px - 0.06, _px + 0.06, -161.06, -160.94, 0.0, 4.55, _SGD)
box('sign150_board', -11.25, -8.85, -161.0, -160.9, 2.75, 4.45, _SG)
box('sign150_frame_t', -11.3, -8.8, -161.04, -160.86, 4.43, 4.5, _SGD)
box('sign150_frame_b', -11.3, -8.8, -161.04, -160.86, 2.7, 2.77, _SGD)
box('sign150_board2', -10.9, -9.2, -161.0, -160.9, 2.15, 2.6, _SG)
# ร้านยางอาคารสีเขียว หัวมุมซอย 33 (ตรงข้ามจุดกลับรถ)
def tyre_shop(fx, y0, y1):
    """v7 ร้านยาง TYREPLUS หัวมุม (sv_tyreplus): ป้ายแผงเขียวใหญ่ด้านบน (ตัวหนังสือธรรมดา ไม่มีโลโก้)
    ชั้นล่าง: หน้าร้านกระจกครึ่งซ้ายของภาพ (+Y) / ช่องอู่เปิดโล่งครึ่งขวา (-Y) มองเห็นข้างในมืด"""
    gr = flat('tp_green', (0.04, 0.42, 0.13, 1), 0.45)
    grd = flat('tp_green_dark', (0.03, 0.26, 0.10, 1), 0.5)
    D = 6.0                                                   # ความลึกช่องชั้นล่าง (หน้าร้าน/อู่ถอยเข้าไป)
    box('tp_body', fx + D, fx + 16, y0, y1, 0, 8.4, M['whitepl'])              # ตัวอาคารด้านหลัง
    box('tp_upper', fx, fx + D, y0, y1, 3.3, 8.4, M['whitepl'])               # ชั้นบนเหนือช่องเปิด
    box('tp_side', fx, fx + D, y0, y0 + 0.3, 0.17, 3.15, M['whitepl'])   # 6b
    box('tp_side2', fx, fx + D, y1 - 0.3, y1, 0.17, 3.15, M['whitepl'])
    box('tp_ceiling', fx, fx + D - 0.05, y0 + 0.3, y1 - 0.3, 3.15, 3.29, flat('tp_ceil', (0.75, 0.75, 0.73, 1), 0.7))
    if V10_LIGHTS:   # v11c: หลอดใต้ฝ้าช่องอู่/หน้าร้าน (ฝ้า z 3.15)
        for _k in range(4):
            _yc = y0 + (y1 - y0) * (_k + 0.5) / 4
            box('tp_tube', fx + 2.2, fx + 2.26, _yc - 0.6, _yc + 0.6, 3.08, 3.13, EMIT['shop_tube']); add_light('shop_tube', fx + 2.23, _yc, 3.08, (-0.7, 0, -0.7))
    box('tp_interior', fx + D - 0.05, fx + D, y0 + 0.3, y1 - 0.3, 0, 3.3, V6['interior'])
    for cy_ in (y0 + (y1 - y0) * k / 4 for k in (1, 2, 3)):
        box('tp_col', fx + 0.05, fx + 0.45, cy_ - 0.2, cy_ + 0.2, 0, 3.3, M['whitepl'])
    mid = y0 + (y1 - y0) * 0.45                                # ฝั่ง -Y = อู่ / ฝั่ง +Y = หน้าร้านกระจก
    box('tp_glass', fx + 1.2, fx + 1.26, mid, y1 - 0.3, 0.17, 3.15, M['glass2'])
    for gy in [mid + 1.6 * k for k in range(int((y1 - 0.3 - mid) / 1.6) + 1)]:
        box('tp_mull', fx + 1.18, fx + 1.28, gy - 0.04, gy + 0.04, 0.17, 3.15, M['steel'])
    box('tp_shopfloor', fx + 1.26, fx + D, mid, y1 - 0.3, 0.17, 0.2, M['white'])
    box('tp_baybar', fx + 1.2, fx + 1.3, y0 + 0.3, mid, 2.9, 3.15, grd)        # คานหน้าอู่สีเขียวเข้ม
    # ป้ายแผงเขียว: กล่อง + แผ่นภาพยื่นหน้ากล่อง 4 ซม. (แยกเป็นวัตถุ SIGN_)
    box('tp_fascia', fx - 0.6, fx + 1.0, y0 - 0.3, y1 + 0.3, 3.4, 8.8, gr, bevel=0.03)
    img_face(fx - 0.64, y0 - 0.2, y1 + 0.2, 4.6, 8.7, -1, 'tyreplus_fascia_v7.png', name='tyreplus_fascia')
    img_face(fx - 0.64, y0 - 0.2, y1 + 0.2, 3.5, 4.5, -1, 'tyreplus_band_v7.png', name='tyreplus_band')
    box('tp_floor', fx - 4, fx + D, y0, y1, 0.0, 0.17, M['yard_tp'])
    # ป้ายตั้งพื้นสีเขียว (ไม่มีตัวหนังสือ: อ่านไม่ออกในภาพอ้างอิง) + ศาลพระภูมิ
    box('tp_stand', fx - 3.2, fx - 3.0, y1 - 1.4, y1 + 0.2, 0.17, 2.2, gr)
    box('shrine_base', fx - 2.6, fx - 2.0, y1 + 0.6, y1 + 1.2, 0.17, 1.4, M['whitepl'])
    box('shrine', fx - 2.75, fx - 1.85, y1 + 0.45, y1 + 1.35, 1.4, 2.2, M['yellow'], bevel=0.04)
box('tp_apron', FRONT_R, 46.0, -10.0, 26.0, 0.0, 0.06, M['yard_tp'])   # v8: ลานปูนสว่าง (ของจริงเป็นคอนกรีต ไม่ใช่ยางมะตอย)
tyre_shop(46.0, -1.0, 21.0)
# v7: คันหินหัวมุมโค้งเรียบ = mesh ต่อเนื่องชิ้นเดียว (กวาดหน้าตัดไปตามเส้นโค้ง) สลับสีแดง-ขาวทุก 0.9 ม.
def swept_curb(pts, w=0.3, h=0.25, seg=0.9, name='cornercurb'):
    bm = bmesh.new(); L = []
    acc = 0.0; dense = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1]); n_ = max(1, int((b - a).length / 0.15))
        for k in range(n_):
            dense.append(a.lerp(b, k / n_))
    dense.append(Vector(pts[-1]))
    prev = None; mat_idx = []
    for i, p in enumerate(dense):
        tng = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]); tng.z = 0; tng.normalize()
        nrm = Vector((-tng.y, tng.x, 0)) * (w / 2)
        hh = h(p, i / max(1, len(dense) - 1)) if callable(h) else h        # v10: ความสูงเปลี่ยนตามจุดได้ (หัวเกาะยกสูง)
        ring = [bm.verts.new(p - nrm), bm.verts.new(p + nrm), bm.verts.new(p + nrm + Vector((0, 0, hh))), bm.verts.new(p - nrm + Vector((0, 0, hh)))]
        if prev:
            acc += (p - dense[i - 1]).length
            for k in range(4):
                f = bm.faces.new((prev[k], prev[(k + 1) % 4], ring[(k + 1) % 4], ring[k])); f.material_index = int(acc / seg) % 2
        prev = ring
    o = obj_from_bm(name, bm, M['red']); o.data.materials.append(M['whitepl'])
    return o
# ======== v9: หัวเกาะกลางช่องกลับรถ (มุมมน คันหินขาวดำโค้งต่อเนื่อง) + เกาะคันหินขาวดำรอบโคนเสากลางช่อง (sv_uturn) ========
def _arc(cx, cy, r, a0, a1, n=10):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n), 0.0) for k in range(n + 1)]
def median_nose(yend, sgn):
    """yend = ขอบเกาะที่ช่องกลับรถ, sgn = +1 ถ้าเกาะอยู่ฝั่ง -Y ของช่อง (หัวเกาะชี้ +Y)"""
    w = 0.25; R = NOSE_R; xl, xr = MED_L + w / 2, MED_R - w / 2; ye = yend - sgn * w / 2; yc = yend - sgn * R
    if sgn > 0:
        pts = _arc(xl + R - w / 2, yc, R - w / 2, math.pi, math.pi / 2) + _arc(xr - R + w / 2, yc, R - w / 2, math.pi / 2, 0)[1:]   # 6b ZF-3
    else:
        pts = _arc(xl + R - w / 2, yc, R - w / 2, math.pi, 1.5 * math.pi) + _arc(xr - R + w / 2, yc, R - w / 2, 1.5 * math.pi, 2 * math.pi)[1:]   # 6b ZF-3
    # v10: ความสูงคันหินโค้ง: ฝั่ง MED_L = NOSE_H ไล่ลงเป็น 0.25 ช่วงครึ่งโค้งฝั่ง MED_R
    xm = (xl + xr) / 2
    def _h(p, t):
        u = min(1.0, max(0.0, (p.x - xm) / (xr - R - xm + 0.3)))
        return NOSE_H + (0.25 - NOSE_H) * u
    o = swept_curb(pts, w=w, h=_h, seg=1.0, name='nose_curb')
    o.data.materials[0] = M['black']; o.data.materials[1] = M['white']
    bm = bmesh.new()                                   # พื้นบนหัวเกาะ (n-gon ตามเส้นกลางคันหิน)
    vs = [bm.verts.new((p[0], p[1], 0.235)) for p in pts]   # 6b ZF-3: 0.25 -> 0.235
    f = bm.faces.new(vs if sgn < 0 else vs[::-1])
    obj_from_bm('nose_top', bm, M['bconc'])
median_nose(UTURN[0], +1)
median_nose(UTURN[1], -1)
# เกาะคันหินขาวดำรอบโคนเสากลางช่องกลับรถ (กว้าง 0.22 ม. ชิดเสา = ไม่กินเส้นทางรถ A/B เกินระยะเผื่อเดิม) — v10: เฉพาะ pier_mode=v9
#   (pier_mode=nose เสาอยู่บนเกาะกลางแล้ว ไม่มีวงรอบโคน)
if PIER_MODE != 'nose':
    _pr = UTURN_PIER[2] + 0.12
    _ring = swept_curb(_arc(UTURN_PIER[0], UTURN_PIER[1], _pr, 0, 2 * math.pi, 40), w=0.22, h=0.22, seg=0.75, name='pier_ring_curb')
    _ring.data.materials[0] = M['black']; _ring.data.materials[1] = M['white']
# v10: พุ่มไม้เตี้ยบนเกาะฝั่งป้อม ต่อจากด้าน +Y ของป้อม ชิดขอบ MED_L (zoom ภาพจริง sv_uturn: แนวพุ่มเขียวเหนือขอบขาวดำ)
_rs = random.Random(1005)
_hy = UTURN[1] + 7.0
while _hy < UTURN[1] + NOSE_LEN - 0.5:
    _r = _rs.uniform(0.38, 0.55)
    _st = random.getstate(); random.seed(_rs.randint(0, 10 ** 6))
    _cl = leafy_clump(MED_L + 0.25 + _r * 0.9, _hy, _r, 0.55); _cl.location.z = 0.25
    random.setstate(_st)
    _hy += _r * 1.5
# v8: แนวคันหินฉายย้อนจาก sv_tyreplus — เริ่มใกล้กล้องซ้ายล่าง วิ่งผ่านหน้ากล้อง แล้วโค้งออกไปทาง +X เข้าหาร้าน (ภาพ ~68%)
def _catmull(P, n=12):
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)) + (0.0,))
    out.append(tuple(P[-1]) + (0.0,))
    return out
CURB_KEY = [(32.0, 11.0), (32.15, 9.1), (32.3, 7.1), (32.38, 5.3), (32.5, 4.2), (32.95, 3.75), (34.2, 3.5), (36.8, 3.35), (42.5, 3.3), (45.6, 3.45)]   # ฉายย้อนจากจุดบนภาพจริง 8 จุด
_cc = _catmull(CURB_KEY)
CURB_RED = flat('curb_red_v8', (0.50, 0.035, 0.03, 1), 0.6)      # แดงเข้มขึ้น (v7 อบแล้วซีดเป็นชมพู)
_co = swept_curb(_cc, w=0.32, h=0.2)
_co.data.materials[0] = CURB_RED
# เส้นขาวทาถนนขนานคันหิน ฝั่ง -Y (ขวาภาพ) ห่าง 0.55 ม.
_wl = []
for i, p in enumerate(_cc):
    q = _cc[min(i + 1, len(_cc) - 1)]; r_ = _cc[max(i - 1, 0)]
    tx, ty = q[0] - r_[0], q[1] - r_[1]; ln = math.hypot(tx, ty) or 1.0
    nx, ny = ty / ln, -tx / ln                                    # ขวาของทิศเดิน = ฝั่ง -Y
    _wl.append((p[0] + nx * 0.42, p[1] + ny * 0.42))   # v9: ชิดคันหินขึ้น (0.55 -> 0.42 ม.)
bm = bmesh.new(); prev = None
for i, p in enumerate(_wl):
    q = _wl[min(i + 1, len(_wl) - 1)]; r_ = _wl[max(i - 1, 0)]
    tx, ty = q[0] - r_[0], q[1] - r_[1]; ln = math.hypot(tx, ty) or 1.0
    nx, ny = -ty / ln * 0.14, tx / ln * 0.14        # v10: กว้าง 0.28 ม. (0.2 ยังกลืนกับลานปูนในเกม tester02 r5 #7)
    ring = [bm.verts.new((p[0] - nx, p[1] - ny, 0.075)), bm.verts.new((p[0] + nx, p[1] + ny, 0.075))]
    if prev: bm.faces.new((prev[0], prev[1], ring[1], ring[0]))
    prev = ring
obj_from_bm('curb_whiteline', bm, flat('line_white_v10', (0.97, 0.97, 0.96, 1), 0.5))
# v9: เสาป้ายขาว-ดำ ซ้ายหน้ากล้อง sv_tyreplus (ฉายย้อนจากภาพจริง ~23% ของความกว้าง, โคนเสาต่ำกว่าเส้นขอบฟ้า ~17°)
#     ป้ายเป็นด้านหลังแผ่นป้ายสีเทาทรงข้าวหลามตัด ไม่มีตัวหนังสือ (ด้านหน้าหันไปทางอื่น มองไม่เห็นในภาพอ้างอิง)
def bw_post(x, y, h=2.6, r=0.055, band=0.5):
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=r, depth=h - band, location=(x, y, band + (h - band) / 2))
    bpy.context.object.data.materials.append(flat('post_white_v9', (0.85, 0.85, 0.83, 1), 0.5))
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=r + 0.004, depth=band, location=(x, y, band / 2))
    bpy.context.object.data.materials.append(M['black'])
bw_post(31.9, 6.0, 2.35)
box('tp_sign_base', 31.7, 32.1, 5.8, 6.2, 0.06, 0.1, M['white'])
_sg = box('tp_signback', 31.88, 31.92, 5.55, 6.45, 1.75, 2.65, galv_mat('signback_v9', (0.55, 0.56, 0.57), 0.15))
_c = Vector((31.9, 6.0, 2.2))                    # หมุน 45° ในระนาบแผ่น = ทรงข้าวหลามตัด
for v in _sg.data.vertices:
    v.co = _c + Matrix.Rotation(math.radians(45), 3, 'X') @ (v.co - _c)
# ตึกสีขาว 5 ชั้นข้างร้านยาง และอาคารให้เช่าด้านซ้าย
box('white5', 46.5, 62, -19.0, -1.6, 0, 17.5, M['whitepl'])
for z in range(4, 17, 3):
    box('w5win', 46.45, 46.5, -18, -2.5, z, z + 1.6, M['glass'])
box('rent2', 46.5, 60, 21.6, 33.0, 0, 7.0, M['whitepl'])
for z in (1.0, 5.0):
    box('r2win', 46.45, 46.5, 22.5, 32, z, z + 2.4, M['glass'])
img_face(46.4, 24.0, 30.5, 5.2, 6.6, -1, 'for_rent_red.jpg', name='for_rent')
# อาคารสูงด้านหลัง
for i in range(0):   # v11: อาคารสุ่มด้านหลัง -> Overture
    side = random.choice((-1, 1))
    bx = side * random.uniform(65, 110); by = random.uniform(Y0 + 30, Y1 + 80)
    w_ = random.uniform(14, 26); d_ = random.uniform(14, 26); h_ = random.uniform(8, 16)
    box('bg_bld', bx - w_ / 2, bx + w_ / 2, by - d_ / 2, by + d_ / 2, 0, h_, random.choice(FAC))
    for z in range(4, int(h_) - 2, 3):
        box('bg_win', bx - w_ / 2 - 0.02 if side > 0 else bx + w_ / 2 - 0.01, bx - w_ / 2 + 0.01 if side > 0 else bx + w_ / 2 + 0.02,
            by - d_ / 2 + 1, by + d_ / 2 - 1, z, z + 1.3, M['glass'])


# ======== v11 (dev02 r6, 5 ธ.ค. 2026): ฉากตามสถานที่จริง — OpenStreetMap (ถนน/ซอย/รถไฟฟ้าสายสีชมพู) + Overture Maps (รูปทรงอาคาร) ========
# ข้อมูลแปลงเป็นพิกัดเกมไว้แล้วใน osm_v11.json (สร้างโดย qa/dev02/r6/prep_osm.py) — ค่าแปลงพิกัดอยู่ใน OSMD['xform'] และ dev02_r6.md
#   Y_game = Y' + 7.0 ; Y' = ระยะตามแนวถนน (azimuth 290°) จากจุด 13.9009 N, 100.5380 E ; X_game = X' - 2.8 (ฝั่งซ้าย/ใต้)
#   ระหว่างเส้นกลางถนนสองฝั่ง X' 1.3..27.0 บีบเป็น -1.5..20.0 ; ฝั่งขวา/เหนือ X_game = X' - 7.0
# ไม่ใช้ภาพถ่ายจริงเป็นพื้นผิว: หน้าตึกทั้งหมดเป็นวัสดุ procedural (ลายตามพิกัด UV เมตร) ไม่มีตัวหนังสือ/โลโก้

def _mk_nodes(m):
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    def M_(op, a, c=None, d=None):
        t = n.new('ShaderNodeMath'); t.operation = op
        for i, v in enumerate((a, c, d)):
            if v is None: continue
            if isinstance(v, (int, float)): t.inputs[i].default_value = float(v)
            else: l.new(v, t.inputs[i])
        return t.outputs[0]
    def MIX(fac, c0, c1):
        t = n.new('ShaderNodeMix'); t.data_type = 'RGBA'
        if isinstance(fac, (int, float)): t.inputs[0].default_value = fac
        else: l.new(fac, t.inputs[0])
        for i, c in ((6, c0), (7, c1)):
            if isinstance(c, tuple): t.inputs[i].default_value = c
            else: l.new(c, t.inputs[i])
        return t.outputs[2]
    def MUL(c, k):
        t = n.new('ShaderNodeMix'); t.data_type = 'RGBA'; t.blend_type = 'MULTIPLY'; t.inputs[0].default_value = 1.0
        l.new(c, t.inputs[6]) if not isinstance(c, tuple) else None
        if isinstance(c, tuple): t.inputs[6].default_value = c
        if isinstance(k, (int, float, tuple)): t.inputs[7].default_value = (k, k, k, 1) if isinstance(k, (int, float)) else k
        else: l.new(k, t.inputs[7])   # v11c: คูณด้วย socket ได้
        return t.outputs[2]
    def BETWEEN(v, a, c):
        return M_('MULTIPLY', M_('GREATER_THAN', v, a), M_('LESS_THAN', v, c))
    def WN(a, c):
        cb = n.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((a, c)):
            if isinstance(v, (int, float)): cb.inputs[i].default_value = float(v)
            else: l.new(v, cb.inputs[i])
        wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; l.new(cb.outputs[0], wn.inputs['Vector'])
        return wn.outputs['Value']
    def PAL(v, cols):
        cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; els = cr.color_ramp.elements
        N_ = len(cols)
        if N_ == 1: els.remove(els[1]); els[0].position = 0.0; els[0].color = cols[0]
        else:
            els[0].position = 0.0; els[1].position = (N_ - 1) / N_
            for k in range(1, N_ - 1): els.new(k / N_)
            assert all(abs(e.position - k / N_) < 1e-5 for k, e in enumerate(els)), 'PAL order'
            for k, e in enumerate(els): e.color = cols[k]
        l.new(v, cr.inputs[0]); return cr.outputs[0]
    return n, l, b, M_, MIX, MUL, BETWEEN, WN, PAL

# v11c (dev02 r7): สีผนังเข้มขึ้น/อิ่มขึ้น (ค่า linear) — v11 ใช้ 0.66–0.93 ซึ่งโดนแดดแล้วเกือบขาว
#   ผสมโทนที่เจอจริงในตึกแถวไทย: ครีม/เบจ (มากสุด) ขาวหม่น เทาปูน เทาเข้ม เขียวพาสเทล ฟ้าพาสเทล ชมพูอมส้ม เหลืองซีด อิฐส้ม
#   (ซ้ำบางสีเพื่อให้ครีม/เทาเจอบ่อยกว่าสีพาสเทล)
# v11d (t02r7 #4 "เมืองของเล่น"): โทนตึกแถวไทยจริง — ขาวหม่น 5 / เทาหม่น 4 / ครีม 4 / เบจซีด 4 = 17 จาก 20 (85%) ; สีพาสเทลเหลือ 3 (15%) และอ่อนลง
FAC_PAL = [(0.64, 0.63, 0.59, 1), (0.46, 0.46, 0.44, 1), (0.62, 0.57, 0.45, 1), (0.55, 0.48, 0.37, 1), (0.60, 0.60, 0.57, 1),
           (0.42, 0.50, 0.42, 1), (0.40, 0.40, 0.39, 1), (0.60, 0.54, 0.42, 1), (0.52, 0.46, 0.37, 1), (0.62, 0.60, 0.55, 1),
           (0.50, 0.49, 0.46, 1), (0.64, 0.59, 0.48, 1), (0.42, 0.48, 0.55, 1), (0.50, 0.45, 0.38, 1), (0.58, 0.58, 0.56, 1),
           (0.32, 0.32, 0.31, 1), (0.58, 0.53, 0.43, 1), (0.56, 0.50, 0.40, 1), (0.60, 0.45, 0.38, 1), (0.66, 0.64, 0.58, 1)]
WHITE_PAL = [(0.66, 0.65, 0.61, 1), (0.62, 0.62, 0.59, 1), (0.64, 0.63, 0.58, 1)]   # v11d: ตึกที่ Street View เป็นสีขาว (WHITE_IDS)
TILE_PAL = [(0.52, 0.48, 0.40, 1), (0.45, 0.45, 0.43, 1), (0.38, 0.30, 0.24, 1), (0.58, 0.58, 0.55, 1), (0.40, 0.44, 0.44, 1)]   # v11d: กระเบื้องโทนกลาง
SHUT_PAL = [(0.34, 0.35, 0.36, 1), (0.20, 0.30, 0.40, 1), (0.23, 0.34, 0.28, 1), (0.47, 0.43, 0.33, 1), (0.40, 0.41, 0.42, 1)]
RUST = (0.26, 0.12, 0.05, 1)
DIRT = (0.40, 0.37, 0.32, 1)        # สีคราบ (คูณกับสีผนัง)
def _grime_nodes(n, l, M_, MIX):
    """ตัวช่วยเพิ่มเติมของ v11c: noise 3D จาก (a, b, c), smoothstep, min"""
    def NZ(a, b, c, scale, detail=3.0, rough=0.55):
        cb = n.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)): cb.inputs[i].default_value = float(v)
            else: l.new(v, cb.inputs[i])
        t = n.new('ShaderNodeTexNoise'); t.noise_dimensions = '3D'
        t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Roughness'].default_value = rough
        l.new(cb.outputs[0], t.inputs['Vector']); return t.outputs['Fac']
    def SS(v, a, b):
        t = n.new('ShaderNodeMapRange'); t.interpolation_type = 'SMOOTHSTEP'; t.clamp = True
        for k, x in (('Value', v), ('From Min', a), ('From Max', b)):
            if isinstance(x, (int, float)): t.inputs[k].default_value = float(x)
            else: l.new(x, t.inputs[k])
        return t.outputs['Result']
    def CL(v):
        return M_('MINIMUM', M_('MAXIMUM', v, 0.0), 1.0)
    return NZ, SS, CL

def facade_v11(style, pal=None):
    """ผนังอาคาร procedural ตาม UV 'fac' (U = ระยะตามผนังเป็นเมตร, V = ความสูงเมตร) + UV 'bid' (u = ค่าสุ่มประจำอาคาร, v11c: v = ความสูงอาคาร)
    + v11c: UV 'wl' (ระยะจากมุมตึกสองข้างของผนังด้านนั้น เมตร) ใช้ทำขอบ/มุมสึก
    style: shop = ตึกแถวริมถนน (ประตูม้วนชั้นล่าง หน้าต่างเหล็กดัด/คานระเบียงชั้นบน คูหาละ 4 ม.)
           row  = ทาวน์เฮาส์/อาคารด้านใน (ประตู+หน้าต่างชั้นล่าง หน้าต่างชั้นบน คูหาละ 5 ม.)
           house = บ้าน 1–2 ชั้น / big = โกดัง-ห้าง ผนังเมทัลชีท / tower = คอนโด / flat = ไกลเกิน 250 ม. สีเรียบ
    v11c คราบ (ทุกอย่างเป็น node ไม่มีไฟล์ภาพ): คราบน้ำฝนไหลลงใต้หน้าต่าง/จากขอบดาดฟ้า, แถบดินกระเด็นโคนผนัง, มุมตึกสึก,
         ด่างปูนหมอง, ความสว่างต่างกันต่อคูหา/ต่อชั้น, ผนังกระเบื้องบางคูหา, ประตูม้วนสีซีด+สนิม"""
    m = bpy.data.materials.new('fac_v11_' + style + ('_w' if pal else '')); m.use_nodes = True
    PAL_ = pal or FAC_PAL   # v11d
    n, l, b, M_, MIX, MUL, BETWEEN, WN, PAL = _mk_nodes(m)
    NZ, SS, CL = _grime_nodes(n, l, M_, MIX)
    b.inputs['Roughness'].default_value = 0.88
    uvf = n.new('ShaderNodeUVMap'); uvf.uv_map = 'fac'; uvb = n.new('ShaderNodeUVMap'); uvb.uv_map = 'bid'
    uvw = n.new('ShaderNodeUVMap'); uvw.uv_map = 'wl'
    sf = n.new('ShaderNodeSeparateXYZ'); l.new(uvf.outputs[0], sf.inputs[0]); U, Z = sf.outputs[0], sf.outputs[1]
    sb = n.new('ShaderNodeSeparateXYZ'); l.new(uvb.outputs[0], sb.inputs[0]); S = M_('MULTIPLY', sb.outputs[0], 1000.0); H = sb.outputs[1]
    sw = n.new('ShaderNodeSeparateXYZ'); l.new(uvw.outputs[0], sw.inputs[0]); CORNER = M_('MINIMUM', sw.outputs[0], sw.outputs[1])
    GLASS = (0.07, 0.085, 0.10, 1); DARK = (0.04, 0.04, 0.045, 1)
    S9 = M_('MULTIPLY', S, 0.0091)                                  # seed ย่อ (ใช้เป็นพิกัดที่ 3 ของ noise)

    def grime(col, wall, strength=1.0, streak_top=True):
        """คราบทั่วไปบนผนัง: ด่าง + คราบไหลจากดาดฟ้า + โคนผนัง + มุมสึก"""
        blot = NZ(M_('MULTIPLY', U, 0.35), M_('MULTIPLY', Z, 0.45), S9, 1.0, 4.0, 0.6)          # ด่างปูนหมอง (~3 ม.)
        g = M_('MULTIPLY', SS(blot, 0.45, 0.75), 0.30)
        st = NZ(M_('MULTIPLY', U, 2.6), M_('MULTIPLY', Z, 0.09), S9, 1.0, 3.0, 0.5)             # เส้นคราบแนวตั้ง (ยืดตาม Z)
        stm = SS(st, 0.52, 0.68)
        if streak_top:
            dtop = M_('SUBTRACT', H, Z)                                                           # ระยะใต้ขอบดาดฟ้า
            g = M_('ADD', g, M_('MULTIPLY', M_('MULTIPLY', stm, M_('SUBTRACT', 1.0, SS(dtop, 0.2, 4.5))), 0.55))
        g = M_('ADD', g, M_('MULTIPLY', stm, 0.12))
        nb = NZ(M_('MULTIPLY', U, 1.3), 0.0, S9, 1.0, 2.0, 0.5)                                 # ขอบบนแถบดินโคนผนังเป็นคลื่น
        base = M_('SUBTRACT', 1.0, SS(Z, 0.05, M_('MULTIPLY_ADD', nb, 0.6, 0.35)))
        g = M_('ADD', g, M_('MULTIPLY', base, 0.65))
        cw = M_('MULTIPLY', M_('SUBTRACT', 1.0, SS(CORNER, 0.03, 0.35)), SS(NZ(U, Z, S9, 2.5, 3.0, 0.6), 0.35, 0.6))
        g = M_('ADD', g, M_('MULTIPLY', cw, 0.45))                                                 # มุมตึกสึก/หมอง
        g = CL(M_('MULTIPLY', g, strength))
        return MIX(g, col, MUL(col, DIRT))

    if style == 'flat':
        wall = PAL(WN(S, 3.0), FAC_PAL)
        col = MUL(wall, M_('MULTIPLY_ADD', WN(S, 8.0), 0.2, 0.85))
        col = grime(col, wall, 0.7)
        l.new(col, b.inputs['Base Color']); return m
    if style == 'big':
        base = PAL(WN(S, 5.0), [(0.48, 0.50, 0.52, 1), (0.30, 0.40, 0.52, 1), (0.56, 0.52, 0.42, 1), (0.36, 0.38, 0.40, 1), (0.55, 0.22, 0.14, 1)])
        rib = M_('MULTIPLY_ADD', M_('SINE', M_('MULTIPLY', U, 2 * math.pi / 0.25)), 0.04, 0.96)
        col = MUL(base, 1.0); col = MIX(M_('SUBTRACT', 1.0, rib), col, MUL(base, 0.80))
        fade = SS(NZ(M_('MULTIPLY', U, 0.2), M_('MULTIPLY', Z, 0.3), S9, 1.0, 2.0, 0.5), 0.4, 0.7)   # เมทัลชีทสีซีดเป็นแผ่น
        col = MIX(M_('MULTIPLY', fade, 0.35), col, (0.62, 0.62, 0.60, 1))
        rs = M_('MULTIPLY', SS(NZ(M_('MULTIPLY', U, 1.5), M_('MULTIPLY', Z, 0.6), S9, 2.0, 4.0, 0.6), 0.6, 0.78), 0.55)
        col = MIX(rs, col, RUST)                                                                    # สนิมเป็นหย่อม
        col = MIX(M_('LESS_THAN', Z, 1.2), col, (0.38, 0.38, 0.36, 1))                              # ผนังปูนเตี้ยด้านล่าง
        col = MIX(BETWEEN(Z, 4.6, 5.4), col, (0.14, 0.16, 0.18, 1))                                 # แถบช่องแสง
        col = grime(col, base, 0.8)
        l.new(col, b.inputs['Base Color']); return m
    if style == 'tower':
        ff = M_('MULTIPLY', M_('FRACT', M_('DIVIDE', Z, 3.2)), 3.2)
        fu = M_('FRACT', M_('DIVIDE', U, 3.6))
        TW = (0.66, 0.65, 0.61, 1)
        col = MIX(BETWEEN(ff, 0.95, 2.45), TW, MIX(BETWEEN(fu, 0.08, 0.92), TW, GLASS))
        col = MIX(M_('LESS_THAN', ff, 0.28), col, (0.42, 0.43, 0.43, 1))                       # ขอบพื้นระเบียง
        col = MIX(M_('LESS_THAN', Z, 4.2), col, MIX(BETWEEN(fu, 0.05, 0.95), (0.55, 0.55, 0.52, 1), (0.12, 0.14, 0.16, 1)))
        col = grime(col, TW, 0.6)
        l.new(col, b.inputs['Base Color']); return m
    UW = {'shop': 4.0, 'row': 5.0, 'house': 3.6}[style]
    GF = {'shop': 3.4, 'row': 3.2, 'house': 3.0}[style]
    FH = {'shop': 3.2, 'row': 3.2, 'house': 3.0}[style]
    uu = M_('DIVIDE', U, UW); unit = M_('FLOOR', uu); fu = M_('FRACT', uu)
    upper = M_('GREATER_THAN', Z, GF)
    floor_i = M_('FLOOR', M_('DIVIDE', M_('SUBTRACT', Z, GF), FH))
    if style == 'shop':
        wall = PAL(WN(M_('ADD', unit, M_('MULTIPLY', S, 0.37)), S), PAL_)                # สีต่อคูหา
        vkey = M_('ADD', unit, M_('MULTIPLY', floor_i, 0.31))                                 # ความสว่างต่อคูหา/ต่อชั้น
    else:
        wall = PAL(WN(S, 1.0), PAL_)                                                       # สีต่ออาคาร
        vkey = M_('MULTIPLY', floor_i, 0.31)
    wall = MUL(wall, M_('MULTIPLY_ADD', WN(vkey, M_('ADD', S, 3.0)), 0.18, 0.86))             # ±9% ต่อแผง
    # ผนังกระเบื้อง 30 ซม. (บางคูหา/บางหลัง ~18%) สีจาก TILE_PAL ร่องยาแนวเข้ม
    tsel = M_('LESS_THAN', WN(M_('ADD', unit, 0.13) if style == 'shop' else 0.13, M_('ADD', S, 11.0)), (0.10 if not pal else 0.0) if style != 'house' else 0.04)
    tcol = PAL(WN(M_('ADD', unit, 0.71), M_('ADD', S, 13.0)), TILE_PAL)
    grout = M_('MAXIMUM', M_('LESS_THAN', M_('FRACT', M_('DIVIDE', U, 0.3)), 0.08), M_('LESS_THAN', M_('FRACT', M_('DIVIDE', Z, 0.3)), 0.08))
    tj = M_('MULTIPLY_ADD', WN(M_('FLOOR', M_('DIVIDE', U, 0.3)), M_('FLOOR', M_('DIVIDE', Z, 0.3))), 0.10, 0.95)
    tile = MIX(grout, MUL(tcol, tj), MUL(tcol, 0.62))
    wall = MIX(M_('MULTIPLY', tsel, upper if style == 'shop' else 1.0), wall, tile)
    # ปูนฉาบ: ลายละเอียด ±4%
    fine = NZ(M_('MULTIPLY', U, 1.0), M_('MULTIPLY', Z, 1.0), S9, 7.0, 3.0, 0.6)
    wall = MUL(wall, M_('MULTIPLY_ADD', fine, 0.10, 0.95))
    n_open = WN(M_('ADD', unit, 0.5), S); n_win = WN(M_('ADD', unit, 0.25), M_('ADD', S, 7.0))
    ff = M_('MULTIPLY', M_('FRACT', M_('DIVIDE', M_('SUBTRACT', Z, GF), FH)), FH)
    col = wall
    win_lo = 0.95
    if style == 'shop':
        # ชั้นล่าง: ประตูเหล็กม้วน (ลอนนอน) สีซีด + สนิม หรือหน้าร้านเปิดมืด เว้นเสา 0.3 ม.
        bay = M_('MULTIPLY', BETWEEN(fu, 0.075, 0.925), M_('LESS_THAN', Z, GF - 0.45))
        sc_ = PAL(WN(M_('ADD', unit, 0.91), M_('ADD', S, 5.0)), SHUT_PAL)
        rib = M_('MULTIPLY_ADD', M_('SINE', M_('MULTIPLY', Z, 2 * math.pi / 0.11)), 0.5, 0.5)
        shut = MIX(rib, MUL(sc_, 0.88), MUL(sc_, 1.06))
        fadeS = SS(NZ(M_('MULTIPLY', U, 0.8), M_('MULTIPLY', Z, 0.5), S9, 1.0, 2.0, 0.5), 0.35, 0.75)
        shut = MIX(M_('MULTIPLY', fadeS, 0.4), shut, (0.55, 0.55, 0.53, 1))                      # สีซีดเป็นดวง
        rust = M_('ADD', M_('MULTIPLY', SS(NZ(M_('MULTIPLY', U, 3.0), M_('MULTIPLY', Z, 1.2), S9, 2.0, 4.0, 0.65), 0.58, 0.75), 0.7),
                  M_('MULTIPLY', M_('SUBTRACT', 1.0, SS(Z, 0.0, 0.7)), 0.5))                         # สนิมเป็นหย่อม + ขอบล่างประตู
        shut = MIX(CL(rust), shut, RUST)
        gnd = MIX(M_('GREATER_THAN', n_open, 0.55), shut, (0.05, 0.05, 0.055, 1))
        col = MIX(bay, col, gnd)
        col = MIX(M_('MULTIPLY', M_('LESS_THAN', fu, 0.075), M_('LESS_THAN', Z, GF)), col, MUL(wall, 0.9))
        # ชั้นบน: หน้าต่างเหล็กดัด + คานระเบียง (แถบเข้มใต้หน้าต่าง)
        wx0, wx1 = 0.17, 0.83
        win = M_('MULTIPLY', M_('MULTIPLY', upper, BETWEEN(fu, wx0, wx1)), BETWEEN(ff, 0.95, 2.45))
        grille = M_('MULTIPLY', M_('LESS_THAN', M_('FRACT', M_('MULTIPLY', U, 6.0)), 0.13), M_('GREATER_THAN', n_win, 0.35))
        col = MIX(win, col, MIX(grille, GLASS, (0.13, 0.12, 0.11, 1)))
        col = MIX(M_('MULTIPLY', upper, M_('LESS_THAN', ff, 0.22)), col, MUL(wall, 0.72))
        col = MIX(M_('MULTIPLY', upper, M_('LESS_THAN', fu, 0.04)), col, MUL(wall, 0.82))
    elif style == 'row':
        wx0, wx1 = 0.2, 0.8; win_lo = 1.0
        door = M_('MULTIPLY', BETWEEN(fu, 0.12, 0.42), M_('LESS_THAN', Z, 2.3))
        gwin = M_('MULTIPLY', BETWEEN(fu, 0.55, 0.88), BETWEEN(Z, 0.9, 2.2))
        dcol = PAL(WN(M_('ADD', unit, 0.4), S), [(0.20, 0.14, 0.10, 1), (0.30, 0.31, 0.32, 1), (0.16, 0.24, 0.30, 1), (0.42, 0.30, 0.18, 1)])
        col = MIX(door, col, dcol); col = MIX(gwin, col, GLASS)
        win = M_('MULTIPLY', M_('MULTIPLY', upper, BETWEEN(fu, wx0, wx1)), BETWEEN(ff, 1.0, 2.3))
        col = MIX(win, col, GLASS)
        col = MIX(M_('MULTIPLY', upper, M_('LESS_THAN', ff, 0.15)), col, MUL(wall, 0.8))
    else:   # house
        wx0, wx1 = 0.3, 0.7; win_lo = 1.0
        ffh = M_('MULTIPLY', M_('FRACT', M_('DIVIDE', Z, FH)), FH)
        hw = M_('MULTIPLY', M_('MULTIPLY', BETWEEN(fu, wx0, wx1), BETWEEN(ffh, 1.0, 2.2)), M_('GREATER_THAN', n_win, 0.3))
        col = MIX(hw, col, GLASS)
        ff = ffh; upper = 1.0
    # คราบน้ำฝนไหลลงจากขอบล่างหน้าต่าง (ยาว ~1.3 ม. จางลงตามระยะ) เป็นเส้นแนวตั้ง
    below = M_('SUBTRACT', win_lo, ff)
    rs = NZ(M_('MULTIPLY', U, 7.0), M_('MULTIPLY', Z, 0.35), S9, 1.0, 2.0, 0.5)
    wmask = M_('MULTIPLY', M_('MULTIPLY', BETWEEN(fu, wx0 - 0.02, wx1 + 0.02), BETWEEN(below, 0.0, 1.3)), M_('SUBTRACT', 1.0, M_('DIVIDE', CL(M_('DIVIDE', below, 1.3)), 1.0)))
    wmask = M_('MULTIPLY', M_('MULTIPLY', wmask, SS(rs, 0.42, 0.62)), upper if style != 'house' else 1.0)
    col = MIX(M_('MULTIPLY', wmask, 0.75), col, MUL(col, DIRT))
    col = grime(col, wall, 1.0)
    l.new(col, b.inputs['Base Color'])
    return m

# v11c: กันสาด (ผ้าใบ/เมทัลชีท) สีหลากหลาย บางผืนเป็นลายทาง สีซีดเป็นดวง + คราบ — UV 'fac' ของกันสาด: U = ระยะตามผนัง
def awning_v11c(i, c, c2=None):
    m = bpy.data.materials.new(f'awn11c_{i}'); m.use_nodes = True
    n, l, b, M_, MIX, MUL, BETWEEN, WN, PAL = _mk_nodes(m)
    NZ, SS, CL = _grime_nodes(n, l, M_, MIX)
    b.inputs['Roughness'].default_value = 0.75
    uvf = n.new('ShaderNodeUVMap'); uvf.uv_map = 'fac'
    sf = n.new('ShaderNodeSeparateXYZ'); l.new(uvf.outputs[0], sf.inputs[0]); U, V = sf.outputs[0], sf.outputs[1]
    col = c
    if c2 is not None:
        col = MIX(M_('LESS_THAN', M_('FRACT', M_('DIVIDE', U, 0.5)), 0.5), c, c2)                # ลายทางกว้าง 25 ซม.
    else:
        col = MIX(0.0, c, c)
    fade = SS(NZ(M_('MULTIPLY', U, 0.6), M_('MULTIPLY', V, 0.6), float(i) * 1.37, 1.0, 3.0, 0.55), 0.35, 0.8)
    col = MIX(M_('MULTIPLY', fade, 0.45), col, MIX(0.5, col, (0.75, 0.74, 0.70, 1)))              # ซีดแดด
    dirt = SS(NZ(M_('MULTIPLY', U, 2.0), M_('MULTIPLY', V, 2.0), float(i) * 2.11, 1.0, 4.0, 0.6), 0.55, 0.75)
    col = MIX(M_('MULTIPLY', dirt, 0.5), col, MUL(col, DIRT))
    l.new(col, b.inputs['Base Color'])
    return m
def sign_v11c(i, c):
    """ป้ายร้านแผ่นสีเปล่า (ไม่มีตัวหนังสือ/โลโก้) + กรอบเข้ม + สีซีด/คราบเล็กน้อย"""
    m = bpy.data.materials.new(f'shopsign11c_{i}'); m.use_nodes = True
    n, l, b, M_, MIX, MUL, BETWEEN, WN, PAL = _mk_nodes(m)
    NZ, SS, CL = _grime_nodes(n, l, M_, MIX)
    b.inputs['Roughness'].default_value = 0.5
    uvf = n.new('ShaderNodeUVMap'); uvf.uv_map = 'fac'
    sf = n.new('ShaderNodeSeparateXYZ'); l.new(uvf.outputs[0], sf.inputs[0]); U, V = sf.outputs[0], sf.outputs[1]
    fade = SS(NZ(M_('MULTIPLY', U, 0.5), M_('MULTIPLY', V, 0.8), float(i) * 1.9, 1.0, 3.0, 0.55), 0.4, 0.8)
    col = MIX(M_('MULTIPLY', fade, 0.35), c, MIX(0.45, c, (0.72, 0.72, 0.70, 1)))
    st = SS(NZ(M_('MULTIPLY', U, 4.0), M_('MULTIPLY', V, 0.3), float(i) * 0.7, 1.0, 2.0, 0.5), 0.55, 0.7)
    col = MIX(M_('MULTIPLY', st, 0.35), col, MUL(col, DIRT))
    l.new(col, b.inputs['Base Color'])
    return m


def roof_v11(kind):
    m = bpy.data.materials.new('roof_v11_' + kind); m.use_nodes = True
    n, l, b, M_, MIX, MUL, BETWEEN, WN, PAL = _mk_nodes(m)
    uvb = n.new('ShaderNodeUVMap'); uvb.uv_map = 'bid'; sb = n.new('ShaderNodeSeparateXYZ'); l.new(uvb.outputs[0], sb.inputs[0])
    S = M_('MULTIPLY', sb.outputs[0], 1000.0)
    if kind == 'tile':     # หลังคากระเบื้อง/เมทัลชีทบ้าน (สีอิฐ น้ำตาล เทาฟ้า เทา)
        col = PAL(WN(S, 11.0), [(0.42, 0.20, 0.13, 1), (0.36, 0.26, 0.20, 1), (0.30, 0.38, 0.46, 1), (0.48, 0.48, 0.47, 1), (0.55, 0.28, 0.18, 1)])
    elif kind == 'sheet':
        col = PAL(WN(S, 13.0), [(0.62, 0.63, 0.64, 1), (0.50, 0.58, 0.66, 1), (0.56, 0.56, 0.54, 1)])
    else:                  # ดาดฟ้าปูน
        col = PAL(WN(S, 17.0), [(0.48, 0.48, 0.46, 1), (0.42, 0.42, 0.41, 1), (0.54, 0.53, 0.50, 1)])
    l.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
    return m

FAC11 = {k: facade_v11(k) for k in ('shop', 'row', 'house', 'big', 'tower', 'flat')}
FAC11.update({k + '_w': facade_v11(k, WHITE_PAL) for k in ('shop', 'row', 'house')})   # v11d
ROOF11 = {k: roof_v11(k) for k in ('tile', 'sheet', 'flat')}
ZB = -0.12                          # โคนผนังลงถึงระดับพื้นรอบนอก (SIGN_ground_far z -0.12) ไม่เห็นช่องใต้ตึก
RAIL_Z0, RAIL_Z1 = 12.9, 14.4       # คานรถไฟฟ้าโมโนเรล (ท้องคาน/หลังคาน)
RAILS = [[tuple(p) for p in r['pts']] for r in OSMD['rail']]
def _seg_dist(px, py, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
    t = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, ((px - a[0]) * vx + (py - a[1]) * vy) / L2))
    return math.hypot(px - a[0] - t * vx, py - a[1] - t * vy)
def near_rail(P, d=3.0):
    for R_ in RAILS:
        for i in range(len(R_) - 1):
            a, b2 = R_[i], R_[i + 1]
            if max(a[1], b2[1]) < min(p[1] for p in P) - d or min(a[1], b2[1]) > max(p[1] for p in P) + d: continue
            if any(_seg_dist(p[0], p[1], a, b2) < d for p in P): return True
            mx = sum(p[0] for p in P) / len(P); my = sum(p[1] for p in P) / len(P)
            if _seg_dist(mx, my, a, b2) < d + 6: return True
    return False

class _BM:
    """bmesh สะสมพร้อม UV 'fac' + 'bid' + material index (0 = ผนัง, 1 = หลังคา)"""
    def __init__(self):
        self.bm = bmesh.new(); self.uf = self.bm.loops.layers.uv.new('fac'); self.ub = self.bm.loops.layers.uv.new('bid')
        self.uw = self.bm.loops.layers.uv.new('wl')   # v11c
    def face(self, co, uvs, seed, mi, wl=None, hh=0.0):
        vs = [self.bm.verts.new(c) for c in co]
        try: f = self.bm.faces.new(vs)
        except ValueError: return None
        f.material_index = mi
        for k_, (lp, uv) in enumerate(zip(f.loops, uvs)):
            lp[self.uf].uv = uv; lp[self.ub].uv = (seed, hh)
            lp[self.uw].uv = wl[k_] if wl else (9.0, 9.0)   # v11c: ไม่ใช่ผนัง = ไกลจากมุม
        return f
    def obj(self, name, mats):
        o = obj_from_bm(name, self.bm, mats[0])
        for mt in mats[1:]: o.data.materials.append(mt)
        return o

N_BLD = {'shop': 0, 'row': 0, 'house': 0, 'big': 0, 'tower': 0, 'flat': 0, 'gable': 0, 'capped_rail': 0}
_BMS = {}
def _bm_for(style, roof):
    k = (style, roof)
    if k not in _BMS: _BMS[k] = _BM()
    return _BMS[k]
def _offset_poly(P, d):
    """6b: เลื่อนผนังทุกด้านออกนอกรูป d ม. (miter; มุมแหลมจำกัด 4 เท่า) -> ผนังที่อยู่แนวเดียวกันของสองหลังห่างกัน |d1 - d2| พอดี"""
    n = len(P); A2 = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); sg = 1.0 if A2 > 0 else -1.0
    def nrm(p, q):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        return ((q[1] - p[1]) / L * sg, -(q[0] - p[0]) / L * sg) if L > 1e-9 else (0.0, 0.0)
    out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        n1, n2 = nrm(a, b), nrm(b, c)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]; ml = math.hypot(mx, my)
        if ml < 1e-9: out.append(b); continue
        mx, my = mx / ml, my / ml; ch = max(mx * n1[0] + my * n1[1], mx * n2[0] + my * n2[1], 0.25)
        out.append((b[0] + mx * d / ch, b[1] + my * d / ch))
    return out
def building_v11(B):
    P = [tuple(p) for p in B['poly']]; h = B.get('h_adj', B['h'] + 0.01 + 0.06 * B['seed']); seed = B['seed']
    P = _offset_poly(P, B['off'])                            # 6b: ผนังทุกด้านเลื่อนออก B['off'] (หลังที่ทับกันต่างกัน >= 5 ซม.)
    style = 'flat' if B['far'] else B['cls']
    if B.get('white') and style in ('shop', 'row', 'house'): style += '_w'   # v11d
    if near_rail(P) and h > 11.0:
        h = 11.0; N_BLD['capped_rail'] += 1          # ใต้แนวคานรถไฟฟ้า: กดความสูงไม่ให้ทะลุคาน
    gable = (B['cls'] == 'house' and len(P) == 4 and not B['far'])
    roof = 'tile' if gable else ('sheet' if B['cls'] == 'big' else 'flat')
    w = _bm_for(style, roof)
    s = 0.0
    for i in range(len(P)):
        a, c = P[i], P[(i + 1) % len(P)]; L = math.hypot(c[0] - a[0], c[1] - a[1])
        w.face(((a[0], a[1], ZB), (c[0], c[1], ZB), (c[0], c[1], h), (a[0], a[1], h)),
               ((s, ZB), (s + L, ZB), (s + L, h), (s, h)), seed, 0, ((0.0, L), (L, 0.0), (L, 0.0), (0.0, L)), h)   # v11c
        s += L + 0.37                                  # เว้นนิดหน่อย กันลายคูหาต่อเนื่องข้ามมุมตึกแบบเดียวกันทุกมุม
    if not gable:
        w.face([(p[0], p[1], h) for p in P], [(p[0], p[1]) for p in P], seed, 1)
    else:
        # หลังคาจั่วตามแนวยาว (บ้านสี่เหลี่ยม) ชายคายื่น 0.45 ม. สูงจั่ว 0.30 x ความกว้าง
        e0 = math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]); e1 = math.hypot(P[2][0] - P[1][0], P[2][1] - P[1][1])
        Q = P if e0 >= e1 else P[1:] + P[:1]           # Q0->Q1 = ด้านยาว
        wdt = min(e0, e1); rh = max(0.9, 0.30 * wdt)
        ax, ay = Q[1][0] - Q[0][0], Q[1][1] - Q[0][1]; La = math.hypot(ax, ay); ax, ay = ax / La, ay / La
        o = 0.45
        def ext(p, sx, sy): return (p[0] + ax * sx * o + (-ay) * sy * o, p[1] + ay * sx * o + ax * sy * o)
        # มุมเรียง Q0 (ต้น ด้านยาวแรก) Q1 (ปลาย) Q2 Q3 ; ด้านยาวแรกอยู่ทางขวาของแกน (polygon ทวนเข็ม -> ภายในอยู่ซ้าย)
        q0, q1, q2, q3 = ext(Q[0], -1, -1), ext(Q[1], 1, -1), ext(Q[2], 1, 1), ext(Q[3], -1, 1)
        m0 = ((Q[0][0] + Q[3][0]) / 2 - ax * o, (Q[0][1] + Q[3][1]) / 2 - ay * o); m1 = ((Q[1][0] + Q[2][0]) / 2 + ax * o, (Q[1][1] + Q[2][1]) / 2 + ay * o)
        ze = h - 0.12; zr = h + rh
        w.face(((q0[0], q0[1], ze), (q1[0], q1[1], ze), (m1[0], m1[1], zr), (m0[0], m0[1], zr)), ((0, 0), (1, 0), (1, 1), (0, 1)), seed, 1)
        w.face(((q2[0], q2[1], ze), (q3[0], q3[1], ze), (m0[0], m0[1], zr), (m1[0], m1[1], zr)), ((0, 0), (1, 0), (1, 1), (0, 1)), seed, 1)
        mq0 = ((Q[0][0] + Q[3][0]) / 2, (Q[0][1] + Q[3][1]) / 2); mq1 = ((Q[1][0] + Q[2][0]) / 2, (Q[1][1] + Q[2][1]) / 2)
        # หน้าจั่ว (ผนัง) สองด้าน
        w.face(((Q[3][0], Q[3][1], h), (Q[0][0], Q[0][1], h), (mq0[0], mq0[1], zr - 0.25)), ((0, h), (1, h), (0.5, zr)), seed, 0, None, zr)
        w.face(((Q[1][0], Q[1][1], h), (Q[2][0], Q[2][1], h), (mq1[0], mq1[1], zr - 0.25)), ((0, h), (1, h), (0.5, zr)), seed, 0, None, zr)
        w.face([(p[0], p[1], h) for p in P], [(p[0], p[1]) for p in P], seed, 1)   # ฝ้าใต้หลังคา (ปิดช่อง)
        N_BLD['gable'] += 1
    N_BLD[style] = N_BLD.get(style, 0) + 1
    return h

# กันสาด + ป้ายร้าน (แผ่นสีเปล่า ไม่มีตัวหนังสือ/แบรนด์) ด้านหน้าตึกแถวริมถนน
AWN11 = [awning_v11c(i, c, c2) for i, (c, c2) in enumerate([((0.10, 0.20, 0.42, 1), None), ((0.42, 0.40, 0.34, 1), None), ((0.13, 0.28, 0.17, 1), None),
        ((0.42, 0.09, 0.06, 1), None), ((0.55, 0.30, 0.08, 1), None), ((0.30, 0.33, 0.36, 1), None), ((0.12, 0.24, 0.48, 1), (0.66, 0.66, 0.62, 1)),
        ((0.48, 0.08, 0.06, 1), (0.66, 0.65, 0.60, 1)), ((0.10, 0.32, 0.18, 1), (0.64, 0.64, 0.58, 1)), ((0.20, 0.42, 0.50, 1), None)])]   # v11c
SIGN11 = [sign_v11c(i, c) for i, c in enumerate([(0.70, 0.70, 0.67, 1), (0.55, 0.07, 0.05, 1), (0.06, 0.20, 0.50, 1), (0.72, 0.48, 0.05, 1), (0.07, 0.32, 0.13, 1), (0.32, 0.33, 0.34, 1), (0.60, 0.20, 0.32, 1)])]   # v11c
_AWB = {}
def _obox(bm, a, c, d0, d1, z0, z1):
    """กล่องตามแนวผนัง a->c ยื่นออกจากผนัง d0..d1 ม. (ด้านนอก = ขวาของทิศ a->c เพราะ polygon ทวนเข็ม)"""
    L = math.hypot(c[0] - a[0], c[1] - a[1]); tx, ty = (c[0] - a[0]) / L, (c[1] - a[1]) / L; nx, ny = ty, -tx
    pts = [(a[0] + nx * d, a[1] + ny * d) for d in (d0, d1)] + [(c[0] + nx * d, c[1] + ny * d) for d in (d1, d0)]
    lo = [bm.verts.new((p[0], p[1], z0)) for p in pts]; hi = [bm.verts.new((p[0], p[1], z1)) for p in pts]
    fs = [bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k])) for k in range(4)]
    fs += [bm.faces.new(hi), bm.faces.new(lo[::-1])]
    bmesh.ops.recalc_face_normals(bm, faces=fs)   # 6b
    uvl = bm.loops.layers.uv.get('fac') or bm.loops.layers.uv.new('fac')   # v11c: U = ระยะตามผนัง, V = z + ระยะยื่น (ลายทางกันสาด)
    for f_ in fs:
        for lp in f_.loops:
            q = lp.vert.co; lp[uvl].uv = ((q.x - a[0]) * tx + (q.y - a[1]) * ty, q.z + (q.x - a[0]) * nx + (q.y - a[1]) * ny)
def shop_front_v11(B, h):
    P = _offset_poly([tuple(p) for p in B['poly']], B['off'])   # 6b: ตามแนวผนังที่เลื่อนแล้ว (กันสาด/ป้ายห่างผนัง 2 ซม. เท่าเดิม)
    for i in B['fronts']:
        a, c = P[i], P[(i + 1) % len(P)]; L = math.hypot(c[0] - a[0], c[1] - a[1])
        nu = max(1, int(round(L / 4.0))); uw = L / nu
        for k in range(nu):
            r = int(hashlib.md5(f"{B['id']}|{i}|{k}".encode()).hexdigest()[:6], 16)
            t0, t1 = (k * uw + 0.12) / L, ((k + 1) * uw - 0.12) / L
            p0 = (a[0] + (c[0] - a[0]) * t0, a[1] + (c[1] - a[1]) * t0); p1 = (a[0] + (c[0] - a[0]) * t1, a[1] + (c[1] - a[1]) * t1)
            tx_, ty_ = (c[0] - a[0]) / L, (c[1] - a[1]) / L; um = (k + 0.5) * uw          # v11c
            def _pt(u_): return (a[0] + tx_ * u_, a[1] + ty_ * u_)
            if r % 5 != 4:
                bm = _AWB.setdefault(('awn', r % len(AWN11)), bmesh.new()); _obox(bm, p0, p1, 0.02, 1.25, 3.02, 3.14)
                if (r >> 4) % 3 != 0:      # v11c: หลอดฟลูออเรสเซนต์ติดผนังใต้กันสาด (~2/3 ของคูหาที่มีกันสาด)
                    _obox(_AWB.setdefault(('tube', 0), bmesh.new()), _pt(um - 0.6), _pt(um + 0.6), 0.03, 0.08, 2.84, 2.90)
                    q_ = _pt(um); add_light('shop_tube', q_[0] + ty_ * 0.055, q_[1] - tx_ * 0.055, 2.87, (ty_, -tx_, 0))
            if r % 3 != 2 and h > 4.5:
                bm = _AWB.setdefault(('sign', (r // 7) % len(SIGN11)), bmesh.new()); _obox(bm, p0, p1, 0.02, 0.12, 3.3, 4.05)
                if (r >> 6) % 2 == 0:      # v11c: ไฟส่องป้าย (รางไฟเหนือป้าย ยื่นหน้าป้าย 2 ซม.)
                    hw_ = (uw - 0.24) * 0.4
                    _obox(_AWB.setdefault(('slight', 0), bmesh.new()), _pt(um - hw_), _pt(um + hw_), 0.14, 0.20, 4.07, 4.12)
                    q_ = _pt(um); add_light('sign_light', q_[0] + ty_ * 0.17, q_[1] - tx_ * 0.17, 4.095, (ty_, -tx_, 0))

import hashlib
# 6b: อาคารที่รอบรูปทับกัน (บางส่วน) ต้องสูงต่างกัน ≥ 5 ซม. ไม่ให้หลังคาอยู่ระนาบเดียวกัน — ปรับตามลำดับข้อมูล (ผลเหมือนเดิมทุกครั้ง)
_placed = []
for B in OSMD['buildings']:
    xs = [p[0] for p in B['poly']]; ys = [p[1] for p in B['poly']]; bb = (min(xs) - 0.1, max(xs) + 0.1, min(ys) - 0.1, max(ys) + 0.1)
    hb = B['h'] + 0.01 + 0.06 * B['seed']
    for _ in range(20):
        if not any(q[0] < bb[1] and bb[0] < q[1] and q[2] < bb[3] and bb[2] < q[3] and abs(qh - hb) < 0.05 for q, qh in _placed): break
        hb += 0.07
    B['h_adj'] = hb; _placed.append((bb, hb))
# 6b: ระยะเลื่อนผนังต่อหลัง 1–4 ซม. ; ถ้ามีผนังของอีกหลังขนาน ทิศเดียวกัน (ต่างกัน < 1°) ห่าง < 0.5 ม. และทับ/ต่อช่วงกัน
#     ต้องเลื่อนต่างกัน >= 5 ซม. (ความละเอียดความลึกของเกมที่ระยะ 250 ม. ~4 ซม.) — ตามลำดับข้อมูล ผลเหมือนเดิมทุกครั้ง
def _ccw_edges(P):
    n = len(P); A2 = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    Q = P if A2 > 0 else P[::-1]; E = []
    for i in range(len(Q)):
        a_, c_ = Q[i], Q[(i + 1) % len(Q)]; L = math.hypot(c_[0] - a_[0], c_[1] - a_[1])
        if L > 0.05: E.append((a_, (c_[0] - a_[0]) / L, (c_[1] - a_[1]) / L, L))
    return E
def _same_wall(E1, E2):
    """ระยะ (ตามแนวตั้งฉากออกนอก) ของผนัง E2 ที่ขนาน ทิศเดียวกัน และทับช่วงกับผนัง E1 ห่างไม่เกิน 0.5 ม."""
    out = []
    for (a1, tx1, ty1, L1) in E1:
        for (a2, tx2, ty2, L2) in E2:
            if tx1 * tx2 + ty1 * ty2 < 0.99985: continue                       # ทิศเดียวกัน (< 1°)
            sd = (a2[0] - a1[0]) * ty1 - (a2[1] - a1[1]) * tx1                # + = ผนัง E2 อยู่นอกผนัง E1
            if abs(sd) > 0.5: continue
            s0 = (a2[0] - a1[0]) * tx1 + (a2[1] - a1[1]) * ty1
            if min(L1, s0 + L2) - max(0.0, s0) > -0.3: out.append(sd)           # ช่วงทับกัน หรือต่อกันห่าง < 30 ซม. (มุมที่เลื่อนแบบ miter ยื่นเกยกันได้)
    return out
_placed = []
for B in OSMD['buildings']:
    xs = [p[0] for p in B['poly']]; ys = [p[1] for p in B['poly']]; bb = (min(xs) - 0.1, max(xs) + 0.1, min(ys) - 0.1, max(ys) + 0.1)
    E = _ccw_edges([tuple(p) for p in B['poly']])
    nb = [(qo, qE) for q, qo, qE in _placed if q[0] < bb[1] and bb[0] < q[1] and q[2] < bb[3] and bb[2] < q[3]]
    nb = [sd + qo for qo, qE in nb for sd in _same_wall(E, qE)]          # ตำแหน่งผนังอีกหลังหลังเลื่อน (เทียบแนวผนังเดิมของหลังนี้)
    off = 0.01 + 0.03 * B['seed']
    for _ in range(12):
        if not any(abs(w_ - off) < 0.05 for w_ in nb): break
        off += 0.053
    B['off'] = off; _placed.append((bb, off, E))
print('BLD off max %.3f moved %d' % (max(B['off'] for B in OSMD['buildings']), sum(B['off'] > 0.0401 for B in OSMD['buildings'])))
for B in OSMD['buildings']:
    hh = building_v11(B)
    if B['fronts'] and not B['far']:
        shop_front_v11(B, hh)
_mats_of = {'flat': (FAC11['flat'],)}
for (style, roof), w in sorted(_BMS.items()):
    w.obj(f'bld11_{style}_{roof}', [FAC11[style], ROOF11[roof]])
for (kind, idx), bm in sorted(_AWB.items()):
    obj_from_bm(f'bld11_{kind}{idx}', bm, {'awn': AWN11, 'sign': SIGN11, 'tube': [EMIT['shop_tube']], 'slight': [EMIT['sign_light']]}[kind][idx])   # v11c
print('BUILDINGS v11', N_BLD)

# ---- ถนนซอยตาม OSM: ปากซอย (อบ lightmap) + ตัวซอยนอกแนวถนน (แผ่น SIGN_ ไม่อบ สีเรียบ เหมือนพื้นรอบนอก) ----
_rp = os.path.join(REAL, 'side_road_v11.png')
if not os.path.exists(_rp):
    _ri = bpy.data.images.new('side_road_v11', 8, 8, alpha=False); _ri.pixels = [150 / 255, 150 / 255, 151 / 255, 1.0] * 64
    _ri.filepath_raw = _rp; _ri.file_format = 'PNG'; _ri.save()
_rm = bpy.data.materials.new('SIGN_side_road_v11'); _rm.use_nodes = True
_rn = _rm.node_tree.nodes; _rb = _rn['Principled BSDF']; _rb.inputs['Roughness'].default_value = 0.92
_rt = _rn.new('ShaderNodeTexImage'); _rt.image = bpy.data.images.load(_rp)
_rx = _rn.new('ShaderNodeMix'); _rx.data_type = 'RGBA'; _rx.blend_type = 'MULTIPLY'; _rx.inputs[0].default_value = 1.0
_rx.inputs[7].default_value = (0.20, 0.20, 0.20, 1)          # albedo ~0.12 ตอนอบ (เท่ายางมะตอยโดนแดด)
_rm.node_tree.links.new(_rt.outputs[0], _rx.inputs[6]); _rm.node_tree.links.new(_rx.outputs[2], _rb.inputs['Base Color'])
bm = bmesh.new(); _uv = bm.loops.layers.uv.new()
_lv = []   # 6b: ระดับของซอยแต่ละเส้น (ระบายสีแบบ greedy: ซอยที่กรอบทับกันได้ระดับต่างกัน 0..10)
for _ki, R_ in enumerate(OSMD['side_roads']):
    _xs = [p[0] for p in R_['pts']]; _ys = [p[1] for p in R_['pts']]; _w = R_['w']
    _bb = (min(_xs) - _w, max(_xs) + _w, min(_ys) - _w, max(_ys) + _w)
    _used = {lv for (q, lv) in _lv if q[0] < _bb[1] and _bb[0] < q[1] and q[2] < _bb[3] and _bb[2] < q[3]}
    _lv.append((_bb, next((k for k in range(11) if k not in _used), _ki % 11)))
for _ki, R_ in enumerate(OSMD['side_roads']):
    P = [tuple(p) for p in R_['pts']]; hw = R_['w'] / 2
    _zr = -0.04 + 0.003 * _lv[_ki][1]          # 6b: ซอยที่ตัดกันอยู่คนละระดับ (ห่าง 3 มม.; z −0.04..−0.0085 — สูงกว่าพื้นรอบนอก −0.05/−0.12 และต่ำกว่าปากซอย z 0)
    if len(P) < 2: continue
    L_, Rr = [], []
    for i, p in enumerate(P):
        a = P[max(i - 1, 0)]; c = P[min(i + 1, len(P) - 1)]
        tx, ty = c[0] - a[0], c[1] - a[1]; ln = math.hypot(tx, ty) or 1.0; nx, ny = -ty / ln, tx / ln
        L_.append(((p[0] + nx * hw, p[1] + ny * hw))); Rr.append((p[0] - nx * hw, p[1] - ny * hw))
    for i in range(len(P) - 1):
        _z = _zr + 0.0015 * (i % 2)             # 6b: ช่วงต่อกันที่หักมุมทับกันเล็กน้อย -> สลับระดับ 1.5 มม.
        try:
            f = bm.faces.new([bm.verts.new((q[0], q[1], _z)) for q in (Rr[i], Rr[i + 1], L_[i + 1], L_[i])])
            for lp in f.loops: lp[_uv].uv = (0.5, 0.5)
        except ValueError: pass
_sr = obj_from_bm('SIGN_side_road_v11', bm, _rm); SIGN_OBJS.append(_sr)
for p in _sr.data.polygons:
    if p.normal.z < 0: p.flip()

# ---- รถไฟฟ้าสายสีชมพู (โมโนเรล): คานตามแนว OSM ความสูงคาน 12.9–14.4 ม. + ตอม่อทุก 30 ม. เฟสจากจุดแยกราง Y 5.2
#      (ระยะตอม่อ/ความสูง = ค่าประมาณ ยังไม่ได้ยืนยันจาก Street View — ภาพอ้างอิง 8 มุมไม่เห็นแนวนี้ชัด ; pink=0 ปิดทั้งชุด) ----
PINK = OPT.get('pink', '1') == '1'
RAILC = galv_mat('pink_beam_v11', (0.70, 0.70, 0.68), 0.15)
def _clip_y(P, a, b):
    out = []
    for i in range(len(P) - 1):
        p, q = P[i], P[i + 1]
        if (p[1] < a and q[1] < a) or (p[1] > b and q[1] > b): continue
        def cl(u, v, yy): t = (yy - u[1]) / (v[1] - u[1]); return (u[0] + t * (v[0] - u[0]), yy)
        pp = p if a <= p[1] <= b else cl(p, q, a if p[1] < a else b)
        qq = q if a <= q[1] <= b else cl(p, q, a if q[1] < a else b)
        if not out or math.hypot(out[-1][0] - pp[0], out[-1][1] - pp[1]) > 1e-3: out.append(pp)
        out.append(qq)
    return out
def _x_at(P, y):
    for i in range(len(P) - 1):
        p, q = P[i], P[i + 1]
        if min(p[1], q[1]) - 1e-6 <= y <= max(p[1], q[1]) + 1e-6 and abs(q[1] - p[1]) > 1e-6:
            return p[0] + (y - p[1]) / (q[1] - p[1]) * (q[0] - p[0])
    return None
def sweep_beam(P, hw, z0, z1, name, mat):
    bm = bmesh.new(); rings = []
    for i, p in enumerate(P):
        a = P[max(i - 1, 0)]; c = P[min(i + 1, len(P) - 1)]
        tx, ty = c[0] - a[0], c[1] - a[1]; ln = math.hypot(tx, ty) or 1.0; nx, ny = -ty / ln * hw, tx / ln * hw
        rings.append([bm.verts.new(v) for v in ((p[0] - nx, p[1] - ny, z0), (p[0] + nx, p[1] + ny, z0), (p[0] + nx, p[1] + ny, z1), (p[0] - nx, p[1] - ny, z1))])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4): bm.faces.new((r0[k], r1[k], r1[(k + 1) % 4], r0[(k + 1) % 4]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # 6b: normal ออกด้านนอก (เกมแสดงด้านหน้าอย่างเดียว)
    return obj_from_bm(name, bm, mat)
RAIL_DRAWN = []
ST = OSMD.get('station')
ST_Y = (min(p[1] for p in ST), max(p[1] for p in ST)) if ST else None
if PINK:
    for R_ in OSMD['rail']:
        P = _clip_y([tuple(p) for p in R_['pts']], Y0 + 1.0, Y1 - 1.0)
        if len(P) < 2 or all(abs(p[0] - 9) > 120 for p in P): continue
        tracks = [P]
        if R_['id'] == '1225451149':                 # ทางคู่ที่ OSM วาดเป็นเส้นเดียว (Y > 5): คานสองคาน ห่าง 3.6 ม.
            tracks = [[(p[0] - 1.8, p[1]) for p in P], [(p[0] + 1.8, p[1]) for p in P]]
        for T in tracks:
            _dz = 0.02 * len(RAIL_DRAWN)            # 6b: รางที่แยก/บรรจบกันไม่ซ้อนระนาบเดียวกัน (ต่างกันรางละ 2 ซม.)
            sweep_beam(T, 0.40, RAIL_Z0 + _dz, RAIL_Z1 + _dz, 'pink_beam', RAILC); RAIL_DRAWN.append(T)
        # ตอม่อ: ทุก 30 ม. (ประมาณ) ; ถ้าแนวรางอยู่เหนือผิวจราจร ย้ายเสาขึ้นทางเท้า (X 27.7) แล้วยื่นคานหัวเสาไปรับราง
        ys = sorted((P[0][1], P[-1][1]))
        y = 5.2 + 30.0 * math.ceil((ys[0] + 2 - 5.2) / 30.0)
        while y < ys[1] - 2:
            xr = [_x_at(T, y) for T in tracks]
            if all(v is not None for v in xr):
                xmid = sum(xr) / len(xr)
                xc = xmid if xmid > ROAD_R3 + 1.2 else ROAD_R3 + 1.7   # 6b: ตำแหน่งตอม่อคงเดิม (อิงขอบทาง 26 เดิม)
                if ST_Y and ST_Y[0] - 2 < y < ST_Y[1] + 2 and R_['id'] == '1225451151':
                    xc = xmid
                bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.85, depth=RAIL_Z0 - 0.75, location=(xc, y, (RAIL_Z0 - 0.75) / 2))
                o = bpy.context.object; o.name = 'pink_pier'; o.data.materials.append(M['pierc'])
                xa, xb = min(xr + [xc]) - 0.9, max(xr + [xc]) + 0.9
                box('pink_cap', xa, xb, y - 0.9, y + 0.9, RAIL_Z0 - 0.8, RAIL_Z0, M['pierc'], bevel=0.05)
            y += 30.0
    # สถานีศรีรัช (PK09) — กรอบตาม OSM (ประมาณ) : ชั้นชานชาลาระหว่างรางสองข้าง + หลังคา + ชั้นจำหน่ายตั๋ว (รูปทรงเรียบ ไม่มีป้าย/โลโก้)
    if ST:
        sy0, sy1 = max(ST_Y[0], Y0 + 2), min(ST_Y[1], Y1 - 2)
        TA = [T for T in RAIL_DRAWN if _x_at(T, (sy0 + sy1) / 2) is not None]
        xs_ = sorted(_x_at(T, (sy0 + sy1) / 2) for T in TA)
        if len(xs_) >= 2:
            xl, xr_ = xs_[0], xs_[-1]
            WALL_ST = flat('station_wall_v11', (0.82, 0.83, 0.82, 1), 0.5); GL_ST = flat('station_glass_v11', (0.30, 0.38, 0.42, 1), 0.15)
            ROOF_ST = sheet_roof_mat('station_roof_v11', (0.78, 0.79, 0.80), 0.3, 'X')
            box('st_platform', xl + 0.45, xr_ - 0.45, sy0 + 8, sy1 - 8, RAIL_Z1 + 0.2, RAIL_Z1 + 0.6, WALL_ST)
            box('st_conc', max(ROAD_R3 + 1.0, xl - 1.5), xr_ + 4.0, sy0 + 20, sy1 - 20, 6.2, 10.4, WALL_ST)
            box('st_conc_glass', max(ROAD_R3 + 1.0, xl - 1.5) - 0.03, max(ROAD_R3 + 1.0, xl - 1.5), sy0 + 22, sy1 - 22, 7.4, 9.6, GL_ST)
            box('st_roof', xl - 2.2, xr_ + 2.2, sy0 + 4, sy1 - 4, RAIL_Z1 + 5.6, RAIL_Z1 + 6.0, ROOF_ST)
            for _xx in (xl + 1.6, xr_ - 1.6):      # v11c: รางไฟใต้หลังคา (ใน col ที่ xl+0.9 / xr-0.9) ; จุดไฟทุก 9 ม.
                box('st_light', _xx - 0.06, _xx + 0.06, sy0 + 10, sy1 - 10, RAIL_Z1 + 5.5, RAIL_Z1 + 5.57, EMIT['station'])
                _yy = sy0 + 10.5
                while _yy < sy1 - 10:
                    add_light('station', _xx, _yy, RAIL_Z1 + 5.5, (0, 0, -1)); _yy += 9.0
            _cx0, _cx1 = max(ROAD_R3 + 1.0, xl - 1.5), xr_ + 4.0     # ใต้ชั้นจำหน่ายตั๋ว (ท้อง z 6.2) แผงไฟ 2 แถวตามแนว Y
            for _xx in (_cx0 + 1.5, _cx1 - 1.5):
                _yy = sy0 + 23.0
                while _yy < sy1 - 22:
                    box('st_clight', _xx - 0.3, _xx + 0.3, _yy - 0.6, _yy + 0.6, 6.12, 6.18, EMIT['station']); add_light('station', _xx, _yy, 6.12, (0, 0, -1)); _yy += 9.0
            yy = sy0 + 6
            while yy < sy1 - 5:
                for xx in (xl + 0.9, xr_ - 0.9):
                    box('st_col', xx - 0.2, xx + 0.2, yy - 0.2, yy + 0.2, RAIL_Z1 + 0.6, RAIL_Z1 + 5.6, M['steel'])
                yy += 9.0
            for xx in (xl - 2.0, xr_ + 2.0):                  # ผนังโปร่ง/ราวกันตกข้างชานชาลา
                box('st_screen', xx - 0.03, xx + 0.03, sy0 + 8, sy1 - 8, RAIL_Z1 + 0.6, RAIL_Z1 + 2.0, GL_ST)

# ---- ปากซอยตาม OSM (คำนวณใน early block: MOUTHS) ----
for sd, a, b in MOUTHS:
    if sd == 'L': plane('soi11', FRONT_L - 1.0, ROAD_L, a, b, 0.0, M['asphalt'])
    else:   # 6b: ขอบซ้ายตาม road_r (ปากซอย Y 168-174.5 อยู่ในช่วงไล่ขอบทาง)
        _bm = bmesh.new(); _e = rr_pts(a, b)
        _bm.faces.new([_bm.verts.new((x, y, 0.0)) for x, y in _e[::-1]] + [_bm.verts.new((FRONT_R + 1.0, a, 0.0)), _bm.verts.new((FRONT_R + 1.0, b, 0.0))])
        obj_from_bm('soi11', _bm, M['asphalt'])


# v11c: จุดไฟ -> LIGHTS_OUT (manifest.lights) เรียงตามระยะจากเส้นทางขี่ (ใกล้ก่อน) ตัดที่ LIGHT_CAP ; ไม่ขึ้นกับลำดับการสร้าง
RIDE_PATH = [(-2.4, -200.0), (-2.4, 5.0), (9.2, 21.5), (15.9, 40.0), (15.9, -100.0)]   # ทางขี่ฝั่งเรา -> ยูเทิร์น -> ฝั่งตรงข้าม (ประมาณ)
def _dpath(x, y):
    return min(_seg_dist(x, y, RIDE_PATH[i], RIDE_PATH[i + 1]) for i in range(len(RIDE_PATH) - 1))
LIGHT_CAP = int(OPT.get('light_cap', 150)); LIGHT_R = 150.0
_lk = sorted(LIGHTS, key=lambda d: (round(_dpath(d['x'], d['y']), 3), d['type'], d['x'], d['y'], d['z']))
LIGHTS_OUT = [dict(d, dist=round(_dpath(d['x'], d['y']), 1)) for d in _lk][:LIGHT_CAP]   # ใกล้ก่อน: ทุกจุดในรัศมี LIGHT_R มาก่อนเสมอ
_cnt = {}
for d in LIGHTS_OUT: _cnt[d['type']] = _cnt.get(d['type'], 0) + 1
print('V11C LIGHTS all', len(LIGHTS), 'out', len(LIGHTS_OUT), 'in150', sum(d['dist'] <= LIGHT_R for d in LIGHTS_OUT), _cnt)

# ---------------- ต้นไม้ / ของประกอบ (โมเดล CC BY) ----------------
ENV = OPT.get('env', os.path.dirname(HERE))  # โมเดล env_*.glb อยู่ในโฟลเดอร์ Downloads
def glb_instance(path):
    """นำเข้า .glb ครั้งแรกเก็บเป็นต้นแบบ ครั้งต่อไปคัดลอก (ใช้ mesh ร่วมกัน) — เร็วกว่านำเข้าซ้ำหลายสิบเท่า"""
    if path not in _GLB:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        tpl = [o for o in bpy.data.objects if o not in before]
        for o in tpl:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            _TPL.objects.link(o)
        _GLB[path] = tpl
    tpl = _GLB[path]; mp = {}
    for o in tpl:
        c = o.copy(); mp[o] = c; sc.collection.objects.link(c)
    for o in tpl:
        if o.parent in mp:
            mp[o].parent = mp[o.parent]; mp[o].matrix_parent_inverse = o.matrix_parent_inverse.copy()
    return [mp[o] for o in tpl]
_BOUNDS = {}
def glb_bounds(key, new):
    """ขอบเขตของโมเดล (คำนวณครั้งเดียวต่อไฟล์ ไม่ต้อง update ฉากทุกครั้ง)"""
    if key not in _BOUNDS:
        bpy.context.view_layer.update()
        mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
        for o in new:
            if o.type == 'MESH' and not o.hide_render:
                for v in o.bound_box:
                    p = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
        _BOUNDS[key] = (mn, mx)
    return _BOUNDS[key]
def import_glb(fname, loc, rotz=0.0, target_h=None, target_len=None, hide_pat=None):
    if fname == 'env_tree44.glb' and in_bld(loc[0], loc[1]):   # v11
        return None
    path = os.path.join(ENV, fname)
    if not os.path.exists(path):
        print('missing', fname); return None
    new = glb_instance(path)
    emp = bpy.data.objects.new(fname, None); sc.collection.objects.link(emp)
    for o in new:
        if o.parent is None:
            o.parent = emp
        if hide_pat and hide_pat(o):
            o.hide_render = True
    mn, mx = glb_bounds((fname, bool(hide_pat)), new)
    size = mx - mn
    k = 1.0
    if target_h:
        k = target_h / max(size.z, 1e-6)
    elif target_len:
        k = target_len / max(size.x, size.y)
    emp.scale = (k, k, k)
    c = (mn + mx) / 2
    emp.rotation_euler.z = rotz
    # วางให้ฐานติดพื้นที่ตำแหน่ง loc
    off = Matrix.Rotation(rotz, 4, 'Z') @ (Vector((c.x, c.y, mn.z)) * k)
    emp.location = Vector(loc) - off
    return emp

for (tx, ty, th) in LOT_TREES:
    import_glb('env_tree44.glb', (tx, ty, 0.08), random.uniform(0, 6.28), target_h=th)
for ty in range(-200, -40, 18):
    import_glb('env_tree44.glb', (FRONT_R + random.uniform(1, 5), ty + random.uniform(-4, 4), 0.1), random.uniform(0, 6.28), target_h=random.uniform(7, 10))
for ty in (50, 72, 104, 136):
    import_glb('env_tree44.glb', (ROAD_L - 2.2, ty, 0.16), random.uniform(0, 6.28), target_h=random.uniform(8, 10.5))
for ty in (-140, -96, -60, 52, 90, 140):   # v11d: 128 -> 140 (t02r7 #6 กิ่งทะลุตอม่อสายสีชมพู)
    import_glb('env_tree44.glb', (ROAD_R3 + 2.2, ty, 0.16), random.uniform(0, 6.28), target_h=random.uniform(8, 10.5))
for ty in (36, 44, 52, 61):
    import_glb('env_tree44.glb', (FRONT_R + random.uniform(4, 14), ty, 0.1), random.uniform(0, 6.28), target_h=random.uniform(7, 9.5))
for jy in (UTURN[0] - 1.4, UTURN[1] + 1.4):
    import_glb('env_jersey55.glb', (MED_L + 1.2, jy, 0.25), math.pi / 2, target_len=2.0, hide_pat=lambda o: 'Plane' in o.name or 'ground' in o.name.lower())

# ---------------- รถจอดประกอบฉาก ----------------
MODELS = os.path.join(HERE, 'models')
def car(fname, loc, rotz, length):
    path = os.path.join(MODELS, fname)
    if not os.path.exists(path):
        return
    new = glb_instance(path)
    emp = bpy.data.objects.new(fname, None); sc.collection.objects.link(emp)
    for o in new:
        if o.parent is None:
            o.parent = emp
        if 'shadow' in o.name.lower() or (o.active_material and 'shadow' in o.active_material.name.lower()):
            o.hide_render = True
    mn, mx = glb_bounds((fname, 'car'), new)
    size = mx - mn; k = length / max(size.x, size.y)
    emp.scale = (k, k, k); emp.rotation_euler.z = rotz
    c = (mn + mx) / 2
    emp.location = Vector(loc) - Matrix.Rotation(rotz, 4, 'Z') @ (Vector((c.x, c.y, mn.z)) * k)
# มอเตอร์ไซค์จอดหน้าตึกแถว (v6: เฉพาะหน้าตึกแถวเก่า ไม่จอดหน้าร้านกาแฟ/บ้าน ตาม sv_65)
for yy in (-58.5, -55.0, -50.8, -49.9, -44.0, -39.5, -108.0, -103.5):
    car('dio.glb', (FRONT_L + 0.9, yy + random.uniform(-0.3, 0.3), 0.16), math.radians(random.choice((0, 180)) + random.uniform(-20, 20)), 1.78)
# รถในฉากตัวอย่าง (ในเกมจริงเป็นรถที่วิ่งได้)
car('dmax.glb', (-2.4, -14.0, 0), math.radians(90), 5.27)
car('city.glb', (-2.4, 55.0, 0), math.radians(90), 4.44)
car('hiace.glb', (20.0, 45.0, 0), math.radians(-90), 4.84)
for (cx_, cy_, mdl, ln) in ((6.8, -62, 'dmax.glb', 5.27), (6.8, -55.5, 'city.glb', 4.44), (11.8, -60, 'city.glb', 4.44), (11.8, -48, 'dmax.glb', 5.27), (6.8, -40, 'hiace.glb', 4.84)):
    car(mdl, (cx_, cy_, 0.25), math.radians(90 if cx_ < 9 else -90), ln)
car('city.glb', (17.8, 6.0, 0), math.radians(-90), 4.44)

# ======== v7: ส่วนต่อปลายถนน (ไม่ให้เห็นขอบโลก sv_150 / sv_forward) ========
EXT = float(OPT.get('ext', 200))   # v11: ฉากหลักยาว 840 ม. แล้ว
EXT_DECK = False                   # v11: สะพานจบในฉาก (VY0/VY1)
if EXT > 0:
    for (a, b) in ((Y0 - EXT, Y0), (Y1, Y1 + EXT)):
        plane('ext_road', ROAD_L, ROAD_R, a, b, 0.0, M['asphalt'])
        mx0 = NAR_X if a < 0 else MED_L
        box('ext_median', mx0, MED_R, a, b, 0.0, 0.25, M['bconc'])
        plane('ext_sw_l', FRONT_L, ROAD_L, a, b, 0.16, M['pave'])
        plane('ext_sw_r', ROAD_R, FRONT_R, a, b, 0.16, M['pave'])
        if EXT_DECK: box('ext_deck', DECK_X0, DECK_X1, a, b, DECK_Z, DECK_Z + 1.25, M['deckc'])
        if EXT_DECK: box('ext_parapet', DECK_X0 - 0.2, DECK_X0 + 0.25, a, b, DECK_Z + 1.25, DECK_Z + 2.35, M['conc'])
        if EXT_DECK: box('ext_parapet2', DECK_X1 - 0.25, DECK_X1 + 0.2, a, b, DECK_Z + 1.25, DECK_Z + 2.35, M['conc'])
        # v8: เสาเฉพาะ 165 ม. แรกจากปลายฉาก (ไกลกว่านั้นเล็กกว่า ~5 px) — ลด chunk เล็กๆ ที่ต้องอบแยก
        near = b if a < 0 else a
        for k in (range(6) if EXT_DECK else ()):
            py = near - 15 - 30 * k if a < 0 else near + 15 + 30 * k
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.1, depth=DECK_Z - 1.2, location=(PIER_X, py, (DECK_Z - 1.2) / 2))
            bpy.context.object.name = 'ext_pier'; bpy.context.object.data.materials.append(M['pierc'])
            box('ext_cap', CAP_X0, CAP_X1, py - 1.0, py + 1.0, DECK_Z - 1.3, DECK_Z, M['pierc'])
        # v8: ตึกเตี้ย/ต้นไม้สองข้าง = แถบยาวต่อเนื่องชิ้นเดียวต่อข้าง (v7 เป็นกล่องทีละหลัง ทำให้เกิด chunk ใหม่ ~40 ชิ้น)
        # v10b (dev02 r5 ต่อ): ตึกส่วนต่อปลายถนนเรขาคณิตเท่า v9 ทุกชิ้น (กล่องยาวชิ้นเดียวต่อข้าง -> จำนวน chunk เท่า v9 = 56)
        #      ความเป็นหลังๆ (สี/ผนังกั้น/แถวหน้าต่าง/ชั้นล่างร้านค้า) มาจากวัสดุ ext_facade_v10 แทน — รอบ r5 แรกทำเป็นกล่องทีละหลัง
        #      ทำให้หน้าของกล่องกระจายไปหลาย tile 40 ม. = chunk เพิ่มเป็น 72 (อบนานขึ้น ไฟล์ใหญ่ขึ้น) จึงย้อนเรขาคณิตกลับ
        for side, fx in ((-1, FRONT_L), (1, FRONT_R)):
            x0, x1 = (fx - 12, fx - 1) if side < 0 else (fx + 1, fx + 12)
            box('ext_bldg', x0, x1, a, b, 0, 6.5, EXT_FAC)
            box('ext_trees', fx + side * 13, fx + side * 30, a, b, 0, 10.5, M['leaf'])   # v10: box() เรียงพิกัดเองแล้ว ด้านบนไม่ดำ
    # v8: พื้นรอบนอกเป็นแผ่น n-gon แผ่นเดียวต่อปลาย จุดยอดเรียงให้จุดศูนย์กลางตกในก้อนเดียวกับส่วนต่อปลายถนน
    #     (v7: แผ่นพื้นข้างฉาก 600 ม. ถูกตัดเข้าไปปนใน chunk ช่วงแยกฝั่ง L/R ทำให้ lightmap ตึกข้างทางละเอียดลดลงมาก = ผนังเลอะ/ลายมัวร์ G-08)
    GND = flat('ground_far', (0.22, 0.24, 0.16, 1), 0.95)
    for (yn, yf) in ((Y0 - 30.0 - 10.0, Y0 - EXT - 500.0), (Y1 + 10.0 + 10.0, Y1 + EXT + 500.0)):
        bm = bmesh.new(); n_ = 10
        near_v = [bm.verts.new((-600 + 1200 * k / (n_ - 1), yn, -0.05)) for k in range(n_)]
        far_v = [bm.verts.new((600, yf, -0.05)), bm.verts.new((-600, yf, -0.05))]
        f = bm.faces.new(near_v + far_v) if yf > yn else bm.faces.new((near_v + far_v)[::-1])
        obj_from_bm('ext_ground', bm, GND)

# v10: พื้นรอบนอกช่วงกลางฉาก (มุมบิน 25–30 ม. เห็นตึกลอยเหนือท้องฟ้า tester02 r5 #10 / tester03 G-52)
#      เป็นแผ่น SIGN_ (export แยก ไม่อบ lightmap -> ไม่ไปกินความละเอียด lightmap ของตึกใน chunk L/R เหมือน v7 G-08)
#      ในเกมแสดงภาพตรงๆ x 0xd2 -> ภาพสี (208,212,193) ให้ได้ ~ (172,175,160) เท่าพื้นไกลที่อบแล้ว ; ใน Blender คูณ factor ให้ albedo = ground_far (0.22,0.24,0.16)
#      ตอนอบจึงสะท้อนแสงเท่าพื้นไกลเดิม ไม่ทำให้ฉากสว่างขึ้น

# v11d (dev02 r8): พื้นรอบนอก (SIGN_ground_far) จากภาพสีเดียว 8x8 (ในเกมเห็นเป็นพื้นขาวโล่ง "เหมือนหิมะ" t02r7 #2)
#   -> ภาพ procedural 2048x2048 ที่สร้างในสคริปต์นี้เอง (numpy ล้วน ไม่ใช่ภาพถ่าย ไม่มีตัวหนังสือ) จากข้อมูลที่มีอยู่แล้ว:
#      รูปอาคาร Overture + ตึกแถวประมาณ (EST) + ของ v10 (KEEP) / landuse OSM (ลานจอดรถ ห้าง โรงเรียน ปั๊ม น้ำ สนามหญ้า)
#   - รอบอาคาร: ลานปูนเทา/คราบ + เงาโคนผนัง ; รั้ว/กำแพงแนวที่ดินรอบอาคาร (เส้นกำแพง + เงา, ระยะร่น 2–6 ม. ประมาณ)
#   - ไกลจากอาคาร > ~20 ม.: ที่ว่าง หญ้า/หญ้าแห้ง/ดิน เป็นหย่อม ; landuse ห้าง/ลานจอด = ลานยางมะตอยมีเส้นช่องจอด ; น้ำ = เขียวเทาเข้ม
#   - แผนที่ UV ไม่เป็นเชิงเส้น: 150 ม. แรกจากแนวหน้าตึกได้ 72% ของความกว้างภาพ (~0.2 ม./px) ที่เหลือ (ถึง 600 ม.) 28%
#   ผลเหมือนเดิมทุกครั้ง (RandomState คงที่ + ข้อมูลเดิม) ; ground=v10 = ภาพสีเดียวแบบเดิม
#   ในเกม: MeshBasicMaterial(map) x 0xd2 -> สีในภาพเป็น "สีที่ต้องการเห็น / 0.82" ; ใน Blender คูณ 0.344 (albedo ใกล้ ground_far เดิม ภาพอบไม่สว่างขึ้น)
GROUND_KEEP = [(-24.1, -10.1, -66.0, -35.5), (-26.3, -10.1, -80.0, -66.0), (-24.1, -10.1, -92.0, -80.0), (-22.1, -10.1, -98.0, -92.0),
    (-24.1, -10.1, -114.0, -98.0), (-18.9, -10.1, -26.5, -12.5), (-50.1, -19.2, -20.2, -12.2), (-54.1, -10.1, -12.0, 42.0), (-64.1, -56.1, -11.5, 14.0),
    (-80.0, -22.1, -47.5, -35.5), (-80.0, -22.1, -26.5, -20.5), (36.0, 52.0, -50.0, -32.0), (41.5, 46.5, -56.8, -52.2), (30.0, 57.0, -71.0, -57.0),
    (36.5, 42.0, -106.0, -84.0), (42.0, 62.0, -1.3, 21.3), (46.5, 62.0, -19.0, -1.6), (46.5, 60.0, 21.6, 33.0)]   # ของ v10 (qa/dev02/r6/prep_osm.py KEEP)
GROUND_APRON = [(30.0, 46.0, -10.0, 26.0)]          # ลาน TYREPLUS (ปูน)
GROUND_LOT = [(-50.0, -10.1, -210.0, -116.0)]       # ที่ดินล้อมรั้ว sv_150 (หญ้า)
def _ground_tex(W=2048, FL_E=-10.6, FR_E=30.5, YA=-460.0, YB=440.0, XM=600.0, KN=150.0, KU=0.72):
    import numpy as np
    rs = np.random.RandomState(8811)
    # ---- กริดโลก 1 ม. สำหรับหน้ากาก/ระยะ ----
    gx0, gy0, GW, GH = -XM - 10, YA - 10, int(2 * XM + 20), int(YB - YA + 20)
    def rast(P, M, val=1):
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        i0, i1 = max(0, int(min(xs) - gx0)), min(GW, int(max(xs) - gx0) + 2); j0, j1 = max(0, int(min(ys) - gy0)), min(GH, int(max(ys) - gy0) + 2)
        if i1 <= i0 or j1 <= j0: return
        X, Y = np.meshgrid(np.arange(i0, i1) + gx0 + 0.5, np.arange(j0, j1) + gy0 + 0.5)
        ins = np.zeros(X.shape, bool); n = len(P)
        for k in range(n):
            (ax, ay), (bx_, by) = P[k - 1], P[k]
            if ay == by: continue
            c = ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) * (bx_ - ax) / (by - ay))
            ins ^= c
        M[j0:j1, i0:i1][ins] = val
    BLD = np.zeros((GH, GW), np.uint8)
    for B in OSMD['buildings']: rast(B['poly'], BLD)
    for (x0, x1, y0, y1) in GROUND_KEEP: rast([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], BLD)
    LU = np.zeros((GH, GW), np.uint8)          # 1 ห้าง/ลานจอด 2 น้ำ 3 หญ้า 4 โรงเรียน/ปั๊ม (ปูน) 5 ที่ล้อมรั้ว sv_150 6 ลานปูน
    for k, P in GROUND_LANDUSE:
        rast(P, LU, {'retail': 1, 'parking': 1, 'water': 2, 'green': 3, 'civic': 4, 'construction': 3}.get(k, 0))
    for (x0, x1, y0, y1) in GROUND_LOT: rast([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], LU, 5)
    for (x0, x1, y0, y1) in GROUND_APRON: rast([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], LU, 6)
    # แปลงที่ดินรอบอาคาร: กรอบสี่เหลี่ยมหมุนตามด้านยาวของอาคาร ร่น 2–6 ม. (ประมาณ) -> ชนิดลานต่อแปลง (ปูน/ปูนเข้ม/กรวดดิน/สวนหญ้า)
    PL = np.zeros((GH, GW), np.uint8); PLOTS = []
    for B in OSMD['buildings']:
        P = B['poly']; n = len(P)
        if n < 3: continue
        hb = int(hashlib.md5(('wall' + B['id']).encode()).hexdigest()[:6], 16)
        k = max(range(n), key=lambda q: math.hypot(P[q][0] - P[q - 1][0], P[q][1] - P[q - 1][1]))
        ex, ey = P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]; L = math.hypot(ex, ey) or 1.0; ex, ey = ex / L, ey / L
        us = [p[0] * ex + p[1] * ey for p in P]; vs = [-p[0] * ey + p[1] * ex for p in P]
        e = 2.0 + (hb >> 3) % 5
        u0, u1, v0, v1 = min(us) - e, max(us) + e, min(vs) - e, max(vs) + e
        Q = [(uu * ex - vv * ey, uu * ey + vv * ex) for uu, vv in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        r = (hb >> 7) % 20
        rast(Q, PL, 1 if r < 11 else (2 if r < 15 else (3 if r < 18 else 4)))
        if hb % 4 != 0 and not B.get('far'): PLOTS.append(Q)
    # ระยะจากอาคาร (Chebyshev ทีละ 1 ม. ถึง 40 ม.)
    D = np.where(BLD > 0, 0, 40).astype(np.float32); cur = BLD > 0
    for s in range(1, 40):
        nb = cur.copy()
        nb[1:, :] |= cur[:-1, :]; nb[:-1, :] |= cur[1:, :]; nb[:, 1:] |= cur[:, :-1]; nb[:, :-1] |= cur[:, 1:]
        D[(nb) & (~cur)] = s; cur = nb
    # ---- พิกัดโลกของทุกพิกเซลในภาพ (แถว 0 = ล่าง ตาม bpy) ----
    i = np.arange(W); half = W // 2
    ul = np.where(i < half, 1.0 - (i + 0.5) / half, (i - half + 0.5) / half)
    maxdL, maxdR = FL_E + XM, XM - FR_E
    def dist_of(u, md): return np.where(u <= KU, u / KU * KN, KN + (u - KU) / (1 - KU) * (md - KN))
    Xc = np.where(i < half, FL_E - dist_of(ul, maxdL), FR_E + dist_of(ul, maxdR)).astype(np.float32)
    Yr = (YA + (np.arange(W) + 0.5) / W * (YB - YA)).astype(np.float32)
    X = np.broadcast_to(Xc[None, :], (W, W)); Y = np.broadcast_to(Yr[:, None], (W, W))
    gi = np.clip((X - gx0).astype(np.int32), 0, GW - 1); gj = np.clip((Y - gy0).astype(np.int32), 0, GH - 1)
    # ระยะแบบนุ่ม (bilinear) กันขั้นบันได 1 ม.
    fx = np.clip(X - gx0 - 0.5, 0, GW - 1.001); fy = np.clip(Y - gy0 - 0.5, 0, GH - 1.001)
    ix, iy = fx.astype(np.int32), fy.astype(np.int32); tx, ty = fx - ix, fy - iy
    Dd = (D[iy, ix] * (1 - tx) * (1 - ty) + D[iy, ix + 1] * tx * (1 - ty) + D[iy + 1, ix] * (1 - tx) * ty + D[iy + 1, ix + 1] * tx * ty)
    lu = LU[gj, gi]
    # ---- value noise ตามพิกัดโลก ----
    def vnoise(scale, seed):
        r = np.random.RandomState(seed); nx, ny = int(2 * XM / scale) + 3, int((YB - YA) / scale) + 3
        G = r.rand(ny, nx).astype(np.float32)
        u = (X + XM) / scale; v = (Y - YA) / scale
        a, b = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); fu, fv = u - a, v - b
        fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv)
        a = np.clip(a, 0, nx - 2); b = np.clip(b, 0, ny - 2)
        return (G[b, a] * (1 - fu) * (1 - fv) + G[b, a + 1] * fu * (1 - fv) + G[b + 1, a] * (1 - fu) * fv + G[b + 1, a + 1] * fu * fv)
    n40, n12, n4, n1 = vnoise(40.0, 1), vnoise(12.0, 2), vnoise(4.0, 3), vnoise(1.1, 4)
    fine = (n4 - 0.5) * 0.10 + (n1 - 0.5) * 0.08 + (rs.rand(W, W).astype(np.float32) - 0.5) * 0.05
    def C(r, g, b): return np.array([r, g, b], np.float32)
    CONC, CONC2, ASPH, DIRT, GRASS, DRYG, WATER = C(176, 174, 166), C(160, 158, 150), C(122, 122, 120), C(160, 145, 118), C(104, 120, 66), C(146, 142, 96), C(70, 86, 80)
    out = np.zeros((W, W, 3), np.float32)
    # ที่อยู่อาศัย/ทั่วไป: ใกล้อาคาร = ลานปูน (ผสมยางมะตอย/ดิน) ; ไกล = ที่ว่าง หญ้า/ดิน
    pl = PL[gj, gi]
    stain = np.clip((n4 - 0.62) * 4, 0, 1)[..., None] * 0.12                  # คราบน้ำมัน/ตะไคร่บนลาน
    yard = np.select([(pl == 1)[..., None], (pl == 2)[..., None], (pl == 3)[..., None], (pl == 4)[..., None]],
                     [CONC, CONC2 * 0.92, (DIRT * 0.6 + CONC2 * 0.4), np.where((n4 > 0.45)[..., None], GRASS, DRYG)], CONC)
    yard = yard * (0.94 + 0.12 * n12[..., None]) * (1 - stain)
    veg = np.where((n12 + (n40 - 0.5) * 0.5 > 0.55)[..., None], GRASS, np.where((n12 > 0.33)[..., None], DRYG, DIRT))
    veg = veg * (0.92 + 0.16 * n4[..., None])
    near_road = np.clip((np.where(X < 0, FL_E - X, X - FR_E) - 18.0) / 6.0, 0, 1)[..., None]   # 18 ม. แรกจากแนวหน้าตึก = ลานปูน/ทางรถ
    open_ = ((pl == 0)[..., None]).astype(np.float32) * np.clip((Dd - 6.0) / 6.0, 0, 1)[..., None] * near_road
    out = yard * (1 - open_) + veg * open_
    # แถบ 18 ม. แรกริมถนนที่ไม่มีแปลง: ลานหน้าอาคาร/ทางรถ เป็นช่วงๆ ตามแนวถนน (ช่วงละ 7.5 ม.) ปูน/ปูนเข้ม/ยางมะตอย/กรวด
    cell = np.floor(Y / 7.5).astype(np.int64) * 7 + (X < 0)
    ch = ((cell * 2654435761) >> 7) % 20
    strip = np.select([(ch < 9)[..., None], (ch < 14)[..., None], (ch < 18)[..., None]], [CONC, CONC2 * 0.93, ASPH * 1.05], DIRT * 0.6 + CONC2 * 0.4)
    strip = strip * (0.94 + 0.12 * n12[..., None]) * (1 - stain)
    sm = ((pl == 0) & (lu == 0))[..., None] * (1 - near_road) * (1 - open_)
    out = out * (1 - sm) + strip * sm
    # landuse
    lot_lines = ((np.mod(X, 2.6) < 0.12) & (np.mod(Y, 16.0) < 5.0))      # เส้นช่องจอด (ประมาณ)
    park = np.where(lot_lines[..., None], C(196, 194, 186), ASPH * (0.95 + 0.1 * n12[..., None]))
    out = np.where((lu == 1)[..., None], park, out)
    out = np.where((lu == 2)[..., None], WATER * (0.95 + 0.1 * n4[..., None]), out)
    out = np.where((lu == 3)[..., None], np.where((n12 > 0.4)[..., None], GRASS, DRYG), out)
    out = np.where((lu == 4)[..., None], CONC, out)
    out = np.where((lu == 5)[..., None], GRASS * 0.9, out)
    out = np.where((lu == 6)[..., None], C(182, 180, 172), out)
    # เงาโคนผนัง (AO) 0–1.5 ม. รอบอาคาร
    ao = np.clip(Dd / 1.6, 0, 1)
    out = out * (0.62 + 0.38 * ao)[..., None]
    out = out * (1.0 + fine)[..., None]
    # ---- รั้ว/กำแพงแนวที่ดิน: กรอบสี่เหลี่ยมหมุนตามด้านยาวของอาคาร ร่น 2–6 ม. (ประมาณ) ----
    def to_px(px_, py_):
        px_ = np.asarray(px_, np.float32); py_ = np.asarray(py_, np.float32)
        left = px_ < FL_E + 0.01; d = np.where(left, FL_E - px_, px_ - FR_E)
        md = np.where(left, maxdL, maxdR)
        u = np.where(d <= KN, d / KN * KU, KU + (d - KN) / (md - KN) * (1 - KU))
        col = np.where(left, (1.0 - u) * half, half + u * half)
        ok = (d >= 0) & (u <= 1)
        return col.astype(np.int32), ((py_ - YA) / (YB - YA) * W).astype(np.int32), ok
    WALL_D, WALL_L = [], []
    for Q in PLOTS:
        for c in range(4):
            (xa, ya), (xb, yb) = Q[c], Q[(c + 1) % 4]
            m = max(2, int(math.hypot(xb - xa, yb - ya) / 0.1))
            t = np.linspace(0, 1, m, dtype=np.float32); wx = xa + (xb - xa) * t; wy = ya + (yb - ya) * t
            keep = ~((wx > FL_E - 1.0) & (wx < FR_E + 1.0))     # ไม่วาดในแนวถนน/ทางเท้า
            if not keep.any(): continue
            wx, wy = wx[keep], wy[keep]
            WALL_D.append((wx - 0.35, wy - 0.25)); WALL_L.append((wx, wy))   # เงากำแพง (แดดบ่ายจาก +X+Y) + สันกำแพงสว่าง
    for lst, col in ((WALL_D, C(96, 96, 92)), (WALL_L, C(204, 202, 194))):
        if not lst: continue
        wx = np.concatenate([a for a, b in lst]); wy = np.concatenate([b for a, b in lst])
        ci, rj, ok = to_px(wx, wy); ok &= (rj >= 0) & (rj < W) & (ci >= 0) & (ci < W)
        gi2 = np.clip((wx - gx0).astype(np.int32), 0, GW - 1); gj2 = np.clip((wy - gy0).astype(np.int32), 0, GH - 1)
        ok &= (BLD[gj2, gi2] == 0) & (LU[gj2, gi2] != 2)
        out[rj[ok], ci[ok]] = col
    return np.clip(out * 1.18, 0, 255).astype(np.uint8)   # เฉลี่ยในเกม (x0xd2) ~130 (v10 = 171 ขาวโพลน ; ทางเท้าอบแล้ว ~140–160)

if OPT.get('far_ground', '1') == '1' and OPT.get('ground', 'v11d') == 'v11d':
    import numpy as _np
    _t = time.time(); _GW = int(OPT.get('ground_res', 2048))
    _FL_E, _FR_E, _YA, _YB, _XM, _KN, _KU = FRONT_L - 0.5, FRONT_R + 0.5, Y0 - 40.0, Y1 + 20.0, 600.0, 150.0, 0.72
    _arr = _ground_tex(_GW, _FL_E, _FR_E, _YA, _YB, _XM, _KN, _KU)
    _gp = os.path.join(REAL, 'ground_far_v11d.png')
    _gi = bpy.data.images.new('ground_far_v11d', _GW, _GW, alpha=False)
    _px = _np.ones((_GW, _GW, 4), _np.float32); _px[..., :3] = _arr.astype(_np.float32) / 255.0
    _gi.pixels.foreach_set(_px.ravel()); _gi.filepath_raw = _gp; _gi.file_format = 'PNG'; _gi.save()
    print('V11D ground texture', _GW, '%.1fs' % (time.time() - _t))
    _gm = bpy.data.materials.new('SIGN_ground_far_v11d'); _gm.use_nodes = True
    _gn = _gm.node_tree.nodes; _gb = _gn['Principled BSDF']; _gb.inputs['Roughness'].default_value = 0.95
    _gt = _gn.new('ShaderNodeTexImage'); _gt.image = _gi
    _gx = _gn.new('ShaderNodeMix'); _gx.data_type = 'RGBA'; _gx.blend_type = 'MULTIPLY'; _gx.inputs[0].default_value = 1.0
    _gx.inputs[7].default_value = (0.344, 0.344, 0.344, 1)
    _gm.node_tree.links.new(_gt.outputs[0], _gx.inputs[6]); _gm.node_tree.links.new(_gx.outputs[2], _gb.inputs['Base Color'])
    _V = lambda y: (y - _YA) / (_YB - _YA)
    for _side in (-1, 1):
        _md = (_FL_E + _XM) if _side < 0 else (_XM - _FR_E)
        _cols = [(0.0, 0.0), (_KN, _KU), (_md, 1.0)]          # (ระยะจากแนวหน้าตึก, u ในครึ่งภาพ)
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        for (d0, u0), (d1, u1) in zip(_cols, _cols[1:]):
            x0, x1 = (_FL_E - d0, _FL_E - d1) if _side < 0 else (_FR_E + d0, _FR_E + d1)
            U0, U1 = (0.5 - 0.5 * u0, 0.5 - 0.5 * u1) if _side < 0 else (0.5 + 0.5 * u0, 0.5 + 0.5 * u1)
            q = [(x0, _YA), (x1, _YA), (x1, _YB), (x0, _YB)]; uq = [(U0, 0.0), (U1, 0.0), (U1, 1.0), (U0, 1.0)]
            if _side < 0: q, uq = q[::-1], uq[::-1]             # หน้าหันขึ้น (+Z)
            f = bm.faces.new([bm.verts.new((x, y, -0.12)) for x, y in q])
            for lp, uvv in zip(f.loops, uq): lp[uvl].uv = uvv
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        SIGN_OBJS.append(obj_from_bm('SIGN_ground_far', bm, _gm))
elif OPT.get('far_ground', '1') == '1':
    _gp = os.path.join(REAL, 'ground_far_v10.png')
    if not os.path.exists(_gp):
        _gi = bpy.data.images.new('ground_far_v10', 8, 8, alpha=False)
        _gi.pixels = [208 / 255, 212 / 255, 193 / 255, 1.0] * 64
        _gi.filepath_raw = _gp; _gi.file_format = 'PNG'; _gi.save()
    _gm = bpy.data.materials.new('SIGN_ground_far_v10'); _gm.use_nodes = True
    _gn = _gm.node_tree.nodes; _gb = _gn['Principled BSDF']; _gb.inputs['Roughness'].default_value = 0.95
    _gt = _gn.new('ShaderNodeTexImage'); _gt.image = bpy.data.images.load(_gp)
    _gx = _gn.new('ShaderNodeMix'); _gx.data_type = 'RGBA'; _gx.blend_type = 'MULTIPLY'; _gx.inputs[0].default_value = 1.0
    _gx.inputs[7].default_value = (0.344, 0.359, 0.293, 1)
    _gm.node_tree.links.new(_gt.outputs[0], _gx.inputs[6]); _gm.node_tree.links.new(_gx.outputs[2], _gb.inputs['Base Color'])
    for (gx0, gx1) in ((-600.0, FRONT_L - 0.5), (FRONT_R + 0.5, 600.0)):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        vs = [bm.verts.new((gx0, Y0 - 40.0, -0.12)), bm.verts.new((gx1, Y0 - 40.0, -0.12)), bm.verts.new((gx1, Y1 + 20.0, -0.12)), bm.verts.new((gx0, Y1 + 20.0, -0.12))]
        f = bm.faces.new(vs)
        for lp, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uvv
        SIGN_OBJS.append(obj_from_bm('SIGN_ground_far', bm, _gm))
# v11d: รั้ว/กำแพงแนวที่ดินตรงช่องว่างแนวหน้าตึกที่ไม่เติมตึก (ประมาณ — ไม่มีภาพยืนยัน)
WALL_V11D = flat('plot_wall_v11d', (0.52, 0.52, 0.49, 1), 0.85)
box('plot_wall_v11d', FRONT_L - 0.45, FRONT_L - 0.30, -234.0, -210.6, -0.2, 1.8, WALL_V11D)      # หน้า The Key (ต่อจากรั้วที่ดิน sv_150)
for _py in [-398.0 + 3.0 * k for k in range(int((398.0 - 268.0) / 3.0) + 1)]:                       # ขวา Y −398..−268 (ไม่เข้า chunk_R-11 Y<−400: ขนาด lightmap คงเดิม): เสาปูน + ลวด (แบบรั้ว sv_150)
    box('plot_post_v11d', FRONT_R + 0.30, FRONT_R + 0.42, _py - 0.06, _py + 0.06, -0.2, 1.5, M['conc'])
for _zz in (0.4, 0.9, 1.4):
    box('plot_wire_v11d', FRONT_R + 0.35, FRONT_R + 0.37, -398.0, -268.0, _zz, _zz + 0.02, M['steel'])
print('V11D plot walls/fences done')
EXPORT_FAR_X = 60.0     # v11: export_game.py แบ่งแถบ LL/RR (ไกลกว่า 60 ม. จากขอบถนน) ทุก 120 ม. ที่ความละเอียด tex/2
EXPORT_TILE_FAR = 120.0
print('INVERTED_BOX fixed', len(INVERTED_BOX), sorted(set(INVERTED_BOX)))
# ลบต้นแบบที่ไม่ได้อยู่ในฉาก (กัน export_game นำไปรวม)
for o in list(_TPL.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.collections.remove(_TPL)
print('BUILD_TIME %.1fs' % (time.time() - _T0))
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
    # v9: มุมตรวจเพิ่ม (ตำแหน่งเดียวกับ tester02/03)
    'police_close': ((-1.0, 14.0, 2.0), (6.0, 22.0, 1.8)),
    'hedge150_close': ((-3.0, -150.0, 1.6), (-9.0, -165.0, 1.0)),
    'pov_124': ((-2.4, -124.0, 1.45), (-2.0, -60.0, 1.6)),
    'pov_161': ((-2.4, -161.0, 1.45), (-2.0, -100.0, 2.6)),
    'lookback_stop': ((1.0, -7.0, 1.5), (0.0, -60.0, 1.5)),
    # v10: กล้องที่ฉายย้อนจากภาพ sv_uturn จริง (5 จุด: มุมป้อม 3 จุด, ตอม่อบนหัวเกาะ, ปลายหัวเกาะ) — ภาพจริงถ่ายจากจุดที่ถอยไปทางซ้าย-หลังกว่ากล้อง sv_uturn เดิม (ประมาณ ไม่แม่นทุกจุด ดู dev02_r5.md)
    'sv_uturn_fit': ((-7.0, 15.0, 2.5), (12.0, 22.0, 2.3)),
    'l_air': ((-10.0, 0.0, 30.0), (-14.0, 200.0, 0.0)),
    'air150': ((-3.0, -150.0, 25.0), (-3.0, -60.0, 8.0)),
    'ride_172': ((-1.6, -172.0, 1.45), (-1.4, -112.0, 1.6)),
    'ride_152': ((-1.6, -152.0, 1.45), (-1.4, -92.0, 1.6)),
    'ride_132': ((-1.6, -132.0, 1.45), (-1.4, -72.0, 1.6)),
    'ride_112': ((-1.6, -112.0, 1.45), (-1.4, -52.0, 1.6)),
    'ride_092': ((-1.6, -92.0, 1.45), (-1.4, -32.0, 1.6)),
    'ride_072': ((-1.6, -72.0, 1.45), (-1.4, -12.0, 1.6)),
    'ride_052': ((-1.6, -52.0, 1.45), (-1.4, 8.0, 1.6)),
    'ride_032': ((-1.6, -32.0, 1.45), (-1.4, 28.0, 1.6)),
    'ride_012': ((-1.6, -12.0, 1.45), (-1.4, 48.0, 1.6)),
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
    sc.view_settings.exposure = float(OPT.get('ev_' + name, OPT.get('ev', SHOT_EV.get(name, 0.0))))   # v7: ev=0 = เหมือนในเกม (lightmap อบที่ exposure 0)
    sc.render.filepath = os.path.join(outdir, f'{name}.png')
    t = time.time(); bpy.ops.render.render(write_still=True); times.append(f'{name} {time.time() - t:.1f}s')
open(os.path.join(outdir, 'times.txt'), 'w').write('\n'.join(times))
if OPT.get('save', '1') == '1':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'junction.blend'))
print('SIGN_OBJS', len(SIGN_OBJS), sorted({o.name.split('.')[0] for o in SIGN_OBJS}))
print('FILLS', len(FILLS) if 'FILLS' in globals() else 0)
print('DONE', times)
