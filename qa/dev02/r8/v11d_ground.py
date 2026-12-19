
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
