# tester03 r1 helper (ดัดแปลงจาก tester01_scripts/t01lib.py, t1lib2.py, t2geom.py และ tester02_scripts/r2_*.py)
# พอร์ต 8769 ไม่ build ใหม่ ไม่แตะ dist-real
import asyncio, json, time, os, sys, math
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/pim-3d/qa/reports/tester01_scripts')
from t2geom import VGEOM
from t1lib2 import GEOM, FREEZE, STEP

BASE = 'http://localhost:8769/index.html'
IMG = os.environ.get('T03IMG', '/home/claude/pim-3d/qa/reports/img/tester03_r1')
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-dev-shm-usage',
        '--js-flags=--max-old-space-size=4096']
INITMEM = open('/home/claude/pim-3d/qa/reports/tester02_scripts/r2_initmem.js').read()
os.makedirs(IMG, exist_ok=True)

# r3: กัก setTimeout ตามค่า ms ที่กำหนด (เช่น 2800 กระดานคำถาม, 1200 ข้อความเตือน, 380/120 หรี่จอ) เพื่อถ่ายภาพทัน แล้วปล่อยเองด้วย __release(ms)
HOLD = r"""(() => { const HS = new Set([HOLDMS]); const st = window.setTimeout.bind(window); window.__held = [];
  window.setTimeout = function (fn, ms, ...a) { if (HS.has(ms|0) && typeof fn === 'function') { window.__held.push([ms|0, fn]); return 900000 + window.__held.length; } return st(fn, ms, ...a); };
  window.__release = (ms) => { const k = window.__held.filter(h => h[0] === ms); window.__held = window.__held.filter(h => h[0] !== ms); k.forEach(h => h[1]()); return k.length; };
})();"""

RAF = "new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))"

# ติดตั้งตัวช่วยกล้องอิสระ: ปิด updateCamera จริงแล้ววางกล้องเอง
FREECAM = r"""(() => { const g = __game; if (!window.__ucam) { window.__ucam = g.updateCamera.bind(g);
  g.updateCamera = function (dt) { if (window.__free) return; window.__ucam(dt); }; }
  window.__cam = (px, py, pz, lx, ly, lz, fov) => { window.__free = true; const c = g.camera; if (fov) { c.fov = fov; c.updateProjectionMatrix(); }
    c.position.set(px, py, pz); c.up.set(0, 1, 0); c.lookAt(lx, ly, lz); g.world.follow(g.player.position); };
  window.__camOff = () => { window.__free = false; const c = g.camera; g.resize(); };
  return true; })()"""

# จุดต่ำสุดของ vertex จริง ต่อรถแต่ละคัน (ลอย/จม)
MINY = r"""(() => { const g = __game; const out = [];
  const one = (name, obj) => { if (!obj || !obj.visible) return; let m = 1e9; for (const v of window.__verts(obj, 3000)) m = Math.min(m, v.y);
    const p = obj.position; out.push({name, minY: +m.toFixed(3), X: +p.x.toFixed(1), Y: +(-p.z).toFixed(1), y: +p.y.toFixed(3)}); };
  for (const [k, a] of Object.entries(g.actors)) one('actor_' + k, a);
  (g.npcs || []).forEach((n, i) => { if (!n.actor) one('npc' + i + '_' + (n.obj.userData.kind || n.obj.name || ''), n.obj); });
  one('player', g.player); return out; })()"""


class T:
    def __init__(self, p, query='', vw=1280, vh=720, mobile=False):
        self.p, self.query, self.vw, self.vh, self.mobile = p, query, vw, vh, mobile
        self.errs, self.cons = [], []

    async def open(self, start=True):
        self.b = await self.p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
        self.ctx = await self.b.new_context(viewport={'width': self.vw, 'height': self.vh}, has_touch=self.mobile, is_mobile=self.mobile)
        if os.environ.get('T03NOMEM') != '1':
            await self.ctx.add_init_script(INITMEM)
        if os.environ.get('T03HOLD'):
            await self.ctx.add_init_script(HOLD.replace('HOLDMS', os.environ['T03HOLD'] + (',6700' if '6000' in os.environ['T03HOLD'] else '')))
        await self.ctx.add_init_script("window.addEventListener('webglcontextlost', e => { window.__ctxlost = (window.__ctxlost || 0) + 1; console.error('T03 CTXLOST ' + performance.now()); }, true); window.addEventListener('webglcontextrestored', e => console.error('T03 CTXRESTORED ' + performance.now()), true);")
        self.pg = await self.ctx.new_page()
        self.pg.set_default_timeout(int(os.environ.get('T03TO', '180000')))
        self.pg.on('pageerror', lambda e: self.errs.append('PAGEERROR ' + str(e)))
        self.pg.on('console', lambda m: self.cons.append(f'{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
        t = time.time()
        await self.pg.goto(BASE + ('?' + self.query if self.query else ''))
        await self.pg.wait_for_function("window.__game && __game.state==='title'", timeout=900000)
        self.loadT = time.time() - t
        await self.ev(GEOM); await self.ev(VGEOM); await self.ev(FREECAM)
        if start:
            await self.ev("document.querySelector('#intro .hit').click()")
            await self.pg.wait_for_function("__game.state==='drive'", timeout=300000)
            await self.ev(FREEZE)
        return self

    async def ev(self, js, arg=None):
        return await self.pg.evaluate(js, arg) if arg is not None else await self.pg.evaluate(js)

    async def step(self, n, ctl=None, stop=None):
        return await self.ev(STEP, [n, ctl, stop])

    async def raf(self):
        await self.pg.evaluate(RAF)

    async def shot(self, name, sub=''):
        await self.raf()
        d = f'{IMG}/{sub}' if sub else IMG
        os.makedirs(d, exist_ok=True)
        path = f'{d}/{name}.png'
        await self.pg.screenshot(path=path)
        return path

    async def cam(self, pos, look, fov=None):
        await self.ev(f"window.__cam({pos[0]},{pos[1]},{pos[2]},{look[0]},{look[1]},{look[2]},{fov or 0})")

    async def camBl(self, pos, look, fov=None):
        """พิกัด Blender (X, Y, Z) -> three (X, Z, -Y)"""
        await self.cam((pos[0], pos[2], -pos[1]), (look[0], look[2], -look[1]), fov)

    async def camOff(self):
        await self.ev("window.__camOff()")

    async def hud(self, on):
        await self.ev(f"(()=>{{for(const el of document.getElementById('app').children){{ if(el.id!=='stage') el.style.visibility='{ 'visible' if on else 'hidden'}'; }} return 1}})()")

    async def miny(self):
        return await self.ev(MINY)

    async def close(self):
        try:
            open('/home/claude/pim-3d/qa/reports/tester03_scripts/r4_console.log', 'a').write(f"== {sys.argv} {time.strftime('%T')}\n" + '\n'.join(self.cons[:60]) + '\n' + '\n'.join(self.errs[:20]) + '\n')
        except Exception:
            pass
        try:
            await self.b.close()
        except Exception:
            pass


def run(coro):
    async def main():
        async with async_playwright() as p:
            await coro(p)
    asyncio.run(main())

# ---- เร็วขึ้น: ปิดลูป RAF ของเกม แล้วเรนเดอร์เอง ----
NOLOOP = r"""(() => { const g = __game; if (!window.__lp) { window.__lp = g.loop.bind(g); g.loop = function () { if (window.__noloop) { requestAnimationFrame(() => g.loop()); return; } window.__lp(); }; }
  window.__noloop = true;
  // เรนเดอร์มุมเกมจริง (ใช้ updateCamera ของเกม) 2 ครั้งให้ภาพกระจกอัปเดต
  window.__rgame = (dt) => { g.updateCamera(dt ?? 1/60); g.world.follow(g.player.position); g.render(); g.render(); return 1; };
  // เรนเดอร์จากกล้องอิสระ (three coords) คืน dataURL jpeg; showPlayer = แสดงรถเรา+คนขี่
  window.__grab = (px, py, pz, lx, ly, lz, fov, showPlayer) => { const c = g.camera; const saveMode = g.camMode; const sp = c.position.clone(), sq = c.quaternion.clone(), sf = c.fov;
    const pv = g.player.visible, rv = g.player.userData.rider ? g.player.userData.rider.visible : true;
    g.camMode = 'free'; if (showPlayer) g.setRiderVisible(true);
    c.fov = fov || 60; c.updateProjectionMatrix(); c.position.set(px, py, pz); c.up.set(0, 1, 0); c.lookAt(lx, ly, lz);
    g.world.follow(g.player.position); g.render(); const url = g.renderer.domElement.toDataURL('image/jpeg', 0.9);
    g.camMode = saveMode; c.position.copy(sp); c.quaternion.copy(sq); c.fov = sf; c.updateProjectionMatrix();
    g.player.visible = pv; if (g.player.userData.rider) g.player.userData.rider.visible = rv; return url; };
  window.__grabGame = () => { window.__rgame(0); return g.renderer.domElement.toDataURL('image/jpeg', 0.9); };
  return 1; })()"""

import base64
def save_url(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(base64.b64decode(url.split(',', 1)[1]))
    return path

async def grab(t, path, pos, look, fov=60, showPlayer=True):
    url = await t.ev(f"window.__grab({pos[0]},{pos[1]},{pos[2]},{look[0]},{look[1]},{look[2]},{fov},{'true' if showPlayer else 'false'})")
    return save_url(url, path)

async def gshot(t, path, jpeg=False):
    """มุมเกม + HUD (page screenshot) หลังเรนเดอร์เอง"""
    await t.ev("window.__rgame(0)")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if jpeg:
        await t.pg.screenshot(path=path, type='jpeg', quality=88)
    else:
        await t.pg.screenshot(path=path)
    return path

# หลายกล้องในภาพเดียว (ตาราง cols x rows) อ่านภาพครั้งเดียว -> ตัดเป็นไฟล์ย่อยใน Python
MULTI = r"""(() => { const g = __game; const T = window.__THREE;
  window.__multi = (views, cols, rows) => { const r = g.renderer; const el = r.domElement; const W = el.width / r.getPixelRatio(), H = el.height / r.getPixelRatio();
    const tw = W / cols, th = H / rows; const saveMode = g.camMode; const pv = g.player.visible; const rid = g.player.userData.rider; const rv = rid ? rid.visible : true;
    r.setScissorTest(true); r.autoClear = true;
    views.forEach((v, i) => { const cx = (i % cols) * tw, cy = (rows - 1 - Math.floor(i / cols)) * th;
      r.setViewport(cx, cy, tw, th); r.setScissor(cx, cy, tw, th);
      let cam;
      if (v.game) { cam = g.camera; const a = cam.aspect; cam.aspect = tw / th; cam.updateProjectionMatrix(); g.setRiderVisible(saveMode !== 'pov' ? true : false);
        if (saveMode === 'pov') { g.player.visible = false; }
        r.render(g.scene, cam); cam.aspect = a; cam.updateProjectionMatrix(); }
      else { cam = new T.PerspectiveCamera(v.fov || 50, tw / th, 0.05, 900); cam.position.set(...v.p); cam.up.set(0, 1, 0); cam.lookAt(...v.l);
        g.setRiderVisible(v.player !== false); r.render(g.scene, cam); }
    });
    r.setScissorTest(false); r.setViewport(0, 0, W, H);
    g.camMode = saveMode; g.player.visible = pv; if (rid) rid.visible = rv;
    return el.toDataURL('image/jpeg', 0.9); };
  return 1; })()"""

from PIL import Image, ImageDraw
async def multi(t, views, cols, rows, names):
    """views: list of dict(p=[x,y,z], l=[x,y,z], fov) หรือ {'game':True} ; names: path ต่อ tile"""
    url = await t.ev("([v,c,r])=>window.__multi(v,c,r)", [views, cols, rows])
    tmp = '/tmp/_t03_multi.jpg'; save_url(url, tmp)
    im = Image.open(tmp); W, H = im.size; tw, th = W // cols, H // rows
    for i, n in enumerate(names):
        if not n: continue
        os.makedirs(os.path.dirname(n), exist_ok=True)
        im.crop(((i % cols) * tw, (i // cols) * th, (i % cols + 1) * tw, (i // cols + 1) * th)).save(n, quality=90)
    return names
