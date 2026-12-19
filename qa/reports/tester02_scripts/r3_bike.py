import asyncio, sys, math
from playwright.async_api import async_playwright
OUT='/home/claude/pim-3d/qa/reports/img/tester02_r3/'
W,H=int(sys.argv[1]),int(sys.argv[2]); tag=sys.argv[3]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        pg = await b.new_page(viewport={'width':W,'height':H}, has_touch=(tag=='phone'), is_mobile=(tag=='phone'))
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html?startY=-60')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
        await pg.screenshot(path=f'{OUT}{tag}_title.png')
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(4000)
        await pg.screenshot(path=f'{OUT}{tag}_pov_hud.png')
        print(await pg.evaluate("JSON.stringify({st:__game.state,pos:__game.pos,fov:__game.camera.fov,cam:__game.camMode})"))
        await pg.evaluate("document.getElementById('hud').style.display='none'")
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=f'{OUT}{tag}_pov_clean.png')
        if tag=='phone': 
            await b.close(); return
        # freeze and orbit around player
        await pg.evaluate("(()=>{const g=__game; g.update=function(){}; g.camMode='none'; g.setRiderVisible(true); for(const el of document.getElementById('app').children){ if(el.id!=='stage') el.style.display='none'; } })()")
        views={'side_left':(-2.6,0.9,0),'front34':(-1.6,1.3,-2.4),'rear34':(1.5,1.4,2.6),'rear':(0,1.2,2.8),'front':(0,1.1,-2.8),'top_rear':(0.2,2.4,1.2)}
        for n,(dx,dy,dz) in views.items():
            await pg.evaluate(f"""(()=>{{const g=__game,p=g.player.position,c=g.camera; c.fov=40; c.updateProjectionMatrix();
              c.position.set(p.x+{dx},p.y+{dy},p.z+{dz}); c.lookAt(p.x,p.y+0.85,p.z);}})()""")
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'{OUT}{tag}_bike_{n}.png')
        print(await pg.evaluate("(()=>{const g=__game;const r=[];g.player.traverse(o=>{if(o.isMesh)r.push(o.name)});return r.slice(0,60).join(',')})()"))
        # actors (sedan A, moto B, sedan C) placed next to player for close inspection
        await pg.evaluate("""(()=>{const g=__game,p=g.player.position; const A=g.actors; let i=0;
          for(const k of ['carLeft','motoLeft','carOpposite']){ const a=A[k]; a.visible=true; a.position.set(p.x-1.5, 0, p.z+10+9*i); a.rotation.y=0; i++; } g.player.visible=false;})()""")
        for k,i in (('carLeft',0),('motoLeft',1),('carOpposite',2)):
            for vn,(dx,dy,dz) in {'front':(0,1.2,-4.2),'rear':(0,1.2,4.2),'side':(-4.5,1.0,0)}.items():
                await pg.evaluate(f"""(()=>{{const g=__game,a=g.actors['{k}'],c=g.camera; c.fov=40; c.updateProjectionMatrix();
                  c.position.set(a.position.x+{dx},a.position.y+{dy},a.position.z+{dz}); c.lookAt(a.position.x,a.position.y+0.7,a.position.z);}})()""")
                await pg.wait_for_timeout(900)
                await pg.screenshot(path=f'{OUT}{tag}_actor_{k}_{vn}.png')
        print('errs',errs[:5]); await b.close()
asyncio.run(main())
