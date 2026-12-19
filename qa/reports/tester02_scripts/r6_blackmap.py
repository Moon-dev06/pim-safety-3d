# tester02 r6: where are the near-black lightmap triangles of given chunks? (area-weighted, by 4 m cell, height band, normal)
import asyncio, json, sys
from playwright.async_api import async_playwright
CH = sys.argv[1].split(',')
JS = r"""((names)=>{const g=__game,s=g.scene; s.updateMatrixWorld(true); const V=g.camera.position.constructor;
 const CV=document.createElement('canvas'); CV.width=1024; CV.height=1024; const CX=CV.getContext('2d',{willReadFrequently:true});
 const out={}; const a=new V(),b=new V(),c=new V();
 s.traverse(m=>{ if(!(m.isMesh && m.material && names.includes(m.material.name.replace('BAKED_','')))) return;
  const tex=m.material.map; CX.clearRect(0,0,1024,1024); CX.drawImage(tex.image,0,0,1024,1024); const D=CX.getImageData(0,0,1024,1024).data;
  const geo=m.geometry, pa=geo.attributes.position, uv=geo.attributes.uv, ix=geo.index; const n=ix?ix.count:pa.count;
  const cells={}; let tA=0,bA=0;
  for(let i=0;i<n;i+=3){ const i0=ix?ix.getX(i):i,i1=ix?ix.getX(i+1):i+1,i2=ix?ix.getX(i+2):i+2;
   const u=(uv.getX(i0)+uv.getX(i1)+uv.getX(i2))/3, v=(uv.getY(i0)+uv.getY(i1)+uv.getY(i2))/3;
   const x=Math.min(1023,Math.max(0,Math.floor(u*1024))), y=Math.min(1023,Math.max(0,Math.floor(v*1024))); const k=(y*1024+x)*4; const L=D[k]+D[k+1]+D[k+2];
   a.fromBufferAttribute(pa,i0).applyMatrix4(m.matrixWorld); b.fromBufferAttribute(pa,i1).applyMatrix4(m.matrixWorld); c.fromBufferAttribute(pa,i2).applyMatrix4(m.matrixWorld);
   const ux=b.x-a.x,uy=b.y-a.y,uz=b.z-a.z,vx=c.x-a.x,vy=c.y-a.y,vz=c.z-a.z; const nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx; const nl=Math.hypot(nx,ny,nz)||1; const ar=nl/2;
   tA+=ar; if(L<24){ bA+=ar; const cx=(a.x+b.x+c.x)/3, cy=-(a.z+b.z+c.z)/3, cz=(a.y+b.y+c.y)/3; const key=[Math.floor(cx/4)*4,Math.floor(cy/4)*4, cz<0.5?'gnd':cz<4?'low':cz<8?'mid':'high', ny/nl>0.7?'up':ny/nl<-0.7?'down':'side'].join(' '); cells[key]=(cells[key]||0)+ar; } }
  out[m.material.name]={total:+tA.toFixed(0), black:+bA.toFixed(0), top:Object.entries(cells).sort((p,q)=>q[1]-p[1]).slice(0,25).map(([k,v])=>k+' : '+v.toFixed(1))}; });
 return JSON.stringify(out,null,1);})"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        ctx = await b.new_context(viewport={'width':640,'height':480}); await ctx.add_init_script('ImageBitmap.prototype.close=function(){}')
        pg = await ctx.new_page(); pg.set_default_timeout(300000)
        await pg.goto('http://localhost:8767/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=300000)
        print(await pg.evaluate(JS, CH)); await b.close()
asyncio.run(main())
