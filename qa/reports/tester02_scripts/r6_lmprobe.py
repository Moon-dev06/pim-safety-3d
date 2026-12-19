# tester02 r5: which baked chunk/mesh covers given ground points, and what lightmap colour it samples there;
# plus per-chunk share of near-black lightmap samples (triangle centroids) to spot broken bakes.
import asyncio, json, sys
from playwright.async_api import async_playwright
PTS = [(28.0,50,'R sw Y50'),(28.0,60,'R sw Y60'),(28.0,70,'R sw Y70'),(28.0,80,'R sw Y80'),(34.0,62,'R lot Y62'),(34.0,72,'R lot Y72'),(40.0,70,'R lot Y70 x40'),(28.0,30,'R sw Y30'),(28.0,90,'R sw Y90'),(-8.6,-3.3,'sv_left apron'),(-9.56,-4.5,'sv_left apron2'),(-5.26,-9.8,'sv_back arrow'),(-8.16,-6.7,'sv_back sidewalk'),
       (-7.65,-1.43,'sv_forward bottom-left'),(-2.0,-60.0,'road Y-60 (ref)'),(-2.0,-10.0,'road Y-10'),(-2.0,10.0,'road Y10'),(-2.0,-30.0,'road Y-30'),(-9.0,-30.0,'sidewalk Y-30'),(-9.0,-15.0,'sidewalk Y-15'),(-9.0,5.0,'sidewalk Y5'),(-0.3,-0.2,'stop line Y-0.2'),(27.5,100,'R sidewalk Y100'),(27.5,140,'R sidewalk Y140'),(27.5,180,'R sidewalk Y180'),(27.5,220,'R sidewalk Y220'),(27.5,300,'R sidewalk Y300'),(27.5,370,'R sidewalk Y370'),(27.5,450,'R sidewalk Y450'),(20,100,'R road Y100'),(20,200,'R road Y200'),(9.2,11.5,'nose -Y top'),(4.6,0,'kerb MED_L Y0'),(9.0,20,'uturn gap Y20'),(-2,20,'road under Y20'),(1.5,-1,'stop zone'),(30,8,'TP lot'),(-6,-161,'sign150 base')]
JS = r"""((pts)=>{const g=__game,s=g.scene; s.updateMatrixWorld(true); const V=g.camera.position.constructor;
 const meshes=[]; s.traverse(o=>{ if(o.isMesh && o.material && /^BAKED_/.test(o.material.name||'')) meshes.push(o); });
 const cache=new Map();
 const CV=document.createElement('canvas'); CV.width=512; CV.height=512; const CX=CV.getContext('2d',{willReadFrequently:true});
 function pix(tex){ if(cache.has(tex)) return cache.get(tex); const im=tex.image; CX.clearRect(0,0,512,512); CX.drawImage(im,0,0,512,512); const d=CX.getImageData(0,0,512,512); const r={w:512,h:512,d:d.data,ow:im.width}; cache.set(tex,r); return r; }
 function samp(P,u,v){ const x=Math.min(P.w-1,Math.max(0,Math.floor(u*P.w))), y=Math.min(P.h-1,Math.max(0,Math.floor((tex_flip? v : v)*P.h))); const i=(y*P.w+x)*4; return [P.d[i],P.d[i+1],P.d[i+2]]; }
 const tex_flip=true;
 const out={points:[],chunks:{}};
 const a=new V(),b=new V(),c=new V();
 for(const m of meshes){ const geo=m.geometry, pa=geo.attributes.position, uv=geo.attributes.uv, ix=geo.index; const tex=m.material.map||m.material.emissiveMap; if(!tex||!uv){ out.chunks[m.material.name+'/'+m.name]='NO MAP'; continue; } const P=pix(tex);
   const n=ix?ix.count:pa.count; let blk=0,tot=0,gA=0,gB=0,gL=0;
   for(let i=0;i<n;i+=3){ const i0=ix?ix.getX(i):i,i1=ix?ix.getX(i+1):i+1,i2=ix?ix.getX(i+2):i+2;
     const u=(uv.getX(i0)+uv.getX(i1)+uv.getX(i2))/3, v=(uv.getY(i0)+uv.getY(i1)+uv.getY(i2))/3; const q=samp(P,u,v); tot++; if(q[0]+q[1]+q[2]<24) blk++;
     a.fromBufferAttribute(pa,i0).applyMatrix4(m.matrixWorld); b.fromBufferAttribute(pa,i1).applyMatrix4(m.matrixWorld); c.fromBufferAttribute(pa,i2).applyMatrix4(m.matrixWorld);
     { const ux=b.x-a.x,uy=b.y-a.y,uz=b.z-a.z,vx=c.x-a.x,vy=c.y-a.y,vz=c.z-a.z; const nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx; const nl=Math.hypot(nx,ny,nz)||1; const ar=nl/2; if(Math.abs(ny/nl)>0.9 && Math.max(a.y,b.y,c.y)<0.5 && ar>0.05){ gA+=ar; if(q[0]+q[1]+q[2]<24) gB+=ar; gL+=ar*(q[0]+q[1]+q[2])/3; } }
     if(Math.max(a.y,b.y,c.y)>0.6) continue;
     for(const [X,Y,lab] of pts){ const x=X,z=-Y; if(Math.max(a.x,b.x,c.x)<x||Math.min(a.x,b.x,c.x)>x||Math.max(a.z,b.z,c.z)<z||Math.min(a.z,b.z,c.z)>z) continue;
       const d=(b.z-c.z)*(a.x-c.x)+(c.x-b.x)*(a.z-c.z); if(Math.abs(d)<1e-9) continue;
       const l1=((b.z-c.z)*(x-c.x)+(c.x-b.x)*(z-c.z))/d, l2=((c.z-a.z)*(x-c.x)+(a.x-c.x)*(z-c.z))/d, l3=1-l1-l2; if(l1<-1e-6||l2<-1e-6||l3<-1e-6) continue;
       const uu=l1*uv.getX(i0)+l2*uv.getX(i1)+l3*uv.getX(i2), vv=l1*uv.getY(i0)+l2*uv.getY(i1)+l3*uv.getY(i2);
       out.points.push([lab, m.material.name, m.name, (l1*a.y+l2*b.y+l3*c.y).toFixed(3), samp(P,uu,vv).join(','), uu.toFixed(4)+','+vv.toFixed(4)]); } }
   out.chunks[m.material.name+'/'+m.name]=[tot, +(blk/tot).toFixed(3), +gA.toFixed(0), +(gA?gB/gA:0).toFixed(3), +(gA?gL/gA:0).toFixed(0)]; }
 return JSON.stringify(out);})"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        ctx = await b.new_context(viewport={'width':960,'height':720}); await ctx.add_init_script('ImageBitmap.prototype.close=function(){}')
        pg = await ctx.new_page(); pg.set_default_timeout(300000)
        await pg.goto('http://localhost:8767/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=300000)
        r = json.loads(await pg.evaluate(JS, [list(x) for x in PTS]))
        for q in r['points']: print('PT', q)
        for k, v in sorted(r['chunks'].items()): print('CH', k, v)
        sys.path.insert(0,'/home/claude/pim-3d/qa/reports/tester02_scripts'); from r5_all import SHOT, camjs
        await pg.evaluate("document.querySelector('#intro .hit').click()"); await pg.wait_for_function("__game.state==='drive'", timeout=120000)
        if len(sys.argv)>1 and sys.argv[1]=='noshots': await b.close(); return
        for n in ['sv_back','sv_left','sv_forward']:
            (px,py,pz),(lx,ly,lz)=SHOT[n]; js=camjs(px,py,pz,lx,ly,lz,73.74)
            await pg.evaluate(js); await pg.wait_for_timeout(2500); await pg.evaluate(js); await pg.wait_for_timeout(800)
            await pg.screenshot(path=f'/home/claude/pim-3d/qa/reports/img/tester02_r5/r5b_keep_{n}.png', timeout=180000); print('shot',n)
        await b.close()
asyncio.run(main())
