import asyncio, sys, json, math
from playwright.async_api import async_playwright
SHOT = {
 'sv_forward': ((-4.2, -4.0, 2.4), (-9.38, 15.32, 2.4)),
 'sv_left': ((-4.2, -4.0, 2.4), (-23.52, 1.18, 2.6)),
 'sv_65r': ((-4.2, -65.0, 2.4), (15.4, -68.5, 2.8)),
 'sv_150': ((-3.0, -150.0, 2.4), (-2.0, -170.0, 2.3)),
 'sv_65': ((-4.2, -65.0, 2.4), (-7.0, -85.0, 3.4)),
 'sv_back': ((-4.2, -4.0, 2.4), (-17.06, -19.32, 3.4)),
 'sv_tyreplus': ((28.7, 1.3, 2.5), (47.2, 8.8, 4.0)),
 'sv_uturn': ((-2.5, 25.5, 2.5), (17.5, 27.5, 2.2)),
 'sv_soi32': ((-4.2, -30.0, 2.4), (-23.0, -36.5, 2.8)),
 'tp_close': ((36.0, 4.0, 5.0), (60.0, 9.0, 5.5)),
 'police_close': ((-1.0, 14.0, 2.0), (6.0, 22.0, 1.8)),
 'sv_right': ((1.2, -4.0, 2.4), (31, 8, 3.0)),
}
OUT='/home/claude/pim-3d/qa/reports/img/tester02_r2/'
W,H = int(sys.argv[1]) if len(sys.argv)>1 else 960, int(sys.argv[2]) if len(sys.argv)>2 else 720
names = sys.argv[3].split(',') if len(sys.argv)>3 else list(SHOT)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        pg = await b.new_page(viewport={'width':W,'height':H})
        await pg.add_init_script(path='/home/claude/pim-3d/qa/reports/tester02_scripts/r2_initmem.js')
        logs=[]
        pg.on('pageerror', lambda e: logs.append('ERR '+str(e)))
        pg.on('console', lambda m: logs.append(m.type+': '+m.text) if m.type in ('error','warning') else None)
        await pg.goto('http://localhost:8767/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(4000)
        print('state', await pg.evaluate("__game.state"), await pg.evaluate("JSON.stringify({pos:__game.pos, npcs:(__game.npcs||[]).length})"))
        # horizontal FOV 90 -> vertical
        vf = 2*math.degrees(math.atan(math.tan(math.radians(45))*H/W))
        for n in names:
            (px,py,pz),(lx,ly,lz) = SHOT[n]
            js = f"""(()=>{{const g=__game; g.v=0; g.pos.X={px}; g.pos.Y={py}; g.syncPlayer(); g.player.visible=false;
              g.camMode='none'; document.getElementById('hud').style.display='none'; for(const el of document.getElementById('app').children){{ if(el.id!=='stage') el.style.display='none'; }} if(!g._fz){{g._fz=1; g.update=function(){{}};}}
              const t=document.getElementById('touch'); if(t) t.style.display='none';
              const c=g.camera; c.fov={vf}; c.updateProjectionMatrix(); c.position.set({px},{pz},{-py}); c.up.set(0,1,0); c.lookAt({lx},{lz},{-ly});
              return g.state;}})()"""
            await pg.evaluate(js)
            await pg.wait_for_timeout(2500)
            await pg.evaluate(js)
            await pg.wait_for_timeout(800)
            await pg.screenshot(path=f'{OUT}game_{n}_{W}x{H}.png')
            print('shot', n)
        print('\n'.join(logs[:20])); await b.close()
asyncio.run(main())
