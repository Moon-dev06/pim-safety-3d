# รอบ 3 (สำเนา t2b_cases): ความเร็วถึง 60/เตือน, ถอยกลับเส้น, ทรงตัว (ไม่บังคับ/ประคองเบาๆ), ล้ม+หน้าปัด, รถโผล่, หยุดไกล/ใกล้, ขอบทาง, ชนรถ, คีย์บอร์ด, หมดเวลา
import json
from t4lib import *
def J(x): return json.dumps(x, ensure_ascii=False)
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.syncPlayer(); g.startDrive(); return g.state; })"""
UIQ = """(()=>{const t=id=>{const e=document.getElementById(id);return e&&!(e.hidden||getComputedStyle(e).display==='none')?(e.innerText||'').trim():null};
  return {state:__game.state, nav:t('nav'), warning:t('warning'), modal:t('modal'), speedVal:t('speedVal'), X:+__game.pos.X.toFixed(2), Y:+__game.pos.Y.toFixed(2), v:+(__game.v*3.6).toFixed(1), score:+__game.score.toFixed(1)}})()"""

async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False)
    await t.ev(FREEZE)
    # ---- POP-IN: ช่วง topic -> drive จากจุดเริ่มจริง ----
    pop = await t.ev(r"""(()=>{const g=__game; const rows=[]; const cam=g.camera; const F=new (g.camera.constructor.prototype.constructor===undefined?Object:Object)();
      return {state:g.state, Y:g.pos.Y, actorsOut:g.actorsOut, vis:[g.actors.carLeft.visible, g.actors.motoLeft.visible]};})()""")
    print('POP topic', J(pop), flush=True)
    await t.shot('P_topic_last', 300)
    await t.pg.wait_for_timeout(2700)  # setTimeout ของ topic จริง
    pop2 = await t.ev(r"""(()=>{const g=__game; const r={state:g.state, Y:+g.pos.Y.toFixed(1), out:g.actorsOut, vis:[g.actors.carLeft.visible, g.actors.motoLeft.visible]}; window.__upd(1/60); g.updateCamera(1/60);
       const cam=g.camera; cam.updateMatrixWorld(); const M=new cam.matrixWorld.constructor().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
       const inView=(o)=>{const p=o.position.clone().applyMatrix4(M); return Math.abs(p.x)<1 && Math.abs(p.y)<1 && p.z<1;};
       r.after={state:g.state, out:g.actorsOut, d:g.npcs.filter(n=>n.actor).map(n=>[n.actor, +(n.Y-g.pos.Y).toFixed(1), inView(n.obj)])}; return r;})()""")
    print('POP drive-start', J(pop2), flush=True)
    await t.shot('P_drive_first', 300)

    # ---- SPEED: เร่งเต็มที่จากจุดเริ่มจริง (-172) ในเลนเดิม มีรถอื่นตามปกติ / และแบบ invuln ----
    for mode in ['normal', 'noTraffic']:
        await t.ev(RESET, [-172, -1.6])
        sp = await t.ev(r"""((mode)=>{const g=__game; const s0=g.score; let k=0, w=[], t60=null, y60=null, vmax=0, crash=0, firstWarnShot=null, scoreSpeed=0;
          for(;k<60*30;k++){ g.input.btn.accel=1; if(mode==='noTraffic'){ g.invuln=9; g.npcs.forEach(n=>{ if(!n.actor) n.Y = 999; }); }
            const sc=g.score; window.__upd(1/60); const e=document.getElementById('warning'); const kmh=g.v*3.6; vmax=Math.max(vmax,kmh);
            if(kmh>=60 && t60===null){ t60=+(k/60).toFixed(2); y60=+g.pos.Y.toFixed(1); }
            if(!e.hidden&&e.innerText&&!w.includes(e.innerText)) w.push(e.innerText+' @Y'+g.pos.Y.toFixed(0)+' v'+kmh.toFixed(0));
            if(g.state!=='drive' || g.pos.Y>-1) break; }
          g.input.btn.accel=0; return {mode, t60, y60, dist60: y60===null?null:+(y60+172).toFixed(1), vmax:+vmax.toFixed(1), Yend:+g.pos.Y.toFixed(1), state:g.state, warns:w, dScore:+(g.score-s0).toFixed(1), speedVal:document.getElementById('speedVal').innerText};})""", mode)
        print('SPEED', J(sp), flush=True)
    # ภาพตอนเกิน 60 พร้อมข้อความเตือน
    await t.ev(RESET, [-172, -1.6])
    w = await t.ev(r"""(()=>{const g=__game; for(let k=0;k<60*30;k++){ g.input.btn.accel=1; g.invuln=9; g.npcs.forEach(n=>{ if(!n.actor) n.Y=999; }); window.__upd(1/60); const e=document.getElementById('warning'); if(g.v*3.6>62 && !e.hidden && e.innerText) return {Y:+g.pos.Y.toFixed(1), v:+(g.v*3.6).toFixed(1), w:e.innerText, sv:document.getElementById('speedVal').innerText}; } return null;})()""")
    print('SPEED shot', J(w), flush=True)
    await t.ev("__game.updateCamera(1/60)"); await t.shot('S_overspeed_warn', 200)
    await t.ev("__game.input.btn.accel=0")

    # ---- BACKUP: เลยเส้น (เร่งค้างจาก -30) แล้วถอยกลับ ----
    for tag, y0, ctl in [('pass-accel', -30, "(g)=>{g.input.btn.accel=1;}"), ('near-brake', -30, "(g)=>{g.input.btn.accel=g.pos.Y<-12?1:0; g.input.btn.brake=g.pos.Y>-5.5?1:0;}"), ('leftlane-stop', -40, "(g)=>{g.pos.X=-1.6; g.input.btn.brake=g.pos.Y>-14?1:0;}")]:
        await t.ev(RESET, [y0, 2.6 if tag != 'leftlane-stop' else -1.6])
        tr = await t.ev(r"""((src)=>{const g=__game; const ctl=eval(src); const rows=[]; let k=0, maxJump=0, maxBack=0, py=g.pos.Y, px=g.pos.X, tB=null, tQ=null, maxY=-99, shots=[];
          for(;k<60*25;k++){ if(g.state==='drive') ctl(g); else { g.input.btn.accel=0; g.input.btn.brake=0; }
            window.__upd(1/60); const dy=g.pos.Y-py, dx=g.pos.X-px; maxJump=Math.max(maxJump, Math.hypot(dx,dy)); py=g.pos.Y; px=g.pos.X; maxY=Math.max(maxY,g.pos.Y);
            if(g.state==='backup'){ if(tB===null) tB={t:k/60, Y:+g.pos.Y.toFixed(2), X:+g.pos.X.toFixed(2)}; maxBack=Math.max(maxBack,-g.v); }
            if(k%12===0) rows.push([+(k/60).toFixed(1), g.state, +g.pos.Y.toFixed(2), +g.pos.X.toFixed(2), +(g.v*3.6).toFixed(1), +(g.heading*57.3).toFixed(0)]);
            if(['question','choose'].includes(g.state)){ tQ=k/60; break; } }
          return {tB, tQ:tQ===null?null:+tQ.toFixed(2), backupDur: tB&&tQ? +(tQ-tB.t).toFixed(2):null, maxY:+maxY.toFixed(2), maxStepPerFrame_m:+maxJump.toFixed(3), maxBackSpeed_kmh:+(maxBack*3.6).toFixed(1), stopPos:g.stopPos, rows:rows.filter((r,i)=>r[1]!=='drive'||i%3===0).slice(-25)};})""", ctl)
        print('BACKUP', tag, J(tr), flush=True)
    # ภาพระหว่างถอย (กล้องปกติ POV)
    await t.ev(RESET, [-30, 2.6])
    await t.ev(STEP, [60 * 10, "(g)=>{ g.input.btn.accel = g.state==='drive'?1:0; }", ['backup']])
    await t.shot('BK_start_backup', 300)
    await t.ev(STEP, [90, None, ['question']]); await t.shot('BK_mid_backup', 300)
    await t.ev("(()=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); const p=g.player.position; g.camera.position.set(p.x-6, 3, p.z+3); g.camera.lookAt(p.x, 0.8, p.z-3);})()")
    await t.shot('BK_mid_backup_side', 400)
    await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false);})()")
    await t.ev(STEP, [60 * 8, None, ['question']]); await t.shot('BK_end_question', 600)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)

    # ---- BALANCE ----
    bal = await t.ev(r"""(()=>{const g=__game; const out={};
      const run=(v0, ctl, secs, keepV)=>{ g.resetLevel(); g.pos.Y=-160; g.pos.X=-1.6; g.v=v0; g.syncPlayer(); g.startDrive(); g.input.enabled=true; g.input.mode='keys'; g.input.btn.left=0; g.input.btn.right=0; g.invuln=99;
        let k=0, maxPhi=0, hist=[]; for(;k<60*secs;k++){ g.invuln=99; g.npcs.forEach(n=>{ if(!n.actor) n.Y=999; }); if(keepV) g.v=v0; hist.push(g.phi); if(ctl) ctl(g, hist, k); window.__upd(1/60); maxPhi=Math.max(maxPhi, Math.abs(g.phi)); if(g.state==='fallen') break; }
        g.input.mode='keys'; g.input.tilt.last=0; g.input.btn.left=0; g.input.btn.right=0;
        return {fell:g.state==='fallen', t:+(k/60).toFixed(2), vEnd:+(g.v*3.6).toFixed(1), maxPhiDeg:+(maxPhi*57.3).toFixed(1)}; };
      const tilt=(c, delay)=> (g, h, k)=>{ g.input.mode='tilt'; g.input.tilt.last=1; const phi=h[Math.max(0,h.length-1-Math.round(delay*60))]; const lean=Math.max(-1,Math.min(1,-c*phi/0.593)); g.input.tilt.value = lean*28 + Math.sign(lean)*1.5; };
      const keys=(th, delay)=> (g, h, k)=>{ const phi=h[Math.max(0,h.length-1-Math.round(delay*60))]*57.3; g.input.btn.left = phi>th?1:0; g.input.btn.right = phi<-th?1:0; };
      const N=10;
      for (const kmh of [5, 8, 10, 12, 15, 20, 30, 45]) {
        const v=kmh/3.6; const rec={};
        for (const [name, ctl] of [['none', null], ['tiltLight(c=1,0.25s)', tilt(1,0.25)], ['tiltMed(c=3,0.25s)', tilt(3,0.25)], ['keys(>4deg,0.25s)', keys(4,0.25)]]) {
          const rs=[]; for(let i=0;i<N;i++) rs.push(run(v, ctl, 10, true));
          rec[name]={falls: rs.filter(r=>r.fell).length+'/'+N, meanT: rs.filter(r=>r.fell).length? +(rs.filter(r=>r.fell).reduce((a,r)=>a+r.t,0)/rs.filter(r=>r.fell).length).toFixed(2):null, maxPhiDeg:+Math.max(...rs.map(r=>r.maxPhiDeg)).toFixed(1)};
        }
        out[kmh+'kmh']=rec;
      }
      // ขี่จริงจากจุดเริ่ม 30 กม./ชม. ไม่กดอะไรเลย (รถไหลช้าลงเอง)
      const coast=[]; for(let i=0;i<N;i++) coast.push(run(8.5, null, 40, false)); out.coastNoInput=coast;
      const coastL=[]; for(let i=0;i<N;i++) coastL.push(run(8.5, tilt(1,0.25), 40, false)); out.coastTiltLight=coastL;
      return out;})()""")
    print('BALANCE', J(bal), flush=True)

    # ---- FALL + หน้าปัด ----
    await t.ev(RESET, [-60, -1.6])
    f = await t.ev(r"""(()=>{const g=__game; g.v=2; let k=0; for(;k<60*4;k++){ g.input.btn.left=1; window.__upd(1/60); if(g.state==='fallen') break;} g.input.btn.left=0; return {t:+(k/60).toFixed(2), state:g.state};})()""")
    await t.ev(STEP, [30, None, None])
    u = await t.ev(UIQ); print('FALL', J(f), J(u), flush=True)
    await t.shot('F_fallen_speedo', 300)
    rec = await t.ev(STEP, [120, None, None]); print('FALL recover', rec, J(await t.ev(UIQ)), flush=True)
    # ล้มตอนเร็ว (ไม่ใช่ช้า): เอียงซ้ายค้างที่ 30
    await t.ev(RESET, [-140, -1.6])
    f2 = await t.ev(r"""(()=>{const g=__game; g.v=8.5; g.invuln=99; let k=0; for(;k<60*5;k++){ g.input.btn.left=1; g.invuln=99; window.__upd(1/60); if(g.state==='fallen') break;} g.input.btn.left=0; return {t:+(k/60).toFixed(2), state:g.state, speedVal:document.getElementById('speedVal').innerText};})()""")
    print('FALL fast', J(f2), flush=True)

    # ---- หยุดไกล / โซน / ----
    for tag, y0, brakeAt in [('FAR', -70, -40), ('MID', -50, -24), ('ZONE', -40, -17.5)]:
        await t.ev(RESET, [y0, 2.6])
        r = await t.ev(STEP, [60 * 20, f"(g)=>{{ g.input.btn.brake = g.pos.Y>{brakeAt}?1:0; }}", ['question', 'creep']])
        r2 = await t.ev(STEP, [60 * 2, "(g)=>{ g.input.btn.brake = 1; }", ['question', 'creep']])
        print('STOP', tag, r, r2, J(await t.ev(UIQ)), flush=True)
        if tag == 'FAR': await t.shot('ST_far', 300)
        await t.ev("__game.input.btn.brake=0")
    # ---- ขอบทาง ----
    await t.ev(RESET, [-120, -1.6])
    c = await t.ev(r"""(()=>{const g=__game; g.invuln=99; const s0=g.score; let k=0, w=''; for(;k<60*4;k++){ g.invuln=99; g.input.btn.left = k<40?1:0; window.__upd(1/60); const e=document.getElementById('warning'); if(!e.hidden && e.innerText) {w=e.innerText; break;} if(g.state!=='drive') break;} g.input.btn.left=0;
       return {t:+(k/60).toFixed(2), warn:w, state:g.state, X:+g.pos.X.toFixed(2), dScore:g.score-s0, v:+(g.v*3.6).toFixed(1)};})()""")
    print('CURB', J(c), flush=True)
    # ---- ชนรถ ----
    await t.ev(RESET, [-150, -1.6])
    cr = await t.ev(r"""(()=>{const g=__game; for(let k=0;k<30;k++) window.__upd(1/60); const n=g.npcs.find(x=>x.actor==='carLeft'); if(!n) return 'no actor';
       g.pos.X = n.X; g.pos.Y = n.Y - n.half - 6; g.heading=0; g.phi=0; g.v=14; const s0=g.score; let w=''; let minD=99;
       for(let k=0;k<60*3;k++){ g.input.btn.accel=1; g.pos.X=n.X; g.phi=0; window.__upd(1/60); minD=Math.min(minD, n.Y-n.half-g.pos.Y); const e=document.getElementById('warning'); if(!e.hidden && e.innerText) w=e.innerText; if(g.state!=='drive') break;}
       g.input.btn.accel=0; return {dScore:g.score-s0, warn:w, minCenterGap:+minD.toFixed(2), state:g.state};})()""")
    print('CRASH-CAR', J(cr), flush=True)
    # ---- คีย์บอร์ดจริง ----
    await t.ev(RESET, [-150, -1.6]); await t.ev("__game.invuln=99")
    await t.pg.keyboard.down('ArrowUp'); k1 = await t.ev(STEP, [60, None, None]); await t.pg.keyboard.up('ArrowUp')
    await t.pg.keyboard.down('ArrowRight'); k2 = await t.ev(STEP, [30, None, None]); await t.pg.keyboard.up('ArrowRight')
    k2b = await t.ev(STEP, [60, None, None])
    await t.pg.keyboard.down('ArrowLeft'); k2c = await t.ev(STEP, [30, None, None]); await t.pg.keyboard.up('ArrowLeft')
    await t.pg.keyboard.down(' '); k3 = await t.ev(STEP, [90, None, None]); await t.pg.keyboard.up(' ')
    print('KEYS up1s', k1, '\n right0.5', k2, '\n release1s', k2b, '\n left0.5', k2c, '\n space1.5s', k3, flush=True)
    # ---- หมดเวลา ----
    await t.ev(RESET, [-30, 2.6])
    await t.ev(STEP, [60 * 20, "(g)=>{ g.input.btn.brake = g.pos.Y>-12?1:0; }", ['question']])
    await t.ev("__game.input.btn.brake=0")
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
    tl = await t.ev("__game.timerLeft")
    tm = await t.ev(STEP, [60 * 6, None, ['modal']]); await t.pg.wait_for_timeout(400)
    print('TIMEOUT start', tl, tm, J(await t.ev(UIQ)), flush=True)
    await t.shot('T_timeout_popup', 200)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()
run(go)
