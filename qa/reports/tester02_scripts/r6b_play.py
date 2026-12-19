# tester02 r6: live gameplay under v10 light: drive to the stop line, choose screen, clip frames for A/B/C (lighting/shadow on cars only)
import asyncio, sys
from playwright.async_api import async_playwright
OUT='/home/claude/pim-3d/qa/reports/img/tester02_r6/'
async def main():
    key=sys.argv[1]; W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (1280,720)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
        pg = await b.new_page(viewport={'width':W,'height':H}); pg.set_default_timeout(180000)
        logs=[]; pg.on('pageerror', lambda e: logs.append('ERR '+str(e)))
        await pg.goto('http://localhost:8767/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=300000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_function("__game.state==='drive'", timeout=120000)
        await pg.wait_for_timeout(3000)
        await pg.screenshot(path=f'{OUT}play6b_{W}_drive.png')
        await pg.evaluate("(()=>{const g=__game; g.v=0; g.stopPos={X:1.0,Y:-5}; g.pos={X:1.0,Y:-5}; g.heading=0; g.resetToChoice(); return g.state;})()")
        await pg.wait_for_timeout(3000)
        await pg.screenshot(path=f'{OUT}play6b_{W}_choose.png')
        if key!='none':
            await pg.evaluate(f"__game.playAnim('{key}')"); await pg.wait_for_timeout(800)
            for i,t in enumerate([2.0, 2.0, 2.0, 2.0]):
                await pg.evaluate(f"(()=>{{const g=__game; for(let k=0;k<{int(t*60)};k++){{ if(g.state!=='anim')break; g.update(1/60); g.updateCamera(1/60);}} }})()")
                await pg.wait_for_timeout(1500)
                await pg.screenshot(path=f'{OUT}play6b_{W}_{key}{i}.png')
        print(await pg.evaluate("__game.state"), logs); await b.close()
asyncio.run(main())
