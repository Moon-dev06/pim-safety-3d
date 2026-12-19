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
    'shutter': M['iron'],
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
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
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
def bike_shop_row(y0, y1, fx, face=+1):
    n = 3; bw = (y1 - y0) / n
    gh, fh = 3.6, 3.2; h = gh + 3 * fh
    mats = (V6['old_conc'], V6['old_conc'], V6['old_grey'])
    bx('forecourt', FRONT_L, face, -(FRONT_L - fx) * face, 0.0, y0, y1, 0.0, 0.18, M['tiles'])
    for i in range(n):
        a, b = y0 + i * bw, y0 + (i + 1) * bw; mat = mats[i]
        bx('bs_body', fx, face, -14.0, -0.35, a, b, 0.0, h, mat)
        bx('bs_upper', fx, face, -0.35, 0.0, a, b, gh, h, mat)
        bx('bs_parapet', fx, face, -14.0, 0.05, a - 0.02, b + 0.02, h, h + 0.8, mat)
        bx('bs_pier', fx, face, -0.35, 0.05, a, a + 0.3, 0.0, h + 0.8, mat)
        bx('bs_interior', fx, face, -0.6, -0.34, a + 0.3, b, 0.0, gh, V6['interior'])
        # ม้วนประตูเหล็กพับขึ้นอยู่ด้านบน (เปิดร้าน)
        bx('bs_shutter_box', fx, face, -0.36, -0.1, a + 0.3, b, gh - 0.55, gh - 0.05, V6['shutter'])
        # ชั้น 2–4: หน้าต่างบานเลื่อน + เหล็กดัด, ชั้น 3–4 มีระเบียงยื่นราวเหล็ก
        for f in range(3):
            z = gh + f * fh
            bx('bs_band', fx, face, -0.05, 0.22, a, b, z - 0.12, z + 0.1, mat)
            bx('bs_win', fx, face, -0.12, 0.005, a + 0.6, b - 0.5, z + 0.9, z + 2.4, M['glass'])
            for k in range(7):
                gy = a + 0.6 + (b - a - 1.1) * (k + 0.5) / 7
                bx('bs_grille', fx, face, 0.02, 0.05, gy - 0.012, gy + 0.012, z + 0.9, z + 2.4, M['dark'])
            if f >= 1:
                bx('bs_balc', fx, face, 0.0, 0.85, a + 0.05, b - 0.05, z - 0.05, z + 0.1, mat)
                bx('bs_rail', fx, face, 0.8, 0.85, a + 0.05, b - 0.05, z + 0.95, z + 1.0, M['steel'])
                for k in range(int((b - a) / 0.25)):
                    gy = a + 0.15 + k * 0.25
                    bx('bs_baluster', fx, face, 0.81, 0.84, gy - 0.01, gy + 0.01, z + 0.1, z + 0.95, M['steel'])
            if (i + f) % 2 == 0:
                ac_unit(fx + face * 0.12, a + 0.9, z + 0.2, face)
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
    bx('os_parapet', fx, face, -14.0, 0.05, a - 0.02, b + 0.02, h, h + 0.7, mat)
    bx('os_pier', fx, face, 0.0, 0.08, a, a + 0.25, 0.0, h + 0.7, mat)
    if shutter == 'closed':
        bx('os_shutter', fx, face, -0.25, 0.005, a + 0.3, b - 0.05, 0.0, gh - 0.3, V6['shutter'])
    else:
        lo = 1.1 if shutter == 'half' else gh - 0.6
        bx('os_interior', fx, face, -0.5, 0.0, a + 0.3, b - 0.05, 0.0, gh - 0.3, V6['interior'])
        bx('os_shutter', fx, face, -0.25, 0.01, a + 0.3, b - 0.05, lo, gh - 0.3, V6['shutter'])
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
            bx('os_balc', fx, face, 0.0, 0.7, a + 0.05, b - 0.05, z - 0.05, z + 0.08, mat)
            bx('os_balc_wall', fx, face, 0.62, 0.7, a + 0.05, b - 0.05, z + 0.08, z + 1.0, mat)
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
        bx('cafe_slab', bfx, face, 0.0, 0.5, y0, y1, z - 0.1, z + 0.12, V6['mint'])
        for j in range(nb):
            a, b = y0 + j * bw, y0 + (j + 1) * bw
            if (j + f) % 3 == 2:   # ช่องกระจก
                bx('cafe_upglass', bfx, face, -0.1, 0.01, a + 0.3, b - 0.3, z + 0.3, z + fh - 0.3, M['glass2'])
                continue
            for s in range(13):
                zz = z + 0.25 + s * 0.23
                bx('cafe_louver', bfx, face, 0.25, 0.4, a + 0.15, b - 0.15, zz, zz + 0.09, V6['louver'])
        for j in range(nb + 1):
            yy = y0 + j * bw
            bx('cafe_fin', bfx, face, 0.0, 0.5, yy - 0.12, yy + 0.12, gh - 0.1, h, V6['mint'])
    # ระเบียงไม้ + เพอร์โกล่า
    bx('cafe_deck', fx, face, -setb, -0.15, y0, y1, 0.0, 0.45, V6['deck'])
    for k in range(int((y1 - y0) / 3.2) + 1):
        py = min(y0 + 0.2 + k * 3.2, y1 - 0.2)
        bx('cafe_post', fx, face, -0.5, -0.3, py - 0.1, py + 0.1, 0.45, 3.5, V6['timber'])
    bx('cafe_beam', fx, face, -0.55, -0.25, y0, y1, 3.3, 3.55, V6['timber'])
    for k in range(int((y1 - y0) / 0.5)):
        py = y0 + 0.25 + k * 0.5
        bx('cafe_rafter', fx, face, -setb, -0.2, py - 0.04, py + 0.04, 3.55, 3.7, V6['timber'])
    bx('cafe_roof', fx, face, -setb, 0.1, y0, y1, 3.72, 3.78, M['glass2'])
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
    box('gh_yard', min(fx, bfx), max(fx, bfx), y0, y1, 0.0, 0.1, M['yard'])

def yellow_bldg(fx, y0, y1, face=+1):
    bx('yb_body', fx, face, -12.0, 0.0, y0, y1, 0.0, 6.8, V6['yellow_wall'])
    bx('yb_parapet', fx, face, -12.0, 0.05, y0, y1, 6.8, 7.3, V6['yellow_wall'])
    bx('yb_front', fx, face, -0.3, 0.01, y0 + 0.4, y1 - 0.4, 0.0, 3.0, M['glass2'])
    bx('yb_awn', fx, face, 0.0, 1.4, y0 + 0.1, y1 - 0.1, 3.1, 3.25, V6['old_cream'])
    bx('yb_win', fx, face, -0.1, 0.01, y0 + 0.8, y1 - 0.8, 4.2, 5.8, M['glass'])

# ---- วางจริง ----
BIKESHOP_FX = FRONT_L - 1.8                      # ตึกร้านจักรยานถอยจากทางเท้า มีลานหน้าร้าน
bike_shop_row(SOI_L[1] + 0.5, -12.5, BIKESHOP_FX)
open_shed(FRONT_L, -12.0, 42.0)
old_row(FRONT_L, -61.5, SOI_L[0] - 0.5, (4, 4, 5, 4, 4, 3), (V6['old_cream'], V6['old_conc'], V6['old_blue'], V6['old_grey']))
cafe(FRONT_L, -78.0, -61.5)
gable_house(FRONT_L, -90.0, -78.0)
yellow_bldg(FRONT_L, -96.0, -90.0)
old_row(FRONT_L, -114.0, -96.0, (3, 3, 2, 3), (V6['old_cream'], V6['old_grey']))
# ป้ายโฆษณาบนหลังคาตึกแถวช่วงซอย (ใน sv_back เป็นภาพคนพื้นฟ้า-แดง: ทำเป็นบล็อกสี ไม่มีภาพคน/ตัวหนังสือ)
box('bb_post', FRONT_L - 6, FRONT_L - 5.7, -45, -44.7, 14.0, 18.0, M['steel'])
box('bb_post2', FRONT_L - 6, FRONT_L - 5.7, -38.3, -38.0, 14.0, 18.0, M['steel'])
box('billboard', FRONT_L - 5.6, FRONT_L - 5.4, -46.5, -36.5, 16.0, 20.5, V6['board_blue'])
box('billboard_blk', FRONT_L - 5.39, FRONT_L - 5.37, -44.0, -40.0, 16.4, 20.1, flat('bb_red', (0.75, 0.15, 0.12, 1), 0.5))
box('billboard_blk2', FRONT_L - 5.39, FRONT_L - 5.37, -39.5, -37.0, 16.4, 18.0, V6['board_white'])
