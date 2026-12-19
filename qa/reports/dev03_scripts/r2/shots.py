# dev03 r2: ถ่ายภาพก่อน/หลังเปลี่ยนโมเดลรถผู้เล่น+คนขี่  usage: python3 shots.py <port> <outdir> [only]
import asyncio, sys, json, os
from playwright.async_api import async_playwright
PORT, OUT = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3].split(',') if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True)
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info']
STEP = "(n)=>{const g=__game; for(let k=0;k<n;k++){ g.update(1/60); g.updateCamera(1/60);} }"

async def boot(b, w, h, startY=None):
    pg = await b.new_page(viewport={'width': w, 'height': h})
    pg.set_default_timeout(120000)
    logs = []
    pg.on('pageerror', lambda e: logs.append('ERR ' + str(e)))
    pg.on('console', lambda m: logs.append(m.text) if ('rror' in m.text or 'warn' in m.type) else None)
    q = f'?startY={startY}' if startY is not None else ''
    await pg.goto(f'http://localhost:{PORT}/index.html{q}')
    await pg.wait_for_function("window.__game && __game.state==='title'", timeout=180000)
    return pg, logs

async def start(pg):
    await pg.evaluate("document.querySelector('#intro .hit').click()")
    await pg.wait_for_function("__game.state==='drive'", timeout=30000)

async def ext_view(pg, name, off, look=0.8, fov=40):
    # กล้องอิสระมองรถผู้เล่น (ซ่อน HUD) off = [x,y,z] เทียบรถในทิศหัวรถ
    await pg.evaluate("""([off,look,fov])=>{const g=__game,T=__THREE; g.camMode='free'; g.setRiderVisible(true);
      const p=g.player.position.clone(); const q=g.player.quaternion; const o=new T.Vector3(...off).applyQuaternion(q);
      g.camera.position.copy(p).add(o); g.baseFov=fov; g.camera.fov=fov; g.camera.updateProjectionMatrix(); g.camera.lookAt(p.x,p.y+look,p.z);
      document.getElementById('hud').style.visibility='hidden'; const lm=document.getElementById('leanMeter'); if(lm) lm.style.visibility='hidden';}""", [off, look, fov])
    await pg.wait_for_timeout(700)
    await pg.screenshot(path=f'{OUT}/{name}.png')

async def metrics(pg, secs=4):
    return await pg.evaluate("""async (secs)=>{const g=__game; const r=g.renderer; let n=0; const t0=performance.now();
      await new Promise(res=>{function f(){n++; if(performance.now()-t0<secs*1000) requestAnimationFrame(f); else res();} requestAnimationFrame(f);});
      const ms=(performance.now()-t0)/n; const i=r.info;
      let tri=0, geo=new Set(), tex=new Set(); const scan=(o)=>o.traverse(m=>{ if(m.isMesh&&m.visible){ geo.add(m.geometry); const idx=m.geometry.index; tri+=(idx?idx.count:m.geometry.attributes.position.count)/3; [].concat(m.material).forEach(mm=>{for(const k in mm){const v=mm[k]; if(v&&v.isTexture) tex.add(v);}}); }});
      scan(g.player); const ptri=tri, pgeo=geo.size, ptex=[...tex].map(t=>t.image?(t.image.width+'x'+t.image.height):'?');
      tri=0; geo=new Set(); tex=new Set(); if(g.vmScene) scan(g.vmScene);
      return {frameMs:+ms.toFixed(1), fps:+(1000/ms).toFixed(1), drawCalls:i.render.calls, sceneTris:i.render.triangles, gpuGeometries:i.memory.geometries, gpuTextures:i.memory.textures,
        heapMB: performance.memory? +(performance.memory.usedJSHeapSize/1048576).toFixed(1):null, playerTris:Math.round(ptri), playerGeos:pgeo, playerTex:ptex, vmTris:Math.round(tri), vmGeos:geo.size, vmTex:[...tex].map(t=>t.image?(t.image.width+'x'+t.image.height):'?')};}""", secs)

def want(k): return ONLY is None or k in ONLY

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=ARGS)
        if want('pov'):
            pg, logs = await boot(b, 1280, 720, -120)
            await pg.screenshot(path=f'{OUT}/title.png')
            if await pg.evaluate("!!document.querySelector('#intro .intro-credit')"):
                await pg.evaluate("document.querySelector('#intro .intro-credit').click()")
                await pg.wait_for_timeout(400)
                await pg.screenshot(path=f'{OUT}/credits.png')
                await pg.evaluate("document.querySelector('#creditsReal [data-close]').click()")
                await pg.wait_for_timeout(300)
                res['credits_hidden_after_close'] = await pg.evaluate("document.getElementById('creditsReal').hidden && __game.state")
            await start(pg)
            await pg.evaluate("__game.hud.hint && document.getElementById('hint') && (document.getElementById('hint').hidden=true)")
            await pg.evaluate("__game.v=5")
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'{OUT}/pov_y-120.png')
            res['pov_metrics'] = await metrics(pg)
            await pg.evaluate("__game.pos.Y=-30; __game.pos.X=2.2; __game.v=6; __game.syncPlayer()")
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'{OUT}/pov_y-30.png')
            # หยุดรถ (เท้าแตะพื้น) แล้วดูจากข้าง
            await pg.evaluate("__game.v=0; __game.input.btn.brake=1")
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'{OUT}/pov_stopped.png')
            await pg.evaluate("__game.input.enabled=false; __game.state='paused'")
            for nm, off, look, fov in [('ext_front34', [1.6, 1.2, -2.4], 0.75, 40), ('ext_side', [3.2, 0.9, 0], 0.7, 36), ('ext_back34', [-1.6, 1.3, 2.6], 0.75, 40),
                                       ('ext_front', [0, 1.1, -3.2], 0.8, 36), ('ext_rider_close', [0.9, 1.4, -1.3], 1.05, 40), ('ext_top', [0.6, 3.4, 0.4], 0.6, 45), ('ext_chase', [3.0, 3.4, 6.4], 0.9, 60)]:
                await ext_view(pg, nm, off, look, fov)
            res['ext_metrics'] = await metrics(pg, 3)
            # มุมคนขี่ซูมแฮนด์: เรนเดอร์ view model ด้วยมุมแคบ
            await pg.evaluate("document.getElementById('hud').style.visibility=''; document.getElementById('leanMeter').style.visibility=''; __game.camMode='pov'; __game.resize(); __game.setRiderVisible(false); __game.state='drive'; __game.input.enabled=true; __game.input.btn.brake=0; __game.v=4")
            await pg.wait_for_timeout(800)
            await pg.evaluate("__game.vmCam.fov=36; __game.vmCam.rotation.x-=0.2; __game.vmCam.updateProjectionMatrix()")
            await pg.wait_for_timeout(800)
            await pg.screenshot(path=f'{OUT}/pov_zoom.png')
            await pg.evaluate("__game.vmCam.fov=(__game.vmView?__game.vmView.fov:64); __game.vmCam.rotation.x+=0.2; __game.vmCam.updateProjectionMatrix()")
            # ล้ม
            await pg.evaluate("__game.v=3; __game.phi=0.9; __game.fall()")
            await pg.evaluate(STEP, 24)
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=f'{OUT}/fall_pov.png')
            await pg.evaluate(STEP, 30)
            await pg.evaluate("__game._st=__game.state; __game.state='paused'")
            await ext_view(pg, 'fall_ext', [2.6, 1.4, -1.6], 0.3, 45)
            await ext_view(pg, 'fall_ext2', [-2.4, 1.2, 2.0], 0.3, 45)
            res['logs_pov'] = logs[:30]
            await pg.close()
        for kind in ['A', 'B', 'C']:
            if not want('clip' + kind): continue
            pg, logs = await boot(b, 1280, 720, -30)
            await start(pg)
            await pg.evaluate("(()=>{const g=__game; g.pos.X=1.5; g.pos.Y=-5.2; g.v=0; g.heading=0; g.phi=0; g.syncPlayer(); g.beginQuestion();})()")
            await pg.wait_for_function("__game.state==='choose'", timeout=60000)
            if kind == 'A':
                await pg.wait_for_timeout(1500)
                await pg.screenshot(path=f'{OUT}/choose.png')
            await pg.evaluate(f"__game.onChoose('{kind}')")
            await pg.wait_for_timeout(800)
            for i, t in enumerate([0.6, 1.4, 1.4, 1.4, 1.4, 1.4]):
                await pg.evaluate(f"(()=>{{const g=__game; for(let k=0;k<{int(t*60)};k++){{ if(g.state!=='anim')break; g.update(1/60); g.updateCamera(1/60);}} }})()")
                await pg.wait_for_timeout(900)
                await pg.screenshot(path=f'{OUT}/clip{kind}_{i}.png')
            res['logs_' + kind] = logs[:20]
            await pg.close()
        if want('mobile'):
            for (w, h, tag) in [(390, 844, 'm390x844'), (844, 390, 'm844x390')]:
                pg, logs = await boot(b, w, h, -30)
                await pg.screenshot(path=f'{OUT}/{tag}_title.png')
                if await pg.evaluate("!!document.querySelector('#intro .intro-credit')"):
                    await pg.evaluate("document.querySelector('#intro .intro-credit').click()")
                    await pg.wait_for_timeout(400)
                    await pg.screenshot(path=f'{OUT}/{tag}_credits.png')
                    await pg.evaluate("document.querySelector('#creditsReal [data-close]').click()")
                await start(pg)
                await pg.evaluate("__game.v=5")
                await pg.wait_for_timeout(1500)
                await pg.screenshot(path=f'{OUT}/{tag}_pov.png')
                await pg.evaluate("(()=>{const g=__game; g.pos.X=1.5; g.pos.Y=-5.2; g.v=0; g.heading=0; g.phi=0; g.syncPlayer(); g.beginQuestion();})()")
                await pg.wait_for_function("__game.state==='choose'", timeout=60000)
                await pg.wait_for_timeout(1200)
                await pg.screenshot(path=f'{OUT}/{tag}_choose.png')
                res['logs_' + tag] = logs[:10]
                await pg.close()
        await b.close()
    old = {}
    fn = f'{OUT}/metrics.json'
    if os.path.exists(fn): old = json.load(open(fn))
    old.update(res)
    json.dump(old, open(fn, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))
asyncio.run(main())
