import asyncio
from playwright.async_api import async_playwright
OUT='/home/claude/pim-3d/qa/reports/img/tester02_r2/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
        pg = await b.new_page(viewport={'width':1280,'height':720})
        await pg.goto('http://localhost:8767/index.html?startY=-60')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(3500)
        r = await pg.evaluate("""(()=>{const g=__game; g.update=function(){}; document.getElementById('hud').style.display='none';
          const c=g.camera; const P=g.player.position; const s=JSON.stringify({cam:[c.position.x,c.position.y,c.position.z],pl:[P.x,P.y,P.z]}); g.camMode='none';
          for(const el of document.getElementById('app').children){ if(el.id!=='stage') el.style.display='none'; }
          c.lookAt(c.position.x, c.position.y-0.62, c.position.z-0.55); return s;})()""")
        print(r)
        await pg.wait_for_timeout(2000)
        await pg.screenshot(path=OUT+'pov_neck_down.png')
        await pg.evaluate("(()=>{const g=__game,c=g.camera; c.position.x+=0.12; c.lookAt(c.position.x-0.12, c.position.y-0.62, c.position.z-0.5);})()")
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=OUT+'pov_neck_down_r.png')
        await b.close()
asyncio.run(main())
