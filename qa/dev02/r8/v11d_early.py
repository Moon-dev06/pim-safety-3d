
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
