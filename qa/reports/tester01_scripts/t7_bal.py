# รอบ 7: ทรงตัว (K_FOLLOW 4.6 + self-right + foot-down) — จำลองในเกมจริง (update จริง สุ่ม noise จริง) แทนที่ input.update ด้วยค่าที่กำหนด
#  HANDS: ปล่อยมือ (lean 0) คงความเร็ว 10/20/40 กม./ชม. 20 วิ x 12 รอบ ; COAST: ปล่อยมือ ไม่เร่ง ไหลจนหยุด ; HOLD: เอียงสุด (lean 1) ค้าง 6 วิ ;
#  JERK: เอียงสุด 0.7 วิ แล้วปล่อย ; STOP: เบรกจนหยุด แล้วนิ่ง 5 วิ (foot-down) ; LOWHOLD: เอียงสุดที่ความเร็วต่ำ
from t7lib import *
SETUP = r"""(()=>{const g=__game; const I=g.input; I._u0=I._u0||I.update; I.update=function(){ this.lean=window.__L||0; this.throttle=window.__T||0; this.brake=window.__B||0; }; return 1;})()"""
RUN = r"""(([mode, kmh, secs, trials, lean, relT])=>{const g=__game; const out=[]; for(let tr=0; tr<trials; tr++){ g.state='drive'; g.pos.X=-1.6; g.pos.Y=-160; g.heading=0; g.phi=0; g.noise=0; g.v=kmh/3.6; g.invuln=99; g.fallT=0; g.npcs.forEach(n=>{ if(!n.actor) g.scene.remove(n.obj); }); g.npcs=g.npcs.filter(n=>n.actor); g.spawnCd=1e9;
   let maxPhi=0, fellAt=null, fellV=null, footT=0, k=0, phiAtEnd=0; const N=Math.round(secs*60);
   for(k=0;k<N;k++){ const t=k/60; window.__L = (mode==='HOLD'||mode==='LOWHOLD')? lean : (mode==='JERK'? (t<relT? lean:0) : 0); window.__T=0; window.__B = (mode==='STOP')?1:0;
     if(mode==='HANDS'||mode==='HOLD'||mode==='JERK') g.v=kmh/3.6+0.006; window.__upd(1/60); g.pos.X=-1.6; g.pos.Y=-160;
     if(g.state!=='drive'){ fellAt=+t.toFixed(2); fellV=+(g.v*3.6).toFixed(1); break; }
     maxPhi=Math.max(maxPhi, Math.abs(g.phi)); if(g.v<1.6 && (window.__B||g.v<0.5)) footT+=1/60; }
   out.push({fellAt, fellV, maxPhiDeg:+(maxPhi*57.3).toFixed(1), endV:+(g.v*3.6).toFixed(1), footT:+footT.toFixed(1)}); g.state='drive'; g.fallT=0; }
  return out; })"""
CASES = [('HANDS', 10, 20, 12, 0, 0), ('HANDS', 20, 20, 12, 0, 0), ('HANDS', 40, 20, 12, 0, 0), ('HANDS', 5, 20, 12, 0, 0), ('HANDS', 3, 20, 12, 0, 0),
         ('COAST', 10, 25, 8, 0, 0), ('COAST', 20, 40, 6, 0, 0), ('COAST', 40, 60, 4, 0, 0),
         ('HOLD', 40, 6, 6, 1, 0), ('HOLD', 20, 6, 6, 1, 0), ('HOLD', 15, 6, 6, 1, 0), ('HOLD', 12, 6, 6, 1, 0), ('HOLD', 10, 6, 6, 1, 0), ('HOLD', 5, 6, 6, 1, 0), ('HOLD', 20, 6, 6, -1, 0), ('HOLD', 10, 6, 6, 0.6, 0), ('HOLD', 5, 6, 6, 0.5, 0),
         ('JERK', 10, 5, 6, 1, 0.7), ('JERK', 20, 5, 6, 1, 0.7), ('JERK', 5, 5, 6, 1, 0.7),
         ('STOP', 20, 10, 4, 0, 0), ('STOP', 10, 10, 4, 0, 0)]
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=True)
    await t.ev(FREEZE); await t.ev(SETUP)
    for c in CASES:
        r = await t.ev(RUN, list(c))
        falls = [x for x in r if x['fellAt'] is not None]
        print('BAL', J({'mode': c[0], 'kmh': c[1], 'lean': c[4], 'trials': len(r), 'falls': len(falls), 'fellAt': [x['fellAt'] for x in falls], 'maxPhi': max(x['maxPhiDeg'] for x in r), 'maxPhiNoFall': max([x['maxPhiDeg'] for x in r if x['fellAt'] is None], default=None), 'endV': [x['endV'] for x in r][:4], 'footT': [x['footT'] for x in r][:4]}), flush=True)
    print('ERRS', ERRF(t), flush=True)
    await t.close()
run(go)
