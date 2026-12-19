# tester01 helper (คัดลอก/ดัดแปลงจาก qa/flow.py, qa/les3.py, qa/shot6.py)
import asyncio, json, time, os
from playwright.async_api import async_playwright

IMG = '/home/claude/pim-3d/qa/reports/img/tester01'
BASE = 'http://localhost:8765/index.html'
ARGS = ['--enable-precise-memory-info', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
os.makedirs(IMG, exist_ok=True)

# JS: วิ่ง update ตรงๆ (dt คงที่) พร้อมฟังก์ชันควบคุมต่อเฟรม ctl(g,k) คืนค่า false = หยุด
SIM = """(([ctlSrc, maxFrames, stopStates]) => {
  const g = __game; const ctl = eval(ctlSrc); let k = 0; const log = [];
  for (; k < maxFrames; k++) {
    const r = ctl(g, k, log);
    if (r === false) break;
    g.update(1/60);
    if (stopStates && stopStates.includes(g.state)) break;
  }
  g.updateCamera(1/60);
  return {k, state: g.state, X: +g.pos.X.toFixed(2), Y: +g.pos.Y.toFixed(2), v: +(g.v*3.6).toFixed(1), phi: +g.phi.toFixed(3),
          score: +g.score.toFixed(1), hearts: g.hearts, log: log.slice(0, 400)};
})"""


class T:
    def __init__(self, p, query='startY=-30', vw=1280, vh=720):
        self.p, self.query, self.vw, self.vh = p, query, vw, vh
        self.errs, self.cons = [], []

    async def open(self):
        self.b = await self.p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
        self.pg = await self.b.new_page(viewport={'width': self.vw, 'height': self.vh})
        self.pg.on('pageerror', lambda e: self.errs.append('PAGEERROR ' + str(e)))
        self.pg.on('console', lambda m: self.cons.append(f'{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
        self.pg.on('requestfailed', lambda r: self.errs.append('REQFAIL ' + r.url))
        t = time.time()
        await self.pg.goto(BASE + ('?' + self.query if self.query else ''))
        await self.pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
        self.loadT = time.time() - t
        return self

    async def start(self, wait_drive=True):
        await self.pg.evaluate("document.querySelector('#intro .hit').click()")
        if wait_drive:
            await self.pg.wait_for_function("__game.state==='drive'", timeout=30000)

    async def sim(self, ctl, frames=60 * 40, stop=None):
        return await self.pg.evaluate(SIM, [ctl, frames, stop])

    async def ev(self, js, arg=None):
        return await self.pg.evaluate(js, arg) if arg is not None else await self.pg.evaluate(js)

    async def shot(self, name, wait=1200):
        await self.pg.wait_for_timeout(wait)
        path = f'{IMG}/{name}.png'
        await self.pg.screenshot(path=path)
        return path

    async def ui(self):
        return await self.pg.evaluate("""(()=>{const t=id=>{const e=document.getElementById(id);return e?{hidden:e.hidden||getComputedStyle(e).display==='none',text:(e.innerText||'').trim().slice(0,300)}:null};
          return {state:__game.state, nav:t('nav'), warning:t('warning'), hint:t('hint'), caption:t('caption'), modal:t('modal'), ask:t('ask'), board:t('board'), lesson:t('lesson'), timer:t('timer'),
          hotspots:[...document.querySelectorAll('#hotspots .hotspot')].map(e=>({k:e.innerText, cls:e.className, vis:getComputedStyle(e).display!=='none' && !document.getElementById('hotspots').hidden, r:[...['left','top','width','height'].map(p=>parseInt(e.style[p]))]}))}})()""")

    async def close(self):
        await self.b.close()


async def stop_before_line(t, stopAt=-12, frames=60 * 40):
    """ขับตรงแล้วเบรกเมื่อ Y > stopAt จนเข้า question"""
    return await t.sim(f"(g,k)=>{{ g.input.btn.brake = g.pos.Y>{stopAt}?1:0; g.input.btn.accel=0; }}", frames, ['question', 'creep'])


def run(coro):
    async def main():
        async with async_playwright() as p:
            await coro(p)
    asyncio.run(main())
