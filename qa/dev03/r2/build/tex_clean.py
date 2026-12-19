# dev03 r2: ลบตัวหนังสือ/ตรา/ทะเบียนออกจาก texture ของ Vespa (henriid) ทุกแผนที่ (สี, ORM, normal) ด้วย inpaint
# ไม่แตะลังท้าย (โอห์มสั่งคงไว้)  usage: python3 -I tex_clean.py <dir with Image_0/1/2.png> <outdir>
import sys, cv2, numpy as np, os
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
base = cv2.imread(f'{src}/Image_0.png'); orm = cv2.imread(f'{src}/Image_1.png'); nor = cv2.imread(f'{src}/Image_2.png')
H, W = base.shape[:2]
# (ชื่อ, กรอบ x0,y0,x1,y1, เกณฑ์ต่างจากค่ากลางรอบข้าง, วงแหวน (cx,cy,rin,rout) หรือ None)
REG = [
  ('script_shield', (2095, 95, 2255, 165), 14, None),
  ('food_roundel', (765, 2575, 890, 2695), 0, None),      # 0 = ทั้งวงกลม
  ('orange_sticker', (393, 412, 450, 462), 0, None),
  ('anchor', (1288, 1000, 1362, 1088), 22, None),
  ('mark_1H', (250, 1785, 310, 1855), 22, None),
  ('mark_86', (420, 1452, 478, 1502), 18, None),
  ('plate_chars', (2690, 3856, 2820, 3984), 30, None),
  ('tyre_ring_a', (8, 3170, 460, 3630), 9, (233, 3399, 150, 204)),
  ('tyre_ring_b', (700, 3320, 1165, 3780), 9, (931, 3549, 150, 204)),
  ('tyre_ring_c', (1165, 3270, 1630, 3735), 9, (1396, 3502, 150, 204)),
  ('tyre_ring_d', (3255, 1410, 3715, 1870), 9, (3485, 1641, 150, 204)),
]
def lum(a): return cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.int16)
report = []
for name, (x0, y0, x1, y1), thr, ring in REG:
    pad = 40
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    m = np.zeros((Y1 - Y0, X1 - X0), np.uint8)
    if thr == 0:
        cx, cy, r = (x0 + x1) / 2 - X0, (y0 + y1) / 2 - Y0, (x1 - x0) / 2
        cv2.circle(m, (int(cx), int(cy)), int(r), 255, -1)
    else:
        srcs = [(base, thr, 31)] if ring else [(base, thr, 31), (nor, 10, 21)]  # วงยาง: ใช้เฉพาะสี (normal มีสันขอบล้อ)
        for arr, t, k in srcs:
            sub = arr[Y0:Y1, X0:X1]
            med = cv2.medianBlur(sub, k)
            d = np.abs(sub.astype(np.int16) - med.astype(np.int16)).max(axis=2)
            mm = (d > t).astype(np.uint8) * 255
            m |= mm
        inner = np.zeros_like(m); inner[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 255
        if ring:
            cx, cy, ri, ro = ring
            yy, xx = np.mgrid[Y0:Y1, X0:X1]
            rr = np.hypot(xx - cx, yy - cy)
            inner &= (((rr > ri) & (rr < ro)).astype(np.uint8) * 255)
        m &= inner
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((1, 1), np.uint8))
        m = cv2.dilate(m, np.ones((7, 7) if ring else (5, 5), np.uint8))
        if ring: m &= inner
    n = int((m > 0).sum())
    for arr in (base, orm, nor):
        sub = arr[Y0:Y1, X0:X1].copy()
        arr[Y0:Y1, X0:X1] = cv2.inpaint(sub, m, 6, cv2.INPAINT_TELEA)
    report.append(f'{name}: {n} px')
    cv2.imwrite(f'{out}/mask_{name}.png', m)
# ทะเบียน: ทาพื้นป้ายให้เรียบสม่ำเสมอ (สีอ่อนตามค่าเฉลี่ยพื้นป้าย) คงกรอบดำ  -> ป้ายเปล่าไม่มีตัวอักษร
px0, py0, px1, py1 = 2690, 3856, 2820, 3984
for arr in (base, orm, nor):
    sub = arr[py0:py1, px0:px1]
    arr[py0:py1, px0:px1] = cv2.GaussianBlur(sub, (0, 0), 3)
cv2.imwrite(f'{out}/base_4k.png', base); cv2.imwrite(f'{out}/orm_4k.png', orm); cv2.imwrite(f'{out}/normal_4k.png', nor)
print('\n'.join(report))
