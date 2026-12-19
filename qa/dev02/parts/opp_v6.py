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
            bx('ob_col', fx, face, 0.0, 0.6, gy - 0.2, gy + 0.2, z, z + fh, mat)

def hut(cx, cy, w, d, h, face=-1):
    """ศาลา/เพิงหลังคาจั่วสีน้ำตาลหลังต้นไม้"""
    box('hut_body', cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, 0.0, h, V6['white_wall'])
    gable('hut_roof', cx - w / 2 - 0.4, cx + w / 2 + 0.4, cy - d / 2 - 0.4, cy + d / 2 + 0.4, h, h + 1.6, V6['roof_tile'])

def long_warehouse(fx, y0, y1, face=-1, setb=9.0):
    """โกดังยาวชั้นเดียว ผนังขาว หลังคาเมทัลชีทสีเทาเข้ม กำแพงเตี้ยสีขาวด้านหน้า (sv_65r กลางภาพ)"""
    bfx = fx - face * setb
    a, b = sorted((bfx, bfx - face * 18.0))
    box('wh_body', a, b, y0, y1, 0.0, 4.2, V6['white_wall'])
    gable('wh_roof', a, b, y0 - 0.6, y1 + 0.6, 4.2, 6.0, flat('wh_roofmat', (0.22, 0.24, 0.27, 1), 0.5, 0.3))
    for k in range(int((y1 - y0) / 4.0)):
        gy = y0 + 1.0 + k * 4.0
        bx('wh_win', bfx, face, -0.05, 0.02, gy, gy + 2.2, 1.6, 2.8, M['glass'])
    box('wh_yard', min(fx, bfx), max(fx, bfx), y0, y1, 0.0, 0.08, M['yard'])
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

opp_old_bldg(FRONT_R + 3.0, -124.0, -96.0)
hut(FRONT_R + 14.0, -88.0, 5.0, 4.5, 2.8)
long_warehouse(FRONT_R, -82.0, -60.0)
market_stalls(FRONT_R, -58.0, -32.0)

# กรวยจราจรสีส้มตรงหัวเกาะช่องกลับรถข้างป้อมตำรวจ (sv_uturn)
CONE_O = flat('cone_orange', (0.95, 0.35, 0.05, 1), 0.5)
for (cx_, cy_) in ((5.3, UTURN[1] + 0.55), (6.1, UTURN[1] + 0.45), (6.9, UTURN[1] + 0.4)):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.17, radius2=0.03, depth=0.7, location=(cx_, cy_, 0.25 + 0.38))
    bpy.context.object.data.materials.append(CONE_O)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.12, depth=0.1, location=(cx_, cy_, 0.25 + 0.42))
    bpy.context.object.data.materials.append(M['white'])
    box('cone_base', cx_ - 0.22, cx_ + 0.22, cy_ - 0.22, cy_ + 0.22, 0.25, 0.29, CONE_O)
