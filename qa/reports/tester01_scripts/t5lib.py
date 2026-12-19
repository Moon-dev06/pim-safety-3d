# tester01 รอบ 5: ตัวช่วยเดิม (t4lib) พอร์ต 8766 ภาพไปที่ img/tester01_r5 ; screenshot timeout 180000 ; สิ่งกีดขวางตามฉาก v9
import t01lib, os
t01lib.BASE = 'http://localhost:8766/index.html'
t01lib.IMG = '/home/claude/pim-3d/qa/reports/img/tester01_r5' + (('/' + os.environ['T01_SUB']) if os.environ.get('T01_SUB') else ('/v9b' if os.environ.get('T01_V9B') else ''))
import os; os.makedirs(t01lib.IMG, exist_ok=True)
from t1lib2 import *
from t2geom import *
import time as _time
# v9 (build_junction_v9.py): เสา PIER_X 9.2 r1.1 ; เสากลางช่องกลับรถ UTURN_PIER (7.6, 20.7) r0.95
#   + วงคันหิน pier_ring_curb ศูนย์กลางรัศมี 1.07 กว้าง 0.22 -> ขอบนอก 1.18 (ยื่นจากผิวเสา 0.23) สูง 0.22
#   + เสาไฟฟ้า/ป้ายทางม้าลาย X ROAD_L-0.7 = -8.2, Y 1.2 ปลอกขาวดำ r0.185 ; แผ่นป้าย X -8.5..-7.9 Y 0.96..0.99 Z 2.45..3.05
OBST = r"""(() => { const g = __game; const piers = [[9.2,-38,1.1],[9.2,-8,1.1],[9.2,34,1.1],[9.2,52,1.1]].map(([x,y,r]) => ({x, y, r}));
  const booth = {x0: 4.6, x1: 8.0, y0: 31.6, y1: 37.6};
  window.__obst = (obj) => { let dp = 1e9, db = 1e9, wp = null, dn = 1e9, dr = 1e9, dpole = 1e9, dsign = 1e9; for (const v of window.__verts(obj, 4000)) { const X = v.x, Y = -v.z, Z = v.y;
      const dc = Math.hypot(X - 7.6, Y - 20.7);
      if (Z <= 2.5) { if (dc - 0.95 < dn) dn = dc - 0.95; for (const p of piers) { const d = Math.hypot(X - p.x, Y - p.y) - p.r; if (d < dp) { dp = d; wp = p.y; } }
        const dx = Math.max(booth.x0 - X, X - booth.x1), dy = Math.max(booth.y0 - Y, Y - booth.y1);
        const d = (dx > 0 || dy > 0) ? Math.hypot(Math.max(0, dx), Math.max(0, dy)) : Math.max(dx, dy); if (d < db) db = d;
        const qx = Math.max(-8.5 - X, X + 7.73), qy = Math.max(0.95 - Y, Y - 1.38); const dpl = (qx > 0 || qy > 0) ? Math.hypot(Math.max(0, qx), Math.max(0, qy)) : Math.max(qx, qy); if (dpl < dpole) dpole = dpl; }
      if (Z <= 0.30) { const d = dc - 1.18; if (d < dr) dr = d; }   // วงคันหิน (สูง 0.22) — เช็กเฉพาะส่วนรถที่ต่ำกว่า 0.30 ม. (ล้อ/บังโคลน/ตัวถังล่าง)
      if (Z >= 2.4 && Z <= 3.1) { const dx = Math.max(-8.5 - X, X + 7.9), dy = Math.max(0.96 - Y, Y - 0.99); const d = (dx > 0 || dy > 0) ? Math.hypot(Math.max(0, dx), Math.max(0, dy)) : Math.max(dx, dy); if (d < dsign) dsign = d; } }
    return {pier: +dp.toFixed(3), pierY: wp, uPier: +dn.toFixed(3), ring: +dr.toFixed(3), pole: +dpole.toFixed(3), sign: dsign > 1e8 ? null : +dsign.toFixed(3), booth: +db.toFixed(3)}; };
  return true; })()"""
SHOT_TO = 180000
async def _open(self):
    self.b = await self.p.chromium.launch(executable_path='/usr/bin/google-chrome', args=t01lib.ARGS)
    self.pg = await self.b.new_page(viewport={'width': self.vw, 'height': self.vh}, **getattr(self, 'ctxopt', {}))
    await self.pg.route(lambda u: 'fonts.googleapis' in u or 'fonts.gstatic' in u, lambda r: r.abort())
    self.pg.on('pageerror', lambda e: self.errs.append('PAGEERROR ' + str(e)))
    self.pg.on('console', lambda m: self.cons.append(f'{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
    self.pg.on('requestfailed', lambda r: self.errs.append('REQFAIL ' + r.url))
    t = _time.time()
    await self.pg.goto(t01lib.BASE + ('?' + self.query if self.query else ''), timeout=180000)
    await self.pg.wait_for_function("window.__game && __game.state==='title'", timeout=240000)
    self.loadT = _time.time() - t
    await self.pg.evaluate(NORENDER)
    return self
NORENDER = "(()=>{const g=__game; if(!window.__r0){ window.__r0=g.render.bind(g); g.render=function(){ if(!window.__norender) window.__r0(); }; } window.__norender=true; return 1;})()"
T.open = _open
async def _shot(self, name, wait=1200):
    await self.pg.evaluate("window.__norender=false")
    await self.pg.wait_for_timeout(max(wait, 400))
    path = f'{t01lib.IMG}/{name}.png'
    await self.pg.screenshot(path=path, timeout=SHOT_TO)
    await self.pg.evaluate("window.__norender=true")
    return path
T.shot = _shot
import json
def J(x): return json.dumps(x, ensure_ascii=False)
