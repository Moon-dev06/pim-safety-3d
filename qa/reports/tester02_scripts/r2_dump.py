import asyncio, sys
from playwright.async_api import async_playwright
JS=r"""(()=>{const g=__game; const T=window.__THREE; const out=[]; g.player.updateMatrixWorld(true);
 g.player.traverse(o=>{ if(o.isMesh||o.isSkinnedMesh){ const b=new (T?T.Box3:Object)(); let s='';
   try{ o.geometry.computeBoundingBox(); const bb=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); s=[bb.min.x,bb.min.y,bb.min.z,bb.max.x,bb.max.y,bb.max.z].map(v=>v.toFixed(2)).join(','); }catch(e){s='?'}
   out.push((o.isSkinnedMesh?'S ':'M ')+o.name+' mat='+(o.material&&o.material.name)+' vis='+o.visible+' bb='+s);}
   if(o.isBone && /hand|wrist|head|neck/i.test(o.name)){ const p=new o.position.constructor(); o.getWorldPosition(p); out.push('B '+o.name+' '+[p.x,p.y,p.z].map(v=>v.toFixed(3)).join(','));}
   if(!o.isMesh && !o.isBone && o.name) out.push('N '+o.name);
 });
 out.push('keys '+Object.keys(g).filter(k=>/grip|rider|hand|helmet|GRIP/i.test(k)).join(','));
 out.push('THREE '+(!!T)); return out.join('\n');})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
        pg = await b.new_page(viewport={'width':640,'height':360})
        await pg.goto('http://localhost:8767/index.html?startY=-60')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=150000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(3000)
        await pg.evaluate("(()=>{const g=__game; g.update=function(){}; g.setRiderVisible(true);})()")
        print(await pg.evaluate(JS)); await b.close()
asyncio.run(main())
