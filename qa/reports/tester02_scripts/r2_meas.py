import asyncio, sys
from playwright.async_api import async_playwright
JS=r"""(()=>{const g=__game; const T=window.__THREE; const out=[]; const v=new T.Vector3();
 function verts(o, cb){ o.updateMatrixWorld(true); o.traverse(m=>{ if(!(m.isMesh)||!m.visible) return; const pa=m.geometry.attributes.position; if(!pa) return;
   for(let i=0;i<pa.count;i++){ v.fromBufferAttribute(pa,i); if(m.isSkinnedMesh){ (m.applyBoneTransform||m.boneTransform).call(m,i,v);} v.applyMatrix4(m.matrixWorld); cb(v,m);} }); }
 function minY(o){ let mn=1e9; verts(o,(p)=>{ if(p.y<mn) mn=p.y;}); return mn; }
 const P=g.player; let rider=null, helm=[]; P.traverse(o=>{ if(o.isSkinnedMesh) rider=o; });
 // helmet = unnamed meshes in rider group above neck
 P.traverse(o=>{ if(o.isMesh && !o.isSkinnedMesh && o.name==='' ) helm.push(o); });
 const hb={min:[1e9,1e9,1e9],max:[-1e9,-1e9,-1e9]}; for(const h of helm) verts(h,(p)=>{ if(p.y<1.2) return; ['x','y','z'].forEach((k,i)=>{hb.min[i]=Math.min(hb.min[i],p[k]);hb.max[i]=Math.max(hb.max[i],p[k]);}); });
 const neck=P.getObjectByName('neck_06'), np=new T.Vector3(); neck.getWorldPosition(np);
 const hd={min:[1e9,1e9,1e9],max:[-1e9,-1e9,-1e9]}; if(rider) verts(rider,(p)=>{ if(p.y<np.y+0.02) return; ['x','y','z'].forEach((k,i)=>{hd.min[i]=Math.min(hd.min[i],p[k]);hd.max[i]=Math.max(hd.max[i],p[k]);}); });
 out.push('helmet bb '+JSON.stringify(hb.min.map(x=>+x.toFixed(3)))+JSON.stringify(hb.max.map(x=>+x.toFixed(3))));
 out.push('head  bb '+JSON.stringify(hd.min.map(x=>+x.toFixed(3)))+JSON.stringify(hd.max.map(x=>+x.toFixed(3))));
 out.push('gap per side (m) x-:'+(hd.min[0]-hb.min[0]).toFixed(3)+' x+:'+(hb.max[0]-hd.max[0]).toFixed(3)+' top:'+(hb.max[1]-hd.max[1]).toFixed(3)+' z-:'+(hd.min[2]-hb.min[2]).toFixed(3)+' z+:'+(hb.max[2]-hd.max[2]).toFixed(3));
 // head-to-helmet nearest distance for top-of-head vertices: min over head verts above (top-0.03) of distance to helmet verts
 const hv=[]; for(const h of helm) verts(h,(p)=>hv.push(p.clone()));
 const top=[]; if(rider) verts(rider,(p)=>{ if(p.y>hd.max[1]-0.03) top.push(p.clone()); });
 let mxd=0; for(const t of top.slice(0,400)){ let d=1e9; for(const q of hv){ const dd=t.distanceTo(q); if(dd<d) d=dd;} if(d>mxd) mxd=d; }
 out.push('top-of-head verts '+top.length+' max dist to nearest helmet vertex '+mxd.toFixed(3)+' m');
 // hands vs grips
 let main=null; P.traverse(o=>{ if(o.isMesh && o.material && o.material.name==='Main') main=o; });
 for(const bn of ['hand_l_026','hand_r_051']){ const b=P.getObjectByName(bn), bp=new T.Vector3(); b.getWorldPosition(bp);
   let d=1e9, q0=null; verts(main,(p)=>{ const dd=p.distanceTo(bp); if(dd<d){d=dd;q0=p.clone();} });
   // palm: average of rider verts within 6cm of wrist bone and beyond it (finger side)
   let pd=1e9; const fing=[]; if(rider) verts(rider,(p)=>{ if(p.distanceTo(bp)<0.10) fing.push(p.clone()); });
   let dmin=1e9; for(const f of fing){ for(let k=0;k<1;k++){} } 
   let close=0; verts(main,(p)=>{ for(const f of fing){ if(f.distanceTo(p)<0.02){ close++; return;} } });
   out.push(bn+' wrist='+[bp.x,bp.y,bp.z].map(x=>x.toFixed(3))+' nearest bike vertex '+d.toFixed(3)+' m; bike verts within 2cm of hand skin: '+close+' (hand skin verts '+fing.length+')'); }
 // minY
 out.push('player minY(verts)='+minY(P).toFixed(3));
 for(const [k,o] of Object.entries(g.actors||{})) if(o) out.push('actor '+k+' minY='+minY(o).toFixed(3)+' vis='+o.visible);
 (g.npcs||[]).forEach((n,i)=>{ if(n.obj) out.push('npc'+i+' minY='+minY(n.obj).toFixed(3)); });
 const props=g.scene.getObjectByName('props'); if(props){ const res=[]; props.children.forEach((c,i)=>{ const m=minY(c); const p=c.position; if(/car|van|truck|moto|bike|pickup|bus/i.test((c.name||'')+(c.userData.file||''))||true) res.push([c.name||i,m,p.x,p.z]); });
   res.sort((a,b)=>Math.abs(b[1])-Math.abs(a[1])); out.push('props n='+res.length+' worst minY: '+res.slice(0,8).map(r=>r[0]+':'+r[1].toFixed(3)+'@('+r[2].toFixed(1)+','+(-r[3]).toFixed(1)+')').join(' ')); }
 return out.join('\n');})()"""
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
