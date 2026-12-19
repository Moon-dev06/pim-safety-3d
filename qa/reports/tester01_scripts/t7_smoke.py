# รอบ 7: หน้าเริ่ม + เครดิต (เปิด/ปิด ปุ่ม/พื้นหลัง/Esc ไม่เริ่มเกมเอง) + ประสิทธิภาพ (ms/เฟรม, heap, renderer.info) ช่วงขี่ Y -120 มุมคนขี่ + ภาพ POV
import sys
from t7lib import *
CR = r"""(()=>{const b=document.getElementById('creditsReal'); const l=document.querySelector('.intro-credit'); const R=e=>{if(!e) return null; const r=e.getBoundingClientRect(); return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]};
  const c=b&&b.querySelector('.cr-card'); return {state:__game.state, link:R(l), linkTxt:l&&l.innerText, boxHidden:b?b.hidden:null, card:R(c), cardScroll: c? [c.scrollHeight, c.clientHeight, getComputedStyle(c).overflowY]:null, close:R(b&&b.querySelector('[data-close]')), text: b? b.innerText.slice(0,1500):null};})()"""
PERF = r"""(async (sec)=>{const g=__game; window.__norender=false; const r=g.renderer; const t0=performance.now(); let n=0; const ft=[]; let last=t0;
  await new Promise(res=>{const f=()=>{const now=performance.now(); ft.push(now-last); last=now; n++; if(now-t0<sec*1000) requestAnimationFrame(f); else res();}; requestAnimationFrame(f);});
  ft.shift(); ft.sort((a,b)=>a-b); const inf=r.info; const m=performance.memory;
  return {frames:n, sec, msMedian:+ft[Math.floor(ft.length/2)].toFixed(0), msP90:+ft[Math.floor(ft.length*0.9)].toFixed(0), calls:inf.render.calls, tris:inf.render.triangles, geoms:inf.memory.geometries, tex:inf.memory.textures, heapMB: m? +(m.usedJSHeapSize/1048576).toFixed(1):null, state:g.state, Y:+g.pos.Y.toFixed(1)};})"""
async def go(p):
    vw, vh = (844, 390) if 'land' in sys.argv else ((390, 844) if 'port' in sys.argv else (1280, 720)); sfx = '' if vw == 1280 else f'_{vw}x{vh}'
    t = T(p, '', vw, vh)
    if vw != 1280: t.ctxopt = {'is_mobile': True, 'has_touch': True, 'device_scale_factor': 1}
    await t.open(); print('LOAD s', round(t.loadT, 1), flush=True)
    await t.shot(f'S_title{sfx}', 1500)
    print('CR0', J(await t.ev(CR)), flush=True)
    l = (await t.ev(CR))['link']
    await t.pg.mouse.click(l[0] + l[2] / 2, l[1] + l[3] / 2); await t.pg.wait_for_timeout(600)
    c1 = await t.ev(CR); print('CR_open', J(c1), flush=True); await t.shot(f'S_credits{sfx}', 300)
    if c1['cardScroll'] and c1['cardScroll'][0] > c1['cardScroll'][1]:
        await t.ev("document.querySelector('#creditsReal .cr-card').scrollTop=9999"); await t.shot(f'S_credits_scrolled{sfx}', 300)
    cl = (await t.ev(CR))['close']; print('CLOSE rect after scroll', cl, flush=True); await t.pg.mouse.click(cl[0] + cl[2] / 2, cl[1] + cl[3] / 2); await t.pg.wait_for_timeout(600)
    print('CR_closebtn', J({k: v for k, v in (await t.ev(CR)).items() if k != 'text'}), flush=True); await t.shot(f'S_credits_closed{sfx}', 300)
    await t.pg.mouse.click(l[0] + l[2] / 2, l[1] + l[3] / 2); await t.pg.wait_for_timeout(400)
    await t.pg.mouse.click(5, 5); await t.pg.wait_for_timeout(600)
    print('CR_backdrop', J({k: v for k, v in (await t.ev(CR)).items() if k != 'text'}), flush=True)
    await t.pg.mouse.click(l[0] + l[2] / 2, l[1] + l[3] / 2); await t.pg.wait_for_timeout(400)
    await t.pg.keyboard.press('Escape'); await t.pg.wait_for_timeout(500)
    print('CR_esc', J({k: v for k, v in (await t.ev(CR)).items() if k != 'text'}), flush=True)
    await t.ev("(()=>{const b=document.getElementById('creditsReal'); if(b) b.hidden=true; return 1;})()")
    await t.start(wait_drive=True)
    await t.ev("(()=>{const g=__game; g.pos.Y=-120; g.pos.X=-1.6; g.syncPlayer(); g.invuln=99; return 1;})()")
    for i in range(2):
        print('PERF', i, J(await t.ev(PERF, 8)), flush=True)
    await t.ev("window.__norender=true")
    await t.ev("(()=>{const g=__game; g.pos.Y=-120; g.pos.X=-1.6; g.v=8; g.phi=0; g.heading=0; g.syncPlayer(); return 1;})()")
    await t.shot(f'S_pov_Y-120{sfx}', 800)
    print('ERRS', ERRF(t), '\nCONSOLE', CONF(t), flush=True)
    await t.close()
if __name__ == "__main__": run(go)
