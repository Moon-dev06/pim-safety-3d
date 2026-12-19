# tester01 รอบ 3: ตัวช่วยเดิม พอร์ต 8766 ภาพไปที่ img/tester01_r3 ; สิ่งกีดขวางตามฉาก v8
import t01lib
t01lib.BASE = 'http://localhost:8766/index.html'
t01lib.IMG = '/home/claude/pim-3d/qa/reports/img/tester01_r3'
import os; os.makedirs(t01lib.IMG, exist_ok=True)
from t1lib2 import *
from t2geom import *
# v8 (build_junction_v8.py): เสา PIER_X 9.2 r1.1 ที่ Y -38,-8,34,52 ; เสาใหม่กลางช่องกลับรถ UTURN_PIER (7.6, 20.7) r0.95
# ป้อมตำรวจ police_booth(6.3, 34.6) hx1.5 hy2.8 ฐาน +0.2 -> X 4.6–8.0, Y 31.6–37.6
OBST = r"""(() => { const g = __game; const piers = [[9.2,-38,1.1],[9.2,-8,1.1],[9.2,34,1.1],[9.2,52,1.1],[7.6,20.7,0.95]].map(([x,y,r]) => ({x, y, r}));
  const booth = {x0: 4.6, x1: 8.0, y0: 31.6, y1: 37.6};
  window.__obst = (obj) => { let dp = 1e9, db = 1e9, wp = null, dn = 1e9; for (const v of window.__verts(obj, 4000)) { if (v.y > 2.5) continue; const X = v.x, Y = -v.z;
      for (const p of piers) { const d = Math.hypot(X - p.x, Y - p.y) - p.r; if (d < dp) { dp = d; wp = p.y; } if (p.y === 20.7 && d < dn) dn = d; }
      const dx = Math.max(booth.x0 - X, X - booth.x1), dy = Math.max(booth.y0 - Y, Y - booth.y1);
      const d = (dx > 0 || dy > 0) ? Math.hypot(Math.max(0, dx), Math.max(0, dy)) : Math.max(dx, dy); if (d < db) db = d; }
    return {pier: +dp.toFixed(3), pierY: wp, newPier: +dn.toFixed(3), booth: +db.toFixed(3)}; };
  return true; })()"""
