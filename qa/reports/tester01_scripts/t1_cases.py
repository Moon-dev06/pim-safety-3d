# กรณีหยุดไกล/ใกล้/เลยเส้น, ล้ม/ทรงตัว, ชนขอบ, ชนรถ, ขับเร็วเกิน, คีย์บอร์ดจริง, หมดเวลาเลือก
import json, sys
from t1lib2 import *

def J(x): return json.dumps(x, ensure_ascii=False)

RESET = """((y) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = 2.6; g.syncPlayer(); g.startDrive(); return g.state; })"""
UIQ = """(()=>{const t=id=>{const e=document.getElementById(id);return e&&!(e.hidden||getComputedStyle(e).display==='none')?(e.innerText||'').trim():null};
  return {state:__game.state, nav:t('nav'), warning:t('warning'), modal:t('modal'), timer:t('timer'), X:+__game.pos.X.toFixed(2), Y:+__game.pos.Y.toFixed(2), v:+(__game.v*3.6).toFixed(1), score:+__game.score.toFixed(1)}})()"""

async def case_stop(t, name, brakeAt, extra=None):
    await t.ev(RESET, brakeAt - 25 if brakeAt > -30 else -60)
    r = await t.ev(STEP, [60 * 20, f"(g)=>{{ g.input.btn.brake = g.pos.Y>{brakeAt}?1:0; }}", ['question', 'creep']])
    u = await t.ev(UIQ)
    print(name, 'after brake', r, J(u), flush=True)
    return r, u

async def settle(t):
    st = await t.ev("__game.state")
    if st in ('creep', 'question'):
        await t.ev(STEP, [60 * 10, None, ['question']])
        await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)

async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM)
    await t.start()
    await t.ev(FREEZE)
    out = {}

    # ---- 1) หยุดไกลเส้นมาก (Y ~ -35): ต้องไม่เข้าคำถาม และบอกให้ขยับเข้าไป ----
    r, u = await case_stop(t, 'FAR', -40)
    r2 = await t.ev(STEP, [60 * 3, "(g)=>{ g.input.btn.brake = 1; }", ['question', 'creep']])
    u2 = await t.ev(UIQ); print('FAR hold 3s', r2, J(u2), flush=True)
    await t.shot('C_far_stop', 600)
    # ขยับเข้าไปต่อเอง: เร่งแล้วเบรกที่ -12
    r3 = await t.ev(STEP, [60 * 20, "(g)=>{ g.input.btn.accel = g.pos.Y<-20?1:0; g.input.btn.brake = g.pos.Y>-14?1:0; }", ['question', 'creep']])
    print('FAR re-approach', r3, J(await t.ev(UIQ)), flush=True)
    await settle(t)
    await t.ev("__game.input.btn.accel=0; __game.input.btn.brake=0")

    # ---- 2) หยุดช่วง -20 (ระหว่าง -40..-14): ----
    r, u = await case_stop(t, 'MID-20', -24)
    await t.shot('C_stop_-20', 500)

    # ---- 3) หยุด -13 (ในโซน) -> creep เข้าไปเอง ----
    r, u = await case_stop(t, 'ZONE-13', -17.5)
    if r['state'] == 'creep':
        await t.shot('C_creep_start', 400)
        c = await t.ev(STEP, [60 * 10, None, ['question']]); print('ZONE creep ->', c, flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
    print('ZONE stopPos', await t.ev("JSON.stringify(__game.stopPos)"), flush=True)
    await t.ev("__game.input.btn.brake=0")

    # ---- 4) หยุดใกล้เส้นมาก (เบรกที่ -5.5 -> หยุดราว -0.3) ----
    r, u = await case_stop(t, 'NEAR', -5.5)
    y_before = r['Y']
    await t.pg.wait_for_timeout(200)
    print('NEAR stopPos', await t.ev("JSON.stringify(__game.stopPos)"), 'jump back m', round(await t.ev("__game.stopPos.Y") - y_before, 2), flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
    await t.shot('C_near_choose', 500)
    await t.ev("__game.input.btn.brake=0")

    # ---- 5) ไม่เบรกเลย ขับเลยเส้น ----
    await t.ev(RESET, -30)
    log = await t.ev("""(()=>{const g=__game; const rows=[]; for(let k=0;k<60*15;k++){ g.input.btn.accel=1; window.__upd(1/60);
        if(k%15===0) rows.push([+g.pos.Y.toFixed(2), +(g.v*3.6).toFixed(1), g.state, g.passedLine, +g.score.toFixed(1), (document.getElementById('warning').hidden?'':document.getElementById('warning').innerText)]);
        if(g.state!=='drive') break;} g.input.btn.accel=0; return {rows, last:[g.pos.Y, g.state, JSON.stringify(g.stopPos)]};})()""")
    maxY = max(rw[0] for rw in log['rows'])
    print('PASS-LINE rows(tail)', J(log['rows'][-12:]), 'last', log['last'], 'maxY', maxY, flush=True)
    await t.shot('C_pastline_question', 300)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
    print('PASS-LINE stopPos', await t.ev("JSON.stringify(__game.stopPos)"), flush=True)
    await t.shot('C_pastline_choose', 500)

    # ---- 6) ทรงตัว: ไม่บังคับเลย ที่ความเร็วสูง vs ต่ำ (10 รอบ) ----
    bal = await t.ev("""(()=>{const g=__game; const res={fast:[], slow:[]};
      for (const [kind, v0] of [['fast', 8.5], ['slow', 1.6]]) for (let i=0;i<10;i++){ g.resetLevel(); g.pos.Y=-80; g.pos.X=1.5; g.v=v0; g.startDrive(); g.input.enabled=true;
        let k=0; for(;k<60*6;k++){ g.v=v0; window.__upd(1/60); if(g.state==='fallen') break; } res[kind].push(g.state==='fallen'? +(k/60).toFixed(2) : null); }
      return res;})()""")
    print('BALANCE no-input fall times s (null=ไม่ล้มใน 6 วิ)', J(bal), flush=True)

    # ---- 7) ล้ม: เอียงซ้ายเต็มที่ตอนช้า ----
    await t.ev(RESET, -60)
    f = await t.ev("""(()=>{const g=__game; g.v=2; const rows=[]; let k=0; for(;k<60*4;k++){ g.input.btn.left=1; window.__upd(1/60); if(k%10===0) rows.push([+(k/60).toFixed(2), g.state, +(g.phi*57.3).toFixed(1), +(g.v*3.6).toFixed(1)]); if(g.state==='fallen') break;} g.input.btn.left=0;
        return {t:+(k/60).toFixed(2), state:g.state, score:g.score, rows};})()""")
    print('FALL lean-left slow', J(f), flush=True)
    await t.ev(STEP, [40, None, None])
    print('FALL ui', J(await t.ev(UIQ)), 'lean phi', await t.ev("(__game.lean.rotation.z*57.3).toFixed(1)"), flush=True)
    await t.shot('C_fallen', 400)
    rec = await t.ev(STEP, [120, None, None]); print('FALL recover', rec, flush=True)
    # ล้มตอนเร็ว: เอียงเต็มที่ที่ 30 km/h
    f2 = await t.ev("""(()=>{const g=__game; g.resetLevel(); g.pos.Y=-120; g.pos.X=1.5; g.v=8.5; g.startDrive(); let k=0; for(;k<60*4;k++){ g.input.btn.left=1; window.__upd(1/60); if(g.state==='fallen') break;} g.input.btn.left=0; return {t:+(k/60).toFixed(2), state:g.state, X:g.pos.X, phi:+(g.phi*57.3).toFixed(1)};})()""")
    print('FALL lean-left fast(30km/h)', J(f2), flush=True)

    # ---- 8) ชนขอบทาง: เอียงขวาค้าง ----
    await t.ev(RESET, -120)
    c = await t.ev("""(()=>{const g=__game; const s0=g.score; let k=0, w=''; for(;k<60*4;k++){ g.input.btn.right = k<40?1:0; window.__upd(1/60); const e=document.getElementById('warning'); if(!e.hidden && e.innerText) {w=e.innerText; break;} if(g.state!=='drive') break;} g.input.btn.right=0;
       return {t:+(k/60).toFixed(2), warn:w, state:g.state, X:+g.pos.X.toFixed(2), dScore:g.score-s0, v:+(g.v*3.6).toFixed(1)};})()""")
    print('CURB', J(c), flush=True)
    await t.shot('C_curb', 200)

    # ---- 9) ชนรถเก๋งในเหตุการณ์ (A) จากด้านหลัง: ตั้ง X ตรงเลนรถเก๋ง แล้วเร่งตาม ----
    await t.ev(RESET, -90)
    cr = await t.ev("""(()=>{const g=__game; for(let k=0;k<30;k++) window.__upd(1/60); const n=g.npcs.find(x=>x.actor==='carLeft'); if(!n) return 'no actor';
       g.pos.X = n.X; g.pos.Y = n.Y - n.half - 6; g.heading=0; g.phi=0; g.v=12; const s0=g.score; const rows=[]; let w='';
       for(let k=0;k<60*4;k++){ g.input.btn.accel=1; g.pos.X=n.X; window.__upd(1/60); const gap=window.__gap2(g.player, n.obj);
         const e=document.getElementById('warning'); if(!e.hidden && e.innerText) w=e.innerText;
         if(k%6===0) rows.push([+(k/60).toFixed(2), +gap.toFixed(2), +(g.v*3.6).toFixed(1), +(n.Y-g.pos.Y).toFixed(2), g.state]); if(g.state!=='drive') break;}
       g.input.btn.accel=0; return {dScore:g.score-s0, warn:w, minGap:Math.min(...rows.map(r=>r[1])), rows:rows.slice(0,30)};})()""")
    print('CRASH-CAR', J(cr), flush=True)
    await t.shot('C_crash_car', 200)

    # ---- 10) ขับเร็วเกิน: เร่งค้าง ----
    await t.ev(RESET, -172)
    sp = await t.ev("""(()=>{const g=__game; const s0=g.score; let k=0, w='', tOver=null; for(;k<60*25;k++){ g.input.btn.accel=1; g.pos.X=1.5; window.__upd(1/60); const e=document.getElementById('warning'); if(g.v*3.6>60.5 && tOver===null) tOver=k/60; if(!e.hidden&&e.innerText) w=e.innerText; if(g.pos.Y>-40) break;} g.input.btn.accel=0;
      return {tOver, vmax:+(g.v*3.6).toFixed(1), warn:w, dScore:+(g.score-s0).toFixed(1), Y:+g.pos.Y.toFixed(1), speedVal:document.getElementById('speedVal').innerText};})()""")
    print('SPEEDING', J(sp), flush=True)
    await t.shot('C_speeding', 200)

    # ---- 11) คีย์บอร์ดจริง: กด ArrowUp / ArrowRight / Space ----
    await t.ev(RESET, -150)
    await t.ev("window.__freeze=false")
    await t.pg.keyboard.down('ArrowUp'); await t.ev(FREEZE)
    k1 = await t.ev(STEP, [60, None, None]); await t.pg.keyboard.up('ArrowUp')
    await t.pg.keyboard.down('ArrowRight'); k2 = await t.ev(STEP, [45, None, None]); await t.pg.keyboard.up('ArrowRight')
    k2b = await t.ev(STEP, [90, None, None])
    await t.pg.keyboard.down(' '); k3 = await t.ev(STEP, [60, None, None]); await t.pg.keyboard.up(' ')
    print('KEYS up', k1, '\n right', k2, '\n release', k2b, '\n space', k3, flush=True)

    # ---- 12) หมดเวลาเลือก ----
    await t.ev(RESET, -30)
    await t.ev("__game.timerLeft = 5; __game.timedOut=false;")
    await t.ev(STEP, [60 * 20, "(g)=>{ g.input.btn.brake = g.pos.Y>-12?1:0; }", ['question']])
    await t.ev("__game.input.btn.brake=0")
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
    tl = await t.ev("__game.timerLeft"); print('TIMEOUT timerLeft at choose', tl, flush=True)
    await t.shot('C_timer_choose', 300)
    tm = await t.ev(STEP, [60 * 6, None, ['modal']])
    await t.pg.wait_for_timeout(500)
    u = await t.ev(UIQ); print('TIMEOUT', tm, J(u), flush=True)
    await t.shot('C_timeout_popup', 300)
    await t.ev("document.querySelector('#modal .btn').click()"); await t.pg.wait_for_timeout(500)
    u = await t.ev(UIQ); print('TIMEOUT after ok', J(u), 'hotspots', await t.ev("[...document.querySelectorAll('#hotspots .hotspot')].map(e=>e.innerText+':'+e.className)"), flush=True)
    s2 = await t.ev(STEP, [60 * 10, None, ['modal']]); print('TIMEOUT wait 10s more', s2, flush=True)
    await t.shot('C_after_timeout', 300)
    print('ERRS', t.errs, '\nCONSOLE', t.cons, flush=True)
    await t.close()

run(go)
