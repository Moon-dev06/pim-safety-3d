# tester01 รอบ 2b: ตัวช่วยเดิม พอร์ต 8766 ภาพไปที่ img/tester01_r2b
import t01lib
t01lib.BASE = 'http://localhost:8766/index.html'
t01lib.IMG = '/home/claude/pim-3d/qa/reports/img/tester01_r2b'
import os; os.makedirs(t01lib.IMG, exist_ok=True)
from t1lib2 import *
from t2geom import *
# เสาตอม่อ v7 (จาก build_junction_v7.py: PIER_X 9.2 r 1.1 ทุกต้น) + ป้อมตำรวจ (7.4, UTURN_Y+3.6) hx 2.3 hy 2.8 ฐาน +0.2
OBST = r"""(() => { const g = __game; const piers = [-38, -8, 10, 34, 52].map(y => ({x: 9.2, y, r: 1.1}));
  const booth = {x0: 7.4 - 2.5, x1: 7.4 + 2.5, y0: 34.6 - 3.0, y1: 34.6 + 3.0};
  // ระยะต่ำสุดจาก vertex ของรถ (ที่สูง < 2.5 ม.) ถึงผิวเสา/ป้อม ในพิกัดเกม (X, Y) ; ลบ = เข้าไปในเสา
  window.__obst = (obj) => { let dp = 1e9, db = 1e9, wp = null; for (const v of window.__verts(obj, 4000)) { if (v.y > 2.5) continue; const X = v.x, Y = -v.z;
      for (const p of piers) { const d = Math.hypot(X - p.x, Y - p.y) - p.r; if (d < dp) { dp = d; wp = p.y; } }
      const dx = Math.max(booth.x0 - X, X - booth.x1), dy = Math.max(booth.y0 - Y, Y - booth.y1);
      const d = (dx > 0 || dy > 0) ? Math.hypot(Math.max(0, dx), Math.max(0, dy)) : Math.max(dx, dy); if (d < db) db = d; }
    return {pier: +dp.toFixed(3), pierY: wp, booth: +db.toFixed(3)}; };
  return true; })()"""
