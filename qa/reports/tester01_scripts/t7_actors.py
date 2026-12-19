# รอบ 7: รถในเหตุการณ์ A (เก๋ง) กับ B (มอไซค์) ระหว่างวิ่งไปจอดรอไฟ (ช่วงขี่) — ซ้อนกันไหม (vertex gap จริง) + ภาพมุมบน ณ จุดใกล้สุด
from t7lib import *
import t7_drive as D
TRACK = r"""(()=>{const g=__game; const A=g.actors.carLeft, B=g.actors.motoLeft; let best=[9]; const rows=[];
  for(let k=0;k<60*40;k++){ window.__L=0; window.__T=0; window.__B=0; g.v=30/3.6; g.pos.X=-1.6; window.__upd(1/60); g.pos.X=-1.6; if(g.pos.Y>-75){ g.pos.Y=-75; }
    const nA=g.npcs.find(n=>n.actor==='carLeft'), nB=g.npcs.find(n=>n.actor==='motoLeft'); if(!nA||!nB) continue;
    if(k%3===0){ const d=window.__vgap(A,B); if(d<best[0]) best=[+d.toFixed(3), k, +nA.X.toFixed(2), +nA.Y.toFixed(2), +nB.X.toFixed(2), +nB.Y.toFixed(2)]; if(k%60===0) rows.push([k, +nA.Y.toFixed(1), +nB.Y.toFixed(1), +d.toFixed(2)]); }
    if(nA.Y>=nA.target-0.01 && nB.Y>=nB.target-0.01) break; }
  return {best, rows};})()"""
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await t.start(wait_drive=True); await t.ev(FREEZE); await t.ev(D.SETUP)
    await t.ev("(()=>{const g=__game; g.spawnCd=1e9; g.npcs.forEach(n=>{ if(!n.actor) g.scene.remove(n.obj); }); g.npcs=g.npcs.filter(n=>n.actor); return g.npcs.map(n=>[n.actor,n.X,n.Y]);})()")
    print('ACTORS0', J(await t.ev("__game.npcs.filter(n=>n.actor).map(n=>[n.actor,+n.X.toFixed(2),+n.Y.toFixed(2),n.speed])")), flush=True)
    r = await t.ev(TRACK); print('TRACK', J(r), flush=True)
    b = r['best']
    if len(b) > 1:
        # เล่นซ้ำถึงเฟรมใกล้สุด: ตั้งตำแหน่งตามค่าที่บันทึก แล้วถ่าย
        await t.ev(f"(()=>{{const g=__game; const nA=g.npcs.find(n=>n.actor==='carLeft'), nB=g.npcs.find(n=>n.actor==='motoLeft'); nA.X={b[2]}; nA.Y={b[3]}; nB.X={b[4]}; nB.Y={b[5]}; nA.obj.position.set(nA.X,0,-nA.Y); nB.obj.position.set(nB.X,0,-nB.Y); return window.__vgap(g.actors.carLeft,g.actors.motoLeft);}})()")
        x, y = (b[2] + b[4]) / 2, (b[3] + b[5]) / 2
        await t.ev(f"(()=>{{const g=__game; const V=g.player.position.constructor; g.renderer.clippingPlanes=[{{normal:new V(0,-1,0), constant:6.5}}]; g.camMode='free'; g.camera.position.set({x}+0.01, 6, -({y})+0.01); g.camera.lookAt({x},0,-({y})); g.camera.updateMatrixWorld(true); return 1;}})()")
        await t.shot('AB_closest_top', 400)
        await t.ev(f"(()=>{{const g=__game; g.camera.position.set({x}+3.5, 1.2, -({y})+3); g.camera.lookAt({x},0.6,-({y})); g.camera.updateMatrixWorld(true); return 1;}})()")
        await t.shot('AB_closest_side', 400)
    print('ERRS', ERRF(t), flush=True)
    await t.close()
if __name__ == '__main__': run(go)
