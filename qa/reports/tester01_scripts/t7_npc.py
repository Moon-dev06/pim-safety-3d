# รอบ 7: พฤติกรรม NPC ยาวขึ้น — เริ่มไกลกว่าเดิม (Y -330 ถนนยาวถึง -420 แล้ว) ให้มีรถทางเดียวกันเกิดหลายคัน ; ขี่เลนกลาง 30 กม./ชม. ด้วย lean
#   บันทึก NPC ทุก 6 เฟรม (รวมตำแหน่งผู้เล่น) ; ภาพมุมบน (ตัดสะพานออก) ตอนรถทางเดียวกันเลี้ยวเข้าซอย 32 และตอนรถสวนผ่านช่องกลับรถ ; นับครั้งที่ "ระวังชน"
import sys, json
from t7lib import *
import t7_drive as D
LOGP = r"""(()=>{const g=__game; (window.__NL=window.__NL||[]).push([window.__k||0, +g.pos.Y.toFixed(1), g.npcs.map(n=>{const s=n.obj.userData.size||{}; return [n.actor||'', n.dir, +n.X.toFixed(2), +n.Y.toFixed(2), +(s.w||0).toFixed(2), +(s.l||0).toFixed(2), n.turn?1:0, n.obj.uuid.slice(0,4), +n.obj.rotation.y.toFixed(2)];}), +g.pos.X.toFixed(2)]); return 1;})()"""
RUN = r"""(([plan, vT, brakeAt, nF, stopOn])=>{const g=__game; const tx=(Y)=>{ let x=plan[0][1]; for(const [y,X] of plan) if(Y>=y) x=X; return x; }; let crashes=0; const s0=g.score; let turnSeen=null;
  for(let k=0;k<nF;k++){ window.__k=(window.__k||0)+1; const s=g.state;
    if(s==='drive'){ const ex=tx(g.pos.Y)-g.pos.X; const hdes=Math.max(-0.25,Math.min(0.25,-ex*0.12)); const eh=g.heading-hdes; window.__L=Math.max(-1,Math.min(1, eh*3.0 + g.phi*0.3 - (g.yawRate||0)*0.4)); const v=g.v*3.6; window.__T=(g.pos.Y<brakeAt && v<vT)?1:0; window.__B=g.pos.Y>=brakeAt?1:0; } else { window.__L=0; window.__T=0; window.__B=0; }
    const inv0=g.invuln; window.__upd(1/60); if(g.invuln>1.5 && inv0<=0.01 && g.state==='drive') crashes++;
    if(window.__k%6===0){ const n=g.npcs; (window.__NL=window.__NL||[]).push([window.__k, +g.pos.Y.toFixed(1), n.map(n=>{const s=n.obj.userData.size||{}; return [n.actor||'', n.dir, +n.X.toFixed(2), +n.Y.toFixed(2), +(s.w||0).toFixed(2), +(s.l||0).toFixed(2), n.turn?1:0, n.obj.uuid.slice(0,4), +n.obj.rotation.y.toFixed(2)];}), +g.pos.X.toFixed(2)]); }
    if(stopOn==='turn' && g.npcs.some(n=>n.turn && n.ang>0.5 && n.ang<1.2)){ turnSeen=g.npcs.find(n=>n.turn); break; }
    if(stopOn==='oppU' && g.npcs.some(n=>n.dir<0 && n.Y>14 && n.Y<26) && (g.state==='creep'||g.state==='drive')){ break; }
    if(['question','choose'].includes(g.state)) break; }
  for(let i=0;i<20;i++) g.updateCamera(1/60);
  return {state:g.state, X:+g.pos.X.toFixed(2), Y:+g.pos.Y.toFixed(2), v:+(g.v*3.6).toFixed(1), crashes, dscore:+(g.score-s0).toFixed(1), turn: turnSeen? [+turnSeen.X.toFixed(1), +turnSeen.Y.toFixed(1), +turnSeen.ang.toFixed(2)]:null, npcs:g.npcs.length}; })"""
TOPAT = "(([x,y,h])=>{const g=__game; const V=g.player.position.constructor; g.renderer.clippingPlanes=[{normal:new V(0,-1,0), constant:6.5}]; g.camMode='free'; g.setRiderVisible(true); g.camera.position.set(x, h, -y+0.01); g.camera.lookAt(x, 0, -y); g.camera.updateMatrixWorld(true); return 1;})"
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=True)
    await t.ev(FREEZE); await t.ev(D.SETUP)
    await t.ev("(()=>{const g=__game; g.pos.Y=-330; g.pos.X=-1.6; g.heading=0; g.phi=0; g.v=30/3.6; g.invuln=0; g.npcs.forEach(n=>{ if(!n.actor) g.scene.remove(n.obj); }); g.npcs=g.npcs.filter(n=>n.actor); g.actorsOut=false; g.npcs=[]; for(const k in g.actors) g.actors[k].visible=false; g.syncPlayer(); return 1;})()")
    plan = [[-999, -1.6], [-95, 1.8], [-60, 2.4]]
    nshot = 0
    for i in range(14):
        r = await t.ev(RUN, [plan, 30, -16, 60 * 40, 'turn' if nshot < 3 else 'oppU'])
        print('RUN', i, J(r), flush=True)
        if r['turn'] and nshot < 3:
            await t.ev(TOPAT, [r['turn'][0] + 2, r['turn'][1] + 2, 6.2]); await t.shot(f'N_turn{nshot}_top', 300)
            await t.ev("(()=>{const g=__game; g.camMode='free'; const n=g.npcs.find(n=>n.turn); g.camera.position.set(n.X+8, 2.2, -(n.Y-6)); g.camera.lookAt(n.X-2, 0.8, -(n.Y+3)); g.camera.updateMatrixWorld(true); return 1;})()"); await t.shot(f'N_turn{nshot}_side', 300)
            await t.ev("(()=>{__game.renderer.clippingPlanes=[]; __game.camMode='pov'; return 1;})()"); nshot += 1
            await t.ev("(()=>{for(let i=0;i<90;i++){ window.__upd(1/60);} return 1;})()")
            continue
        if r['state'] in ('creep', 'drive') and not r['turn'] and r['Y'] > -30:
            await t.ev(TOPAT, [17, 20, 6.2]); await t.shot(f'N_oppU_{i}_top', 300); await t.ev("(()=>{__game.renderer.clippingPlanes=[]; __game.camMode='pov'; return 1;})()")
            await t.ev("(()=>{for(let i=0;i<60;i++){ window.__upd(1/60);} return 1;})()")
        if r['state'] in ('question', 'choose'): break
    NL = await t.ev("window.__NL"); json.dump(NL, open('logs_r7/npc_long.json', 'w'))
    print('NLEN', len(NL), 'ERRS', ERRF(t), '\nCONSOLE', CONF(t), flush=True)
    await t.close()
if __name__ == '__main__': run(go)
