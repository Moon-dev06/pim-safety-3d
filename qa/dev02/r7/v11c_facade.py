# v11c (dev02 r7): สีผนังเข้มขึ้น/อิ่มขึ้น (ค่า linear) — v11 ใช้ 0.66–0.93 ซึ่งโดนแดดแล้วเกือบขาว
#   ผสมโทนที่เจอจริงในตึกแถวไทย: ครีม/เบจ (มากสุด) ขาวหม่น เทาปูน เทาเข้ม เขียวพาสเทล ฟ้าพาสเทล ชมพูอมส้ม เหลืองซีด อิฐส้ม
#   (ซ้ำบางสีเพื่อให้ครีม/เทาเจอบ่อยกว่าสีพาสเทล)
FAC_PAL = [(0.60, 0.50, 0.33, 1), (0.52, 0.42, 0.28, 1), (0.62, 0.61, 0.56, 1), (0.36, 0.36, 0.34, 1), (0.29, 0.46, 0.33, 1),
           (0.29, 0.41, 0.54, 1), (0.60, 0.34, 0.29, 1), (0.64, 0.52, 0.20, 1), (0.21, 0.22, 0.22, 1), (0.58, 0.48, 0.32, 1),
           (0.47, 0.24, 0.13, 1), (0.40, 0.50, 0.28, 1), (0.42, 0.40, 0.48, 1), (0.56, 0.55, 0.50, 1)]
TILE_PAL = [(0.52, 0.44, 0.33, 1), (0.30, 0.45, 0.43, 1), (0.34, 0.21, 0.13, 1), (0.58, 0.58, 0.55, 1), (0.20, 0.30, 0.44, 1)]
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

def facade_v11(style):
    """ผนังอาคาร procedural ตาม UV 'fac' (U = ระยะตามผนังเป็นเมตร, V = ความสูงเมตร) + UV 'bid' (u = ค่าสุ่มประจำอาคาร, v11c: v = ความสูงอาคาร)
    + v11c: UV 'wl' (ระยะจากมุมตึกสองข้างของผนังด้านนั้น เมตร) ใช้ทำขอบ/มุมสึก
    style: shop = ตึกแถวริมถนน (ประตูม้วนชั้นล่าง หน้าต่างเหล็กดัด/คานระเบียงชั้นบน คูหาละ 4 ม.)
           row  = ทาวน์เฮาส์/อาคารด้านใน (ประตู+หน้าต่างชั้นล่าง หน้าต่างชั้นบน คูหาละ 5 ม.)
           house = บ้าน 1–2 ชั้น / big = โกดัง-ห้าง ผนังเมทัลชีท / tower = คอนโด / flat = ไกลเกิน 250 ม. สีเรียบ
    v11c คราบ (ทุกอย่างเป็น node ไม่มีไฟล์ภาพ): คราบน้ำฝนไหลลงใต้หน้าต่าง/จากขอบดาดฟ้า, แถบดินกระเด็นโคนผนัง, มุมตึกสึก,
         ด่างปูนหมอง, ความสว่างต่างกันต่อคูหา/ต่อชั้น, ผนังกระเบื้องบางคูหา, ประตูม้วนสีซีด+สนิม"""
    m = bpy.data.materials.new('fac_v11_' + style); m.use_nodes = True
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
        wall = PAL(WN(M_('ADD', unit, M_('MULTIPLY', S, 0.37)), S), FAC_PAL)                # สีต่อคูหา
        vkey = M_('ADD', unit, M_('MULTIPLY', floor_i, 0.31))                                 # ความสว่างต่อคูหา/ต่อชั้น
    else:
        wall = PAL(WN(S, 1.0), FAC_PAL)                                                       # สีต่ออาคาร
        vkey = M_('MULTIPLY', floor_i, 0.31)
    wall = MUL(wall, M_('MULTIPLY_ADD', WN(vkey, M_('ADD', S, 3.0)), 0.18, 0.86))             # ±9% ต่อแผง
    # ผนังกระเบื้อง 30 ซม. (บางคูหา/บางหลัง ~18%) สีจาก TILE_PAL ร่องยาแนวเข้ม
    tsel = M_('LESS_THAN', WN(M_('ADD', unit, 0.13) if style == 'shop' else 0.13, M_('ADD', S, 11.0)), 0.18 if style != 'house' else 0.06)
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

