# รอบ 6: (3) รถล้มขณะขี่ไม่จมพื้น (หลายความเร็ว/ซ้าย-ขวา) + ภาพมุมพื้น ; (5) fov คลิป C คืนค่าหลังจบคลิป/โหมด POV ; (4) ภาพล้อ
import sys
from t6lib import *
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.heading = 0; g.syncPlayer(); g.startDrive(); return g.state; })"""
MINY = r"""(() => { const g = __game; const V = g.player.position.constructor; g.player.updateMatrixWorld(true); let m = 1e9, nm = null; const v = new V();
  g.player.traverse(o => { if (!o.isMesh || !o.visible || o.name === 'blob') return; const pa = o.geometry.attributes.position; const st = Math.max(1, Math.floor(pa.count / 3000));
    for (let i = 0; i < pa.count; i += st) { v.fromBufferAttribute(pa, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, v); v.applyMatrix4(o.matrixWorld); if (v.y < m) { m = v.y; nm = o.name; } } }); return [m, nm]; })"""
FALL = r"""(([kmh, side]) => { const g = __game; g.v = kmh / 3.6; g.invuln = 99; g.setRiderVisible(true); let k = 0, t0 = null, min = 9, part = null, ser = [], deepest = null;
  const mf = eval(window.__MINY);
  for (; k < 60 * 8; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); if (t0 === null) { g.input.btn.left = side < 0 ? 1 : 0; g.input.btn.right = side > 0 ? 1 : 0; } else { g.input.btn.left = 0; g.input.btn.right = 0; }
    window.__upd(1/60); if (g.state === 'fallen' && t0 === null) t0 = k;
    if (t0 !== null) { const [m, nm] = mf(); if (m < min) { min = m; part = nm; deepest = (k - t0) / 60; } if ((k - t0) % 12 === 0) ser.push([+((k - t0) / 60).toFixed(1), +m.toFixed(3), +(g.lean.rotation.z * 57.3).toFixed(0), +g.lean.position.y.toFixed(3)]); if (k - t0 > 60 * 2.5) break; } }
  g.input.btn.left = 0; g.input.btn.right = 0; return {kmh, side, fellAfter: t0 === null ? null : +(t0 / 60).toFixed(2), minY: +min.toFixed(3), part, atT: deepest, series: ser.slice(0, 14), state: g.state}; })"""
STOPAT = r"""((T) => { const g = __game; const k0 = window.__fk || 0; return 1; })"""
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    await t.ev(f"window.__MINY = {J(MINY)}")
    # ---- (3) ล้มขณะขี่ ----
    for kmh, side in [(30, -1), (30, 1), (45, -1), (15, 1), (8, -1), (3, 1)]:
        await t.ev(RESET, [-140, -1.6])
        r = await t.ev(FALL, [kmh, side]); print('FALL', J(r), flush=True)
    # เฟรมต่อเฟรมช่วงลุก (fallT 1.70–1.90 วิ) ที่ 30 กม./ชม.
    await t.ev(RESET, [-140, -1.6])
    det = await t.ev(r"""(() => { const g = __game; const mf = eval(window.__MINY); g.v = 30 / 3.6; g.invuln = 99; g.setRiderVisible(true); const rows = []; let t0 = null;
      for (let k = 0; k < 60 * 6; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); g.input.btn.left = t0 === null ? 1 : 0; window.__upd(1/60); if (g.state === 'fallen' && t0 === null) t0 = k;
        if (t0 !== null) { const tt = (k - t0) / 60; if (tt >= 1.68 && tt <= 1.95) { const [m] = mf(); rows.push([+tt.toFixed(3), g.state, +m.toFixed(3), +(g.lean.rotation.z * 57.3).toFixed(1), +g.lean.position.y.toFixed(3), +(g.phi * 57.3).toFixed(1)]); } if (tt > 1.95) break; } }
      g.input.btn.left = 0; return rows; })()""")
    print('FALLDETAIL', J(det), flush=True)
    # มุม POV ตอนลุกขึ้น (fallT 1.80 -> เฟรมถัดไป): กล้องเอียงตาม phi กลับตรงในเฟรมเดียวไหม
    await t.ev(RESET, [-140, -1.6])
    await t.ev(r"""(() => { const g = __game; g.camMode = 'pov'; g.v = 30 / 3.6; g.invuln = 99; let t0 = null; for (let k = 0; k < 60 * 6; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); g.input.btn.left = t0 === null ? 1 : 0; window.__upd(1/60); g.updateCamera(1/60); if (g.state === 'fallen' && t0 === null) t0 = k; if (t0 !== null && g.fallT >= 1.78) break; } g.input.btn.left = 0; return [g.state, g.fallT, g.phi]; })()""")
    for i, tag in enumerate(['F_getup_a', 'F_getup_b', 'F_getup_c']):
        print('GETUP', tag, J(await t.ev("(()=>{const g=__game; return [g.state, +(g.fallT||0).toFixed(3), +(g.phi*57.3).toFixed(1), +(g.camera.rotation.z*57.3).toFixed(1)];})()")), flush=True)
        await t.shot(tag, 150)
        await t.ev("(()=>{ const g=__game; for (let i=0;i<2;i++){ window.__upd(1/60); g.updateCamera(1/60);} return 1; })()")
    # ภาพ: ล้มที่ 30 กม./ชม. เอียงซ้าย ณ เวลาที่จมลึกสุด และหลังนอนนิ่ง
    for kmh, side, tag in [(30, -1, 'L30'), (30, 1, 'R30')]:
        await t.ev(RESET, [-140, -1.6])
        await t.ev(r"""(([kmh, side]) => { const g = __game; g.v = kmh / 3.6; g.invuln = 99; g.setRiderVisible(true); let t0 = null;
          for (let k = 0; k < 60 * 8; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); g.input.btn.left = t0 === null && side < 0 ? 1 : 0; g.input.btn.right = t0 === null && side > 0 ? 1 : 0; window.__upd(1/60); if (g.state === 'fallen' && t0 === null) t0 = k; if (t0 !== null && k - t0 > 50) break; } g.input.btn.left = 0; g.input.btn.right = 0; return 1; })""", [kmh, side])
        await t.ev(r"""(() => { const g = __game; const p = g.player.position; g.camMode = 'free'; const V = p.constructor; const fwd = new V(0, 0, -1).applyAxisAngle(new V(0, 1, 0), g.heading); const side = new V(fwd.z, 0, -fwd.x);
           g.camera.position.set(p.x + side.x * 2.6 - fwd.x * 0.6, 0.35, p.z + side.z * 2.6 - fwd.z * 0.6); g.camera.lookAt(p.x, 0.2, p.z); document.getElementById('hud').style.visibility = 'hidden'; return 1; })()""")
        await t.shot(f'F_{tag}_ground', 300)
        await t.ev(r"""(() => { const g = __game; const p = g.player.position; const V = p.constructor; const fwd = new V(0, 0, -1).applyAxisAngle(new V(0, 1, 0), g.heading); const side = new V(fwd.z, 0, -fwd.x);
           g.camera.position.set(p.x - side.x * 2.6 + fwd.x * 0.6, 0.35, p.z - side.z * 2.6 + fwd.z * 0.6); g.camera.lookAt(p.x, 0.2, p.z); return 1; })()""")
        await t.shot(f'F_{tag}_ground2', 300)
        await t.ev("(()=>{document.getElementById('hud').style.visibility=''; const g=__game; g.camMode='pov'; return 1;})()")
    # ---- (6) POV fov ตามความเร็ว + เส้นความเร็ว ----
    SP = r"""((kmh) => { const g = __game; g.invuln = 99; const rows = []; for (let k = 0; k < 150; k++) { g.v = kmh / 3.6; g.invuln = 99; g.input.btn.accel = 0; g.input.btn.brake = 0; g.phi *= 0.5; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); window.__upd(1/60); g.updateCamera(1/60); }
      const e = document.getElementById('speedlines'); return {kmh, state: g.state, camMode: g.camMode, fov: +g.camera.fov.toFixed(2), base: g.baseFov, lines: +(+e.style.opacity).toFixed(3), linesZ: getComputedStyle(e).zIndex, speedVal: document.getElementById('speedVal').innerText}; })"""
    for kmh in [0, 20, 30, 33, 36, 40, 50, 60]:
        await t.ev(RESET, [-150, -1.6]); r = await t.ev(SP, kmh); print('SPEED', J(r), flush=True)
        if kmh in (40, 60):
            await t.ev("(()=>{const g=__game; g.camMode='pov'; try{g.setRiderVisible(false);}catch(e){window.__srvErr=String(e);} return 1;})()"); await t.shot(f'SPD_{kmh}_pov', 400)
    # ลำดับชั้น: speedlines อยู่ใต้ HUD/ป้าย/กระดานไหม (z-index ของ stage กับ hud)
    zi = await t.ev("""(()=>{ const o={}; for (const id of ['stage','speedlines','hud','nav','hint','ask','board','warning','levelTitle']) { const e=document.getElementById(id); if(!e){o[id]=null; continue;} const cs=getComputedStyle(e); o[id]={z:cs.zIndex, pos:cs.position, parent:e.parentElement&&e.parentElement.id}; } return o; })()""")
    print('ZORDER', J(zi), flush=True)
    # ขี่ 60 แล้วเบรกจนหยุดที่เส้น -> ป้ายคำถาม: เส้นความเร็วต้องหาย fov กลับค่าปกติ
    await t.ev(RESET, [-80, 2.5])
    r = await t.ev(r"""(() => { const g = __game; const e = document.getElementById('speedlines'); const rows = []; let k = 0;
      for (; k < 60 * 30; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); if (g.state === 'drive') { if (g.pos.Y < -30) { g.v = Math.max(g.v, 60 / 3.6); g.input.btn.brake = 0; } else g.input.btn.brake = 1; } window.__upd(1/60); g.updateCamera(1/60);
        if (k % 30 === 0) rows.push([+g.pos.Y.toFixed(1), g.state, +(g.v * 3.6).toFixed(0), +g.camera.fov.toFixed(1), +(+e.style.opacity).toFixed(2)]); if (g.state === 'question') break; }
      return {rows, end: [g.state, +g.camera.fov.toFixed(2), +(+e.style.opacity).toFixed(2)]}; })()""")
    print('BRAKE60', J(r), flush=True)
    await t.ev("window.__norender=false"); await t.pg.wait_for_timeout(500)
    await t.pg.screenshot(path=f'{t01lib.IMG}/SPD_question_after60.png', timeout=180000); await t.ev("window.__norender=true")
    print('ASKSTATE', J(await t.ev("[__game.state, !document.getElementById('ask').hidden, +(+document.getElementById('speedlines').style.opacity).toFixed(2), +__game.camera.fov.toFixed(2)]")), flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    # ---- (5) fov คลิป C ----
    print('FOV choose(after 60 brake)', J(await t.ev("[__game.state, __game.camMode, __game.camera.fov, __game.baseFov]")), flush=True)
    print('FOV choose', J(await t.ev("[__game.state, __game.camMode, __game.camera.fov, __game.baseFov]")), flush=True)
    await t.ev("__game.onChoose('C')"); await t.pg.wait_for_function("__game.state==='anim'", timeout=30000)
    fv = await t.ev(r"""(() => { const g = __game; const an = g.anim; const s = []; let mn = 999, k = 0; while (g.state === 'anim' && k++ < 1500) { window.__upd(1/60); g.updateCamera(1/60); if (g.state === 'anim') { mn = Math.min(mn, g.camera.fov); if (k % 60 === 0) s.push([+an.t.toFixed(1), +g.camera.fov.toFixed(1)]); } }
       return {minFov: +mn.toFixed(1), series: s, after: [g.state, g.camMode, +g.camera.fov.toFixed(2), g.camera.projectionMatrix.elements[5].toFixed(4)]}; })()""")
    print('FOV clipC', J(fv), flush=True)
    await t.pg.wait_for_function("document.querySelector('#modal .btn')", timeout=30000)
    await t.shot('FOV_after_C_modal', 200)
    await t.ev("document.querySelector('#modal .btn').click()")
    for _ in range(60):
        if await t.ev("__game.state") == 'choose': break
        await t.pg.wait_for_timeout(300)
    await t.ev("(()=>{ for(let i=0;i<5;i++) { window.__upd(1/60); __game.updateCamera(1/60); } return 1; })()")
    print('FOV back choose', J(await t.ev("[__game.state, __game.camMode, +__game.camera.fov.toFixed(2), __game.baseFov, +(2*Math.atan(1/__game.camera.projectionMatrix.elements[5])*57.2958).toFixed(2)]")), flush=True)
    await t.shot('FOV_back_choose', 200)
    # คลิป A ต่อ (ต้องไม่ซูม) แล้วกลับ POV ขับใหม่
    await t.ev("__game.onChoose('A')"); await t.pg.wait_for_function("__game.state==='anim'", timeout=30000)
    fa = await t.ev(r"""(() => { const g = __game; let mn = 999, mx = 0, k = 0; while (g.state === 'anim' && k++ < 1500) { window.__upd(1/60); g.updateCamera(1/60); if (g.state === 'anim') { mn = Math.min(mn, g.camera.fov); mx = Math.max(mx, g.camera.fov); } } return {min: +mn.toFixed(2), max: +mx.toFixed(2), state: g.state}; })()""")
    print('FOV clipA', J(fa), flush=True)
    await t.ev(RESET, [-60, -1.6]); await t.ev("(()=>{ for(let i=0;i<30;i++) { window.__upd(1/60); __game.updateCamera(1/60); } return 1; })()")
    print('FOV pov drive', J(await t.ev("[__game.state, __game.camMode, +__game.camera.fov.toFixed(2), +(2*Math.atan(1/__game.camera.projectionMatrix.elements[5])*57.2958).toFixed(2)]")), flush=True)
    await t.shot('FOV_pov_drive', 200)
    # ---- (4) ภาพล้อ: เก๋ง A ระหว่างวิ่งในคลิป safe (ซ่อน modal, เดินด้วย update ของเกมเพื่อให้ spinWheels ทำงาน) ----
    await t.ev("(()=>{const g=__game; g.stopPos={X:1,Y:-5}; g.pos={X:1,Y:-5}; g.heading=0; g.resetToChoice(); g.chosen=g.level.choices.find(c=>c.correct); g.playAnim('safe'); return 1;})()")
    await t.ev("(()=>{ const g=__game; while (g.anim.t < 10.0) window.__upd(1/60); return g.anim.t; })()")
    cam = "(()=>{const g=__game; const o=g.actors.carLeft; o.updateMatrixWorld(true); const p=o.position; const V=p.constructor; const side=new V(1,0,0).applyQuaternion(o.quaternion); g.camMode='free'; g.setRiderVisible(true); g.camera.position.set(p.x+side.x*3.0, 0.45, p.z+side.z*3.0); g.camera.lookAt(p.x, 0.35, p.z); document.getElementById('hud').style.visibility='hidden'; document.getElementById('modal').style.visibility='hidden'; return [+p.x.toFixed(2), +(-p.z).toFixed(2), o.userData.spin.map(w=>+w.rotation.x.toFixed(2))];})()"
    print('WSHOT0', await t.ev(cam), flush=True); await t.shot('W_sedan_t0', 300)
    await t.ev("(()=>{ const g=__game; for(let i=0;i<4;i++) window.__upd(1/60); return 1; })()")
    print('WSHOT1', await t.ev(cam), flush=True); await t.shot('W_sedan_t1', 300)
    # รถเรามุมข้าง (ล้อหน้าลอย 4.6 ซม.?) ตอนจอด
    await t.ev("(()=>{const g=__game; const p=g.player.position; const V=p.constructor; const fwd=new V(0,0,-1).applyQuaternion(g.player.quaternion); const side=new V(fwd.z,0,-fwd.x); g.camera.position.set(p.x+side.x*1.6, 0.25, p.z+side.z*1.6); g.camera.lookAt(p.x, 0.2, p.z); return 1;})()")
    await t.shot('W_player_side', 300)
    await t.ev("(()=>{document.getElementById('hud').style.visibility=''; document.getElementById('modal').style.visibility=''; return 1;})()")
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
run(go)
