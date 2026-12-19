# สร้าง build_junction_v8.py จาก v7 (v7 ไม่ถูกแก้) — ทุกจุดที่แทนต้องเจอครั้งเดียวพอดี
import sys
D = '/mnt/user-data/outputs/pim3d_render/'
s = open(D + 'build_junction_v7.py', encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (n, old[:80])
    s = s.replace(old, new)

# ---- 1) เสาตอม่อ: เอา Y=10 ออก เพิ่มเสากลางช่องกลับรถ (sv_uturn 83%) ----
rep("""         (10, 'sv_uturn'), (34, 'sv_uturn+sv_forward'),""",
    """         (34, 'sv_uturn+sv_forward'),""")
rep("""for py, ev in PIERS:
    flared_pier(PIER_X, py)
""", """for py, ev in PIERS:
    flared_pier(PIER_X, py)
# v8: เสากลางช่องกลับรถ (sv_uturn: เสาหัวบานที่ ~83% ของความกว้างภาพ "ใช้ Street View เดาให้ใกล้สุด")
#     ฉายย้อนจากกล้อง sv_uturn ได้ตำแหน่งในช่องเปิด (12..31) เลือกจุดที่พ้นเส้นทางรถ A/B/ผู้เล่นในเกม (ดู dev02_r3.md)
#     (7.6, 20.7) r 0.95 -> ภาพ 80% ; ห่างเส้นทางรถเก๋ง A >= 0.37 ม., มอไซค์ B >= 0.30 ม., ผู้เล่น (หยุดที่ X<=3.4) >= 0.27 ม.
UTURN_PIER = (7.6, 20.7, 0.95)
flared_pier(UTURN_PIER[0], UTURN_PIER[1], r=UTURN_PIER[2])
""")

# ---- 2) ไฟเติมใต้สะพาน: ไม่ทอดเงา + ไฟน้อยลง + แรงต่างกันตามช่วง (ตรงช่องกลับรถมืดลง, ช่วง -70 สว่างขึ้น) ----
old_fill_start = s.index("BOUNCE = float(OPT.get('bounce', 1.8))")
old_fill_end = s.index("# ---------------- ป้อมตำรวจใต้ทางยกระดับ")
s = s[:old_fill_start] + '''BOUNCE = float(OPT.get('bounce', 1.0))   # v8: ตัวคูณรวม (1.0 = ค่าที่ตั้งตามภาพจริง, 0 = ปิด)
# v8: แรงไฟส่องขึ้นท้องสะพาน (W/m2) ทีละช่วง Y — ช่วง sv_65r (-100..-50) ต้องสว่างขึ้น, ช่วงช่องกลับรถ (-10..45) ต้องมืดลง
#     ช่วงต่อกันไล่ระดับทีละขั้น ไม่ให้เห็นรอยต่อ
DECK_FILL = [(Y0 - 300, -100, 2.6), (-100, -50, 3.0), (-50, -35, 2.3), (-35, -20, 1.6), (-20, 50, 0.7), (50, 70, 1.2), (70, Y1 + 300, 1.8)]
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

''' + s[old_fill_end:]

# ---- 3) ป้อมตำรวจ: แคบลง พ้นเสา Y34, กระจกเข้มเฉพาะครึ่งฝั่งช่องกลับรถ ตามสัดส่วนจริง ----
a = s.index('def police_booth(cx, cy):'); b = s.index('police_booth(7.4, UTURN[1] + 3.6)')
s = s[:a] + '''def police_booth(cx, cy):
    """v8 ป้อมตำรวจจราจรปากเกร็ด (sv_uturn): ตัวป้อมปูนขาวยาวตามแนวถนน ครึ่งฝั่ง +Y (ซ้ายภาพ) เป็นผนังขาวทึบเต็มสูง
    ครึ่งฝั่งช่องกลับรถ (-Y) มีหน้าต่างกระจกเข้มช่วงบน (z 1.5-2.9) ผนังขาวด้านล่าง / วงกลมน้ำเงินเรียบที่ขอบกระจก / หลังคาลาดเข้ม
    v8: ลดความลึก (X) จาก 4.6 เป็น 3.0 ม. ไม่ให้เสา Y 34 ทะลุหลังคา (R-59)"""
    hx, hy = 1.5, 2.8
    WB = flat('booth_white', (0.86, 0.86, 0.84, 1), 0.6)
    GL = flat('booth_glass_dark', (0.03, 0.035, 0.045, 1), 0.15)
    RF = flat('booth_roof_dark', (0.11, 0.12, 0.13, 1), 0.6)
    box('booth_base', cx - hx - 0.2, cx + hx + 0.2, cy - hy - 0.2, cy + hy + 0.2, 0.0, 0.3, M['bconc'])
    box('booth_body', cx - hx, cx + hx, cy - hy, cy + hy, 0.3, 3.2, WB)
    gy1 = cy + 0.25                                                   # กระจกด้านหน้าเริ่มจากขอบ -Y ถึงกลางตัวป้อม
    box('booth_glass', cx - hx - 0.03, cx - hx + 0.02, cy - hy + 0.15, gy1, 1.5, 2.9, GL)          # หน้า (-X)
    box('booth_glass_s', cx - hx + 0.15, cx + hx - 0.15, cy - hy - 0.03, cy - hy + 0.02, 1.5, 2.9, GL)  # ด้านช่องกลับรถ (-Y)
    box('booth_eave', cx - hx - 0.25, cx + hx + 0.1, cy - hy - 0.25, cy + hy + 0.25, 3.2, 3.35, WB)
    bm = bmesh.new(); e = 0.4; ex = 0.12; z0, z1 = 3.35, 4.05
    lo = [bm.verts.new(c) for c in ((cx - hx - e, cy - hy - e, z0), (cx + hx + ex, cy - hy - e, z0), (cx + hx + ex, cy + hy + e, z0), (cx - hx - e, cy + hy + e, z0))]
    hi = [bm.verts.new(c) for c in ((cx - 0.3, cy - hy + 1.2, z1), (cx + 0.3, cy - hy + 1.2, z1), (cx + 0.3, cy + hy - 1.2, z1), (cx - 0.3, cy + hy - 1.2, z1))]
    for k in range(4):
        bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
    bm.faces.new(hi); bm.faces.new(lo[::-1])
    obj_from_bm('booth_roof', bm, RF)
    # วงกลมน้ำเงินที่ขอบกระจกฝั่งกลางป้อม (ตามภาพจริง)
    img_face(cx - hx - 0.06, gy1 - 1.15, gy1 - 0.15, 1.65, 2.65, -1, 'police_circle_v7.png', name='police_circle')
''' + s[b:]
rep('police_booth(7.4, UTURN[1] + 3.6)', 'police_booth(6.3, UTURN[1] + 3.6)   # v8: X 4.8-7.8 (เสา Y34 เริ่ม X 8.1)')

# ---- 4) ลานโกดังซ้าย (sv_left): หลังคาโค้งน้อยลง โปร่งเห็นด้านหลัง ไม่มีผนังเหล็กดำทึบด้านหลัง ----
rep("    EZ, CZ = 8.5, 11.5                                # v7: หลังคาโค้งสูง (ชายคา 8.5 ม. สัน 11.5 ม.)",
    "    EZ, CZ = 8.5, 10.0                                # v8: หลังคาโค้งตื้น (ชายคา 8.5 ม. สัน 10 ม.) ตาม sv_left")
rep("    box('shed_back', sx0 - 0.3, sx0, y0 + 0.5, y1 - 0.5, 0, EZ, M['iron'])\n",
    """    # v8: ด้านหลังเปิดโล่ง (ของจริงมองทะลุเห็นลาน/อาคารด้านหลัง ใต้หลังคาสว่าง) แทนผนังเหล็กดำทึบ
    #     อาคารเตี้ยสีเทาอ่อน ผนังเมทัลชีทฟ้า ถอยลึกหลังโรงเรือน (ซ้ายภาพ sv_left)
    box('shed_rear_bldg', sx0 - 14, sx0 - 6, y0 + 0.5, y0 + 26, 0, 6.0, V6_GREY_LIGHT)
    box('shed_rear_blue', sx0 - 6.05, sx0 - 6.0, y0 + 3, y0 + 20, 0.3, 4.2, V6_BLUE_SHEET)
    # โครงถักใต้หลังคา (แนวยาวตามโรงเรือน) ให้ดูเป็นโครงเหล็กโปร่งตามภาพจริง
    for k in range(1, 6):
        u = k / 6.0; xk = sx0 + (sx1 - sx0) * u; zk = EZ + (CZ - EZ) * math.sin(math.pi * u) - 0.55
        box('shed_truss', xk - 0.06, xk + 0.06, y0 + 0.8, y1 - 0.8, zk, zk + 0.12, SHED_STEEL)
""")
rep("SKY_L = flat('skylight'", "V6_GREY_LIGHT = flat('rear_grey', (0.70, 0.71, 0.72, 1), 0.6)\nV6_BLUE_SHEET = flat('rear_blue_sheet', (0.20, 0.42, 0.66, 1), 0.5)\nSKY_L = flat('skylight'")
rep("    box('shed_floor', sx0, sx1, y0 + 0.5, y1 - 0.5, 0.06, 0.12, M['yard'])\n", "")   # พื้นลานต่อเนื่องเป็นผืนเดียวกับลาน (ไม่มีขอบพื้นยก)

# ---- 5) sv_150 ขวาภาพ (ฝั่งซ้ายถนน -210..-116): ต้นไม้ใหญ่หนาทึบ + พุ่มไม้ทึบหลังแนวรั้ว แทนสนามหญ้า+เสารั้ว ----
rep("""for py in [Y0 + 2.5 * k for k in range(int((-116 - Y0) / 2.5) + 1)]:
    box('lot_post', FRONT_L - 0.25, FRONT_L - 0.1, py - 0.06, py + 0.06, 0, 1.8, M['conc'])
LOT_TREES = [(FRONT_L - random.uniform(3, 14), random.uniform(-205, -122)) for _ in range(10)]""",
"""# v8: รั้วเสาปูนสีเทาเตี้ย ห่างทุก 3 ม. (ไม่ใช่รั้วไม้) + แนวพุ่มไม้ทึบด้านหลังรั้ว (กล่องเดียวยาวต่อเนื่อง พื้นที่อบน้อย)
for py in [Y0 + 3.0 * k for k in range(int((-116 - Y0) / 3.0) + 1)]:
    box('lot_post', FRONT_L - 0.22, FRONT_L - 0.1, py - 0.06, py + 0.06, 0, 1.5, M['bconc'])
box('lot_hedge', FRONT_L - 3.2, FRONT_L - 0.5, Y0, -118.0, 0.0, 3.0, M['leaf'])
# ต้นไม้ใหญ่ (โมเดล glb = props ไม่อบ lightmap) 3 แถว เรือนยอดชนกัน
random.seed(8150)
LOT_TREES = []
for row, (xa, xb, step, hh) in enumerate(((1.0, 2.6, 4.0, (5.5, 8)), (1.5, 4.0, 5.0, (9, 13)), (5.5, 9.0, 6.0, (11, 15)), (10.0, 15.0, 7.0, (12, 16)))):
    y = Y0 + random.uniform(0, step)
    while y < -120:
        LOT_TREES.append((FRONT_L - random.uniform(xa, xb), y, random.uniform(*hh)))
        y += step * random.uniform(0.8, 1.15)""")
rep("""for (tx, ty) in LOT_TREES:
    import_glb('env_tree44.glb', (tx, ty, 0.08), random.uniform(0, 6.28), target_h=random.uniform(8, 12))""",
"""for (tx, ty, th) in LOT_TREES:
    import_glb('env_tree44.glb', (tx, ty, 0.08), random.uniform(0, 6.28), target_h=th)""")
rep("""for zz in (0.5, 1.0, 1.5):
    box('lot_wire', FRONT_L - 0.2, FRONT_L - 0.17, Y0, -116.0, zz, zz + 0.02, M['steel'])""",
"""for zz in (0.4, 0.9, 1.4):
    box('lot_wire', FRONT_L - 0.18, FRONT_L - 0.16, Y0, -116.0, zz, zz + 0.02, M['steel'])""")

# ---- 6) หัวมุม TYREPLUS: แนวคันหินโค้งตาม sv_tyreplus + เส้นขาวฝั่งถนน + ลานปูนสว่าง ----
rep("box('tp_apron', FRONT_R, 46.0, -10.0, 26.0, 0.0, 0.06, M['asphalt'])",
    "box('tp_apron', FRONT_R, 46.0, -10.0, 26.0, 0.0, 0.06, M['yard'])   # v8: ลานปูนสว่าง (ของจริงเป็นคอนกรีต ไม่ใช่ยางมะตอย)")
a = s.index("_cc = [(30.5 + 0.2 * k"); b = s.index("swept_curb(_cc)\n") + len("swept_curb(_cc)\n")
s = s[:a] + '''# v8: แนวคันหินฉายย้อนจาก sv_tyreplus — เริ่มใกล้กล้องซ้ายล่าง วิ่งผ่านหน้ากล้อง แล้วโค้งออกไปทาง +X เข้าหาร้าน (ภาพ ~68%)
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
    _wl.append((p[0] + nx * 0.55, p[1] + ny * 0.55))
bm = bmesh.new(); prev = None
for i, p in enumerate(_wl):
    q = _wl[min(i + 1, len(_wl) - 1)]; r_ = _wl[max(i - 1, 0)]
    tx, ty = q[0] - r_[0], q[1] - r_[1]; ln = math.hypot(tx, ty) or 1.0
    nx, ny = -ty / ln * 0.075, tx / ln * 0.075
    ring = [bm.verts.new((p[0] - nx, p[1] - ny, 0.075)), bm.verts.new((p[0] + nx, p[1] + ny, 0.075))]
    if prev: bm.faces.new((prev[0], prev[1], ring[1], ring[0]))
    prev = ring
obj_from_bm('curb_whiteline', bm, M['white'])
''' + s[b:]

# ---- 7) ส่วนต่อปลายถนน: ลดจำนวน chunk/พื้นที่อบ (ตึก+ต้นไม้เป็นแถบยาวชิ้นเดียว, เสาเฉพาะ 165 ม. แรก, พื้นรอบนอกไม่ปนกับ chunk ช่วงแยก) ----
a = s.index("        for py in range(int(a) + 15, int(b), 30):"); b = s.index("# ลบต้นแบบที่ไม่ได้อยู่ในฉาก")
s = s[:a] + '''        # v8: เสาเฉพาะ 165 ม. แรกจากปลายฉาก (ไกลกว่านั้นเล็กกว่า ~5 px) — ลด chunk เล็กๆ ที่ต้องอบแยก
        near = b if a < 0 else a
        for k in range(6):
            py = near - 15 - 30 * k if a < 0 else near + 15 + 30 * k
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.1, depth=DECK_Z - 1.2, location=(PIER_X, py, (DECK_Z - 1.2) / 2))
            bpy.context.object.name = 'ext_pier'; bpy.context.object.data.materials.append(M['pierc'])
            box('ext_cap', CAP_X0, CAP_X1, py - 1.0, py + 1.0, DECK_Z - 1.3, DECK_Z, M['pierc'])
        # v8: ตึกเตี้ย/ต้นไม้สองข้าง = แถบยาวต่อเนื่องชิ้นเดียวต่อข้าง (v7 เป็นกล่องทีละหลัง ทำให้เกิด chunk ใหม่ ~40 ชิ้น)
        for side, fx in ((-1, FRONT_L), (1, FRONT_R)):
            x0, x1 = (fx - 12, fx - 1) if side < 0 else (fx + 1, fx + 12)
            box('ext_bldg', x0, x1, a, b, 0, 6.5, FAC[1 if side < 0 else 2])
            box('ext_trees', fx + side * 13, fx + side * 30, a, b, 0, 10.5, M['leaf'])
    # v8: พื้นรอบนอกเป็นแผ่น n-gon แผ่นเดียวต่อปลาย จุดยอดเรียงให้จุดศูนย์กลางตกในก้อนเดียวกับส่วนต่อปลายถนน
    #     (v7: แผ่นพื้นข้างฉาก 600 ม. ถูกตัดเข้าไปปนใน chunk ช่วงแยกฝั่ง L/R ทำให้ lightmap ตึกข้างทางละเอียดลดลงมาก = ผนังเลอะ/ลายมัวร์ G-08)
    GND = flat('ground_far', (0.22, 0.24, 0.16, 1), 0.95)
    for (yn, yf) in ((Y0 - 30.0 - 10.0, Y0 - EXT - 500.0), (Y1 + 10.0 + 10.0, Y1 + EXT + 500.0)):
        bm = bmesh.new(); n_ = 10
        near_v = [bm.verts.new((-600 + 1200 * k / (n_ - 1), yn, -0.05)) for k in range(n_)]
        far_v = [bm.verts.new((600, yf, -0.05)), bm.verts.new((-600, yf, -0.05))]
        f = bm.faces.new(near_v + far_v) if yf > yn else bm.faces.new((near_v + far_v)[::-1])
        obj_from_bm('ext_ground', bm, GND)

''' + s[b:]

# ---- 8) G-20 ตึกกล่องดำทึบช่วงเริ่ม (คอนโดหลังที่ดิน: หน้าต่างกระจกเข้มเต็มผนัง) -> ผนังขาว หน้าต่างเป็นแถบเว้นช่อง ----
rep("    box('condo_win', condo_x + 14, condo_x + 14.05, -214, -186, z, z + 1.7, M['glass'])",
    "    box('condo_win', condo_x + 14, condo_x + 14.05, -213, -187, z + 0.3, z + 1.5, M['glass'])")
rep("    box('condo_winN', condo_x - 13, condo_x + 13, -185, -184.95, z, z + 1.7, M['glass'])",
    "    box('condo_winN', condo_x - 12, condo_x + 12, -185, -184.95, z + 0.3, z + 1.5, M['glass'])")

s = s.replace("print('DONE', times)", "print('FILLS', len(FILLS) if 'FILLS' in globals() else 0)\nprint('DONE', times)")
open(D + 'build_junction_v8.py', 'w', encoding='utf-8').write(s)
print('ok', len(s))
