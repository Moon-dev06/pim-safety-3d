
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
