# รอบ 5 (สำเนา t4_flow, พอร์ต 8766): วงจรครบ + หน้าปัดระหว่างคลิป + กระจก POV ซ่อนตอนเลือกด้วยการคลิกจริง (B ผิด -> C ผิด -> A ถูก -> การ์ด -> ปลอดภัย -> จบ -> เล่นอีกครั้ง), ขนาดกรอบกด, เวลาคำบรรยาย, ล้มซ้ำหลังลุก
import json
from t5lib import *
def J(x): return json.dumps(x, ensure_ascii=False)
RECT = """(()=>[...document.querySelectorAll('#hotspots .hotspot')].map(e=>{const r=e.getBoundingClientRect(); return {k:e.innerText.trim(), cls:e.className, w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.x), y:Math.round(r.y), pe:getComputedStyle(e).pointerEvents, op:getComputedStyle(e).opacity}}))()"""
# เดินภาพเหตุการณ์ทีละเฟรม บันทึกเวลาที่คำบรรยายเปลี่ยน + เวลาชน
ANIMRUN = r"""((maxT)=>{const g=__game; const an=g.anim; let last=null; const caps=[]; let k=0;
  while(g.state==='anim' && k++<60*maxT){ window.__upd(1/60); const c=document.getElementById('caption'); const ct=c&&!c.hidden?c.innerText.trim():''; if(ct!==last){ caps.push([+(an.t).toFixed(2), ct]); last=ct; } if(k%30===0){ const pm=an.movers&&an.movers.find(m=>m.obj===g.player); (window.__spd=window.__spd||[]).push([g.animKind, +(an.t).toFixed(1), document.getElementById('speedVal').innerText, pm? +(pm.v*3.6).toFixed(1):null]); } if(g.state!=='anim') break; }
  for(let i=0;i<60;i++) g.updateCamera(1/60); return {t:+an.t.toFixed(2), hitT: an.hitT===null?null:+an.hitT.toFixed(2), caps, state:g.state};})"""

async def click_spot(t, key):
    r = [h for h in await t.ev(RECT) if h['k'] == key][0]
    await t.pg.mouse.click(r['x'] + r['w'] / 2, r['y'] + r['h'] / 2)
    await t.pg.wait_for_function("__game.state==='anim'", timeout=60000)

async def go(p):
    t = await T(p, 'startY=-30').open()
    await to_choose(t)
    await t.shot('L_choose', 300)
    print('MIRRORS choose', await t.ev("[__game.state, __game.vmMirrors? __game.vmMirrors.visible : 'no vmMirrors']"), flush=True)
    print('HOTSPOTS 1280x720', J(await t.ev(RECT)), flush=True)
    for key in ['B', 'C']:
        await click_spot(t, key)
        r = await t.ev(ANIMRUN, 20); print('ANIM', key, J(r), flush=True)
        await t.pg.wait_for_function("document.querySelector('#modal .btn') && __game.state==='modal'", timeout=60000)
        await t.pg.wait_for_timeout(500)
        print('POPUP', key, J(await t.ev("document.getElementById('modal').innerText")), 'hearts', await t.ev("__game.hearts"), flush=True)
        await t.shot(f'L_popup_{key}', 200)
        await t.ev("document.querySelector('#modal .btn').click()")
        await t.pg.wait_for_function("__game.state==='choose'", timeout=60000); await t.pg.wait_for_timeout(600)
        print('AFTER', key, J(await t.ev(RECT)), flush=True)
        await t.shot(f'L_after_{key}', 200)
    await click_spot(t, 'A')
    await t.ev("(()=>{const g=__game; for(let i=0;i<6;i++) window.__upd(1/60);})()")
    r = await t.ev(ANIMRUN, 3.0); await t.shot('L_animA_t3', 200)
    r2 = await t.ev(r"""(()=>{const g=__game; const an=g.anim; while(g.state==='anim' && an.hitT===null) window.__upd(1/60); for(let i=0;i<60;i++) g.updateCamera(1/60); const c=document.getElementById('caption'); return {t:+an.t.toFixed(2), cap:c&&!c.hidden?c.innerText:''};})()""")
    print('A at hit', J(r2), flush=True); await t.shot('L_animA_hit', 200)
    r3 = await t.ev(ANIMRUN, 20); print('ANIM A first3s', J(r), 'rest', J(r3), flush=True)
    await t.pg.wait_for_function("!document.getElementById('lesson').hidden", timeout=90000); await t.pg.wait_for_timeout(1500)
    print('LESSON', J(await t.ev("document.getElementById('lesson').innerText")), flush=True)
    await t.shot('L_lesson', 300)
    await t.ev("document.querySelector('#lesson .next').click()")
    await t.pg.wait_for_function("__game.state==='anim' && __game.animKind==='safe'", timeout=60000)
    for i, T_ in enumerate([4, 8, 12]):
        await t.ev(r"""((T)=>{const g=__game; while(g.state==='anim' && g.anim.t<T) window.__upd(1/60); for(let i=0;i<60;i++) g.updateCamera(1/60);})""", T_)
        await t.shot(f'L_safe_t{T_}', 200)
    r = await t.ev(ANIMRUN, 20); print('SAFE', J(r), flush=True)
    await t.pg.wait_for_function("document.querySelector('#modal .btn') && __game.state==='modal'", timeout=60000); await t.pg.wait_for_timeout(800)
    print('COMPLETE', J(await t.ev("document.getElementById('modal').innerText")), flush=True)
    await t.shot('L_complete', 200)
    await t.ev("document.querySelector('#modal .btn').click()")
    await t.pg.wait_for_timeout(3000)
    print('REPLAY state', await t.ev("[__game.state, __game.hearts, __game.score, document.getElementById('board').hidden]"), flush=True)
    await t.shot('L_replay', 200)
    print('SPEEDO in clips', J(await t.ev("window.__spd")), flush=True)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()
run(go)
