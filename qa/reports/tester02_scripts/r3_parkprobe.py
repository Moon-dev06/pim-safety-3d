# measure parked props (city/dmax/hiace) minY vs ground under them (raycast)
import asyncio
from playwright.async_api import async_playwright
JS=r"""(()=>{const g=__game,s=g.scene; const V=g.camera.position.constructor; const out=[];
 const R=new (g.__R||Object)(); return 'x';})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
        pg=await b.new_page(viewport={'width':480,'height':270})
        await pg.goto('http://localhost:8767/index.html?startY=-60')
        await pg.wait_for_function("window.__game && __game.state==='title'",timeout=150000)
        r=await pg.evaluate(r"""(()=>{const g=__game,s=g.scene; const V=g.camera.position.constructor; const out=[]; const ground=[];
          s.updateMatrixWorld(true);
          s.traverse(o=>{ if(o.isMesh && /chunk/i.test(o.name||'')) ground.push(o); });
          const tgt=[[6.824,-55.5],[11.776,-60.0],[7.008,-62.0],[11.592,-48.0],[6.802,-39.984]];
          // find prop roots near those XY
          for(const [X,Y] of tgt){ let best=null,bd=1e9; s.traverse(o=>{ if(o.parent===s||o.parent&&o.parent.parent===s){ const p=new V(); o.getWorldPosition(p); const d=Math.hypot(p.x-X,p.z+Y); if(d<bd && d<1.5 && !/chunk/i.test(o.name||'')){bd=d;best=o;} } });
            if(!best){out.push(X+','+Y+' notfound'); continue;}
            let mn=1e9; best.traverse(m=>{ if(m.isMesh){ const pa=m.geometry.attributes.position; const v=new V(); for(let i=0;i<pa.count;i+=3){ v.fromBufferAttribute(pa,i).applyMatrix4(m.matrixWorld); if(v.y<mn) mn=v.y; } } });
            // ground: highest chunk vertex within 0.6m of XY
            let gy=-1e9; for(const m of ground){ const pa=m.geometry.attributes.position; const v=new V(); for(let i=0;i<pa.count;i++){ v.fromBufferAttribute(pa,i).applyMatrix4(m.matrixWorld); if(Math.abs(v.x-X)<1.0 && Math.abs(-v.z-Y)<1.0 && v.y<1.0 && v.y>gy) gy=v.y; } }
            out.push(`${best.name} @${X},${Y} minY=${mn.toFixed(3)} groundTop=${gy.toFixed(3)} gap=${(mn-gy).toFixed(3)}`); }
          out.push('chunks '+ground.length); return out.join('\n');})()""")
        print(r); await b.close()
asyncio.run(main())
