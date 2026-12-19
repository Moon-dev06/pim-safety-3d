# รอบ 7b: เครดิต (ปุ่มปิดติดล่างกรอบ, Esc ปิด) ที่ 1280x720 / 844x390 + จอแนวตั้ง 390x844 ต้องขึ้น #rotate
import sys
from t7lib import *
import t7_smoke as S
VIS = r"""(()=>{const e=document.getElementById('rotate'); if(!e) return {exists:false}; const cs=getComputedStyle(e); const r=e.getBoundingClientRect(); return {exists:true, hidden:e.hidden, display:cs.display, vis:cs.visibility, op:cs.opacity, z:cs.zIndex, rect:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)], text:e.innerText.trim().slice(0,80)};})()"""
async def go(p):
    for vw, vh in [(1280, 720), (844, 390), (390, 844)]:
        sfx = f'_{vw}x{vh}'
        t = T(p, '', vw, vh)
        if vw != 1280: t.ctxopt = {'is_mobile': True, 'has_touch': True}
        await t.open()
        print('VP', vw, vh, 'ROTATE', J(await t.ev(VIS)), flush=True)
        await t.shot(f'B7_title{sfx}', 1500)
        c0 = await t.ev(S.CR); l = c0['link']
        if l and l[2] > 0:
            await t.pg.mouse.click(l[0] + l[2] / 2, l[1] + l[3] / 2); await t.pg.wait_for_timeout(600)
            c1 = await t.ev(S.CR)
            card, cl = c1['card'], c1['close']
            inside = card and cl and cl[1] >= card[1] and cl[1] + cl[3] <= card[1] + card[3] + 1 and cl[1] + cl[3] <= vh
            print('OPEN', J({k: v for k, v in c1.items() if k != 'text'}), 'closeVisibleInCard', inside, flush=True)
            await t.shot(f'B7_credits{sfx}', 300)
            if c1['boxHidden'] is False and inside:
                await t.pg.mouse.click(cl[0] + cl[2] / 2, cl[1] + cl[3] / 2); await t.pg.wait_for_timeout(500)
                print('CLOSEBTN (no scroll)', J({k: v for k, v in (await t.ev(S.CR)).items() if k in ('state', 'boxHidden')}), flush=True)
            await t.pg.mouse.click(l[0] + l[2] / 2, l[1] + l[3] / 2); await t.pg.wait_for_timeout(500)
            await t.ev("document.querySelector('#creditsReal .cr-card').scrollTop=200"); await t.pg.wait_for_timeout(300)
            c2 = await t.ev(S.CR); print('SCROLLED close', c2['close'], 'card', c2['card'], flush=True); await t.shot(f'B7_credits_scrolled{sfx}', 300)
            await t.pg.keyboard.press('Escape'); await t.pg.wait_for_timeout(500)
            print('ESC', J({k: v for k, v in (await t.ev(S.CR)).items() if k in ('state', 'boxHidden')}), flush=True)
        print('ERRS', ERRF(t), 'CONSOLE', CONF(t), flush=True)
        await t.close()
run(go)
