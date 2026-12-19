# สร้าง build_junction_v11.py จาก v10 (ไม่แก้ v10) — แก้แบบแทนข้อความ ทุกจุดต้องเจอ 1 ครั้งพอดี ไม่งั้นหยุด
import sys
SRC = '/mnt/user-data/outputs/pim3d_render/build_junction_v10.py'
DST = '/mnt/user-data/outputs/pim3d_render/build_junction_v11.py'
BLOCK = open('/home/claude/pim-3d/qa/dev02/r6/v11_block.py', encoding='utf-8').read()
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'pattern count {n} != {count}: {old[:80]!r}')
    s = s.replace(old, new)

HEAD = """# v11 (dev02 r6, 5 ธ.ค. 2026): ฉากทั้งช่วง Y -420..420 ตามสถานที่จริง — OpenStreetMap (แนว/จำนวนเลนถนน ปากซอย ทางยกระดับ รถไฟฟ้าสายสีชมพู)
#     + Overture Maps (รูปทรงอาคาร 1,299 หลัง ความสูงตามประเภท/ขนาด) + หน้าตึก procedural ; ของรอบยูเทิร์น (รัศมี ~60 ม.) ที่เทียบ Street View แล้วคงเดิม
#     ข้อมูล: osm_v11.json (qa/dev02/r6/prep_osm.py) ; ค่าแปลงพิกัดโลก<->เกม: qa/reports/dev02_r6.md ; ห้ามใช้ภาพจริงเป็นผิว (ไม่มี)
"""
s = HEAD + s

# ---- ช่วงฉาก ----
rep("Y0, Y1 = -210.0, 150.0", "Y0, Y1 = -420.0, 420.0               # v11: ตาม OSM (v10: -210..150)\nLOT_Y0 = -210.0                     # v11: ที่ดินล้อมรั้ว/พุ่มไม้ (sv_150) คงช่วงเดิม")

# ---- early block: โหลด OSM + ปากซอย (ใช้ตัดทางเท้า) ----
EARLY = """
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
"""
rep("STOP_R = 34.0                      # เส้นหยุดฝั่งตรงข้าม\n", "STOP_R = 34.0                      # เส้นหยุดฝั่งตรงข้าม\n" + EARLY)
rep("for (a, b) in [(Y0, SOI_L[0]), (SOI_L[1], DRIVE_L[0]), (DRIVE_L[1], Y1)]:",
    "for (a, b) in cut_mouths([(Y0, SOI_L[0]), (SOI_L[1], DRIVE_L[0]), (DRIVE_L[1], Y1)], 'L'):")
rep("for (a, b) in [(Y0, SOI_R[0]), (SOI_R[1], Y1)]:", "for (a, b) in cut_mouths([(Y0, SOI_R[0]), (SOI_R[1], Y1)], 'R'):")

# ---- ฝั่งเราหลังยูเทิร์น: OSM 2 เลน (970646416) -> เกาะกลางเรียวออกที่ Y 55..75 (กลับด้านของช่วง NARROW_Y) ----
WIDEN = """
# v11: OSM ฝั่งเราเลยช่องกลับรถเหลือ 2 เลน (way 970646416, เลนขวาสุดคือเลนเข้าช่องกลับรถ turn:lanes through|through|right)
#      -> เกาะกลางขยายจาก MED_L เป็น NAR_X ช่วง Y 55..75 (นอกเส้นทางผู้เล่น/รถ A B C ทั้งหมด ซึ่งเลี้ยวที่ Y 12-31)
WIDEN_Y = (55.0, 75.0)
for (_a, _b) in ung(WIDEN_Y[1], Y1):
    box('median_wide_n', NAR_X + 0.25, MED_L + 0.3, _a, _b, 0.0, 0.25, M['bconc'])
    striped_curb(NAR_X, NAR_X + 0.25, _a, _b, 0.25, M['black'], M['white'])
for k in range(8):
    t0 = WIDEN_Y[1] - (k + 1) * 2.5; xk = NAR_X + (MED_L - NAR_X) * (k + 1) / 8
    box('median_taper_n', xk, MED_L + 0.3, t0, t0 + 2.5, 0.0, 0.25, M['bconc'])
    striped_curb(xk - 0.25, xk, t0, t0 + 2.5, 0.25, M['black'], M['white'])
"""
rep("# พุ่มไม้ในกระถาง\ndef shrub(", WIDEN + "\n# พุ่มไม้ในกระถาง\ndef shrub(")
rep("    dash_line(x, NARROW_Y[1] if x < 5 else Y0, UTURN[0], 400, 0, 0.12, 'y'); dash_line(x, UTURN[1], Y1, 400, 0, 0.12, 'y')",
    "    [dash_line(x, _a, _b, 400, 0, 0.12, 'y') for (_a, _b) in ung(NARROW_Y[1] if x < 5 else Y0, UTURN[0]) + ung(UTURN[1], WIDEN_Y[0] if x < 5 else Y1)]\n"
    "[dash_line(NAR_X - 0.35, _a, _b, 400, 0, 0.14, 'y') for (_a, _b) in ung(WIDEN_Y[1], Y1)]   # v11: ขอบเกาะหลังขยาย\n"
    "dash_line((ROAD_L + NAR_X) / 2, WIDEN_Y[1] - 8, Y1, 3, 6)                    # v11: เส้นแบ่ง 2 เลน\n"
    "for x in (-4.1, -0.7): dash_line(x, UTURN[1] + 2, WIDEN_Y[0] + 4, 3, 6)")


# ---- ช่องกลับรถเพิ่มตาม OSM primary_link (158521634 ที่ Y -107..-97 ใต้สะพาน, 32014900 ที่ Y 116..138) ----
rep("def cut_mouths(ranges, side):", """MED_GAPS = [(-107.5, -99.5), (117.0, 137.0)] if OPT.get('uturn2', '1') == '1' else []   # v11: ช่องเปิดเกาะกลาง (ตอม่อ Y -98 อยู่นอกช่อง)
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
def cut_mouths(ranges, side):""")
rep("""box('median_wide', NAR_X + 0.25, MED_L + 0.3, Y0, NARROW_Y[0], 0.0, 0.25, M['bconc'])
striped_curb(NAR_X, NAR_X + 0.25, Y0, NARROW_Y[0], 0.25, M['black'], M['white'])
for k in range(8):
    t0 = NARROW_Y[0] + k * 2.5; xk = NAR_X + (MED_L - NAR_X) * (k + 1) / 8
""", """for (_a, _b) in ung(Y0, NARROW_Y[0]):
    box('median_wide', NAR_X + 0.25, MED_L + 0.3, _a, _b, 0.0, 0.25, M['bconc'])
    striped_curb(NAR_X, NAR_X + 0.25, _a, _b, 0.25, M['black'], M['white'])
for k in range(8):
    t0 = NARROW_Y[0] + k * 2.5; xk = NAR_X + (MED_L - NAR_X) * (k + 1) / 8
    if ung(t0, t0 + 2.5) != [(t0, t0 + 2.5)]: continue   # v11: ตกในช่องกลับรถ
""")
rep("""for (a, b) in [(Y0, UTURN[0]), (UTURN[1], Y1)]:
    a2 = a + NOSE_R""", """for (a, b) in ung(Y0, UTURN[0]) + ung(UTURN[1], Y1):   # v11: เว้นช่องกลับรถเพิ่ม (MED_GAPS)
    a2 = a + NOSE_R""")
rep("""    else:               # เกาะฝั่งป้อม (+Y)
        ym = a + NOSE_LEN""", """    elif a != UTURN[1]:  # v11: ช่วงที่ไม่ติดช่องกลับรถหลัก = ขอบสูงปกติ
        striped_curb(MED_L, MED_L + 0.25, a2, b2, 0.25, M['black'], M['white'])
    else:               # เกาะฝั่งป้อม (+Y)
        ym = a + NOSE_LEN""")
rep("dash_line(NAR_X - 0.35, Y0, NARROW_Y[0], 400, 0, 0.14, 'y')", "[dash_line(NAR_X - 0.35, _a, _b, 400, 0, 0.14, 'y') for (_a, _b) in ung(Y0, NARROW_Y[0])]")

# ---- ทางยกระดับ: ตามช่วง bridge=viaduct ของ OSM (way 32024869/32024878) + ทางลาดลงพื้น 90 ม. ----
rep("DECK_X0, DECK_X1, DECK_Z = 2.5, 22.0, 8.2\n",
    "DECK_X0, DECK_X1, DECK_Z = 2.5, 22.0, 8.2\nVY0, VY1 = -261.0, 298.0             # v11: ปลายช่วงสะพาน (OSM bridge=viaduct) ; ต่อทางลาดลง 90 ม. (ค่าประมาณ)\nRAMP = 90.0\n")
rep("Y0, Y1, DECK_Z + 0.9, DECK_Z + 1.25, M['deckc']", "VY0, VY1, DECK_Z + 0.9, DECK_Z + 1.25, M['deckc']")
rep("gx - 0.35, gx + 0.35, Y0, Y1,", "gx - 0.35, gx + 0.35, VY0, VY1,")
rep("gx - 0.55, gx + 0.55, Y0, Y1,", "gx - 0.55, gx + 0.55, VY0 + 0.03, VY1 - 0.03,")   # 6b: ปลายสะพานเปิดโล่ง -> ปลายครีบล่างคานถอย 3 ซม. ไม่ซ้อนหน้าปลายคาน
rep("box('parapet', x0, x1, Y0, Y1,", "box('parapet', x0, x1, VY0, VY1,")
rep("box('parapet_lip', x0 - 0.1, x1 + 0.1, Y0, Y1,", "box('parapet_lip', x0 - 0.1, x1 + 0.1, VY0 + 0.03, VY1 - 0.03,")
RAMPS = """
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
"""
rep("join(deck_parts, 'expressway')\n", "join(deck_parts, 'expressway')\n" + RAMPS)
rep("         (34, 'sv_uturn+sv_forward'), (52, 'grid'), (82, 'sv_forward'), (112, 'sv_forward'), (142, 'grid')]",
    "         (34, 'sv_uturn+sv_forward'), (52, 'grid'), (82, 'sv_forward'), (112, 'sv_forward'), (142, 'grid')]\n"
    "PIERS = [(-248, 'grid11'), (-218, 'grid11')] + PIERS + [(172, 'grid11'), (202, 'grid11'), (232, 'grid11'), (262, 'grid11'), (290, 'grid11')]   # v11: ช่วงสะพานยาวขึ้น ระยะ 30 ม. (ไม่ได้ยืนยัน)")
rep("DECK_FILL = [(Y0 - 300, -100, 2.6), (-100, -50, 3.0), (-50, -35, 2.3), (-35, -20, 1.6), (-20, 50, 0.7), (50, 70, 1.2), (70, Y1 + 300, 1.8)]",
    "DECK_FILL = [(VY0, -100, 2.6), (-100, -50, 3.0), (-50, -35, 2.3), (-35, -20, 1.6), (-20, 50, 0.7), (50, 70, 1.2), (70, VY1, 1.8)]   # v11: เฉพาะใต้สะพานจริง")

# ---- เสาไฟฟ้าต่อออก (RNG แยก ไม่กระทบลำดับสุ่มเดิม) ----
EXTPOLE = """
# v11: เสาไฟฟ้า/สายไฟต่อไปตลอดช่วงใหม่ (Y -412..-204 และ 152..412) ใช้ RNG แยก — ลำดับสุ่มของของเดิมไม่เปลี่ยน
_rp11 = random.Random(1111)
def _cpole11(x, y, h=9.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.17, depth=h, location=(x, y, h / 2)); bpy.context.object.data.materials.append(M['conc'])
    for z in (h - 0.4, h - 1.4): box('xarm', x - 0.9, x + 0.9, y - 0.06, y + 0.06, z - 0.06, z + 0.06, M['conc'])
    return [(x - 0.8, y, h - 0.35), (x + 0.8, y, h - 0.35), (x - 0.7, y, h - 1.35), (x + 0.7, y, h - 1.35)]
for side_x in (ROAD_L - 0.7, ROAD_R + 0.7):
    for rng in ((-412, -204), (160, 413)):   # 6b: เดิมซ้ำเสาเดิมที่ Y -204
        prev = None
        for py in range(rng[0], rng[1], 26):
            if any(sd == ('L' if side_x < 0 else 'R') and a - 1 < py < b + 1 for sd, a, b in MOUTHS): prev = None; continue
            pts = _cpole11(side_x, py + _rp11.uniform(-1, 1))
            if prev:
                for a_, b_ in zip(prev, pts): wire(a_, b_, _rp11.uniform(0.35, 0.8))
            prev = pts
"""
rep("# v9: ปลอกขาวดำโคนเสา + ป้ายทางม้าลาย", EXTPOLE + "\n# v9: ปลอกขาวดำโคนเสา + ป้ายทางม้าลาย")

# ---- ตึกสมมติของ v6/v7 นอกพื้นที่ Street View: แทนด้วย Overture ----
rep("""shophouse_row(FRONT_L - 5.0, 44.0, Y1, +1, floors=(1, 2))""", """pass  # v11: แถวตึกสมมติ -> อาคารจาก Overture (shophouse_row(FRONT_L - 5.0, 44.0, Y1, +1, floors=(1, 2)))""")
rep("""shophouse_row(FRONT_R + 6, Y0, -108, -1, floors=(1, 2))""", "pass  # v11 (เดิม shophouse_row ฝั่งขวา Y0..-108)")
rep("shophouse_row(FRONT_R, -30, -20, -1)\n", "# v11: shophouse_row(FRONT_R, -30, -20, -1) -> Overture\n")
rep("shophouse_row(FRONT_R + 22, SOI_R[1] + 12, 70, -1, floors=(1, 2))\n", "# v11: shophouse_row(FRONT_R + 22, ...) -> Overture (จำกัดสูง 6.6 ม. ในรัศมี 60 ม. ตาม Street View)\n")
rep("shophouse_row(FRONT_R, 70, Y1, -1)\n", "# v11: shophouse_row(FRONT_R, 70, Y1, -1) -> Overture\n")
for ln in ("box('lot_grass', FRONT_L - 40, FRONT_L, Y0, -116.0, 0.0, 0.08, grass)",
           "for py in [Y0 + 3.0 * k for k in range(int((-116 - Y0) / 3.0) + 1)]:",
           "_hy = Y0 + 1.0\n", "    y = Y0 + random.uniform(0, step)",
           "    box('lot_wire', FRONT_L - 0.18, FRONT_L - 0.16, Y0, -116.0, zz, zz + 0.02, M['steel'])"):
    rep(ln, ln.replace('Y0', 'LOT_Y0'))
rep("""box('condo', condo_x - 14, condo_x + 14, -215, -185, 0, 78, M['whitepl'])
for z in range(4, 76, 3):""", """# v11: คอนโด 78 ม. สมมติ -> The Key แจ้งวัฒนะ อาคาร A/B ตามรูปทรง OSM (Overture class=apartments)
for z in ():""")
rep("for i in range(14):\n    side = random.choice((-1, 1))", "for i in range(0):   # v11: อาคารสุ่มด้านหลัง -> Overture\n    side = random.choice((-1, 1))")

# ---- ต้นไม้ glb ห้ามตกในตัวอาคาร Overture ----
rep("def import_glb(fname, loc, rotz=0.0, target_h=None, target_len=None, hide_pat=None):\n    path = os.path.join(ENV, fname)",
    "def import_glb(fname, loc, rotz=0.0, target_h=None, target_len=None, hide_pat=None):\n    if fname == 'env_tree44.glb' and in_bld(loc[0], loc[1]):   # v11\n        return None\n    path = os.path.join(ENV, fname)")

# ---- บล็อกหลัก v11 (อาคาร/ซอย/รถไฟฟ้า) ก่อนส่วนต้นไม้ ----
rep("# ---------------- ต้นไม้ / ของประกอบ (โมเดล CC BY) ----------------", BLOCK + "\n# ---------------- ต้นไม้ / ของประกอบ (โมเดล CC BY) ----------------")

# ---- ส่วนต่อปลายถนน: สั้นลง, ไม่มีสะพาน (สะพานจบในฉากแล้ว) ----
rep("EXT = float(OPT.get('ext', 300))", "EXT = float(OPT.get('ext', 200))   # v11: ฉากหลักยาว 840 ม. แล้ว\nEXT_DECK = False                   # v11: สะพานจบในฉาก (VY0/VY1)")
rep("        box('ext_deck',", "        if EXT_DECK: box('ext_deck',")
rep("        box('ext_parapet',", "        if EXT_DECK: box('ext_parapet',")
rep("        box('ext_parapet2',", "        if EXT_DECK: box('ext_parapet2',")
rep("        for k in range(6):\n            py = near", "        for k in (range(6) if EXT_DECK else ()):\n            py = near")

# ---- export: แบ่ง chunk ตึกไกล (เกิน 60 ม. จากทางเท้า) เป็นก้อนใหญ่ความละเอียดต่ำ ----
rep("print('INVERTED_BOX fixed'", "EXPORT_FAR_X = 60.0     # v11: export_game.py แบ่งแถบ LL/RR (ไกลกว่า 60 ม. จากขอบถนน) ทุก 120 ม. ที่ความละเอียด tex/2\nEXPORT_TILE_FAR = 120.0\nprint('INVERTED_BOX fixed'")

# ---- กล้องตรวจ v11 ----
rep("    'air150': ((-3.0, -150.0, 25.0), (-3.0, -60.0, 8.0)),\n}",
    "    'air150': ((-3.0, -150.0, 25.0), (-3.0, -60.0, 8.0)),\n"
    + "".join(f"    'ride_{-y:03d}': ((-1.6, {y}.0, 1.45), (-1.4, {y + 60}.0, 1.6)),\n" for y in range(-172, 0, 20))
    + "}")

# ======== รอบ 6b: แก้ Z-fighting (tester03_zfight_r1 ZF-1..ZF-6 + ส่วนใหม่ v11) ========
# ZF-1: os_interior หน้าเดียวกับ os_body (d 0) -> หน้ามืดยื่น 2 ซม. ประตูม้วนยื่น 4 ซม. (ห่างกันชั้นละ 2 ซม.)
rep("bx('os_shutter', fx, face, -0.25, 0.005, a + 0.3, b - 0.05, 0.0, gh - 0.3, V6['shutter'])",
    "bx('os_shutter', fx, face, -0.25, 0.02, a + 0.3, b - 0.05, 0.0, gh - 0.3, V6['shutter'])   # 6b ZF-1: 5 มม. -> 2 ซม.")
rep("bx('os_interior', fx, face, -0.5, 0.0, a + 0.3, b - 0.05, 0.0, gh - 0.3, V6['interior'])",
    "bx('os_interior', fx, face, -0.5, 0.02, a + 0.3, b - 0.05, 0.0, gh - 0.3, V6['interior'])   # 6b ZF-1: หน้าเดิมทับ os_body (0 มม.)")
rep("bx('os_shutter', fx, face, -0.25, 0.01, a + 0.3, b - 0.05, lo, gh - 0.3, V6['shutter'])",
    "bx('os_shutter', fx, face, -0.25, 0.04, a + 0.3, b - 0.05, lo, gh - 0.3, V6['shutter'])    # 6b ZF-1")
# ZF-2: ขอบขาวดำ MED_L ฝังใต้ median_wide/taper -> ไม่สร้างช่วงที่เกาะกว้างคลุม (Y < NARROW_Y[1] และ Y > WIDEN_Y[0]) ; median_wide/taper จบที่ MED_L+0.25 (ไม่ทับ median 4.75-4.80)
rep("def cut_mouths(ranges, side):", """WIDEN_Y = (55.0, 75.0)
def curb_medl(a, b, h):
    a = max(a, NARROW_Y[1]); b = min(b, WIDEN_Y[0])     # 6b ZF-2: เฉพาะช่วงที่ขอบ MED_L เป็นขอบเกาะจริง
    if b - a > 0.05: striped_curb(MED_L, MED_L + 0.25, a, b, h, M['black'], M['white'])
def cut_mouths(ranges, side):""")
s_old = s
for old, new in (("striped_curb(MED_L, MED_L + 0.25, a2, ym, 0.25, M['black'], M['white'])", "curb_medl(a2, ym, 0.25)"),
                 ("striped_curb(MED_L, MED_L + 0.25, ym, b2, NOSE_H, M['black'], M['white'])", "curb_medl(ym, b2, NOSE_H)"),
                 ("striped_curb(MED_L, MED_L + 0.25, a2, b2, 0.25, M['black'], M['white'])", "curb_medl(a2, b2, 0.25)"),
                 ("striped_curb(MED_L, MED_L + 0.25, a2, ym, NOSE_H, M['black'], M['white'])", "curb_medl(a2, ym, NOSE_H)"),
                 ("striped_curb(MED_L, MED_L + 0.25, ym, b2, 0.25, M['black'], M['white'])", "curb_medl(ym, b2, 0.25)")):
    rep(old, new)
rep("    box('median_wide', NAR_X + 0.25, MED_L + 0.3, _a, _b, 0.0, 0.25, M['bconc'])", "    box('median_wide', NAR_X + 0.25, MED_L + 0.25, _a, _b, 0.0, 0.25, M['bconc'])   # 6b ZF-2: 4.8 -> 4.75")
rep("    box('median_taper', xk, MED_L + 0.3, t0, t0 + 2.5, 0.0, 0.25, M['bconc'])", "    box('median_taper', xk, MED_L + 0.25, t0, t0 + 2.5, 0.0, 0.25, M['bconc'])")
rep("    box('median_wide_n', NAR_X + 0.25, MED_L + 0.3, _a, _b, 0.0, 0.25, M['bconc'])", "    box('median_wide_n', NAR_X + 0.25, MED_L + 0.25, _a, _b, 0.0, 0.25, M['bconc'])")
rep("    box('median_taper_n', xk, MED_L + 0.3, t0, t0 + 2.5, 0.0, 0.25, M['bconc'])", "    box('median_taper_n', xk, MED_L + 0.25, t0, t0 + 2.5, 0.0, 0.25, M['bconc'])")
rep("WIDEN_Y = (55.0, 75.0)\nbox(", "box(") if s.count("WIDEN_Y = (55.0, 75.0)\nbox(") else None
# ZF-3: คันหินโค้งเริ่มที่ yc (= ปลายคันหินตรง b2) ไม่ย้อนทับ 0.3 ม. ; nose_top ต่ำกว่าผิวเกาะ 1.5 ซม. (ไม่ทับ median/หน้าบนคันหิน)
rep("        pts = [(xl, yc - 0.3, 0.0)] + _arc(xl + R - w / 2, yc, R - w / 2, math.pi, math.pi / 2) + _arc(xr - R + w / 2, yc, R - w / 2, math.pi / 2, 0) + [(xr, yc - 0.3, 0.0)]",
    "        pts = _arc(xl + R - w / 2, yc, R - w / 2, math.pi, math.pi / 2) + _arc(xr - R + w / 2, yc, R - w / 2, math.pi / 2, 0)[1:]   # 6b ZF-3")
rep("        pts = [(xl, yc + 0.3, 0.0)] + _arc(xl + R - w / 2, yc, R - w / 2, math.pi, 1.5 * math.pi) + _arc(xr - R + w / 2, yc, R - w / 2, 1.5 * math.pi, 2 * math.pi) + [(xr, yc + 0.3, 0.0)]",
    "        pts = _arc(xl + R - w / 2, yc, R - w / 2, math.pi, 1.5 * math.pi) + _arc(xr - R + w / 2, yc, R - w / 2, 1.5 * math.pi, 2 * math.pi)[1:]   # 6b ZF-3")
rep("    vs = [bm.verts.new((p[0], p[1], 0.25)) for p in pts]\n    f = bm.faces.new(vs if sgn < 0 else vs[::-1])\n    obj_from_bm('nose_top'",
    "    vs = [bm.verts.new((p[0], p[1], 0.235)) for p in pts]   # 6b ZF-3: 0.25 -> 0.235\n    f = bm.faces.new(vs if sgn < 0 else vs[::-1])\n    obj_from_bm('nose_top'")
# ZF-4: cafe_fin สร้างซ้ำในลูปชั้น -> ย้ายออกนอกลูป ; slab ยื่น 0.49 (ครีบ 0.5)
rep("""        for j in range(nb + 1):
            yy = y0 + j * bw
            bx('cafe_fin', bfx, face, 0.0, 0.5, yy - 0.12, yy + 0.12, gh - 0.1, h, V6['mint'])""",
    """    for j in range(nb + 1):   # 6b ZF-4: เดิมอยู่ในลูป for f (สร้างซ้ำ 2 ชิ้น)
        yy = y0 + j * bw
        bx('cafe_fin', bfx, face, 0.0, 0.5, yy - 0.12, yy + 0.12, gh - 0.1, h, V6['mint'])""")
rep("bx('cafe_slab', bfx, face, 0.0, 0.5, y0, y1, z - 0.1, z + 0.12, V6['mint'])", "bx('cafe_slab', bfx, face, 0.0, 0.49, y0, y1, z - 0.1, z + 0.12, V6['mint'])   # 6b ZF-4")
# ZF-5: แผงเมทัลชีทฟ้า (shed_rear_blue) หน้าเดียวกับผนัง shed_rear_bldg X -56.1 -> ยื่นออก 2 ซม.
rep("box('shed_rear_blue', sx0 - 6.05, sx0 - 6.0, y0 + 3, y0 + 20, 0.3, 4.2, V6_BLUE_SHEET)", "box('shed_rear_blue', sx0 - 6.0, sx0 - 5.98, y0 + 3, y0 + 20, 0.3, 4.2, V6_BLUE_SHEET)   # 6b ZF-5")
# ZF-6: bs_pier ด้าน -Y ระนาบเดียวกับ bs_upper -> เสายื่น 1 ซม.
rep("bx('bs_pier', fx, face, -0.35, 0.05, a, a + 0.3, 0.0, h + 0.8, mat)", "bx('bs_pier', fx, face, -0.34, 0.05, a - 0.01, a + 0.3, 0.0, h + 0.8, mat)   # 6b ZF-6")

# ---- 6b: คู่ผิวซ้อนอื่นที่ coplanar.py พบ (ไม่อยู่ในรายงาน tester03) ----
rep("bx('bs_parapet', fx, face, -BS_DEPTH, 0.05, a - 0.02, b + 0.02, h, h + 0.8, mat)", "bx('bs_parapet', fx, face, -BS_DEPTH, 0.05, a, b, h, h + 0.8, mat)   # 6b: เดิมเกยกัน 4 ซม. หน้าระนาบเดียวกัน")
rep("bx('bs_interior', fx, face, -0.6, -0.34, a + 0.3, b, 0.0, gh, V6['interior'])", "bx('bs_interior', fx, face, -0.6, -0.34, a + 0.3, b - 0.01, 0.0, gh, V6['interior'])   # 6b")
rep("bx('bs_balc', fx, face, 0.0, 0.85, a + 0.05, b - 0.05, z - 0.05, z + 0.1, mat)", "bx('bs_balc', fx, face, 0.0, 0.85, a + 0.05, b - 0.05, z - 0.05, z + 0.11, mat)   # 6b: บนพื้นระเบียง != บนคิ้ว")
rep("bx('os_parapet', fx, face, -14.0, 0.05, a - 0.02, b + 0.02, h, h + 0.7, mat)", "bx('os_parapet', fx, face, -14.0, 0.05, a, b, h, h + 0.7, mat)   # 6b")
rep("bx('os_pier', fx, face, 0.0, 0.08, a, a + 0.25, 0.0, h + 0.7, mat)", "bx('os_pier', fx, face, 0.0, 0.08, a - 0.01, a + 0.25, 0.0, h + 0.7, mat)   # 6b: ด้าน -Y ไม่ทับคิ้ว/กำแพงดาดฟ้า")
rep("bx('os_balc', fx, face, 0.0, 0.7, a + 0.05, b - 0.05, z - 0.05, z + 0.08, mat)", "bx('os_balc', fx, face, 0.0, 0.7, a + 0.05, b - 0.05, z - 0.05, z + 0.09, mat)   # 6b")
rep("bx('os_shutter', fx, face, -0.25, 0.04, a + 0.3, b - 0.05, lo, gh - 0.3, V6['shutter'])", "bx('os_shutter', fx, face, -0.25, 0.04, a + 0.31, b - 0.06, lo, gh - 0.3, V6['shutter'])")
rep("box('gh_yard', min(fx, bfx), max(fx, bfx), y0, y1, 0.0, 0.1, M['yard'])", "box('gh_yard', min(fx - 0.01 * face, bfx), max(fx - 0.01 * face, bfx), y0, y1, 0.0, 0.1, M['yard'])   # 6b: ไม่ทับหน้ากำแพงรั้ว")
rep("box('wh_yard', min(fx, bfx), max(fx, bfx), y0, y1, 0.0, 0.08, M['yard'])", "box('wh_yard', min(fx - 0.01 * face, bfx), max(fx - 0.01 * face, bfx), y0, y1, 0.0, 0.08, M['yard'])   # 6b")
rep("y_a, y_b = (yb - 12, yb) if side < 0 else (yb, yb + 6)", "y_a, y_b = (yb - 12, yb - 0.02) if side < 0 else (yb, yb + 6)   # 6b: ไม่ทับผนังข้าง os_body ที่ Y -35.5")
rep("box('bay_back', x0, x1, y0, y0 + 0.2, 0.0, ez,", "box('bay_back', x0 + 0.2, x1, y0, y0 + 0.2, 0.0, ez,")
rep("bx('ob_col', fx, face, 0.0, 0.6, gy - 0.2, gy + 0.2, z, z + fh, mat)", "bx('ob_col', fx, face, 0.0, 0.58, gy - 0.2, gy + 0.2, z, z + fh, mat)   # 6b: หน้าเสา != หน้าพื้นยื่น")
rep("box('tp_side', fx, fx + D, y0, y0 + 0.3, 0, 3.3, M['whitepl'])", "box('tp_side', fx, fx + D, y0, y0 + 0.3, 0.17, 3.15, M['whitepl'])   # 6b")
rep("box('tp_side2', fx, fx + D, y1 - 0.3, y1, 0, 3.3, M['whitepl'])", "box('tp_side2', fx, fx + D, y1 - 0.3, y1, 0.17, 3.15, M['whitepl'])")
rep("box('tp_ceiling', fx, fx + D, y0, y1, 3.15, 3.3,", "box('tp_ceiling', fx, fx + D - 0.05, y0 + 0.3, y1 - 0.3, 3.15, 3.29,")
rep("box('shed_beam', sx1 - 0.2, sx1 + 0.2,", "box('shed_beam', sx1 - 0.19, sx1 + 0.19,")
rep("box('shed_beam0', sx0 - 0.2, sx0 + 0.2,", "box('shed_beam0', sx0 - 0.19, sx0 + 0.19,")

rep("y_a, y_b = (yb - 12, yb - 0.02) if side < 0 else (yb, yb + 6)", "y_a, y_b = (yb - 12, yb - 0.05) if side < 0 else (yb, yb + 6)")
rep("bx('os_shutter', fx, face, -0.25, 0.04, a + 0.31, b - 0.06, lo, gh - 0.3, V6['shutter'])", "bx('os_shutter', fx, face, -0.25, 0.04, a + 0.31, b - 0.06, lo, gh - 0.31, V6['shutter'])")
rep("box('shed_beam', sx1 - 0.19, sx1 + 0.19, y0 + 0.8, y1 - 0.8,", "box('shed_beam', sx1 - 0.19, sx1 + 0.19, y0 + 0.81, y1 - 0.81,")
rep("box('shed_beam0', sx0 - 0.19, sx0 + 0.19, y0 + 0.8, y1 - 0.8,", "box('shed_beam0', sx0 - 0.19, sx0 + 0.19, y0 + 0.81, y1 - 0.81,")
rep("bx('bs_pier', fx, face, -0.34, 0.05, a - 0.01, a + 0.3, 0.0, h + 0.8, mat)", "bx('bs_pier', fx, face, -0.34, 0.06, a - 0.01, a + 0.3, 0.0, h + 0.8, mat)")

rep("box('parapet_lip', x0 - 0.1, x1 + 0.1, VY0 + 0.03, VY1 - 0.03, DECK_Z + 0.55, DECK_Z + 1.25,", "box('parapet_lip', x0 - 0.1, x1 + 0.1, VY0 + 0.03, VY1 - 0.03, DECK_Z + 0.55, DECK_Z + 1.24,")   # 6b: บนปีก != บนพื้นสะพาน


# ======== รอบ 6b (ต่อ): ฝั่งตรงข้ามจำนวนเลนตาม OSM (โอห์มตัดสิน 5 ธ.ค. 2026) ========
rep("ROAD_L, MED_L, MED_R, ROAD_R = -7.5, 4.5, 14.0, 26.0\n", """ROAD_L, MED_L, MED_R, ROAD_R = -7.5, 4.5, 14.0, 22.0   # 6b: ROAD_R 26 -> 22 (ฝั่งตรงข้าม 2 เลนตาม OSM)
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
    \"\"\"ขอบทางฝั่งตรงข้าม (X ของคันหิน) ที่ตำแหน่ง Y\"\"\"
    for (ya, xa), (yb, xb) in zip(_RR_PTS, _RR_PTS[1:]):
        if ya <= y <= yb: return xa + (xb - xa) * (y - ya) / (yb - ya)
    return ROAD_R
def rr_pts(a, b, dx=0.0):
    \"\"\"จุดบนเส้น road_r(y)+dx จาก y=a ถึง b (รวมจุดหักมุม)\"\"\"
    return [(road_r(y) + dx, y) for y in [a] + [p[0] for p in _RR_PTS if a < p[0] < b] + [b]]
def rr_split(a, b):
    \"\"\"แบ่งช่วง (a,b) ตามจุดหักมุมของขอบทาง -> [(u, v, คงที่?)]\"\"\"
    ys = [a] + [p[0] for p in _RR_PTS if a < p[0] < b] + [b]
    return [(u, v, abs(road_r(u) - road_r(v)) < 1e-6) for u, v in zip(ys, ys[1:])]
def opp_lanes(y):
    \"\"\"จำนวนเลนฝั่งตรงข้ามที่ Y (ช่วงไล่ขอบทางนับ 2)\"\"\"
    return 3 if OPP3_Y[0] <= y <= OPP3_Y[1] else 2
""")
# ผิวถนนหลัก: ขอบขวาตาม road_r
rep("plane('road', ROAD_L, ROAD_R, Y0, Y1, 0.0, M['asphalt'])\n", """_bm = bmesh.new()   # 6b: ขอบขวาตาม road_r (ช่วง 3 เลนกว้างออก)
_bm.faces.new([_bm.verts.new((ROAD_L, Y0, 0.0))] + [_bm.verts.new((x, y, 0.0)) for x, y in rr_pts(Y0, Y1)] + [_bm.verts.new((ROAD_L, Y1, 0.0))])
obj_from_bm('road', _bm, M['asphalt'])
""")
# ทางเท้า + คันหินฝั่งขวา: ช่วงตรง = กล่องเดิม, ช่วงไล่ = ปริซึมเอียง
rep("""for (a, b) in cut_mouths([(Y0, SOI_R[0]), (SOI_R[1], Y1)], 'R'):
    sidewalk(ROAD_R + 0.25, ROAD_R + SW, a, b)
    striped_curb(ROAD_R, ROAD_R + 0.25, a, b, 0.2, M['red'], M['white'])
""", """def _slant_prism(name, pts_in, x_out, z1, mat):
    \"\"\"ปริซึมจากเส้นเอียง pts_in (ขึ้นตาม Y) ถึง X = x_out สูง z1 : หน้าบน + หน้าด้านถนน (ไม่มีหน้าล่าง/หัวท้าย = ชนกล่องข้างเคียง)\"\"\"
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
    \"\"\"คันหินสลับสีตามขอบ road_r ช่วงเอียง (ผิวด้านถนนอยู่บน road_r)\"\"\"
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
""")
# เส้นแบ่งเลน + ขอบทางขาว
rep("""for x in (17.8, 21.9):
    dash_line(x, STOP_R + 0.5, STOP_R + 30, 30, 0)
    dash_line(x, STOP_R + 30, Y1, 3, 6)
""", """dash_line(17.8, STOP_R + 0.5, STOP_R + 30, 30, 0)     # 6b: ฝั่งตรงข้าม 2 เลน -> เส้นแบ่งเลนเส้นเดียว (เดิม 17.8 + 21.9)
dash_line(17.8, STOP_R + 30, Y1, 3, 6)
dash_line(17.8, Y0, -40.0, 3, 6)                     # 6b: ต่อเส้นแบ่งเลนนอกรัศมี 60 ม. ด้านใต้ (v10 ไม่มีเส้นช่วง Y < 34)
dash_line(21.9, OPP3_Y[0], OPP3_Y[1], 3, 6)          # 6b: ช่วง 3 เลนตาม OSM
""")
rep("dash_line(ROAD_R - 0.35, Y0, Y1, 400, 0, 0.16)\n", """for (_a, _b, _c) in rr_split(Y0, Y1):                # 6b: ขอบทางขาวตาม road_r (ช่วงไล่ = แถบเอียง)
    if _c: dash_line(road_r(_a) - 0.35, _a, _b, 400, 0, 0.16)
    else:
        _bm = bmesh.new(); _q = [(road_r(_a) - 0.43, _a), (road_r(_a) - 0.27, _a), (road_r(_b) - 0.27, _b), (road_r(_b) - 0.43, _b)]
        _bm.faces.new([_bm.verts.new((x, y, 0.006)) for x, y in _q]); marks_w.append(obj_from_bm('mark', _bm, None))
""")
# เสาไฟฟ้า/ต้นไม้/ตอม่อสายสีชมพู/สถานี ฝั่งขวาคงตำแหน่งเดิม (อิงขอบทาง 26 เดิม)
rep("for side_x in (ROAD_L - 0.7, ROAD_R + 0.7):\n", "for side_x in (ROAD_L - 0.7, ROAD_R3 + 0.7):   # 6b: เสาฝั่งขวาคงที่เดิม (26.7)\n", count=2)
rep("import_glb('env_tree44.glb', (ROAD_R + 2.2, ty, 0.16)", "import_glb('env_tree44.glb', (ROAD_R3 + 2.2, ty, 0.16)")
rep("FRONT_R = ROAD_R + SW\n", "FRONT_R = ROAD_R3 + SW   # 6b: แนวหน้าตึกขวาคงเดิม (30)\n")

# ======== รอบ 6b (ต่อ): ผิวซ้อนที่เหลือจาก coplanar.py ที่หันเข้าหาผู้เล่น/กล้อง (หน้าที่ฝังในผนังหรือหันหลังให้ถนนไม่แก้) ========
rep("    box('weeds', gx0, gx1, gy0, gy1, 0.0 if gy1 < -6.5 and gx1 > ROAD_L - 0.2 else 0.16, 0.2, GRASS_T)",
    "    box('weeds', gx0, gx1, gy0, gy1, 0.0 if gy1 < -6.5 and gx1 > ROAD_L - 0.2 else 0.16, 0.21, GRASS_T)   # 6b: บนหญ้า != บนคันหิน (0.2) ข้างเส้นหยุด")
rep("marks_w.append(plane('stop', ROAD_L + 0.3, MED_L - 0.3, -0.4, 0.0, 0.006, None))",
    "marks_w.append(plane('stop', ROAD_L + 0.45, MED_L - 0.33, -0.4, 0.0, 0.006, None))   # 6b: ไม่ทับเส้นขอบทางขาว/เส้นเหลือง")
rep("marks_w.append(plane('stop_r', MED_R + 0.3, ROAD_R - 0.3, STOP_R, STOP_R + 0.4, 0.006, None))",
    "marks_w.append(plane('stop_r', MED_R + 0.33, ROAD_R - 0.45, STOP_R, STOP_R + 0.4, 0.006, None))   # 6b")
rep("for (ya, x0, x1) in [(1.2, ROAD_L + 0.4, MED_L - 0.4), (STOP_R - 4.6, MED_R + 0.4, ROAD_R - 0.4)]:",
    "for (ya, x0, x1) in [(1.2, ROAD_L + 0.45, MED_L - 0.4), (STOP_R - 4.6, MED_R + 0.4, ROAD_R - 0.4)]:   # 6b: ม้าลายฝั่งเราเริ่มพ้นเส้นขอบทาง (เลื่อน 5 ซม.)")
rep("        bx('bs_shutter_box', fx, face, -0.36, -0.1, a + 0.3, b, gh - 0.55, gh - 0.05, V6['shutter'])",
    "        bx('bs_shutter_box', fx, face, -0.36, -0.1, a + 0.31, b - 0.01, gh - 0.55, gh - 0.05, V6['shutter'])   # 6b")
rep("            bx('bs_band', fx, face, -0.05, 0.22, a, b, z - 0.12, z + 0.1, mat)",
    "            bx('bs_band', fx, face, -0.05, 0.22, a - 0.02 if i == 0 else a, b, z - 0.12, z + 0.1, mat)   # 6b: คิ้วห้องแรกยื่นพ้นผนังข้าง (Y -26.5) 2 ซม.")
rep("            bx('os_balc_wall', fx, face, 0.62, 0.7, a + 0.05, b - 0.05, z + 0.08, z + 1.0, mat)",
    "            bx('os_balc_wall', fx, face, 0.62, 0.7, a + 0.06, b - 0.06, z + 0.09, z + 1.0, mat)   # 6b: ปลาย/ล่างผนังระเบียง != พื้นระเบียง")
rep("bx('os_pier', fx, face, 0.0, 0.08, a - 0.01, a + 0.25, 0.0, h + 0.7, mat)", "bx('os_pier', fx, face, 0.0, 0.08, a - 0.01, a + 0.25, 0.0, h + 0.72, mat)")
rep("    bx('cafe_roof', fx, face, -setb, 0.1, y0, y1, 3.72, 3.78, M['glass2'])",
    "    bx('cafe_roof', fx, face, -setb, 0.1, y0 + 0.01, y1 - 0.01, 3.72, 3.78, M['glass2'])   # 6b: ปลายหลังคา != ปลายพื้นยื่น/คิ้ว (Y -66)")
rep("    box('bay_floor', x0, x1, y0, y1, 0.0, 0.06, M['yard'])", "    box('bay_floor', x0, x1 - 0.01, y0 + 0.01, y1, 0.0, 0.06, M['yard'])   # 6b")
rep("        box('bay_purlin', xx - 0.04, xx + 0.04, y0, y1, ez - 0.14, ez, SHED_STEEL)", "        box('bay_purlin', xx - 0.04, xx + 0.04, y0 + 0.01, y1, ez - 0.14, ez, SHED_STEEL)   # 6b")

rep("    box('booth_base', cx - hx - 0.2, cx + hx + 0.2, cy - hy - 0.2, cy + hy + 0.2, 0.0, 0.3, M['bconc'])",
    "    box('booth_base', cx - hx - 0.2, cx + hx + 0.2, cy - hy - 0.2, cy + hy + 0.21, 0.0, 0.3, M['bconc'])   # 6b: ด้าน +Y != ปลายคันหิน MED_L (Y 37.6)")
rep("        bx('cafe_fin', bfx, face, 0.0, 0.5, yy - 0.12, yy + 0.12, gh - 0.1, h, V6['mint'])",
    "        bx('cafe_fin', bfx, face, -0.02, 0.5, yy - 0.12, yy + 0.12, gh - 0.09, h, V6['mint'])   # 6b: หลังครีบฝังผนัง 2 ซม. ; ล่างครีบ != ล่างพื้นยื่น")

open(DST, 'w', encoding='utf-8').write(s)
print('wrote', DST, len(s))
