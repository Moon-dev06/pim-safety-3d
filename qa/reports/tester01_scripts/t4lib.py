# tester01 รอบ 4: ตัวช่วยเดิม พอร์ต 8766 ภาพไปที่ img/tester01_r4 ; สิ่งกีดขวางตามฉาก v8
import t01lib
t01lib.BASE = 'http://localhost:8766/index.html'
t01lib.IMG = '/home/claude/pim-3d/qa/reports/img/tester01_r4'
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
# รอบ 4: ภาพหน้าจอรอฟอนต์นานเมื่อ CPU ถูกแชร์ -> ให้เวลา 120 วิ และตัดคำขอฟอนต์ภายนอกให้ล้มทันที (ในเครื่องไม่มีเน็ตอยู่แล้ว)
_open0 = T.open
import time as _time
async def _open(self):
    # เหมือน T.open เดิม + ตัดคำขอ fonts.googleapis/gstatic ทันที (ไม่งั้นภาพหน้าจอค้างรอฟอนต์)
    self.b = await self.p.chromium.launch(executable_path='/usr/bin/google-chrome', args=t01lib.ARGS)
    self.pg = await self.b.new_page(viewport={'width': self.vw, 'height': self.vh})
    await self.pg.route(lambda u: 'fonts.googleapis' in u or 'fonts.gstatic' in u, lambda r: r.abort())
    self.pg.on('pageerror', lambda e: self.errs.append('PAGEERROR ' + str(e)))
    self.pg.on('console', lambda m: self.cons.append(f'{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
    self.pg.on('requestfailed', lambda r: self.errs.append('REQFAIL ' + r.url))
    t = _time.time()
    await self.pg.goto(t01lib.BASE + ('?' + self.query if self.query else ''))
    await self.pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
    self.loadT = _time.time() - t
    return self
T.open = _open
async def _shot(self, name, wait=1200):
    await self.pg.wait_for_timeout(wait)
    path = f'{t01lib.IMG}/{name}.png'
    await self.pg.screenshot(path=path, timeout=120000)
    return path
T.shot = _shot
# ปิดการเรนเดอร์ระหว่างจำลอง (CPU 2 คอร์แชร์กับคนอื่น) เปิดเฉพาะตอนถ่ายภาพ — ไม่แตะโค้ดเกม แค่ครอบ __game.render ในหน้าเว็บ
NORENDER = "(()=>{const g=__game; if(!window.__r0){ window.__r0=g.render.bind(g); g.render=function(){ if(!window.__norender) window.__r0(); }; } window.__norender=true; return 1;})()"
_open1 = T.open
async def _open2(self):
    r = await _open1(self)
    await self.pg.evaluate(NORENDER)
    return r
T.open = _open2
async def _shot2(self, name, wait=1200):
    await self.pg.evaluate("window.__norender=false")
    await self.pg.wait_for_timeout(max(wait, 400))
    path = f'{t01lib.IMG}/{name}.png'
    await self.pg.screenshot(path=path, timeout=120000)
    await self.pg.evaluate("window.__norender=true")
    return path
T.shot = _shot2
