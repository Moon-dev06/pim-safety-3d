# สร้าง build_junction_v11c.py จาก build_junction_v11.py (ไม่แก้ v10/v11) — แก้แบบแทนข้อความ ทุกจุดต้องเจอตามจำนวนพอดี ไม่งั้นหยุด
#   v11c = A) หน้าตึก procedural สีเข้ม/อิ่มขึ้น + คราบ (ฝน/โคนผนัง/มุม/ด่าง) + ประตูม้วน/กันสาด/ป้ายซีด-สนิม
#          B) จุดไฟ (หลอดหน้าร้าน ไฟส่องป้าย โคมไฟถนน ป้อมตำรวจ สถานีสายสีชมพู) เป็น mesh เรืองแสง + รายการ LIGHTS_OUT -> manifest.lights
import sys
D = '/home/claude/pim-3d/qa/dev02/r7/'
SRC = '/mnt/user-data/outputs/pim3d_render/build_junction_v11.py'
DST = '/mnt/user-data/outputs/pim3d_render/build_junction_v11c.py'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'pattern count {n} != {count}: {old[:90]!r}')
    s = s.replace(old, new)
FAC = open(D + 'v11c_facade.py', encoding='utf-8').read()
EARLY = open(D + 'v11c_early.py', encoding='utf-8').read()
LAMPS = open(D + 'v11c_lamps.py', encoding='utf-8').read()

s = """# v11c (dev02 r7, 10 ธ.ค. 2026): = v11 (รอบ 6b) + หน้าตึก procedural สีอิ่ม/คราบ + จุดไฟเรืองแสง (manifest.lights) — สร้างจาก v11 ด้วย qa/dev02/r7/make_v11c.py
#     ผัง/เส้นทาง/ถนนเท่า v11 ทุกค่า ; ตึก v10 รัศมี ~60 ม. คงสี/ผัง (เพิ่มคราบจาง + หลอดไฟหน้าร้าน ปิดได้ด้วย v10lights=0)
#     ไม่มีไฟล์ภาพใหม่ ไม่มีภาพถ่าย ไม่มีตัวหนังสือ/โลโก้ (ป้ายร้านยังเป็นแผ่นสีเปล่า)
""" + s

# ---- early: วัสดุดวงไฟ + LIGHTS + คราบ v10 (หลัง M = {...}) ----
rep("for k, v in list(M.items()):\n    pass\n", "for k, v in list(M.items()):\n    pass\n" + EARLY)

# ---- คราบจางบนผนังตึก v10 (facade_material ทั้งกรณีมี texture และกรณีสีแทน) ----
rep("""    if not b.inputs['Base Color'].links:
        return m
    src = b.inputs['Base Color'].links[0].from_socket""", """    if not b.inputs['Base Color'].links:
        _rgb = n.new('ShaderNodeRGB'); _rgb.outputs[0].default_value = tuple(b.inputs['Base Color'].default_value)   # v11c
        l.new(_grime_v10(n, l, _rgb.outputs[0]), b.inputs['Base Color'])
        return m
    src = b.inputs['Base Color'].links[0].from_socket""")
rep("    l.new(mul2.outputs[2], b.inputs['Base Color'])\n    return m\nCOLORS",
    "    l.new(_grime_v10(n, l, mul2.outputs[2]), b.inputs['Base Color'])   # v11c\n    return m\nCOLORS")

# ---- เสาไฟฟ้า: จดตำแหน่ง (ไม่ใช้ random) ----
rep("def concrete_pole(x, y, h=9.0):\n", "def concrete_pole(x, y, h=9.0):\n    POLES.append((x, y, h))   # v11c\n")
rep("def _cpole11(x, y, h=9.0):\n", "def _cpole11(x, y, h=9.0):\n    POLES.append((x, y, h))   # v11c\n")
rep("# v9: ปลอกขาวดำโคนเสา + ป้ายทางม้าลาย", LAMPS + "\n# v9: ปลอกขาวดำโคนเสา + ป้ายทางม้าลาย")

# ---- ป้อมตำรวจ: ไฟใต้ชายคา ด้าน -Y (ช่องกลับรถ) และด้าน -X (หันหาผู้ขับ) ----
rep("police_booth(6.3, UTURN[1] + 3.6)   # v8: X 4.8-7.8 (เสา Y34 เริ่ม X 8.1)\n",
    """police_booth(6.3, UTURN[1] + 3.6)   # v8: X 4.8-7.8 (เสา Y34 เริ่ม X 8.1)
_bcx, _bcy, _bhx, _bhy = 6.3, UTURN[1] + 3.6, 1.5, 2.8      # v11c: ไฟใต้ชายคา (ชายคา z 3.2) ห่างผนัง 6 ซม.
box('booth_light_s', _bcx - 0.6, _bcx + 0.6, _bcy - _bhy - 0.16, _bcy - _bhy - 0.06, 3.10, 3.18, EMIT['booth']); add_light('booth', _bcx, _bcy - _bhy - 0.11, 3.14, (0, -1, 0))
box('booth_light_w', _bcx - _bhx - 0.16, _bcx - _bhx - 0.06, _bcy + 0.2, _bcy + 1.4, 3.10, 3.18, EMIT['booth']); add_light('booth', _bcx - _bhx - 0.11, _bcy + 0.8, 3.14, (-1, 0, 0))
""")

# ---- ตึก v10: หลอดหน้าร้าน (เฉพาะห้องที่เปิดประตูม้วนสุด / ใต้กันสาดร้านจักรยาน / ฝ้าร้านยาง) ----
rep("    if awn is not None:  # กันสาดผ้าใบลาดเอียง\n",
    "    if shutter == 'open' and V10_LIGHTS:   # v11c: หลอดที่ขอบบนช่องร้าน ใต้ม้วนประตู (gh-0.6) ยื่นพ้นหน้าห้องมืด\n"
    "        _ty = (a + b) / 2; _hl = min(0.6, (b - a) / 2 - 0.5)\n"
    "        shop_tube(fx, face, 0.03, 0.08, _ty - _hl, _ty + _hl, gh - 0.78, gh - 0.72)\n"
    "    if awn is not None:  # กันสาดผ้าใบลาดเอียง\n")
rep("        bx('bs_shutter_box', fx, face, -0.36, -0.1, a + 0.31, b - 0.01, gh - 0.55, gh - 0.05, V6['shutter'])   # 6b\n",
    "        bx('bs_shutter_box', fx, face, -0.36, -0.1, a + 0.31, b - 0.01, gh - 0.55, gh - 0.05, V6['shutter'])   # 6b\n"
    "        if V10_LIGHTS: shop_tube(fx, face, 0.22, 0.27, (a + b) / 2 - 0.6, (a + b) / 2 + 0.6, gh - 0.17, gh - 0.11)   # v11c: ใต้กันสาด (ท้อง gh-0.05)\n")
rep("    box('tp_ceiling', fx, fx + D - 0.05, y0 + 0.3, y1 - 0.3, 3.15, 3.29, flat('tp_ceil', (0.75, 0.75, 0.73, 1), 0.7))\n",
    "    box('tp_ceiling', fx, fx + D - 0.05, y0 + 0.3, y1 - 0.3, 3.15, 3.29, flat('tp_ceil', (0.75, 0.75, 0.73, 1), 0.7))\n"
    "    if V10_LIGHTS:   # v11c: หลอดใต้ฝ้าช่องอู่/หน้าร้าน (ฝ้า z 3.15)\n"
    "        for _k in range(4):\n"
    "            _yc = y0 + (y1 - y0) * (_k + 0.5) / 4\n"
    "            box('tp_tube', fx + 2.2, fx + 2.26, _yc - 0.6, _yc + 0.6, 3.08, 3.13, EMIT['shop_tube']); add_light('shop_tube', fx + 2.23, _yc, 3.08, (-0.7, 0, -0.7))\n")

# ---- หน้าตึก procedural v11 -> v11c ----
# v11c: แก้บั๊ก PAL ของ v11 — สร้างจุดสีด้วย els.new(0.0) แล้วค่อยตั้ง position ทำให้ลำดับจุดใน ColorRamp ไม่เรียง (จุดที่ 2 อยู่ 0.93)
#        แบบ CONSTANT จึงได้สีแรกเกือบทั้งช่วง 0..0.93 = ทุกคูหา/ทุกหลังเป็นสีแรก (ครีม) -> ต้นเหตุหลักที่ v11 สีไม่ต่างกัน
rep("""        for k, c in enumerate(cols):
            e = els[k] if k < 2 else els.new(0.0)
            e.position = k / len(cols); e.color = c
        if len(cols) == 1: els.remove(els[1])
        l.new(v, cr.inputs[0]); return cr.outputs[0]""", """        N_ = len(cols)
        if N_ == 1: els.remove(els[1]); els[0].position = 0.0; els[0].color = cols[0]
        else:
            els[0].position = 0.0; els[1].position = (N_ - 1) / N_
            for k in range(1, N_ - 1): els.new(k / N_)
            assert all(abs(e.position - k / N_) < 1e-5 for k, e in enumerate(els)), 'PAL order'
            for k, e in enumerate(els): e.color = cols[k]
        l.new(v, cr.inputs[0]); return cr.outputs[0]""")
rep("        t.inputs[7].default_value = (k, k, k, 1) if isinstance(k, (int, float)) else k\n",
    "        if isinstance(k, (int, float, tuple)): t.inputs[7].default_value = (k, k, k, 1) if isinstance(k, (int, float)) else k\n"
    "        else: l.new(k, t.inputs[7])   # v11c: คูณด้วย socket ได้\n")
a = s.index('# สีผนังตึกแถว/บ้านแถวนี้'); b_ = s.index('def roof_v11(kind):')
assert s.count('# สีผนังตึกแถว/บ้านแถวนี้') == 1 and a < b_
s = s[:a] + FAC + '\n' + s[b_:]

# UV 'bid'.v = ความสูงอาคาร (คราบไหลจากขอบดาดฟ้า) + UV 'wl' = ระยะจากมุมตึกสองข้าง (มุมสึก)
rep("        self.bm = bmesh.new(); self.uf = self.bm.loops.layers.uv.new('fac'); self.ub = self.bm.loops.layers.uv.new('bid')\n"
    "    def face(self, co, uvs, seed, mi):\n",
    "        self.bm = bmesh.new(); self.uf = self.bm.loops.layers.uv.new('fac'); self.ub = self.bm.loops.layers.uv.new('bid')\n"
    "        self.uw = self.bm.loops.layers.uv.new('wl')   # v11c\n"
    "    def face(self, co, uvs, seed, mi, wl=None, hh=0.0):\n")
rep("        for lp, uv in zip(f.loops, uvs):\n            lp[self.uf].uv = uv; lp[self.ub].uv = (seed, 0.0)\n",
    "        for k_, (lp, uv) in enumerate(zip(f.loops, uvs)):\n            lp[self.uf].uv = uv; lp[self.ub].uv = (seed, hh)\n"
    "            lp[self.uw].uv = wl[k_] if wl else (9.0, 9.0)   # v11c: ไม่ใช่ผนัง = ไกลจากมุม\n")
rep("""        w.face(((a[0], a[1], ZB), (c[0], c[1], ZB), (c[0], c[1], h), (a[0], a[1], h)),
               ((s, ZB), (s + L, ZB), (s + L, h), (s, h)), seed, 0)""",
    """        w.face(((a[0], a[1], ZB), (c[0], c[1], ZB), (c[0], c[1], h), (a[0], a[1], h)),
               ((s, ZB), (s + L, ZB), (s + L, h), (s, h)), seed, 0, ((0.0, L), (L, 0.0), (L, 0.0), (0.0, L)), h)   # v11c""")
rep("""        w.face(((Q[3][0], Q[3][1], h), (Q[0][0], Q[0][1], h), (mq0[0], mq0[1], zr - 0.25)), ((0, h), (1, h), (0.5, zr)), seed, 0)
        w.face(((Q[1][0], Q[1][1], h), (Q[2][0], Q[2][1], h), (mq1[0], mq1[1], zr - 0.25)), ((0, h), (1, h), (0.5, zr)), seed, 0)""",
    """        w.face(((Q[3][0], Q[3][1], h), (Q[0][0], Q[0][1], h), (mq0[0], mq0[1], zr - 0.25)), ((0, h), (1, h), (0.5, zr)), seed, 0, None, zr)
        w.face(((Q[1][0], Q[1][1], h), (Q[2][0], Q[2][1], h), (mq1[0], mq1[1], zr - 0.25)), ((0, h), (1, h), (0.5, zr)), seed, 0, None, zr)""")

# กันสาด/ป้าย: วัสดุ procedural ใหม่ (สีมากขึ้น ลายทางบางผืน ซีด/คราบ) ; ป้ายยังเป็นแผ่นสีเปล่า
rep("AWN11 = [flat(f'awn11_{i}', c, 0.7) for i, c in enumerate([(0.16, 0.30, 0.55, 1), (0.62, 0.58, 0.50, 1), (0.22, 0.38, 0.28, 1), (0.55, 0.14, 0.10, 1), (0.82, 0.80, 0.76, 1)])]\n",
    "AWN11 = [awning_v11c(i, c, c2) for i, (c, c2) in enumerate([((0.10, 0.20, 0.42, 1), None), ((0.42, 0.40, 0.34, 1), None), ((0.13, 0.28, 0.17, 1), None),\n"
    "        ((0.42, 0.09, 0.06, 1), None), ((0.55, 0.30, 0.08, 1), None), ((0.30, 0.33, 0.36, 1), None), ((0.12, 0.24, 0.48, 1), (0.66, 0.66, 0.62, 1)),\n"
    "        ((0.48, 0.08, 0.06, 1), (0.66, 0.65, 0.60, 1)), ((0.10, 0.32, 0.18, 1), (0.64, 0.64, 0.58, 1)), ((0.20, 0.42, 0.50, 1), None)])]   # v11c\n")
rep("SIGN11 = [flat(f'shopsign11_{i}', c, 0.5) for i, c in enumerate([(0.85, 0.85, 0.83, 1), (0.70, 0.12, 0.10, 1), (0.10, 0.28, 0.62, 1), (0.85, 0.62, 0.10, 1), (0.12, 0.42, 0.20, 1), (0.45, 0.46, 0.47, 1)])]\n",
    "SIGN11 = [sign_v11c(i, c) for i, c in enumerate([(0.70, 0.70, 0.67, 1), (0.55, 0.07, 0.05, 1), (0.06, 0.20, 0.50, 1), (0.72, 0.48, 0.05, 1), (0.07, 0.32, 0.13, 1), (0.32, 0.33, 0.34, 1), (0.60, 0.20, 0.32, 1)])]   # v11c\n")
rep("""    fs = [bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k])) for k in range(4)]
    fs += [bm.faces.new(hi), bm.faces.new(lo[::-1])]
    bmesh.ops.recalc_face_normals(bm, faces=fs)   # 6b""", """    fs = [bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k])) for k in range(4)]
    fs += [bm.faces.new(hi), bm.faces.new(lo[::-1])]
    bmesh.ops.recalc_face_normals(bm, faces=fs)   # 6b
    uvl = bm.loops.layers.uv.get('fac') or bm.loops.layers.uv.new('fac')   # v11c: U = ระยะตามผนัง, V = z + ระยะยื่น (ลายทางกันสาด)
    for f_ in fs:
        for lp in f_.loops:
            q = lp.vert.co; lp[uvl].uv = ((q.x - a[0]) * tx + (q.y - a[1]) * ty, q.z + (q.x - a[0]) * nx + (q.y - a[1]) * ny)""")
# หน้าร้าน Overture: หลอดใต้กันสาด + ไฟส่องป้าย
rep("""            if r % 5 != 4:
                bm = _AWB.setdefault(('awn', r % len(AWN11)), bmesh.new()); _obox(bm, p0, p1, 0.02, 1.25, 3.02, 3.14)
            if r % 3 != 2 and h > 4.5:
                bm = _AWB.setdefault(('sign', (r // 7) % len(SIGN11)), bmesh.new()); _obox(bm, p0, p1, 0.02, 0.12, 3.3, 4.05)""",
    """            tx_, ty_ = (c[0] - a[0]) / L, (c[1] - a[1]) / L; um = (k + 0.5) * uw          # v11c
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
                    q_ = _pt(um); add_light('sign_light', q_[0] + ty_ * 0.17, q_[1] - tx_ * 0.17, 4.095, (ty_, -tx_, 0))""")
rep("    obj_from_bm(f'bld11_{kind}{idx}', bm, (AWN11 if kind == 'awn' else SIGN11)[idx])\n",
    "    obj_from_bm(f'bld11_{kind}{idx}', bm, {'awn': AWN11, 'sign': SIGN11, 'tube': [EMIT['shop_tube']], 'slight': [EMIT['sign_light']]}[kind][idx])   # v11c\n")

# ---- สถานีศรีรัช: ไฟใต้หลังคาชานชาลา (2 แถว) + ไฟใต้ชั้นจำหน่ายตั๋ว ----
rep("            box('st_roof', xl - 2.2, xr_ + 2.2, sy0 + 4, sy1 - 4, RAIL_Z1 + 5.6, RAIL_Z1 + 6.0, ROOF_ST)\n",
    """            box('st_roof', xl - 2.2, xr_ + 2.2, sy0 + 4, sy1 - 4, RAIL_Z1 + 5.6, RAIL_Z1 + 6.0, ROOF_ST)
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
""")

# ---- หลังบล็อกหลัก: จัดลำดับจุดไฟตามระยะจากเส้นทางขี่ แล้วตัดที่ LIGHT_CAP (export เขียนลง manifest.lights) ----
FIN = """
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
"""
rep("# ---------------- ต้นไม้ / ของประกอบ (โมเดล CC BY) ----------------", FIN + "\n# ---------------- ต้นไม้ / ของประกอบ (โมเดล CC BY) ----------------")

open(DST, 'w', encoding='utf-8').write(s)
print('wrote', DST, len(s))
