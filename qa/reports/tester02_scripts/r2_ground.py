import asyncio
from playwright.async_api import async_playwright
OUT='/home/claude/pim-3d/qa/reports/img/tester02_r2/'
JS="""(()=>{const g=__game; const T=window.__THREE; const out=[];
 const list=[...(g.npcs||[]).map((n,i)=>['npc'+i+':'+(n.kind||n.type||''),n.obj]), ...Object.entries(g.actors||{}).map(([k,v])=>['actor:'+k,v]), ['player',g.player]];
 for(const [k,o] of list){ if(!o) continue; o.updateMatrixWorld(true); let mn=1e9, mx=-1e9, vis=o.visible;
   o.traverse(m=>{ if(m.isMesh && m.geometry){ m.geometry.computeBoundingBox(); const b=m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld); mn=Math.min(mn,b.min.y); mx=Math.max(mx,b.max.y);} });
   out.push(k+' vis='+vis+' minY='+mn.toFixed(3)+' maxY='+mx.toFixed(2)+' pos='+o.position.x.toFixed(1)+','+o.position.z.toFixed(1)); }
 return out.join('\\n');})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        pg = await b.new_page(viewport={'width':960,'height':540})
        await pg.add_init_script(path='/home/claude/pim-3d/qa/reports/tester02_scripts/r2_initmem.js')
        await pg.goto('http://localhost:8767/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(3000)
        print('--drive'); print(await pg.evaluate(JS))
        await pg.evaluate("__game.pos.Y=-3; __game.v=0.1; __game.input.btn.brake=1")
        try:
            await pg.wait_for_function("__game.state==='choose'", timeout=60000)
        except Exception as e: print('nochoose', await pg.evaluate("__game.state"))
        await pg.evaluate("__game.input.btn.brake=0")
        print('--choose', await pg.evaluate("__game.state")); print(await pg.evaluate(JS))
        await pg.evaluate("(()=>{const g=__game; g.update=function(){}; g.camMode='none'; for(const el of document.getElementById('app').children){ if(el.id!=='stage') el.style.display='none'; } const c=g.camera,p=g.player.position; c.fov=60; c.updateProjectionMatrix(); c.position.set(p.x-6,p.y+3.5,p.z+5); c.lookAt(p.x+4,p.y+0.5,p.z-8);})()")
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path=OUT+'choose_overview.png')
        await b.close()
asyncio.run(main())
