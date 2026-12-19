# tester02 r5: v9 in-game fidelity shots. One Chrome.
# pass 1: real drive POV 1280x720 (mirrors / shutters / edge line), pass 2: frozen camera sv_* + extra (960x720),
# pass 3: frozen POV 1280x720 with game fov, pass 4: camera-jump dome test.
import asyncio, sys, math, json
from playwright.async_api import async_playwright
OUT = '/home/claude/pim-3d/qa/reports/img/tester02_r5/'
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
 'sv_right': ((1.2, -4.0, 2.4), (31, 8, 3.0)),
 'tp_close': ((36.0, 4.0, 5.0), (60.0, 9.0, 5.5)),
 'police_close': ((-1.0, 14.0, 2.0), (6.0, 22.0, 1.8)),
 'far150': ((-3.0, -150.0, 2.4), (-30.0, -170.0, 3.0)),
 'hedge150_close': ((-3.0, -150.0, 1.6), (-9.0, -165.0, 1.0)),
 'lot_side': ((-3.0, -150.0, 2.4), (-25.0, -150.0, 4.0)),
 # v9 checks
 'uturn_nose': ((0.5, 16.0, 3.2), (9.2, 22.0, 0.2)),
 'pier_ring': ((3.0, 17.5, 1.5), (7.6, 20.7, 0.1)),
 'uturn_top': ((9.2, 6.0, 16.0), (9.2, 22.0, 0.0)),
 'uturn_from_far': ((20.5, 34.0, 2.2), (6.0, 14.0, 0.6)),
 'xwalk_pole': ((-3.5, -6.0, 1.6), (-8.2, 1.2, 2.4)),
 'pov_stop': ((1.2, -1.0, 1.38), (8, 20, 1.2)),
 'lot_roof_under': ((-6.0, -2.0, 1.6), (-22.0, 2.0, 4.5)),
 'pov_161': ((-2.4, -161.0, 1.45), (-2.0, -100.0, 2.6)),
 'stopline': ((-1.0, -9.0, 1.5), (-1.0, 2.0, 0.0)),
 'stopline_hi': ((-1.5, -9.0, 7.0), (-1.5, 0.0, 0.0)),
 'c1_top': ((-4.0, -22.0, 14.0), (-4.0, -8.0, 0.0)),
 'r_y60': ((20.0, 60.0, 2.4), (40.0, 72.0, 3.0)),
 'r_y100': ((20.0, 100.0, 2.4), (40.0, 112.0, 3.0)),
 'r_y140': ((20.0, 140.0, 2.4), (40.0, 152.0, 3.0)),
 'r_y180': ((20.0, 180.0, 2.4), (40.0, 192.0, 3.0)),
 'r_y220': ((20.0, 220.0, 2.4), (40.0, 232.0, 3.0)),
 'r_fwd100': ((20.0, 90.0, 2.4), (22.0, 200.0, 2.0)),
 'r_air': ((20.0, 60.0, 30.0), (24.0, 300.0, 0.0)),
 'l_air': ((-10.0, 0.0, 30.0), (-14.0, 200.0, 0.0)),
}
POV = {  # 1280x720 with game fov
 'pov_124': ((-2.4, -124.0, 1.45), (-2.0, -60.0, 1.6)),
 'pov_124L': ((-2.4, -124.0, 1.45), (-12.0, -105.0, 2.0)),
 'pov_112L': ((-2.4, -112.0, 1.45), (-12.0, -98.0, 2.0)),
 'pov_150edge': ((-4.0, -158.0, 1.45), (-5.0, -100.0, 0.6)),
 'pov_100edge': ((-4.0, -100.0, 1.45), (-5.5, -50.0, 0.4)),
 'pov_30edge': ((-4.0, -30.0, 1.45), (-6.5, 10.0, 0.4)),
 'pov_stop_720': ((1.2, -1.0, 1.38), (8, 20, 1.2)),
 'lookback_stop': ((1.0, -7.0, 1.5), (0.0, -60.0, 1.5)),
}
JUMP = {  # screenshot shortly after a camera jump (dome must follow at once)
 'jump_air150': ((-3.0, -150.0, 25.0), (-3.0, -60.0, 8.0)),
 'jump_lookback_air': ((0.0, -5.0, 25.0), (0.0, -150.0, 5.0)),
 'jump_far_end': ((0.0, -250.0, 3.0), (0.0, -400.0, 3.0)),
 'jump_lookback_stop': ((1.0, -7.0, 1.5), (0.0, -60.0, 1.5)),
}
def camjs(px, py, pz, lx, ly, lz, fov):
    return f"""(()=>{{const g=__game; g.v=0; g.pos.X={px}; g.pos.Y={py}; g.syncPlayer(); g.player.visible=false;
      g.camMode='none'; document.getElementById('hud').style.display='none'; for(const el of document.getElementById('app').children){{ if(el.id!=='stage') el.style.display='none'; }} if(!g._fz){{g._fz=1; g.update=function(){{}};}}
      const t=document.getElementById('touch'); if(t) t.style.display='none';
      const c=g.camera; c.fov={fov}; c.updateProjectionMatrix(); c.position.set({px},{pz},{-py}); c.up.set(0,1,0); c.lookAt({lx},{lz},{-ly});
      return g.state;}})()"""
async def shot(pg, name, **kw):
    await pg.screenshot(path=f'{OUT}{name}.png', timeout=180000, **kw); print('shot', name, flush=True)
async def main():
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else ['drive', 'sv', 'pov', 'jump']
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        pg = await b.new_page(viewport={'width':1280,'height':720})
        logs = []
        pg.on('pageerror', lambda e: logs.append('ERR '+str(e)))
        pg.on('console', lambda m: logs.append(m.type+': '+m.text) if m.type == 'error' else None)
        pg.set_default_timeout(180000)
        await pg.goto('http://localhost:8767/index.html?startY=-130')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=300000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_function("__game.state==='drive'", timeout=120000)
        fov0 = await pg.evaluate("__game.camera.fov"); print('game fov', fov0, 'mem', await pg.evaluate("JSON.stringify(__game.renderer.info.memory)"), flush=True)
        if 'drive' in only:
            # real riding POV: hold gas, keep balanced via game's own update loop
            await pg.evaluate("__game.input.btn.gas=1")
            for i in range(6):
                await pg.wait_for_timeout(2500)
                st = await pg.evaluate("JSON.stringify({st:__game.state,Y:+__game.pos.Y.toFixed(1),X:+__game.pos.X.toFixed(1),v:+(__game.v||0).toFixed(1)})")
                print('drive', i, st, flush=True)
                await shot(pg, f'drive_{i}')
            await pg.evaluate("__game.input.btn.gas=0")
        if 'sv' in only:
            await pg.set_viewport_size({'width':960,'height':720}); await pg.wait_for_timeout(1500)
            vf = 2*math.degrees(math.atan(math.tan(math.radians(45))*720/960))
            for n, ((px,py,pz),(lx,ly,lz)) in SHOT.items():
                js = camjs(px,py,pz,lx,ly,lz,vf)
                await pg.evaluate(js); await pg.wait_for_timeout(2500); await pg.evaluate(js); await pg.wait_for_timeout(800)
                await shot(pg, f'game_{n}')
        if 'pov' in only:
            await pg.set_viewport_size({'width':1280,'height':720}); await pg.wait_for_timeout(1500)
            for n, ((px,py,pz),(lx,ly,lz)) in POV.items():
                js = camjs(px,py,pz,lx,ly,lz,fov0)
                await pg.evaluate(js); await pg.wait_for_timeout(2500); await pg.evaluate(js); await pg.wait_for_timeout(800)
                await shot(pg, f'p720_{n}')
        if 'jump' in only:
            await pg.set_viewport_size({'width':1280,'height':720}); await pg.wait_for_timeout(1000)
            for n, ((px,py,pz),(lx,ly,lz)) in JUMP.items():
                await pg.evaluate(camjs(px,py,pz,lx,ly,lz,fov0)); await pg.wait_for_timeout(150)
                await shot(pg, n)
        print('\n'.join(logs[:20])); await b.close()
if __name__ == '__main__':
    asyncio.run(main())
