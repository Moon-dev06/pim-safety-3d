# รอบ 7: หมดเวลาเลือก (เดินเวลาเกมจริง 7 วิ ด้วย update) + ตอบผิดจนหัวใจหมด -> หน้าหัวใจหมด -> เริ่มใหม่ (แยกจาก t7_flow2 ที่ถูกหยุดกลางทาง)
import sys
from t7lib import *
import t7_flow as F
FF = r"""((st)=>{const g=__game; let k=0; while(g.state!==st && k++<60*60) window.__upd(1/60); for(let i=0;i<20;i++) g.updateCamera(1/60); return [g.state, k];})"""
async def go(p):
    vw, vh = (844, 390) if 'land' in sys.argv else (1280, 720); sfx = '' if vw == 1280 else '_m'
    t = T(p, 'startY=-30', vw, vh)
    if vw != 1280: t.ctxopt = {'is_mobile': True, 'has_touch': True}
    await t.open()
    await t.start(wait_drive=True); await t.ev(FREEZE)
    await t.ev("(()=>{__game.input.btn.brake=1; return 1;})()"); await t.ev(FF, 'question'); await t.ev("(()=>{__game.input.btn.brake=0; return 1;})()")
    print('Q', J(await t.ev(FF, 'choose')), flush=True); await t.shot(f'G_choose{sfx}', 300)
    print('CHOOSE', J(await t.ev(F.STAT)), J(await t.ev(F.RECT)), flush=True)
    r = await t.ev(r"""(()=>{const g=__game; const tm=document.getElementById('timer'); const seq=[]; for(let k=0;k<60*8;k++){ window.__upd(1/60); if(k%30===0) seq.push([+(k/60).toFixed(1), g.state, tm? tm.innerText.trim():null]); if(g.state!=='choose') break; } return seq;})()""")
    print('TIMER', J(r), flush=True); await t.pg.wait_for_timeout(800)
    print('AFTER TIMER', J(await t.ev(F.STAT)), flush=True); await t.shot(f'G_timeout{sfx}', 300)
    if await t.ev("__game.state") == 'modal':
        b = await F.modal_btn(t); await t.pg.mouse.click(b[0], b[1]); await t.pg.wait_for_timeout(1200)
    print('AFTER TIMEOUT BTN', J(await t.ev(F.STAT)), J(await t.ev("(()=>{const e=document.getElementById('timer'); return e?[e.hidden, e.innerText]:null})()")), flush=True); await t.shot(f'G_after_timeout{sfx}', 300)
    print('NOTE: B/C ที่ตอบผิดแล้วกดซ้ำไม่ได้ (hotspot gone) -> ต่อคำถามเสียหัวใจได้สูงสุด 2 ; ตั้ง hearts=1 เพื่อดูหน้าหัวใจหมด', flush=True)
    await t.ev("(()=>{const g=__game; g.hearts=1; g.hud.setHearts(1, 5); return 1;})()")
    for i in range(2):
        st = await t.ev(F.STAT)
        if st['state'] != 'choose': break
        await F.clickspot(t, 'C' if i % 2 == 0 else 'B'); await t.ev(F.ANIMRUN, 30)
        b = await F.modal_btn(t); await t.pg.wait_for_timeout(500); st = await t.ev(F.STAT); print('WRONG', i, J(st), flush=True)
        if st['hearts'] == 0 or 'หมด' in (st['modal'] or ''): await t.shot(f'G_gameover{sfx}', 300)
        await t.pg.mouse.click(b[0], b[1]); await t.pg.wait_for_timeout(2000)
        st2 = await t.ev(F.STAT); print('AFTERBTN', i, J(st2), flush=True)
        if st2['state'] != 'choose':
            await t.shot(f'G_after_gameover{sfx}', 300); break
    print('ERRS', ERRF(t), '\nCONSOLE', CONF(t), flush=True)
    await t.close()
if __name__ == '__main__': run(go)
