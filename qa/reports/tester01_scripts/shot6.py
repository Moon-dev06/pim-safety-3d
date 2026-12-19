import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':1280,'height':720})
        logs=[]
        pg.on('pageerror', lambda e: logs.append('ERR '+str(e)))
        pg.on('console', lambda m: logs.append(m.text) if 'anim' in m.text or 'rror' in m.text else None)
        await pg.goto('http://localhost:8765/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=90000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(5000)
        await pg.screenshot(path='/tmp/v1.png')
        # ข้ามไปช่วงคำถามทันที
        await pg.evaluate("__game.pos.Y=-3; __game.v=0.1; __game.input.btn.brake=1")
        await pg.wait_for_function("__game.state==='choose'", timeout=60000)
        await pg.evaluate("__game.input.btn.brake=0")
        # เร่งเวลา: เรียก update ตรงๆ ให้แอนิเมชันเดินแบบ dt คงที่ แล้วถ่ายภาพเป็นช่วง
        await pg.evaluate("__game.onChoose('" + sys.argv[1] + "')")
        await pg.wait_for_timeout(800)
        for i,t in enumerate([2.5, 2.5, 2.0, 1.6, 1.6]):
            await pg.evaluate(f"(()=>{{const g=__game; for(let k=0;k<{int(t*60)};k++){{ if(g.state!=='anim')break; g.update(1/60); g.updateCamera(1/60);}} }})()")
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'/tmp/a{i}.png')
        logs.append(await pg.evaluate("__game.state+' hitT='+(__game.anim&&__game.anim.hitT)"))
        print('\n'.join(logs)); await b.close()
asyncio.run(main())
