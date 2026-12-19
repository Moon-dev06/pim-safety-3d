# PM03 r3: ตรวจซ้ำแบบลูปเวลาจริง (ไม่ freeze) — กระจก POV ตอนหน้าเลือกบนมือถือ + ข้อความล้ม/คำแนะนำบนคอม
import asyncio, json, sys, os
from playwright.async_api import async_playwright
TAG = sys.argv[1]
IMG = '/home/claude/pim-3d/qa/reports/img/PM03_r3/real'
os.makedirs(IMG, exist_ok=True)
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
VP = {'desk': dict(viewport={'width': 1280, 'height': 720}),
      'phone': dict(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)}[TAG]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
        pg = await (await b.new_context(**VP)).new_page(); pg.set_default_timeout(180000)
        await pg.route(lambda u: 'fonts.g' in u, lambda r: r.abort())
        await pg.goto('http://localhost:8771/index.html?startY=-40', timeout=180000)
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=240000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_function("!document.getElementById('board').hidden", timeout=30000)
        await pg.screenshot(path=f'{IMG}/{TAG}_topic.png', timeout=180000)
        await pg.wait_for_function("__game.state==='drive'", timeout=60000)
        if False:
            # ล้มด้วยปุ่มซ้ายค้าง (ลูปจริง) แล้วถ่ายข้อความทันที
            await pg.evaluate("__game.input.btn.left=1")
            await pg.wait_for_function("__game.state==='fallen'", timeout=120000)
            await pg.evaluate("__game.input.btn.left=0")
            await pg.screenshot(path=f'{IMG}/{TAG}_fallen.png', timeout=180000)
            print('FALL warn', await pg.evaluate("[document.getElementById('warning').hidden, document.getElementById('warning').innerText]"), flush=True)
            await pg.wait_for_function("__game.state==='drive'", timeout=120000)
        await pg.evaluate("(()=>{const g=__game; const f=()=>{ if(g.state==='drive'){ g.input.btn.brake = g.pos.Y>-16?1:0; } else g.input.btn.brake=0; if(g.state!=='choose') requestAnimationFrame(f); }; f(); })()")
        await pg.wait_for_function("__game.state==='choose'", timeout=240000)
        await pg.evaluate("__game.input.btn.brake=0")
        await pg.wait_for_timeout(800)
        print('MIRRORS visible at choose', await pg.evaluate("__game.vmMirrors && __game.vmMirrors.visible"), await pg.evaluate("[__game.pos.X, __game.pos.Y]"), flush=True)
        await pg.screenshot(path=f'{IMG}/{TAG}_choose_realloop.png', timeout=180000)
        # หมดเวลา (ลูปจริง)
        await pg.wait_for_function("__game.state==='modal'", timeout=240000)
        await pg.wait_for_timeout(1200)
        print('TIMEOUT modal', await pg.evaluate("document.getElementById('modal').innerText"), flush=True)
        await pg.screenshot(path=f'{IMG}/{TAG}_timeout.png', timeout=180000)
        await b.close()
asyncio.run(main())
