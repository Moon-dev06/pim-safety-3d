# รอบ 6: ภาพล้อ (R-65) — รถเก๋ง A/C และมอไซค์ B มุมข้างระดับล้อ ตอนจอด + ระหว่างวิ่ง 2 จังหวะห่าง 3 เฟรม (ลายกระทะต้องหมุน) ; ล้อหลังรถ C ดูว่าล้นซุ้มล้อไหม
from t6lib import *
from PIL import Image
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.chosen = g.level.choices.find(c => c.correct); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
HIDE = "(()=>{for (const id of ['hud','hotspots','ask','timer','caption','modal','lesson']) { const e = document.getElementById(id); if (e) e.style.visibility = 'hidden'; } return 1;})()"
CAM = r"""(([who, side, dist, along, h]) => { const g = __game; const o = g.actors[who] || g.player; o.updateMatrixWorld(true); const p = o.position; const V = p.constructor; const q = o.getWorldQuaternion(new o.quaternion.constructor());
  const s = new V(1, 0, 0).applyQuaternion(q), f = new V(0, 0, -1).applyQuaternion(q); g.camMode = 'free'; g.setRiderVisible(true);
  const tgt = p.clone().add(f.clone().multiplyScalar(along)); g.camera.position.set(tgt.x + s.x * side * dist, h, tgt.z + s.z * side * dist); g.camera.lookAt(tgt.x, 0.33, tgt.z); g.camera.fov = 40; g.camera.updateProjectionMatrix(); g.camera.updateMatrixWorld(true);
  return [+p.x.toFixed(2), +(-p.z).toFixed(2), (o.userData.spin || []).map(w => +w.rotation.x.toFixed(2))]; })"""
STEP = r"""((n) => { const g = __game; for (let i = 0; i < n; i++) { window.__upd(1/60); } return window.__an ? +window.__an.t.toFixed(2) : null; })"""
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    await t.ev(HIDE)
    out = []
    # จอด (ก่อนเริ่มคลิป t=0) : เก๋ง A ขวา/ซ้าย, รถ C, มอไซค์ B
    await t.ev(SETUP2, ['safe', 1.0, -5.0]); await t.ev(HIDE)
    for who, side in [('carLeft', 1), ('carLeft', -1), ('carOpposite', 1), ('carOpposite', -1), ('motoLeft', 1)]:
        print('CAM', who, side, J(await t.ev(CAM, [who, side, 3.2, 0, 0.55])), flush=True); out.append(await t.shot(f'WI_still_{who}_{side}', 300))
    # วิ่ง: คลิป safe เดินถึง 9.5 วิ (เก๋ง A/มอไซค์ B วิ่ง) แล้วถ่าย 2 จังหวะ
    for who, T0 in [('carLeft', 9.5), ('motoLeft', 6.0)]:
        await t.ev(SETUP2, ['safe', 1.0, -5.0]); await t.ev(HIDE); await t.ev(STEP, int(T0 * 60))
        for k in range(2):
            print('RUN', who, k, J(await t.ev(CAM, [who, 1, 2.6, 0, 0.5])), flush=True); out.append(await t.shot(f'WI_run_{who}_{k}', 300)); await t.ev(STEP, 3)
    # รถ C ระหว่างวิ่ง (คลิป C) + หลังชน
    await t.ev(SETUP2, ['C', 1.0, -5.0]); await t.ev(HIDE); await t.ev(STEP, int(6.5 * 60))
    for k in range(2):
        print('RUN carOpposite', k, J(await t.ev(CAM, ['carOpposite', 1, 3.0, 0, 0.5])), flush=True); out.append(await t.shot(f'WI_run_carOpposite_{k}', 300)); await t.ev(STEP, 3)
    await t.ev(STEP, int(3.0 * 60))
    print('AFTER C', J(await t.ev(CAM, ['carOpposite', -1, 3.2, 0, 0.6])), flush=True); out.append(await t.shot('WI_afterhit_carOpposite', 300))
    print('AFTER C player', J(await t.ev(CAM, ['player', 1, 2.4, 0, 0.5])), flush=True); out.append(await t.shot('WI_afterhit_player', 300))
    # รถเราจอดมุมข้าง (ล้อหน้าแยกหมุนได้ ล้อหลังไม่แยก)
    await t.ev(SETUP2, ['safe', 1.0, -5.0]); await t.ev(HIDE)
    print('PLAYER', J(await t.ev(CAM, ['player', 1, 2.0, 0, 0.4])), flush=True); out.append(await t.shot('WI_still_player', 300))
    ims = [Image.open(x).resize((640, 360)) for x in out]; S = Image.new('RGB', (1280, 360 * ((len(ims) + 1) // 2)))
    for i, im in enumerate(ims): S.paste(im, ((i % 2) * 640, (i // 2) * 360))
    S.save(f'{t01lib.IMG}/WI_sheet.jpg', quality=88)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], flush=True)
    await t.close()
run(go)
