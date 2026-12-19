# รอบ 5: ภาพข้อความรถล้มจริง (ล้มจากการขี่ช้า+เอียง) — กันข้อความหายก่อนถ่าย (ภาพหน้าจอเครื่องนี้ใช้ > 2.2 วิ) ด้วย clearTimeout(hud.warnTimer) หลังเกมสั่ง warn แล้ว
import sys
from t5lib import *
from t5_ui import LINES
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.syncPlayer(); g.startDrive(); return g.state; })"""
async def go(p):
    for mob in [False, True]:
        vw, vh = (844, 390) if mob else (1280, 720); sfx = '_m' if mob else ''
        t = T(p, 'startY=-60', vw, vh)
        if mob: t.ctxopt = {'has_touch': True, 'is_mobile': True, 'device_scale_factor': 1}
        await t.open()
        await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=120000); await t.ev(FREEZE)
        await t.ev(RESET, [-60, -1.6])
        f = await t.ev(r"""(()=>{const g=__game; g.v=2; let k=0; for(;k<60*4;k++){ g.input.btn.left=1; window.__upd(1/60); if(g.state==='fallen') break;} g.input.btn.left=0; clearTimeout(g.hud.warnTimer); return {t:+(k/60).toFixed(2), state:g.state};})()""")
        await t.ev(STEP, [20, None, None]); await t.ev("clearTimeout(__game.hud.warnTimer)")
        L = await t.ev(LINES, 'warning'); print('FALLMSG', vw, J(f), J(L), 'touch', await t.ev("__game.touch"), flush=True)
        await t.shot(f'U_fall_msg_held{sfx}', 300)
        await t.close()
run(go)
