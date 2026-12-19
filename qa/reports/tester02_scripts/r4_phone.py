# tester02 r4: phone landscape 844x390 (R-50 hint vs lean bar/hands, mirror size) + desk 1280x720 same moments; bike/actors 1.5 m (desk only)
import asyncio, sys
from playwright.async_api import async_playwright
OUT = '/home/claude/pim-3d/qa/reports/img/tester02_r4/'
W, H, tag = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
BOX = r"""(()=>{const out={}; for(const sel of ['#hud','.hint','#hint','#lean','.lean','#touch','#speed','.speedo','#board','#ask']){ document.querySelectorAll(sel).forEach((e,i)=>{ const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); if(r.width>0&&cs.display!=='none'&&cs.visibility!=='hidden'&&!e.hidden) out[sel+i]=[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom), (e.textContent||'').trim().slice(0,40)]; }); }
 if(__game.leanMeter){const r=__game.leanMeter.getBoundingClientRect(); out.leanMeter=[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom),String(!__game.leanMeter.hidden)];}
 return JSON.stringify(out);})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        ph = tag == 'phone'
        pg = await b.new_page(viewport={'width':W,'height':H}, has_touch=ph, is_mobile=ph, device_scale_factor=1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html?startY=-60')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=240000)
        await pg.screenshot(path=f'{OUT}{tag}_title.png')
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=f'{OUT}{tag}_topic.png')
        await pg.wait_for_function("__game.state==='drive'", timeout=60000)
        for t in (300, 2500, 5500, 7500):
            await pg.wait_for_timeout(t - (0 if t == 300 else prev))
            prev = t
            await pg.screenshot(path=f'{OUT}{tag}_drive_{t}ms.png')
            print(t, await pg.evaluate(BOX), await pg.evaluate("JSON.stringify({st:__game.state,Y:__game.pos.Y.toFixed(1),mode:__game.input.mode,touch:__game.touch})"), flush=True)
        # drive to stop line then question/choose (screens owned by tester03 but needed for mirror/overlap)
        r = await pg.evaluate("""(()=>{const g=__game; let k=0; for(;k<60*60;k++){ g.input.btn.brake = g.pos.Y>-9?1:0; g.input.btn.gas = g.pos.Y<=-9?1:0; g.update(1/60); if(g.state!=='drive'&&g.state!=='creep')break; } return g.state+' k'+k+' Y'+g.pos.Y.toFixed(1)+' X'+g.pos.X.toFixed(1)})()""")
        print('stop', r, flush=True)
        try:
            await pg.wait_for_function("__game.state==='choose'", timeout=20000)
        except Exception as e:
            print('no choose', await pg.evaluate('__game.state'))
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=f'{OUT}{tag}_choose.png'); print('choose', await pg.evaluate(BOX), flush=True)
        print('errs', errs[:5]); await b.close()
asyncio.run(main())
