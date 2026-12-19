# รอบ 6: ล้อหมุน — (ก) ทุกคันที่มีล้อแยก: ตำแหน่งล้อเทียบตัวรถ/พื้น (ล้อแตะพื้น ไม่ลอย ไม่หลุดนอกตัวรถ)
#   (ข) ระหว่างคลิป A/B/C/safe (เดินด้วย update จริงของเกม ซึ่งเรียก spinWheels): มุมหมุนสะสม vs ระยะ/รัศมี, ทิศ (จุดบนสุดของล้อเคลื่อนไปทางหน้ารถเทียบดุม)
#   (ค) รถจอดนิ่ง (หน้าเลือก) ล้อไม่หมุน (ง) ตอนชน/ล้ม ดุมล้ออยู่ที่เดิมในกรอบตัวรถ
from t6lib import *
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
INFO = r"""(() => { const g = __game; const V = g.player.position.constructor; const out = []; const seen = new Set(); g.scene.updateMatrixWorld(true);
  const nm = o => o === g.player ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || [null])[0];
  g.scene.traverse(o => { if (!o.userData || !o.userData.spin || seen.has(o)) return; seen.add(o); const inv = o.matrixWorld.clone().invert(); const ws = [];
    for (const w of o.userData.spin) { const c = new V().setFromMatrixPosition(w.matrixWorld); const loc = c.clone().applyMatrix4(inv); let my = 1e9; w.updateMatrixWorld(true);
      w.traverse(m => { if (!m.isMesh) return; const pa = m.geometry.attributes.position; const v = new V(); for (let i = 0; i < pa.count; i += 3) { v.fromBufferAttribute(pa, i).applyMatrix4(m.matrixWorld); my = Math.min(my, v.y); } });
      ws.push({r: +(w.userData.r || 0).toFixed(3), cy: +c.y.toFixed(3), minY: +my.toFixed(3), loc: [+loc.x.toFixed(2), +loc.y.toFixed(2), +loc.z.toFixed(2)]}); }
    out.push({name: nm(o) || o.name || '?', n: ws.length, root: [+o.position.x.toFixed(1), +(-o.position.z).toFixed(1)], vis: o.visible, ws}); });
  return out; })()"""
# ติดตามล้อของคันหนึ่งระหว่างเดินเกม n เฟรม
TRACK = r"""(([who, n]) => { const g = __game; const V = g.player.position.constructor; const o = who === 'player' ? g.player : g.actors[who];
  if (!o.userData.spin) return {who, noSpin: true}; const ws = o.userData.spin; o.updateMatrixWorld(true);
  const pos0 = ws.map(w => w.position.clone()), par0 = ws.map(w => w.parent);
  const f = new V(); let prevP = new V().setFromMatrixPosition(o.matrixWorld); let dist = 0, turn = 0, okF = 0, badF = 0, ratioBad = 0, moving = 0, still = 0, stillRot = 0, skipped = 0; const rows = [];
  for (let k = 0; k < n; k++) { const q = o.getWorldQuaternion(new o.quaternion.constructor()); f.set(0, 0, -1).applyQuaternion(q);
    const w = ws[0]; w.updateMatrixWorld(true); const hub = new V().setFromMatrixPosition(w.matrixWorld); const R = w.userData.r || 0.3;
    const pl = hub.clone().add(new V(0, R, 0)).applyMatrix4(w.matrixWorld.clone().invert()); const rx0 = w.rotation.x;
    const st0 = g.state; window.__upd(1/60); if (g.state !== st0 && g.state !== 'anim' && g.state !== 'choose' && g.state !== 'drive') break;
    o.updateMatrixWorld(true); w.updateMatrixWorld(true); const p = new V().setFromMatrixPosition(o.matrixWorld); const d = (p.x - prevP.x) * f.x + (p.z - prevP.z) * f.z; prevP = p;
    const dr = w.rotation.x - rx0;
    if (Math.abs(d) >= 3) { skipped++; continue; }
    dist += d; turn += dr;
    if (Math.abs(d) > 0.003) { moving++; const hub2 = new V().setFromMatrixPosition(w.matrixWorld); const mv = pl.clone().applyMatrix4(w.matrixWorld).sub(hub2).sub(new V(0, R, 0)).dot(f);
      if (Math.sign(mv) === Math.sign(d)) okF++; else badF++; if (Math.abs(dr - (-d / R)) > 0.02) ratioBad++; }
    else { still++; stillRot += Math.abs(dr); }
    if (k % 60 === 0) rows.push([+(window.__an ? window.__an.t : 0).toFixed(1), +dist.toFixed(2), +turn.toFixed(2)]); }
  const moved = ws.map((w, i) => +w.position.distanceTo(pos0[i]).toFixed(4)), reparent = ws.filter((w, i) => w.parent !== par0[i]).length;
  return {who, dist: +dist.toFixed(2), turn: +turn.toFixed(2), expect: +(-dist / (ws[0].userData.r || 0.3)).toFixed(2), movingFrames: moving, topForward: okF, topBackward: badF, ratioMismatch: ratioBad, stillFrames: still, stillRot: +stillRot.toFixed(4), teleportSkipped: skipped, hubMovedInBody: Math.max(...moved), reparent, state: g.state, rows}; })"""
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    info = await t.ev(INFO)
    for i in info: print('WHEELS', J(i), flush=True)
    # ขับเข้าแยกจริง (รถเรา + รถ A/B วิ่งมาจอด)
    print('DRIVE player', J(await t.ev(TRACK, ['player', 240])), flush=True)
    await t.ev(STEP, [60 * 30, "(g)=>{ g.input.btn.brake = g.pos.Y>-12?1:0; }", ['question']])
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    # ถอยหลัง (เลยเส้นแล้วถอย): ทิศล้อต้องกลับด้าน
    await t.ev("(()=>{const g=__game; g.resetLevel(); g.pos.X=2.6; g.pos.Y=-1; g.heading=0; g.v=4; g.syncPlayer(); g.startDrive(); return 1;})()")
    await t.ev(STEP, [60 * 6, "(g)=>{ g.input.btn.brake = g.state==='drive'?1:0; }", ['backup', 'repos', 'question']])
    print('BACKUP state', await t.ev("__game.state"), flush=True)
    print('BACKUP player', J(await t.ev(TRACK, ['player', 600])), flush=True)
    await t.ev(STEP, [60 * 20, None, ['question']])
    # (ค) จอดนิ่ง
    for who in ['player', 'carLeft', 'motoLeft', 'carOpposite']: print('STILL', J(await t.ev(TRACK, [who, 120])), flush=True)
    for kind, whos in [('A', ['player', 'carLeft']), ('B', ['player', 'motoLeft']), ('C', ['player', 'carOpposite']), ('safe', ['player', 'carLeft', 'motoLeft'])]:
        for who in whos:
            await t.ev(SETUP2, [kind, 1.0, -5.0]); await t.ev("(()=>{ for(let i=0;i<2;i++) window.__upd(1/60); return 1; })()")
            r = await t.ev(TRACK, [who, 900])
            print('CLIP', kind, J(r), flush=True)
    # ภาพ: ล้อรถเก๋ง A มุมข้างระดับล้อ 2 จังหวะห่าง 0.1 วิ ระหว่างวิ่ง (คลิป safe) + ล้อตอนล้ม (คลิป A หลังชน)
    await t.ev(SETUP2, ['safe', 1.0, -5.0])
    await t.ev("(()=>{const an=window.__an; for(let i=0;i<60*9;i++){ window.__upd(1/60); } return an.t;})()")
    cam = "(()=>{const g=__game; const o=g.actors.carLeft; const p=o.position; const q=o.quaternion; g.camMode='free'; g.setRiderVisible(true); const V=p.constructor; const side=new V(1,0,0).applyQuaternion(q); g.camera.position.set(p.x+side.x*3.2, 0.5, p.z+side.z*3.2); g.camera.lookAt(p.x, 0.4, p.z); g.camera.updateMatrixWorld(true); document.getElementById('hud').style.visibility='hidden'; return [+p.x.toFixed(2), +(-p.z).toFixed(2)];})()"
    print('SHOT1', await t.ev(cam)); await t.shot('W_sedan_t0', 300)
    await t.ev("(()=>{ for(let i=0;i<5;i++) window.__upd(1/60); return 1;})()"); print('SHOT2', await t.ev(cam)); await t.shot('W_sedan_t1', 300)
    await t.ev(SETUP2, ['A', 1.0, -5.0])
    await t.ev("(()=>{const an=window.__an; for(let i=0;i<60*8.3;i++){ window.__upd(1/60); } return an.t;})()")
    await t.ev("(()=>{const g=__game; const p=g.player.position; g.camMode='free'; g.setRiderVisible(true); g.camera.position.set(p.x-2.8, 0.5, p.z-1.2); g.camera.lookAt(p.x, 0.3, p.z); return 1;})()")
    await t.shot('W_fallen_player', 300)
    await t.ev("document.getElementById('hud').style.visibility=''")
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
run(go)
