import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':1280,'height':720})
        errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html?startY=-110')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=90000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_function("__game.state==='drive'", timeout=30000)
        # จำลองเร็ว: วิ่ง update ตรงๆ
        await pg.evaluate("""(()=>{const g=__game; g.addNpc(-1.6,-80,1,8); g.addNpc(-5.5,-70,1,8);
          for(let k=0;k<60*40;k++){ const Y=g.pos.Y; g.input.btn.brake = Y>-12?1:0; g.input.btn.accel = Y<-30?1:0; g.update(1/60); if(g.state!=='drive')break; }
          window.__s = g.state+' Y='+g.pos.Y.toFixed(1)+' npcs='+g.npcs.map(n=>(n.actor||'n')+':'+n.X.toFixed(1)+','+n.Y.toFixed(1)).join(' ');})()""")
        print(await pg.evaluate("window.__s"))
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path='/tmp/flow1.png')
        await pg.wait_for_timeout(3000)
        await pg.screenshot(path='/tmp/flow2.png')
        print(errs)
        await b.close()
asyncio.run(main())
