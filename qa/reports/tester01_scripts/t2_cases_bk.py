# รอบ 2: ความเร็วถึง 60/เตือน, ถอยกลับเส้น, ทรงตัว (ไม่บังคับ/ประคองเบาๆ), ล้ม+หน้าปัด, รถโผล่, หยุดไกล/ใกล้, ขอบทาง, ชนรถ, คีย์บอร์ด, หมดเวลา
import json
from t2lib import *
def J(x): return json.dumps(x, ensure_ascii=False)
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.syncPlayer(); g.startDrive(); return g.state; })"""
UIQ = """(()=>{const t=id=>{const e=document.getElementById(id);return e&&!(e.hidden||getComputedStyle(e).display==='none')?(e.innerText||'').trim():null};
  return {state:__game.state, nav:t('nav'), warning:t('warning'), modal:t('modal'), speedVal:t('speedVal'), X:+__game.pos.X.toFixed(2), Y:+__game.pos.Y.toFixed(2), v:+(__game.v*3.6).toFixed(1), score:+__game.score.toFixed(1)}})()"""

async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False)
    await t.ev(FREEZE)
    # ภาพระหว่างถอย (กล้องปกติ POV)
    await t.ev(RESET, [-30, 2.6])
    r = await t.ev(STEP, [60 * 10, "(g)=>{ g.input.btn.accel = g.state==='drive'?1:0; }", ['backup']]); print('BK1', r, flush=True)
    await t.shot('BK_start_backup', 300)
    r = await t.ev(STEP, [90, "(g)=>{ g.input.btn.accel = 0; }", ['question']]); print('BK2', r, flush=True); await t.shot('BK_mid_backup', 300)
    await t.ev("(()=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); const p=g.player.position; g.camera.position.set(p.x-6, 3, p.z+3); g.camera.lookAt(p.x, 0.8, p.z-3);})()")
    await t.shot('BK_mid_backup_side', 400)
    await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false);})()")
    r = await t.ev(STEP, [60 * 8, None, ['question']]); print('BK3', r, flush=True)
    await t.pg.wait_for_timeout(3000); print('BK state', await t.ev("__game.state"), flush=True)
    await t.shot('BK_end_question', 600)
    await t.close()
run(go)
