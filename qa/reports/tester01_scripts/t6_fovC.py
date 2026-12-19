# รอบ 6: fov ผ่านวงจรจริง — ขับเข้าแยก -> หน้าเลือก -> คลิป C (ซูม) -> ป๊อปอัปผิด -> กลับหน้าเลือก (fov ต้องคืน) -> คลิป A -> ขับใหม่ POV
from t6lib import *
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.heading = 0; g.syncPlayer(); g.startDrive(); return g.state; })"""
ANIM = r"""(() => { const g = __game; let mn = 999, mx = 0, k = 0; const s = []; while (g.state === 'anim' && k++ < 1500) { window.__upd(1/60); g.updateCamera(1/60); if (g.state === 'anim') { mn = Math.min(mn, g.camera.fov); mx = Math.max(mx, g.camera.fov); if (k % 60 === 0) s.push([+g.anim.t.toFixed(1), g.camMode, +g.camera.fov.toFixed(1)]); } } return {min: +mn.toFixed(2), max: +mx.toFixed(2), series: s, after: [g.state, g.camMode, +g.camera.fov.toFixed(2)]}; })()"""
FOV = "[__game.state, __game.camMode, +__game.camera.fov.toFixed(2), __game.baseFov, +(2*Math.atan(1/__game.camera.projectionMatrix.elements[5])*57.2958).toFixed(2)]"
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    await t.ev(RESET, [-40, 2.5])
    await t.ev(STEP, [60 * 30, "(g)=>{ g.invuln=99; g.npcs.forEach(n=>{ if(!n.actor) n.Y=999; }); if (g.pos.Y < -25) g.v = Math.max(g.v, 50/3.6); g.input.btn.brake = g.pos.Y > -9 ? 1 : 0; }", ['question']])
    await t.ev("__game.input.btn.brake=0")
    print('Q', J(await t.ev(FOV)), flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    print('CHOOSE', J(await t.ev(FOV)), flush=True); await t.shot('FOV_choose1', 200)
    await t.ev("__game.onChoose('C')"); await t.pg.wait_for_function("__game.state==='anim'", timeout=30000)
    print('CLIP C', J(await t.ev(ANIM)), flush=True)
    await t.pg.wait_for_function("document.querySelector('#modal .btn')", timeout=30000)
    print('MODAL', J(await t.ev(FOV)), flush=True); await t.shot('FOV_after_C_modal', 200)
    await t.ev("document.querySelector('#modal .btn').click()")
    await t.pg.wait_for_function("__game.state==='choose'", timeout=30000)
    await t.ev("(()=>{ for(let i=0;i<5;i++){ window.__upd(1/60); __game.updateCamera(1/60);} return 1; })()")
    print('CHOOSE2', J(await t.ev(FOV)), flush=True); await t.shot('FOV_back_choose', 200)
    await t.ev("__game.onChoose('A')"); await t.pg.wait_for_function("__game.state==='anim'", timeout=30000)
    print('CLIP A', J(await t.ev(ANIM)), flush=True)
    await t.ev(RESET, [-60, -1.6]); await t.ev("(()=>{ for(let i=0;i<30;i++){ window.__upd(1/60); __game.updateCamera(1/60);} return 1; })()")
    print('POV', J(await t.ev(FOV)), flush=True); await t.shot('FOV_pov_drive', 200)
    await t.close()
run(go)
