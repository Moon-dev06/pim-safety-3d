# รอบ 7: ภาพรถ/คนขี่ใหม่ระหว่างเล่น — วางเท้าเมื่อหยุด, เอียง, ล้ม/ลุก (มุมนอก + ระยะต่ำสุดของเท้า/รถถึงพื้น), POV เอียง, เข็มหน้าปัดตามความเร็ว, กระจกเห็นรถด้านหลังถูกข้าง
import sys, json
from t7lib import *
import t7_drive as D
CAM = "(([dx,dy,dz,lx,ly,lz])=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); const p=g.player.position; g.camera.position.set(p.x+dx, p.y+dz, p.z-dy); g.camera.lookAt(p.x+lx, p.y+lz, p.z-ly); g.camera.updateMatrixWorld(true); return 1;})"
POV = "(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false); for(let i=0;i<30;i++) g.updateCamera(1/60); return 1;})()"
STEPN = "(([n,L,Tq,B,hold])=>{const g=__game; for(let i=0;i<n;i++){ window.__L=L; window.__T=Tq; window.__B=B; if(hold!=null) g.v=hold/3.6; window.__upd(1/60); if(g.state!=='drive' && g.state!=='fallen') break; } for(let i=0;i<20;i++) g.updateCamera(1/60); return {state:g.state, X:+g.pos.X.toFixed(2), Y:+g.pos.Y.toFixed(2), v:+(g.v*3.6).toFixed(1), phi:+(g.phi*57.3).toFixed(1), leanZ:+(g.lean.rotation.z*57.3).toFixed(1), foot: g.riderRig? +g.riderRig.footW.toFixed(2):null, fallT:+(g.fallT||0).toFixed(2)};})"
# จุดต่ำสุดของ mesh คนขี่ (skinned) และรถ แยกส่วน + จุดต่ำสุดฝั่งซ้าย/ขวา (กรอบรถ)
LOW = r"""(()=>{const g=__game; const V=g.player.position.constructor; const res={}; const inv=g.player.matrixWorld.clone().invert(); g.player.updateMatrixWorld(true);
  let rider={y:1e9,x:0}, bike={y:1e9}; g.player.traverse(o=>{ if(!o.isMesh||!o.visible||o.name==='blob') return; const pa=o.geometry.attributes.position; const st=Math.max(1,Math.floor(pa.count/3000));
    for(let i=0;i<pa.count;i+=st){ const v=new V().fromBufferAttribute(pa,i); if(o.isSkinnedMesh) o.applyBoneTransform(i,v); v.applyMatrix4(o.matrixWorld); const loc=v.clone().applyMatrix4(inv);
      if(o.isSkinnedMesh){ if(v.y<rider.y) rider={y:v.y, x:loc.x, z:loc.z}; } else if(v.y<bike.y) bike={y:v.y, x:loc.x, z:loc.z}; } });
  return {riderMinY:+rider.y.toFixed(3), riderMinAt:[+rider.x.toFixed(2), +(rider.z||0).toFixed(2)], bikeMinY:+bike.y.toFixed(3), bikeMinAt:[+(bike.x||0).toFixed(2), +(bike.z||0).toFixed(2)]};})()"""
NEEDLE = "(()=>{const g=__game; return g.gaugeNeedle? {rotZdeg:+(g.gaugeNeedle.rotation.z*57.3).toFixed(1), a:g.gaugeA, kmh:+(g.v*3.6).toFixed(1)}:null;})()"
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=True)
    await t.ev(FREEZE); await t.ev(D.SETUP)
    await t.ev("(()=>{const g=__game; g.npcs.forEach(n=>{ if(!n.actor) g.scene.remove(n.obj); }); g.npcs=g.npcs.filter(n=>n.actor); g.spawnCd=1e9; g.pos.X=-1.6; g.pos.Y=-150; g.heading=0; g.phi=0; g.v=30/3.6; g.invuln=99; g.syncPlayer(); return 1;})()")
    r = await t.ev(STEPN, [90, 0, 0, 0, 30]); print('CRUISE30', J(r), J(await t.ev(LOW)), flush=True)
    await t.ev(POV); await t.shot('V_pov_30', 300)
    for nm, c in {'rear34': [2.2, -3.2, 1.6, 0, 0.3, 0.8], 'side': [3.2, 0, 1.0, 0, 0, 0.7], 'front34': [2.0, 2.8, 1.4, 0, 0, 0.8]}.items():
        await t.ev(CAM, c); await t.shot(f'V_ride30_{nm}', 300)
    # เอียงขวา
    await t.ev(POV); r = await t.ev(STEPN, [40, 0.8, 0, 0, 30]); print('LEAN R', J(r), flush=True); await t.shot('V_pov_leanR', 300)
    await t.ev(CAM, [0.01, -4.0, 1.3, 0, 0, 0.8]); await t.shot('V_leanR_rear', 300)
    r = await t.ev(STEPN, [60, 0, 0, 0, 30]);
    await t.ev("(()=>{const g=__game; g.pos.X=-1.6; g.heading=0; g.syncPlayer(); return 1;})()")
    # เข็มหน้าปัด: 0/20/40/60
    for kmh in [60, 40, 20]:
        await t.ev(POV); r = await t.ev(STEPN, [30, 0, 0, 0, kmh]); n = await t.ev(NEEDLE); print('NEEDLE', kmh, J(n), flush=True)
        path = await t.shot(f'V_gauge_{kmh}', 300)
    # เบรกจนหยุด -> วางเท้า
    r = await t.ev(STEPN, [240, 0, 0, 1, None]); print('STOP', J(r), J(await t.ev(LOW)), J(await t.ev(NEEDLE)), flush=True)
    await t.ev(POV); await t.shot('V_pov_stopped', 300)
    for nm, c in {'front': [0.01, 3.0, 1.0, 0, 0, 0.6], 'left': [-2.6, 0.3, 0.7, 0, 0, 0.5], 'rear': [0.01, -3.0, 1.0, 0, 0, 0.6], 'left34low': [-1.8, 1.6, 0.25, 0, 0, 0.3]}.items():
        await t.ev(CAM, c); await t.shot(f'V_stop_{nm}', 300)
    # ออกตัว -> ยกเท้า
    r = await t.ev(STEPN, [60, 0, 1, 0, None]); print('GO', J(r), flush=True)
    await t.ev(CAM, [-2.6, 0.3, 0.7, 0, 0, 0.5]); await t.shot('V_go_left', 300)
    # กระจก: รถหลังซ้าย (เลนซ้าย) และหลังขวา
    await t.ev("(()=>{const g=__game; g.pos.X=-1.6; g.pos.Y=-150; g.heading=0; g.phi=0; g.v=0; g.syncPlayer(); g.addNpc(-5.0, -158, 1, 0); return g.npcs.length;})()")
    await t.ev(POV); r = await t.ev(STEPN, [30, 0, 0, 1, 0]); await t.shot('V_mirror_carRearLeft', 300)
    await t.ev("(()=>{const g=__game; const n=g.npcs[g.npcs.length-1]; n.X=0.2; n.Y=-158; n.obj.position.x=0.2; return 1;})()")
    r = await t.ev(STEPN, [30, 0, 0, 1, 0]); await t.shot('V_mirror_carRearRight', 300)
    await t.ev(CAM, [0.01, 6, 4, 0, -4, 0]); await t.shot('V_mirror_setup_top', 300)
    # ล้ม: เอียงสุดที่ 8 กม./ชม.
    await t.ev("(()=>{const g=__game; g.npcs.forEach(n=>{ if(!n.actor) g.scene.remove(n.obj); }); g.npcs=g.npcs.filter(n=>n.actor); g.pos.X=-1.6; g.pos.Y=-150; g.heading=0; g.phi=0; g.v=8/3.6; g.syncPlayer(); return 1;})()")
    r = await t.ev(STEPN, [300, 1, 0, 0, 8]); print('FALLSTART', J(r), flush=True)
    for ft in [0.5, 1.3, 2.05, 2.5]:
        r = await t.ev(f"(()=>{{const g=__game; let k=0; while(g.state==='fallen' && g.fallT<{ft} && k++<600){{ window.__L=0; window.__T=0; window.__B=0; window.__upd(1/60);}} for(let i=0;i<20;i++) g.updateCamera(1/60); return {{state:g.state, fallT:+(g.fallT||0).toFixed(2), phi:+(g.phi*57.3).toFixed(1)}};}})()")
        low = await t.ev(LOW); print('FALL', ft, J(r), J(low), flush=True)
        await t.ev(CAM, [0.01, -4.2, 1.2, 0, 0, 0.4]); await t.shot(f'V_fall_rear_{ft}', 300)
        await t.ev(CAM, [3.0, 0.5, 0.4, 0, 0, 0.3]); await t.shot(f'V_fall_side_{ft}', 300)
        await t.ev(POV); await t.shot(f'V_fall_pov_{ft}', 300)
    print('ERRS', ERRF(t), '\nCONSOLE', CONF(t), flush=True)
    await t.close()
if __name__ == '__main__': run(go)
