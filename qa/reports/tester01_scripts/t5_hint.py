# รอบ 5b: คำแนะนำตอนเริ่มขับบนจอสัมผัส (ไม่มีเซนเซอร์เอียง -> โหมดปุ่มกด) และบนคอม — ข้อความอะไร + ภาพ (ยืดเวลาแสดงคำแนะนำด้วยการเก็บ opacity ไว้)
from t5lib import *
async def go(p):
    for vw, vh, touch in [(844, 390, True), (1280, 720, False)]:
        t = T(p, 'startY=-60', vw, vh)
        if touch: t.ctxopt = {'has_touch': True, 'is_mobile': True, 'device_scale_factor': 1}
        await t.open()
        await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=120000); await t.ev(FREEZE)
        r = await t.ev("""(()=>{const h=document.getElementById('hint'); const m=document.getElementById('modeBtn'); h.style.transition='none'; h.style.opacity=1;
          return {touch: __game.touch, mode: __game.input.mode, hintHidden: h.hidden, hint: h.innerText, modeBtn: m && !m.hidden ? m.innerText : null};})()""")
        print('HINT', vw, J(r), flush=True)
        await t.shot(f'U_hint_start{"_m" if touch else ""}', 200)
        await t.close()
run(go)
