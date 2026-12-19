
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
        t.inputs[7].default_value = (k, k, k, 1) if isinstance(k, (int, float)) else k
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
        for k, c in enumerate(cols):
            e = els[k] if k < 2 else els.new(0.0)
            e.position = k / len(cols); e.color = c
        if len(cols) == 1: els.remove(els[1])
        l.new(v, cr.inputs[0]); return cr.outputs[0]
    return n, l, b, M_, MIX, MUL, BETWEEN, WN, PAL

# สีผนังตึกแถว/บ้านแถวนี้ (ปูนครีม ขาว เทาอ่อน เหลืองซีด ฟ้าซีด ชมพูอิฐซีด) — โทนเดียวกับ COLORS ของ v10
FAC_PAL = [(0.86, 0.82, 0.72, 1), (0.88, 0.88, 0.86, 1), (0.74, 0.75, 0.74, 1), (0.90, 0.83, 0.62, 1), (0.72, 0.79, 0.82, 1),
           (0.84, 0.70, 0.62, 1), (0.93, 0.92, 0.88, 1), (0.66, 0.68, 0.66, 1)]
def facade_v11(style):
    """ผนังอาคาร procedural ตาม UV 'fac' (U = ระยะตามผนังเป็นเมตร, V = ความสูงเมตร) + UV 'bid' (u = ค่าสุ่มประจำอาคาร)
    style: shop = ตึกแถวริมถนน (ประตูม้วนชั้นล่าง หน้าต่างเหล็กดัด/คานระเบียงชั้นบน คูหาละ 4 ม.)
           row  = ทาวน์เฮาส์/อาคารด้านใน (ประตู+หน้าต่างชั้นล่าง หน้าต่างชั้นบน คูหาละ 5 ม.)
           house = บ้าน 1–2 ชั้น / big = โกดัง-ห้าง ผนังเมทัลชีท / tower = คอนโด / flat = ไกลเกิน 250 ม. สีเรียบ"""
    m = bpy.data.materials.new('fac_v11_' + style); m.use_nodes = True
    n, l, b, M_, MIX, MUL, BETWEEN, WN, PAL = _mk_nodes(m)
    b.inputs['Roughness'].default_value = 0.85
    uvf = n.new('ShaderNodeUVMap'); uvf.uv_map = 'fac'; uvb = n.new('ShaderNodeUVMap'); uvb.uv_map = 'bid'
    sf = n.new('ShaderNodeSeparateXYZ'); l.new(uvf.outputs[0], sf.inputs[0]); U, Z = sf.outputs[0], sf.outputs[1]
    sb = n.new('ShaderNodeSeparateXYZ'); l.new(uvb.outputs[0], sb.inputs[0]); S = M_('MULTIPLY', sb.outputs[0], 1000.0)
    GLASS = (0.075, 0.09, 0.105, 1); DARK = (0.04, 0.04, 0.045, 1)
    if style == 'flat':
        l.new(PAL(WN(S, 3.0), FAC_PAL), b.inputs['Base Color']); return m
    if style == 'big':
        base = PAL(WN(S, 5.0), [(0.70, 0.72, 0.74, 1), (0.62, 0.70, 0.78, 1), (0.80, 0.78, 0.72, 1), (0.58, 0.60, 0.62, 1)])
        rib = M_('MULTIPLY_ADD', M_('SINE', M_('MULTIPLY', U, 2 * math.pi / 0.25)), 0.04, 0.96)
        col = MUL(base, 1.0); col = MIX(M_('SUBTRACT', 1.0, rib), col, MUL(base, 0.80))
        col = MIX(M_('LESS_THAN', Z, 1.2), col, (0.55, 0.55, 0.53, 1))                       # ผนังปูนเตี้ยด้านล่าง
        col = MIX(BETWEEN(Z, 4.6, 5.4), col, (0.20, 0.23, 0.26, 1))                           # แถบช่องแสง
        l.new(col, b.inputs['Base Color']); return m
    if style == 'tower':
        ff = M_('MULTIPLY', M_('FRACT', M_('DIVIDE', Z, 3.2)), 3.2)
        fu = M_('FRACT', M_('DIVIDE', U, 3.6))
        col = MIX(BETWEEN(ff, 0.95, 2.45), (0.90, 0.90, 0.88, 1), MIX(BETWEEN(fu, 0.08, 0.92), (0.90, 0.90, 0.88, 1), GLASS))
        col = MIX(M_('LESS_THAN', ff, 0.28), col, (0.62, 0.63, 0.63, 1))                       # ขอบพื้นระเบียง
        col = MIX(M_('LESS_THAN', Z, 4.2), col, MIX(BETWEEN(fu, 0.05, 0.95), (0.80, 0.80, 0.78, 1), (0.16, 0.19, 0.21, 1)))
        l.new(col, b.inputs['Base Color']); return m
    UW = {'shop': 4.0, 'row': 5.0, 'house': 3.6}[style]
    GF = {'shop': 3.4, 'row': 3.2, 'house': 3.0}[style]
    FH = {'shop': 3.2, 'row': 3.2, 'house': 3.0}[style]
    uu = M_('DIVIDE', U, UW); unit = M_('FLOOR', uu); fu = M_('FRACT', uu)
    if style == 'shop':
        wall = PAL(WN(M_('ADD', unit, M_('MULTIPLY', S, 0.37)), S), FAC_PAL)         # สีต่อคูหา
    else:
        wall = PAL(WN(S, 1.0), FAC_PAL)                                               # สีต่ออาคาร
    n_open = WN(M_('ADD', unit, 0.5), S); n_win = WN(M_('ADD', unit, 0.25), M_('ADD', S, 7.0))
    upper = M_('GREATER_THAN', Z, GF)
    ff = M_('MULTIPLY', M_('FRACT', M_('DIVIDE', M_('SUBTRACT', Z, GF), FH)), FH)
    col = wall
    if style == 'shop':
        # ชั้นล่าง: ประตูเหล็กม้วน (ลอนนอน) หรือหน้าร้านเปิดมืด เว้นเสา 0.3 ม.
        bay = M_('MULTIPLY', BETWEEN(fu, 0.075, 0.925), M_('LESS_THAN', Z, GF - 0.45))
        shut = MIX(M_('MULTIPLY_ADD', M_('SINE', M_('MULTIPLY', Z, 2 * math.pi / 0.11)), 0.5, 0.5), (0.40, 0.41, 0.42, 1), (0.47, 0.48, 0.49, 1))
        gnd = MIX(M_('GREATER_THAN', n_open, 0.55), shut, (0.05, 0.05, 0.055, 1))
        col = MIX(bay, col, gnd)
        col = MIX(M_('MULTIPLY', M_('LESS_THAN', fu, 0.075), M_('LESS_THAN', Z, GF)), col, MUL(wall, 0.9))
        # ชั้นบน: หน้าต่างเหล็กดัด + คานระเบียง (แถบเข้มใต้หน้าต่าง)
        win = M_('MULTIPLY', M_('MULTIPLY', upper, BETWEEN(fu, 0.17, 0.83)), BETWEEN(ff, 0.95, 2.45))
        grille = M_('MULTIPLY', M_('LESS_THAN', M_('FRACT', M_('MULTIPLY', U, 6.0)), 0.13), M_('GREATER_THAN', n_win, 0.35))
        col = MIX(win, col, MIX(grille, GLASS, (0.16, 0.16, 0.17, 1)))
        col = MIX(M_('MULTIPLY', upper, M_('LESS_THAN', ff, 0.22)), col, MUL(wall, 0.78))
        col = MIX(M_('MULTIPLY', upper, M_('LESS_THAN', fu, 0.04)), col, MUL(wall, 0.85))
    elif style == 'row':
        door = M_('MULTIPLY', BETWEEN(fu, 0.12, 0.42), M_('LESS_THAN', Z, 2.3))
        gwin = M_('MULTIPLY', BETWEEN(fu, 0.55, 0.88), BETWEEN(Z, 0.9, 2.2))
        col = MIX(door, col, (0.22, 0.17, 0.13, 1)); col = MIX(gwin, col, GLASS)
        win = M_('MULTIPLY', M_('MULTIPLY', upper, BETWEEN(fu, 0.2, 0.8)), BETWEEN(ff, 1.0, 2.3))
        col = MIX(win, col, GLASS)
        col = MIX(M_('MULTIPLY', upper, M_('LESS_THAN', ff, 0.15)), col, MUL(wall, 0.85))
    else:   # house
        hw = M_('MULTIPLY', M_('MULTIPLY', BETWEEN(fu, 0.3, 0.7), BETWEEN(M_('MULTIPLY', M_('FRACT', M_('DIVIDE', Z, FH)), FH), 1.0, 2.2)), M_('GREATER_THAN', n_win, 0.3))
        col = MIX(hw, col, GLASS)
    col = MIX(M_('LESS_THAN', Z, 0.15), col, MUL(wall, 0.7))                         # คราบโคนผนัง
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 4.0
    l.new(uvf.outputs[0], nz.inputs['Vector'])
    cn = n.new('ShaderNodeValToRGB'); cn.color_ramp.elements[0].position = 0.35; cn.color_ramp.elements[0].color = (0.86, 0.86, 0.85, 1)
    cn.color_ramp.elements[1].position = 0.7; l.new(nz.outputs['Fac'], cn.inputs[0])
    col = MUL(col, 1.0); t = n.new('ShaderNodeMix'); t.data_type = 'RGBA'; t.blend_type = 'MULTIPLY'; t.inputs[0].default_value = 1.0
    l.new(col, t.inputs[6]); l.new(cn.outputs[0], t.inputs[7])
    l.new(t.outputs[2], b.inputs['Base Color'])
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
    def face(self, co, uvs, seed, mi):
        vs = [self.bm.verts.new(c) for c in co]
        try: f = self.bm.faces.new(vs)
        except ValueError: return None
        f.material_index = mi
        for lp, uv in zip(f.loops, uvs):
            lp[self.uf].uv = uv; lp[self.ub].uv = (seed, 0.0)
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
    if near_rail(P) and h > 11.0:
        h = 11.0; N_BLD['capped_rail'] += 1          # ใต้แนวคานรถไฟฟ้า: กดความสูงไม่ให้ทะลุคาน
    gable = (B['cls'] == 'house' and len(P) == 4 and not B['far'])
    roof = 'tile' if gable else ('sheet' if B['cls'] == 'big' else 'flat')
    w = _bm_for(style, roof)
    s = 0.0
    for i in range(len(P)):
        a, c = P[i], P[(i + 1) % len(P)]; L = math.hypot(c[0] - a[0], c[1] - a[1])
        w.face(((a[0], a[1], ZB), (c[0], c[1], ZB), (c[0], c[1], h), (a[0], a[1], h)),
               ((s, ZB), (s + L, ZB), (s + L, h), (s, h)), seed, 0)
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
        w.face(((Q[3][0], Q[3][1], h), (Q[0][0], Q[0][1], h), (mq0[0], mq0[1], zr - 0.25)), ((0, h), (1, h), (0.5, zr)), seed, 0)
        w.face(((Q[1][0], Q[1][1], h), (Q[2][0], Q[2][1], h), (mq1[0], mq1[1], zr - 0.25)), ((0, h), (1, h), (0.5, zr)), seed, 0)
        w.face([(p[0], p[1], h) for p in P], [(p[0], p[1]) for p in P], seed, 1)   # ฝ้าใต้หลังคา (ปิดช่อง)
        N_BLD['gable'] += 1
    N_BLD[style] += 1
    return h

# กันสาด + ป้ายร้าน (แผ่นสีเปล่า ไม่มีตัวหนังสือ/แบรนด์) ด้านหน้าตึกแถวริมถนน
AWN11 = [flat(f'awn11_{i}', c, 0.7) for i, c in enumerate([(0.16, 0.30, 0.55, 1), (0.62, 0.58, 0.50, 1), (0.22, 0.38, 0.28, 1), (0.55, 0.14, 0.10, 1), (0.82, 0.80, 0.76, 1)])]
SIGN11 = [flat(f'shopsign11_{i}', c, 0.5) for i, c in enumerate([(0.85, 0.85, 0.83, 1), (0.70, 0.12, 0.10, 1), (0.10, 0.28, 0.62, 1), (0.85, 0.62, 0.10, 1), (0.12, 0.42, 0.20, 1), (0.45, 0.46, 0.47, 1)])]
_AWB = {}
def _obox(bm, a, c, d0, d1, z0, z1):
    """กล่องตามแนวผนัง a->c ยื่นออกจากผนัง d0..d1 ม. (ด้านนอก = ขวาของทิศ a->c เพราะ polygon ทวนเข็ม)"""
    L = math.hypot(c[0] - a[0], c[1] - a[1]); tx, ty = (c[0] - a[0]) / L, (c[1] - a[1]) / L; nx, ny = ty, -tx
    pts = [(a[0] + nx * d, a[1] + ny * d) for d in (d0, d1)] + [(c[0] + nx * d, c[1] + ny * d) for d in (d1, d0)]
    lo = [bm.verts.new((p[0], p[1], z0)) for p in pts]; hi = [bm.verts.new((p[0], p[1], z1)) for p in pts]
    fs = [bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k])) for k in range(4)]
    fs += [bm.faces.new(hi), bm.faces.new(lo[::-1])]
    bmesh.ops.recalc_face_normals(bm, faces=fs)   # 6b
def shop_front_v11(B, h):
    P = _offset_poly([tuple(p) for p in B['poly']], B['off'])   # 6b: ตามแนวผนังที่เลื่อนแล้ว (กันสาด/ป้ายห่างผนัง 2 ซม. เท่าเดิม)
    for i in B['fronts']:
        a, c = P[i], P[(i + 1) % len(P)]; L = math.hypot(c[0] - a[0], c[1] - a[1])
        nu = max(1, int(round(L / 4.0))); uw = L / nu
        for k in range(nu):
            r = int(hashlib.md5(f"{B['id']}|{i}|{k}".encode()).hexdigest()[:6], 16)
            t0, t1 = (k * uw + 0.12) / L, ((k + 1) * uw - 0.12) / L
            p0 = (a[0] + (c[0] - a[0]) * t0, a[1] + (c[1] - a[1]) * t0); p1 = (a[0] + (c[0] - a[0]) * t1, a[1] + (c[1] - a[1]) * t1)
            if r % 5 != 4:
                bm = _AWB.setdefault(('awn', r % len(AWN11)), bmesh.new()); _obox(bm, p0, p1, 0.02, 1.25, 3.02, 3.14)
            if r % 3 != 2 and h > 4.5:
                bm = _AWB.setdefault(('sign', (r // 7) % len(SIGN11)), bmesh.new()); _obox(bm, p0, p1, 0.02, 0.12, 3.3, 4.05)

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
    obj_from_bm(f'bld11_{kind}{idx}', bm, (AWN11 if kind == 'awn' else SIGN11)[idx])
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
