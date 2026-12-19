# รอบ 3: เลยเส้นด้วยความเร็วจากเลนซ้ายสุด/เลนกลาง (รวมกรณีเปลี่ยนเลนเข้าเลนกลางหน้ารถเก๋ง A) -> ถอยตาม planBackup
# ติดตามทุกเฟรม: ระยะ vertex ถึงรถเก๋ง A / มอไซค์ B / รถ NPC ทุกคัน, มุมไถลข้าง, ระยะเวลา, จุดจบ ; ภาพระหว่างถอยในรอบเดียวกัน (สุ่มแบบกำหนด seed)
import json, sys
from t3lib import *
def J(x): return json.dumps(x, ensure_ascii=False)
SEED = """((s)=>{ let a = s >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; return 1; })"""
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.heading = 0; g.syncPlayer(); g.startDrive(); window.__S = null; return g.state; })"""
# ควบคุม: เลน laneA จน Y > swY แล้วเปลี่ยนไป laneB (≤ swRate ม./เฟรม) ; เร่งถึง Y<accelTo ; เบรกเมื่อ Y>brakeAt ; ทำทีละ chunk เฟรม
DRIVE = r"""(([accelTo, brakeAt, laneA, laneB, swY, swRate, chunk]) => { const g = __game; const P = g.player, A = g.actors.carLeft, B = g.actors.motoLeft;
  const S = window.__S || (window.__S = {k: 0, vmax: 0, vPass: null, py: g.pos.Y, px: g.pos.X, bk: [], stopAt: null, maxYdrive: -999});
  for (let c = 0; c < chunk && S.k < 60 * 80; c++, S.k++) { const k = S.k; const s0 = g.state;
    if (s0 === 'drive') { g.invuln = 0; g.input.btn.accel = g.pos.Y < accelTo ? 1 : 0; g.input.btn.brake = g.pos.Y > brakeAt ? 1 : 0; const hx = g.pos.Y > swY ? laneB : laneA; const r = g.pos.Y > swY ? swRate : 0.03; g.pos.X += Math.max(-r, Math.min(r, hx - g.pos.X)); g.phi *= 0.9; }
    else { g.input.btn.accel = 0; g.input.btn.brake = 0; }
    S.vmax = Math.max(S.vmax, g.v * 3.6); const yb = g.pos.Y; window.__upd(1/60); const s = g.state; if (S.vPass === null && yb < 0 && g.pos.Y >= 0) S.vPass = +(g.v * 3.6).toFixed(1);
    if (s === 'drive') S.maxYdrive = Math.max(S.maxYdrive, g.pos.Y);
    if (s === 'creep' || s === 'backup') { const r = S[s] || (S[s] = {t0: +(k/60).toFixed(2), X0: +g.pos.X.toFixed(2), Y0: +g.pos.Y.toFixed(2), path: s === 'backup' ? JSON.parse(JSON.stringify(g.backupPath)).map(w => [+w.X.toFixed(2), +w.Y.toFixed(2), w.back]) : null, maxSpeed: 0, maxSlipDeg: 0, slipFrames: 0, maxHeadDeg: 0, minGapA: 1e9, minGapB: 1e9, minGapNpc: 1e9, minY: 99, n: 0, maxStep: 0, revDist: 0, fwdDist: 0, Apos: [+A.position.x.toFixed(2), +(-A.position.z).toFixed(2)], Bpos: [+B.position.x.toFixed(2), +(-B.position.z).toFixed(2)]});
      const dy = (g.pos.Y - S.py) * 60, dx = (g.pos.X - S.px) * 60, sp = Math.hypot(dx, dy); r.maxSpeed = Math.max(r.maxSpeed, +sp.toFixed(2)); r.maxStep = Math.max(r.maxStep, +(sp/60).toFixed(3));
      if (g.v < 0) r.revDist += sp / 60; else r.fwdDist += sp / 60;
      if (sp > 0.05) { const h = g.heading; const ax = -Math.sin(h), ay = Math.cos(h); const slip = Math.acos(Math.min(1, Math.abs(ax * dx + ay * dy) / sp)) * 57.3; if (slip > r.maxSlipDeg) { r.maxSlipDeg = +slip.toFixed(1); r.tSlip = +(k/60).toFixed(2); } if (slip > 20) r.slipFrames++; }
      r.maxHeadDeg = Math.max(r.maxHeadDeg, +Math.abs(g.heading * 57.3).toFixed(1)); r.minY = Math.min(r.minY, +g.pos.Y.toFixed(2));
      if (k % 2 === 0) { const ga = window.__vgap(P, A), gb = window.__vgap(P, B); if (ga < r.minGapA) { r.minGapA = +ga.toFixed(3); r.tA = +(k/60).toFixed(2); r.atA = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2)]; } if (gb < r.minGapB) { r.minGapB = +gb.toFixed(3); r.tB = +(k/60).toFixed(2); r.atB = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2)]; }
        for (const n of g.npcs) { if (n.actor || !n.obj || Math.abs(n.Y - g.pos.Y) > 12) continue; const d = window.__vgap(P, n.obj); if (d < r.minGapNpc) { r.minGapNpc = +d.toFixed(3); r.npcAt = [+n.X.toFixed(2), +n.Y.toFixed(2), +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(k/60).toFixed(2)]; } } }
      if (k % 20 === 0) S.bk.push([+(k/60).toFixed(2), s, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(g.heading*57.3).toFixed(0), +(g.v*3.6).toFixed(1), document.getElementById('speedVal').innerText]);
      r.t1 = +(k/60).toFixed(2); r.X1 = +g.pos.X.toFixed(2); r.Y1 = +g.pos.Y.toFixed(2); r.dur = +(r.t1 - r.t0).toFixed(2); r.n++; }
    else if (s0 === 'drive' && S.stopAt === null && (s === 'backup' || s === 'creep' || s === 'question')) S.stopAt = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(k/60).toFixed(2)];
    S.py = g.pos.Y; S.px = g.pos.X; if (s === 'question' || s === 'choose') { S.done = true; break; } }
  const out = {k: S.k, state: g.state, X: +g.pos.X.toFixed(2), Y: +g.pos.Y.toFixed(2), done: !!S.done};
  if (S.done) Object.assign(out, {stopPos: g.stopPos, vmax: +S.vmax.toFixed(1), vPassLine: S.vPass, maxYdrive: +S.maxYdrive.toFixed(2), stopAt: S.stopAt, creep: S.creep, backup: S.backup, bk: S.bk});
  return out; })"""
TOP = """(([h]) => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(-1.0, h, -1.0); g.camera.lookAt(-1.0, 0, -1.01); })"""
SIDE = """(() => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); const p = g.player.position; g.camera.position.set(p.x + 7, 3.2, p.z + 2); g.camera.lookAt(p.x - 1, 0.6, p.z); })"""
POV = "(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false); g.updateCamera(1/60);})()"
CASES = {  # tag: (laneA, laneB, swY, swRate, accelTo, brakeAt, seed)
  'FL_brake12': (-5.5, -5.5, 99, 0.03, -30, -12, 11), 'FL_brake20': (-5.5, -5.5, 99, 0.03, -30, -20, 12), 'FL_full': (-5.5, -5.5, 99, 0.03, 5, 99, 13),
  'FL_to_mid_brake12': (-5.5, -1.5, -14, 0.06, -30, -12, 14), 'FL_to_mid_brake20': (-5.5, -1.5, -14, 0.06, -30, -20, 15),
  'FL_to_Bfront': (-5.5, -0.3, -10, 0.07, -30, -12, 16), 'MID_stay_full': (-1.5, -1.5, 99, 0.03, 5, 99, 17), 'R_full': (-1.5, 2.5, -75, 0.03, 5, 99, 18)}
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await t.start(wait_drive=False); await t.ev(FREEZE)
    pr = await t.ev(r"""(()=>{const g=__game; const out=[]; const B=new (g.player.position.constructor)(); g.scene.updateMatrixWorld(true);
      g.scene.traverse(o=>{ if(!o.isMesh) return; const n=(o.name||'')+'|'+(o.parent&&o.parent.name||''); if(!/pier|booth|police|uturn|ป้อม/i.test(n)) return; o.geometry.computeBoundingBox(); const bb=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);
        out.push([n, +bb.min.x.toFixed(2), +bb.max.x.toFixed(2), +(-bb.max.z).toFixed(2), +(-bb.min.z).toFixed(2), +bb.min.y.toFixed(2), +bb.max.y.toFixed(2)]); }); return out.filter(r=>r[3]<60&&r[4]>-50);})()""")
    print('PIERPROBE', J(pr), flush=True)
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else list(CASES)
    for tag in only:
        la, lb, swY, swR, accelTo, brakeAt, seed = CASES[tag]
        await t.ev(SEED, seed); await t.ev(RESET, [-172, la])
        # ขับจนเริ่มถอย
        r = await t.ev(DRIVE, [accelTo, brakeAt, la, lb, swY, swR, 1])
        while await t.ev("__game.state") not in ('backup', 'creep', 'question', 'choose') and r['k'] < 60 * 60:
            r = await t.ev(DRIVE, [accelTo, brakeAt, la, lb, swY, swR, 30])
        i = 0
        while True:
            st = await t.ev("__game.state")
            if st in ('backup', 'creep') and i < 9:
                await t.ev(POV); await t.shot(f'BK_{tag}_{i}_pov', 150)
                await t.ev(TOP, [17]); await t.shot(f'BK_{tag}_{i}_top', 250)
                await t.ev(SIDE); await t.shot(f'BK_{tag}_{i}_side', 250)
                await t.ev(POV)
                i += 1
            r = await t.ev(DRIVE, [accelTo, brakeAt, la, lb, swY, swR, 120])
            if r['done'] or r['k'] >= 60 * 80: break
        print('BACKUP', tag, J(r), flush=True)
        await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
        await t.ev(POV); await t.shot(f'BK_{tag}_end_choose', 500)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()
if __name__ == "__main__": run(go)
