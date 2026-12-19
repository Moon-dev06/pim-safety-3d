# รอบ 6: เล่นเวลาจริง (ไม่ freeze) เลือก C (ผิด) -> ป๊อปอัป -> ตกลง -> กลับหน้าเลือก: วง A/B อยู่ตรงรถไหม (fov ซูมของคลิป C ค้างตอนคำนวณวง?)
import sys
from t6lib import *
import t5_nat as N
async def go(p):
    vw, vh = (844, 390) if 'mobile' in sys.argv else (1280, 720); sfx = '_m' if vw == 844 else ''
    t = T(p, 'startY=-30', vw, vh)
    await t.open(); await t.ev("window.__norender=false"); await t.ev(VGEOM)
    await t.start(wait_drive=True)
    await t.ev("(()=>{const g=__game; g.pos.Y=-7.5; g.pos.X=1.5; g.v=1.5; g.syncPlayer(); return 1;})()")
    await t.pg.keyboard.down('ArrowDown')
    await t.pg.wait_for_function("__game.state==='choose'", timeout=120000); await t.pg.keyboard.up('ArrowDown')
    await t.pg.wait_for_timeout(1500)
    print('CHOOSE1', J(await t.ev(N.CIRC)), J(await t.ev("[__game.camera.fov, __game.stopPos]")), flush=True); await t.shot(f'AC6b_choose1{sfx}', 300)
    await t.ev("document.querySelector('#hotspots .hotspot:nth-child(3)') ? 1 : 0")
    await t.ev("__game.onChoose('C')")
    await t.pg.wait_for_function("document.querySelector('#modal .btn') && __game.state!=='anim'", timeout=180000)
    print('MODAL fov', await t.ev("__game.camera.fov"), flush=True)
    await t.ev("document.querySelector('#modal .btn').click()")
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    print('BACK0 fov', await t.ev("__game.camera.fov"), J(await t.ev(N.CIRC)), flush=True)
    await t.pg.wait_for_timeout(2500)
    print('BACK2.5s', J(await t.ev(N.CIRC)), J(await t.ev("[__game.camera.fov]")), flush=True); await t.shot(f'AC6b_back_choose{sfx}', 300)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], flush=True)
    await t.close()
run(go)
