# รอบ 2: วงจรครบด้วยการคลิกจริง (B ผิด -> C ผิด -> A ถูก -> การ์ด -> ปลอดภัย -> จบ -> เล่นอีกครั้ง), ขนาดกรอบกด, เวลาคำบรรยาย, ล้มซ้ำหลังลุก
import json
from pm03lib import *
def J(x): return json.dumps(x, ensure_ascii=False)
RECT = """(()=>[...document.querySelectorAll('#hotspots .hotspot')].map(e=>{const r=e.getBoundingClientRect(); return {k:e.innerText.trim(), cls:e.className, w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.x), y:Math.round(r.y), pe:getComputedStyle(e).pointerEvents, op:getComputedStyle(e).opacity}}))()"""
# เดินภาพเหตุการณ์ทีละเฟรม บันทึกเวลาที่คำบรรยายเปลี่ยน + เวลาชน
ANIMRUN = r"""((maxT)=>{const g=__game; const an=g.anim; let last=null; const caps=[]; let k=0;
  while(g.state==='anim' && k++<60*maxT){ window.__upd(1/60); const c=document.getElementById('caption'); const ct=c&&!c.hidden?c.innerText.trim():''; if(ct!==last){ caps.push([+(an.t).toFixed(2), ct]); last=ct; } if(g.state!=='anim') break; }
  for(let i=0;i<60;i++) g.updateCamera(1/60); return {t:+an.t.toFixed(2), hitT: an.hitT===null?null:+an.hitT.toFixed(2), caps, state:g.state};})"""

async def click_spot(t, key):
    r = [h for h in await t.ev(RECT) if h['k'] == key][0]
    await t.pg.mouse.click(r['x'] + r['w'] / 2, r['y'] + r['h'] / 2)
    await t.pg.wait_for_function("__game.state==='anim'", timeout=60000)

async def go(p):
    t = await T(p, 'startY=-30').open()
    await to_choose(t)
    await t.shot('L_choose', 300)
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
    # ล้มแล้วลุก: ไม่บังคับต่อ จะล้มซ้ำกี่ครั้งใน 10 วิ (10 รอบ) / ประคองเบาๆ
    rr = await t.ev(r"""(()=>{const g=__game; const res={none:[], tilt:[]};
      for (const mode of ['none','tilt']) for (let i=0;i<10;i++){ g.resetLevel(); g.pos.Y=-120; g.pos.X=-1.6; g.v=2; g.syncPlayer(); g.startDrive(); g.input.enabled=true; g.invuln=0;
        let falls=0, prev=g.state, h=[]; for(let k=0;k<60*10;k++){ g.npcs.forEach(n=>{ if(!n.actor) n.Y=999; });
          if (g.state==='drive') { if (falls===0) { g.input.btn.left=1; } else { g.input.btn.left=0;
            if (mode==='tilt') { g.input.mode='tilt'; g.input.tilt.last=1; h.push(g.phi); const ph=h[Math.max(0,h.length-16)]; const l=Math.max(-1,Math.min(1,-1*ph/0.593)); g.input.tilt.value=l*28+Math.sign(l)*1.5; } } }
          window.__upd(1/60); if (g.state==='fallen' && prev!=='fallen') falls++; prev=g.state; }
        g.input.mode='keys'; g.input.tilt.last=0; g.input.btn.left=0; res[mode].push(falls); }
      return res;})()""")
    print('REFALL (จำนวนครั้งที่ล้มใน 10 วิ รวมครั้งแรกที่ตั้งใจล้ม)', J(rr), flush=True)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()
run(go)
