# tester02 r7: v11c fidelity shots on the 8790 build (dist-real). Frozen camera. Fresh Chrome per call.
# usage: python3 r7_shots.py name1,name2,...|GROUP [tag]
import asyncio, sys, math
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/pim-3d/qa/reports/tester02_scripts')
from r5_all import SHOT, camjs
OUT = '/home/claude/pim-3d/qa/reports/img/tester02_r7/'
URL = 'http://localhost:8790/index.html?startY=-30'
CAM = {}
for k in ['sv_forward','sv_left','sv_back','sv_65','sv_65r','sv_150','sv_tyreplus','sv_uturn','sv_soi32','sv_right']:
    CAM[k] = (SHOT[k][0], SHOT[k][1], 90, 960, 720)
G = {'sv': [k for k in CAM]}
# riding POV every 20 m on our side (game fov, 1280x720), look 60 m ahead slightly right of lane
G['ride'] = []
for y in range(-172, 0, 20):
    n = f'ride_{y}'; CAM[n] = ((-2.4, y, 1.45), (-1.6, y+60, 1.6), None, 1280, 720); G['ride'].append(n)
CAM['ride_stop'] = ((1.2, -1.0, 1.38), (8, 20, 1.2), None, 1280, 720); G['ride'].append('ride_stop')
CAM['ride_uturn'] = ((7.0, 15.0, 1.45), (13.0, 30.0, 1.4), None, 1280, 720); G['ride'].append('ride_uturn')
# beyond the U-turn on our side, looking forward
G['beyond'] = []
for y in [20, 40, 60, 100, 140]:
    n = f'beyond_{y}'; CAM[n] = ((-2.4, y, 1.45), (-1.6, y+60, 1.6), None, 1280, 720); G['beyond'].append(n)
# oncoming side, riding -Y (after U-turn) every 20 m
G['opp'] = []
for y in range(40, -121, -20):
    n = f'opp_{y}'; CAM[n] = ((17.5, y, 1.45), (16.8, y-60, 1.6), None, 1280, 720); G['opp'].append(n)
for y in [160, 140]:
    n = f'opp_{y}'; CAM[n] = ((17.5, y, 1.45), (16.8, y-60, 1.6), None, 1280, 720); G['opp'].append(n)
# far views
CAM.update({
 'far_start': ((-2.4, -172.0, 1.45), (-1.6, 0.0, 3.0), None, 1280, 720),
 'far_start_z': ((-2.4, -172.0, 1.45), (-1.0, 0.0, 3.5), 30, 1280, 720),
 'far_start_z2': ((-2.4, -172.0, 1.45), (3.0, 150.0, 6.0), 18, 1280, 720),
 'far_lookback': ((-2.4, -150.0, 1.6), (-1.5, -400.0, 3.0), None, 1280, 720),
 'far_stop_fwd': ((1.0, -2.0, 1.6), (1.0, 250.0, 3.0), None, 1280, 720),
 'far_opp_back': ((17.5, 40.0, 1.6), (17.0, -250.0, 4.0), None, 1280, 720),
})
G['far'] = ['far_start','far_start_z','far_start_z2','far_lookback','far_stop_fwd','far_opp_back']
# lamps / station / glow / plan views
CAM.update({
 'lamp_L_m49': ((-3.0, -60.0, 2.0), (-6.45, -48.6, 6.5), 70, 960, 720),
 'lamp_L_m127': ((-3.0, -138.0, 2.0), (-6.45, -127.0, 6.5), 70, 960, 720),
 'lamp_L_1': ((-3.5, -10.0, 2.0), (-6.45, 1.2, 6.5), 70, 960, 720),
 'lamp_R_m48': ((19.0, -60.0, 2.0), (24.95, -48.1, 6.5), 70, 960, 720),
 'lamp_row_L': ((-4.5, -175.0, 2.0), (-6.5, -20.0, 5.5), 50, 960, 720),
 'lamp_row_R': ((21.0, 40.0, 2.0), (24.5, -120.0, 5.5), 50, 960, 720),
 'station_far': ((17.0, -120.0, 1.6), (34.0, -210.0, 14.0), 70, 960, 720),
 'station_side': ((-2.4, -175.0, 1.6), (34.0, -210.0, 12.0), 70, 960, 720),
 'station_air': ((0.0, -150.0, 40.0), (34.0, -215.0, 8.0), 70, 960, 720),
 'pink_view': ((18.0, -40.0, 1.6), (27.0, -120.0, 13.0), 70, 960, 720),
 'glow_shop_L': ((-4.0, -125.0, 1.6), (-12.0, -105.0, 2.8), 70, 960, 720),
 'glow_booth': ((-1.0, 14.0, 2.0), (6.0, 22.0, 2.5), 90, 960, 720),
 'glow_tp': ((28.7, 1.3, 2.5), (47.2, 8.8, 4.0), 90, 960, 720),
 'glow_shop_R': ((17.0, 85.0, 1.6), (32.0, 100.0, 3.0), 70, 960, 720),
 'plan_uturn2': ((9.0, -103.0, 45.0), (9.0, -102.9, 0.0), 70, 960, 720),
 'plan_opp3': ((14.0, 150.0, 55.0), (14.0, 150.1, 0.0), 70, 960, 720),
 'plan_soi32': ((-10.0, -31.0, 45.0), (-10.0, -30.9, 0.0), 70, 960, 720),
 'plan_uturn': ((9.0, 15.0, 55.0), (9.0, 15.1, 0.0), 80, 960, 720),
 'air_road': ((5.0, -200.0, 60.0), (8.0, 0.0, 0.0), 70, 960, 720),
})
G['lamp'] = ['lamp_L_m49','lamp_L_m127','lamp_L_1','lamp_R_m48','lamp_row_L','lamp_row_R']
G['stn'] = ['station_far','station_side','station_air','pink_view']
G['glow'] = ['glow_shop_L','glow_booth','glow_tp','glow_shop_R']
G['plan'] = ['plan_uturn2','plan_opp3','plan_soi32','plan_uturn','air_road']
INIT = r"""(()=>{ window.__ctx={lost:0};
 const og=HTMLCanvasElement.prototype.getContext;
 HTMLCanvasElement.prototype.getContext=function(t,a){ const c=og.call(this,t,a); if(c && /webgl/.test(t) && !this.__l){ this.__l=1;
   this.addEventListener('webglcontextlost',()=>{__ctx.lost++;}); } return c; };
})()"""
async def main():
    names = []
    for n in sys.argv[1].split(','):
        names += G.get(n, [n])
    tag = sys.argv[2] if len(sys.argv) > 2 else 'g'
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        ctx = await b.new_context(viewport={'width':1280,'height':720}); await ctx.add_init_script(INIT)
        pg = await ctx.new_page(); pg.set_default_timeout(240000)
        logs = []
        pg.on('pageerror', lambda e: logs.append('ERR '+str(e)))
        await pg.goto(URL)
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=400000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_function("__game.state==='drive'", timeout=200000)
        await pg.wait_for_timeout(1500)
        FOV = {1280: await pg.evaluate("__game.camera.fov")}
        print('fov', FOV, flush=True)
        for n in names:
            (px,py,pz),(lx,ly,lz),hf,W,H = CAM[n]
            if pg.viewport_size['width'] != W:
                await pg.set_viewport_size({'width':W,'height':H}); await pg.wait_for_timeout(1200)
            vf = FOV.get(W, 60) if hf is None else 2*math.degrees(math.atan(math.tan(math.radians(hf/2))*H/W))
            js = camjs(px,py,pz,lx,ly,lz,vf)
            await pg.evaluate(js); await pg.wait_for_timeout(2500); await pg.evaluate(js); await pg.wait_for_timeout(800)
            await pg.screenshot(path=f'{OUT}{tag}_{n}.png', timeout=240000)
            print('shot', n, await pg.evaluate("JSON.stringify(__ctx)"), flush=True)
        print('\n'.join(logs[:10])); await b.close()
asyncio.run(main())
