# รอบ 2b: sweep ต่อจาก t2b_nat (ที่ browser crash กลางทาง) + ตรวจ vertex เสาในฉากที่ความสูง 0–4 ม.
import json, sys
from t2b_nat import *
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM); await t.ev(VGEOM); await t.ev(OBST)
    sc = await t.ev(r"""(()=>{const g=__game; const V=g.player.position.constructor; const skip=new Set(); const add=o=>o.traverse(c=>skip.add(c)); add(g.player); Object.values(g.actors).forEach(add);
      const res={}; for(const cy of [10,34,-8]) res[cy]={n:0, rmin:9, rmax:0, zmin:99, zmax:-99};
      g.scene.updateMatrixWorld(true); g.scene.traverse(o=>{ if(!o.isMesh||skip.has(o)) return; const pa=o.geometry.attributes.position; if(!pa) return; const v=new V();
        for(let i=0;i<pa.count;i++){ v.fromBufferAttribute(pa,i).applyMatrix4(o.matrixWorld); if(v.y<0.2||v.y>4) continue; const X=v.x, Y=-v.z;
          for(const cy of [10,34,-8]){ const d=Math.hypot(X-9.2,Y-cy); if(d<1.6){ const r=res[cy]; r.n++; r.rmin=Math.min(r.rmin,d); r.rmax=Math.max(r.rmax,d); r.zmin=Math.min(r.zmin,v.y); r.zmax=Math.max(r.zmax,v.y);} } } });
      for(const k in res) for(const q of ['rmin','rmax','zmin','zmax']) res[k][q]=+res[k][q].toFixed(2); return res;})()""")
    print('SCENE-PIER', J(sc), flush=True)
    await to_choose(t); await t.ev(HIDEUI)
    skip = int(sys.argv[1]) if len(sys.argv) > 1 else 0; i = 0
    for X in [1.0, 1.5, 2.6, 3.4]:
        for Y in [-7.5, -4, -0.4]:
            for kind in ['A', 'B', 'C', 'safe']:
                i += 1
                if i <= skip: continue
                await t.ev(SETUP2, [kind, X, Y]); m = await t.ev(PLAY)
                print('SW', J({'X': X, 'Y': Y, 'kind': kind, **m}), flush=True)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()
run(go)
