# tester02 r5: re-shoot with a fresh Chrome and a WebGL context-loss listener, to separate real scene faults
# from black frames caused by lost lightmap textures. argv[1] = comma list of shot names, argv[2] = tag,
# argv[3] = 'keep' to make ImageBitmap.close() a no-op (test only, to see whether black comes from re-upload of closed bitmaps)
import asyncio, sys, math, json
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/pim-3d/qa/reports/tester02_scripts')
from r5_all import SHOT, POV, JUMP, camjs
OUT = '/home/claude/pim-3d/qa/reports/img/tester02_r5/'
INIT = r"""(()=>{ window.__ctx={lost:0,restored:0,ev:[]};
 const og=HTMLCanvasElement.prototype.getContext;
 HTMLCanvasElement.prototype.getContext=function(t,a){ const c=og.call(this,t,a); if(c && /webgl/.test(t) && !this.__l){ this.__l=1;
   this.addEventListener('webglcontextlost',()=>{__ctx.lost++; __ctx.ev.push('lost@'+performance.now().toFixed(0));});
   this.addEventListener('webglcontextrestored',()=>{__ctx.restored++; __ctx.ev.push('restored@'+performance.now().toFixed(0));}); } return c; };
 if (KEEP && window.ImageBitmap) ImageBitmap.prototype.close=function(){ window.__closed=(window.__closed||0)+1; };
})()"""
async def main():
    names = sys.argv[1].split(','); tag = sys.argv[2]; keep = len(sys.argv) > 3 and sys.argv[3] == 'keep'
    ALL = {**{k: ('sv', v) for k, v in SHOT.items()}, **{k: ('pov', v) for k, v in POV.items()}, **{k: ('jump', v) for k, v in JUMP.items()}}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        ctx = await b.new_context(viewport={'width':960,'height':720})
        await ctx.add_init_script(INIT.replace('KEEP', 'true' if keep else 'false'))
        pg = await ctx.new_page(); pg.set_default_timeout(180000)
        logs = []
        pg.on('pageerror', lambda e: logs.append('ERR '+str(e)))
        pg.on('console', lambda m: logs.append(m.type+': '+m.text) if m.type in ('error','warning') else None)
        await pg.goto('http://localhost:8767/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=300000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_function("__game.state==='drive'", timeout=120000)
        fov0 = await pg.evaluate("__game.camera.fov")
        for n in names:
            kind, ((px,py,pz),(lx,ly,lz)) = ALL[n]
            W, H = (960, 720) if kind == 'sv' else (1280, 720)
            if pg.viewport_size['width'] != W:
                await pg.set_viewport_size({'width':W,'height':H}); await pg.wait_for_timeout(1000)
            vf = 2*math.degrees(math.atan(math.tan(math.radians(45))*720/960)) if kind == 'sv' else fov0
            js = camjs(px,py,pz,lx,ly,lz,vf)
            if kind == 'jump':
                await pg.evaluate(js); await pg.wait_for_timeout(150)
            else:
                await pg.evaluate(js); await pg.wait_for_timeout(2500); await pg.evaluate(js); await pg.wait_for_timeout(800)
            await pg.screenshot(path=f'{OUT}{tag}_{n}.png', timeout=180000)
            print('shot', n, await pg.evaluate("JSON.stringify({ctx:__ctx, closed:window.__closed||0, mem:__game.renderer.info.memory})"), flush=True)
        print('\n'.join(logs[:20])); await b.close()
asyncio.run(main())
