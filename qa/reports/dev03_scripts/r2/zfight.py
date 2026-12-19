# dev03 r2: ซูมมุมคนขี่ที่หน้าปัด (เข็ม/หน้าปัด/ขอบ) และกระจกสองข้าง (ผิวกระจก/ขอบโครเมียม) 3 ตำแหน่งกล้องเยื้องกัน เพื่อหาการทับซ้อน (z-fighting)
import asyncio, sys, os
from playwright.async_api import async_playwright
PORT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 960, 'height': 720}); pg.set_default_timeout(120000)
        await pg.goto(f'http://localhost:{PORT}/index.html?startY=-120')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=180000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_function("__game.state==='drive'", timeout=30000)
        await pg.evaluate("(()=>{const g=__game; g.v=9; document.getElementById('hud').style.visibility='hidden'; document.getElementById('leanMeter').style.visibility='hidden'; document.getElementById('hint').hidden=true; g.input.enabled=false;})()")
        tg = await pg.evaluate("""(()=>{const g=__game,T=__THREE; const W=(o)=>{const v=o.getWorldPosition(new T.Vector3()); return [v.x,v.y,v.z];};
          const L=g.vmModel.getObjectByName('mirror_glass_L'), R=g.vmModel.getObjectByName('mirror_glass_R');
          return {gauge: W(g.gauge), L: L?W(L):null, R: R?W(R):null};})()""")
        print(tg)
        for nm, t, fov in [('gauge', tg['gauge'], 9), ('mirrorL', tg['L'], 11), ('mirrorR', tg['R'], 11)]:
            for k, (dx, dy) in enumerate([(0, 0), (0.012, 0.006), (-0.01, -0.008)]):
                await pg.evaluate("""([t,fov,dx,dy])=>{const g=__game,T=__THREE; const c=g.vmCam; g.setVmView(g.vmView); c.position.x+=dx; c.position.y+=dy;
                   c.fov=fov; c.updateProjectionMatrix(); c.lookAt(new T.Vector3(...t)); g.v=9;}""", [t, fov, dx, dy])
                await pg.wait_for_timeout(900)
                await pg.screenshot(path=f'{OUT}/z_{nm}_{k}.png')
        await b.close()
asyncio.run(main())
