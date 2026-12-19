# tester02 r6: v10 (afternoon sun az160) in-game shots, frozen camera. Fresh Chrome per call, context-loss listener.
# usage: python3 r6_shots.py name1,name2,... [tag]      (name 'ALL_SV' / 'ALL_POV' expand)
import asyncio, sys, math, json
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/pim-3d/qa/reports/tester02_scripts')
from r5_all import SHOT, POV, camjs
OUT = '/home/claude/pim-3d/qa/reports/img/tester02_r6/'
CAM = {}
for k, v in SHOT.items(): CAM[k] = (v[0], v[1], 90, 960, 720)
for k, v in POV.items(): CAM[k] = (v[0], v[1], None, 1280, 720)   # None = game fov
CAM.update({  # dev02_r5 check cameras (qa/dev02/r5/rcam.py)
 'police_v': ((2.0, 24.0, 1.8), (6.3, 34.4, 2.0), 90, 960, 720),
 'nose_far': ((1.0, 16.5, 1.6), (8.0, 9.0, 0.5), 90, 960, 720),
 'sv150_sign': ((-3.0, -150.0, 2.4), (-10.0, -161.0, 3.0), 60, 960, 720),
 'tp_line': ((30.0, 8.0, 3.0), (36.0, 3.0, 0.0), 90, 960, 720),
 'sv_uturn_fit': ((-7.0, 15.0, 2.5), (12.0, 22.0, 2.3), 90, 960, 720),
 'top_shadow': ((6.0, 10.0, 60.0), (6.0, 10.1, 0.0), 90, 960, 720),
 'pier_new': ((3.0, 14.0, 1.5), (9.2, 9.6, 1.5), 90, 960, 720),
 'pov_stop_d2': ((1.5, -2.0, 1.45), (4.0, 30.0, 1.2), 104.6, 1280, 720),
 'pov_m40': ((-2.4, -40.0, 1.45), (0.0, 20.0, 1.2), 104.6, 1280, 720),
 'chase': ((4.7, -5.0, 3.4), (2.8, 5.0, 0.7), 104.6, 1280, 720),
 'clipC': ((19.0, 10.0, 3.2), (8.0, 22.0, 0.8), 104.6, 1280, 720),
 'pov_m80': ((-2.4, -80.0, 1.45), (-1.0, -20.0, 1.4), 104.6, 1280, 720),
 'far_fwd_150': ((-2.4, -158.0, 1.45), (-1.0, 0.0, 3.0), 104.6, 1280, 720),
 'far_lookback': ((1.0, -2.0, 1.6), (-1.0, -250.0, 2.0), 104.6, 1280, 720),
 'far_fwd_stop': ((1.0, -2.0, 1.6), (1.0, 250.0, 3.0), 104.6, 1280, 720),
 'phone_stop': ((1.5, -2.0, 1.45), (4.0, 30.0, 1.2), None, 844, 390),
 'phone_m80': ((-2.4, -80.0, 1.45), (-1.0, -20.0, 1.4), None, 844, 390),
})
INIT = r"""(()=>{ window.__ctx={lost:0,restored:0};
 const og=HTMLCanvasElement.prototype.getContext;
 HTMLCanvasElement.prototype.getContext=function(t,a){ const c=og.call(this,t,a); if(c && /webgl/.test(t) && !this.__l){ this.__l=1;
   this.addEventListener('webglcontextlost',()=>{__ctx.lost++;}); this.addEventListener('webglcontextrestored',()=>{__ctx.restored++;}); } return c; };
})()"""
async def main():
    names = []
    for n in sys.argv[1].split(','):
        if n == 'ALL_SV': names += [k for k, v in CAM.items() if v[3] == 960]
        elif n == 'ALL_POV': names += [k for k, v in CAM.items() if v[3] == 1280]
        else: names.append(n)
    tag = sys.argv[2] if len(sys.argv) > 2 else 'g'
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        ctx = await b.new_context(viewport={'width':960,'height':720}); await ctx.add_init_script(INIT)
        pg = await ctx.new_page(); pg.set_default_timeout(180000)
        logs = []
        pg.on('pageerror', lambda e: logs.append('ERR '+str(e)))
        pg.on('console', lambda m: logs.append(m.type+': '+m.text) if m.type in ('error','warning') else None)
        await pg.goto('http://localhost:8767/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=300000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_function("__game.state==='drive'", timeout=120000)
        await pg.wait_for_timeout(1500)
        FOV = {}
        for (w,h) in [(844,390),(1280,720)]:
            await pg.set_viewport_size({'width':w,'height':h}); await pg.wait_for_timeout(1500)
            FOV[w] = await pg.evaluate("__game.camera.fov")
        print('game fov', FOV, flush=True)
        pg.on('framenavigated', lambda f: logs.append('NAVIGATED '+f.url) if f == pg.main_frame else None)
        info = await pg.evaluate("JSON.stringify({fog: __game.scene.fog && {c:__game.scene.fog.color.getHexString(), d:__game.scene.fog.density}, fov:__game.camera.fov})")
        print('info', info, flush=True)
        for n in names:
            (px,py,pz),(lx,ly,lz),hf,W,H = CAM[n]
            if pg.viewport_size['width'] != W or pg.viewport_size['height'] != H:
                await pg.set_viewport_size({'width':W,'height':H}); await pg.wait_for_timeout(1200)
            vf = FOV[W] if hf is None else 2*math.degrees(math.atan(math.tan(math.radians(hf/2))*H/W))
            js = camjs(px,py,pz,lx,ly,lz,vf)
            if not await pg.evaluate("!!window.__game && __game.state!=='title'"):
                print('PAGE RELOADED/LOST before', n, logs[-5:], flush=True); break
            await pg.evaluate(js); await pg.wait_for_timeout(2500); await pg.evaluate(js); await pg.wait_for_timeout(800)
            await pg.screenshot(path=f'{OUT}{tag}_{n}.png', timeout=180000)
            print('shot', n, await pg.evaluate("JSON.stringify({ctx:__ctx, mem:__game.renderer.info.memory})"), flush=True)
        print('\n'.join(logs[:20])); await b.close()
asyncio.run(main())
