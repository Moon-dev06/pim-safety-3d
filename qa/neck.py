import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':1280,'height':720})
        await pg.goto('http://localhost:8765/index.html?startY=-60')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=90000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(3500)
        if len(sys.argv)>1: await pg.evaluate(sys.argv[1])
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path='/tmp/neck.png')
        await b.close()
asyncio.run(main())
