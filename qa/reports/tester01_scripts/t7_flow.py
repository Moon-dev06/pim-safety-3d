# รอบ 7: วงจรเกมครบจากจุดเริ่มจริง (คลิกจริงทุกปุ่ม): ขี่ -> หยุด -> คำถาม -> เลือก B ผิด -> C ผิด -> A ถูก -> การ์ดความรู้ -> ภาพปลอดภัย -> จบด่าน -> เล่นอีกครั้ง
#   -> ล้ม (เอียงสุดที่ความเร็วต่ำ) + ลุกขี่ต่อ -> เลยเส้น (ถอย/หรี่จอ) -> หมดเวลาเลือก -> ตอบผิดจนหัวใจหมด -> เริ่มใหม่
import sys, json
from t7lib import *
import t7_drive as D
RECT = """(()=>[...document.querySelectorAll('#hotspots .hotspot')].map(e=>{const r=e.getBoundingClientRect(); return {k:e.innerText.trim(), cls:e.className, w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.x), y:Math.round(r.y)}}))()"""
ANIMRUN = r"""((maxT)=>{const g=__game; const an=g.anim; let last=null; const caps=[]; let k=0;
  while(g.state==='anim' && k++<60*maxT){ window.__upd(1/60); const c=document.getElementById('caption'); const ct=c&&!c.hidden?c.innerText.trim():''; if(ct!==last){ caps.push([+(an.t).toFixed(2), ct]); last=ct; } }
  for(let i=0;i<30;i++) g.updateCamera(1/60); return {t:+an.t.toFixed(2), hitT: an.hitT==null?null:+an.hitT.toFixed(2), caps, state:g.state};})"""
UNTIL = r"""((T)=>{const g=__game; while(g.state==='anim' && g.anim.t<T) window.__upd(1/60); for(let i=0;i<20;i++) g.updateCamera(1/60); return [g.state, g.anim? +g.anim.t.toFixed(2):null, g.anim? g.anim.hitT:null];})"""
UNTILHIT = r"""(()=>{const g=__game; while(g.state==='anim' && g.anim.hitT==null) window.__upd(1/60); for(let i=0;i<20;i++) g.updateCamera(1/60); const c=document.getElementById('caption'); return [g.state, +g.anim.t.toFixed(2), c&&!c.hidden?c.innerText:''];})"""
STAT = "(()=>({state:__game.state, hearts:__game.hearts, score:+__game.score.toFixed(1), heartsDom:document.querySelectorAll('#hearts .on, .hearts .on, #hearts span:not(.off)').length, wrong:__game.wrongCount, cam:__game.camMode, fov:+__game.camera.fov.toFixed(1), modal:(document.getElementById('modal')&&!document.getElementById('modal').hidden)?document.getElementById('modal').innerText.slice(0,400):null}))()"
async def clickspot(t, key):
    r = [h for h in await t.ev(RECT) if h['k'] == key][0]
    await t.pg.mouse.click(r['x'] + r['w'] / 2, r['y'] + r['h'] / 2)
    await t.pg.wait_for_function("__game.state==='anim'", timeout=60000)
async def modal_btn(t, sel='#modal .btn'):
    await t.pg.wait_for_function(f"document.querySelector('{sel}') && __game.state==='modal'", timeout=120000)
    b = await t.ev(f"(()=>{{const r=document.querySelector('{sel}').getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2, document.querySelector('{sel}').innerText];}})()")
    return b
async def drive_to_choose(t, tag, sfx, plan=None, brakeAt=-16, shots=True):
    await t.ev("window.__SHOTAT=[]")
    r = await t.ev(D.DRIVE, [plan or [[-999, -1.6], [-95, 1.8], [-60, 2.4]], 32, brakeAt, 60 * 90, 60])
    print('DRIVE', tag, J(r), flush=True)
    for i in range(400):
        st = await t.ev("__game.state")
        if st == 'question' and shots and i == 0: await t.shot(f'F_{tag}_question{sfx}', 200)
        if st == 'choose': break
        await t.ev("(()=>{for(let i=0;i<30;i++) window.__upd(1/60);})()")
    await t.pg.wait_for_timeout(500)
    return r
async def go(p):
    vw, vh = (844, 390) if 'land' in sys.argv else (1280, 720); sfx = '' if vw == 1280 else '_m'
    t = T(p, '', vw, vh)
    if vw != 1280: t.ctxopt = {'is_mobile': True, 'has_touch': True}
    await t.open()
    h = await t.ev("(()=>{const r=document.querySelector('#intro .hit').getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2];})()")
    await t.pg.mouse.click(*h)
    await t.pg.wait_for_function("__game.state==='drive' || __game.state==='topic'", timeout=60000)
    print('AFTER START', J(await t.ev(STAT)), flush=True)
    await t.pg.wait_for_function("__game.state==='drive'", timeout=60000)
    await t.ev(FREEZE); await t.ev(D.SETUP)
    await drive_to_choose(t, 'p1', sfx)
    print('CHOOSE1', J(await t.ev(STAT)), J(await t.ev(RECT)), flush=True); await t.shot(f'F_choose1{sfx}', 300)
    for key in ['B', 'C']:
        await clickspot(t, key)
        for T_ in [1.0, 3.5]:
            await t.ev(UNTIL, T_); await t.shot(f'F_clip{key}_t{T_}{sfx}', 200)
        hr = await t.ev(UNTILHIT); print('HIT', key, J(hr), flush=True); await t.shot(f'F_clip{key}_hit{sfx}', 200)
        await t.ev(UNTIL, hr[1] + 1.5); await t.shot(f'F_clip{key}_hit+1.5{sfx}', 200)
        r = await t.ev(ANIMRUN, 25); print('ANIM', key, J(r), flush=True)
        b = await modal_btn(t); await t.pg.wait_for_timeout(600)
        print('POPUP', key, J(await t.ev(STAT)), flush=True); await t.shot(f'F_popup_{key}{sfx}', 200)
        await t.pg.mouse.click(b[0], b[1])
        await t.pg.wait_for_function("__game.state==='choose'", timeout=60000); await t.pg.wait_for_timeout(800)
        print('BACK', key, J(await t.ev(STAT)), J(await t.ev(RECT)), flush=True); await t.shot(f'F_back_{key}{sfx}', 200)
    await clickspot(t, 'A')
    for T_ in [1.0, 3.5]:
        await t.ev(UNTIL, T_); await t.shot(f'F_clipA_t{T_}{sfx}', 200)
    hr = await t.ev(UNTILHIT); print('HIT A', J(hr), flush=True); await t.shot(f'F_clipA_hit{sfx}', 200)
    await t.ev(UNTIL, hr[1] + 1.5); await t.shot(f'F_clipA_hit+1.5{sfx}', 200)
    r = await t.ev(ANIMRUN, 25); print('ANIM A', J(r), flush=True)
    await t.pg.wait_for_function("!document.getElementById('lesson').hidden", timeout=120000); await t.pg.wait_for_timeout(1500)
    print('LESSON', J(await t.ev("document.getElementById('lesson').innerText")), J(await t.ev(STAT)), flush=True); await t.shot(f'F_lesson{sfx}', 300)
    nb = await t.ev("(()=>{const r=document.querySelector('#lesson .next').getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2];})()")
    await t.pg.mouse.click(*nb)
    await t.pg.wait_for_function("__game.state==='anim' && __game.animKind==='safe'", timeout=60000)
    for T_ in [3, 7, 11]:
        await t.ev(UNTIL, T_); await t.shot(f'F_safe_t{T_}{sfx}', 200)
    r = await t.ev(ANIMRUN, 25); print('SAFE', J(r), flush=True)
    b = await modal_btn(t); await t.pg.wait_for_timeout(1000)
    print('COMPLETE', J(await t.ev(STAT)), flush=True); await t.shot(f'F_complete{sfx}', 200)
    await t.pg.mouse.click(b[0], b[1]); await t.pg.wait_for_timeout(2500)
    print('REPLAY', J(await t.ev(STAT)), flush=True); await t.shot(f'F_replay{sfx}', 200)
    # ---- รอบ 2: ล้ม + ลุก + เลยเส้น ----
    for i in range(60):
        if await t.ev("__game.state") == 'drive': break
        await t.ev("(()=>{for(let i=0;i<30;i++) window.__upd(1/60);})()"); await t.pg.wait_for_timeout(200)
    print('P2 start', J(await t.ev(STAT)), J(await t.ev("[__game.pos, __game.v*3.6]")), flush=True)
    await t.ev("(()=>{const g=__game; g.v=2.5; return 1;})()")
    fr = await t.ev(r"""(()=>{const g=__game; const s0=g.score; const rows=[]; let k=0; for(;k<600;k++){ window.__L=1; window.__T=0; window.__B=0; window.__upd(1/60); rows.push([k, g.state, +(g.phi*57.3).toFixed(1)]); if(g.state!=='drive') break; } for(let i=0;i<20;i++) g.updateCamera(1/60); return {k, state:g.state, phi:+(g.phi*57.3).toFixed(1), dscore:+(g.score-s0).toFixed(1), hearts:g.hearts, warn:(document.getElementById('warning')||{}).innerText};})()""")
    print('FALL', J(fr), flush=True); await t.shot(f'F_fall_pov0{sfx}', 200)
    await t.ev("(()=>{window.__L=0; for(let i=0;i<40;i++) window.__upd(1/60); for(let i=0;i<20;i++) __game.updateCamera(1/60);})()"); await t.shot(f'F_fall_pov1{sfx}', 200)
    print('FALL+0.7', J(await t.ev(STAT)), J(await t.ev("[document.getElementById('warning')&&document.getElementById('warning').innerText, __game.fallT]")), flush=True)
    gr = await t.ev(r"""(()=>{const g=__game; let k=0; for(;k<400 && g.state!=='drive';k++){ window.__L=0; window.__T=0; window.__B=0; window.__upd(1/60);} const r=[]; for(let i=0;i<240;i++){ window.__upd(1/60); if(i%20==0) r.push([+(g.v*3.6).toFixed(1), +(g.phi*57.3).toFixed(1), g.state]); } return {k, after4s:r, state:g.state};})()""")
    print('GETUP + 4s hands-off no throttle', J(gr), flush=True); await t.shot(f'F_after_getup{sfx}', 200)
    # เลยเส้น: ขับ 30 กม./ชม. ไม่เบรก
    r = await t.ev(D.DRIVE, [[[-999, 2.4]], 30, 99, 60 * 60, 60]); print('OVERSHOOT drive', J(r), flush=True)
    seen = []
    for i in range(120):
        st = await t.ev("[__game.state, +__game.pos.X.toFixed(2), +__game.pos.Y.toFixed(2), +(__game.v*3.6).toFixed(1), +(+getComputedStyle(document.getElementById('fadecut')||document.body).opacity).toFixed(2), (document.getElementById('warning')||{}).innerText]")
        seen.append(st)
        if st[0] == 'choose': break
        if st[0] in ('backup', 'repos', 'creep') and len([s for s in seen if s[0] == st[0]]) <= 4: await t.shot(f'F_over_{st[0]}_{len(seen)}{sfx}', 100)
        await t.ev("(()=>{for(let i=0;i<20;i++) window.__upd(1/60);})()"); await t.pg.wait_for_timeout(150)
    print('OVERSHOOT seq', J(seen[::2]), flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000); await t.pg.wait_for_timeout(700)
    print('CHOOSE2', J(await t.ev(STAT)), J(await t.ev(RECT)), flush=True); await t.shot(f'F_choose2{sfx}', 200)
    # หมดเวลา: ปล่อยลูปจริงเดิน (unfreeze) 9 วิ
    await t.ev("window.__freeze=false"); await t.ev("window.__norender=false")
    await t.pg.wait_for_timeout(9000)
    print('TIMEOUT', J(await t.ev(STAT)), J(await t.ev("(()=>{const e=document.getElementById('timer'); return e? [e.hidden, e.innerText]:null;})()")), flush=True); await t.shot(f'F_timeout{sfx}', 200)
    if await t.ev("__game.state") == 'modal':
        b = await modal_btn(t); await t.pg.mouse.click(b[0], b[1]); await t.pg.wait_for_timeout(1500)
    print('AFTER TIMEOUT', J(await t.ev(STAT)), flush=True); await t.shot(f'F_after_timeout{sfx}', 200)
    await t.ev("window.__freeze=true"); await t.ev("window.__norender=true")
    # หัวใจหมด: ตอบผิดซ้ำ
    for i in range(8):
        st = await t.ev(STAT)
        if st['state'] != 'choose': break
        await clickspot(t, 'B' if i % 2 == 0 else 'C'); r = await t.ev(ANIMRUN, 30)
        b = await modal_btn(t); await t.pg.wait_for_timeout(500); st = await t.ev(STAT); print('WRONG', i, J(st), flush=True)
        if st['hearts'] in (0, 5) and i > 0 or 'หมด' in (st['modal'] or ''):
            await t.shot(f'F_gameover{sfx}', 200)
        await t.pg.mouse.click(b[0], b[1]); await t.pg.wait_for_timeout(2000)
        st2 = await t.ev(STAT); print('AFTERBTN', i, J(st2), flush=True)
        if st2['state'] != 'choose':
            await t.shot(f'F_after_gameover{sfx}', 200); break
        await t.pg.wait_for_timeout(300)
    print('ERRS', ERRF(t), '\nCONSOLE', CONF(t), flush=True)
    await t.close()
if __name__ == "__main__": run(go)
