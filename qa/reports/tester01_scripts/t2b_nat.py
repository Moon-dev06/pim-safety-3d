# รอบ 2b: (1) ตรวจตำแหน่งเสา/ป้อมจากฉากจริง (2) เล่นแบบธรรมชาติจากจุดเริ่ม (เลนซ้าย/กลาง/ขวา หยุดก่อนเส้น, เลยเส้นแล้วถอย)
#          แล้วเล่น A/B/C/safe จากจุดที่หยุดจริง (3) sweep 12 ตำแหน่งของ dev01 + จุดเพิ่ม : เวลาชน, ระยะจริงตอนชน, ซ้อนหลังชน, ทุกคู่, เสา/ป้อม
import json, sys
from t2blib import *
def J(x): return json.dumps(x, ensure_ascii=False)
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.heading = 0; g.syncPlayer(); g.startDrive(); return g.state; })"""
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
PLAY = r"""(() => { const g = __game, an = window.__an; const P = g.player; const nm = o => o === P ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || ['?'])[0];
  const ms = an.movers.map(m => m.obj); const other = an.hit ? an.hit.other.obj : null; const pairs = {}; let atHit = null, post = 1e9, k = 0; const obst = {};
  while (!an.done && k++ < 1500) { const h0 = an.hitT; an.update(1/60);
    if (h0 === null && an.hitT !== null && other) atHit = +window.__vgap(P, other).toFixed(3);
    if (k % 3) continue;
    if (other && an.hitT !== null) post = Math.min(post, window.__vgap(P, other));
    for (let i = 0; i < ms.length; i++) for (let j = i + 1; j < ms.length; j++) { const key = nm(ms[i]) + '-' + nm(ms[j]); const d = window.__vgap(ms[i], ms[j]); if (!pairs[key] || d < pairs[key][0]) pairs[key] = [+d.toFixed(3), +an.t.toFixed(2), an.hitT !== null]; }
    if (k % 6 === 0) for (const o of ms) { const r = window.__obst(o); const n = nm(o); const c = obst[n] || {pier: 1e9, booth: 1e9}; if (r.pier < c.pier) { c.pier = r.pier; c.pierY = r.pierY; c.tp = +an.t.toFixed(2); } if (r.booth < c.booth) { c.booth = r.booth; c.tb = +an.t.toFixed(2); } obst[n] = c; } }
  const oth = Object.entries(pairs).filter(([kk]) => !(other && (kk === 'player-' + nm(other) || kk === nm(other) + '-player')));
  return {hitT: an.hitT === null ? null : +an.hitT.toFixed(2), other: other ? nm(other) : null, atHit, postMin: post < 1e8 ? +post.toFixed(3) : null, dur: +an.t.toFixed(2),
    otherPairsMin: oth.length ? oth.reduce((a, b) => (b[1][0] < a[1][0] ? b : a)) : null, pairs, obst}; })()"""
# ขับธรรมชาติ: ไม่เลี้ยว (คง X เดิม แค่หน่วงการเอียง) เร่งถึง Y<accelTo แล้วปล่อย เบรกเมื่อ Y>brakeAt ; บันทึกช่วง creep/backup
DRIVE = r"""(([accelTo, brakeAt, holdX]) => { const g = __game; let k = 0; const tr = {}; let py = g.pos.Y, px = g.pos.X, vmax = 0;
  for (; k < 60 * 60; k++) { if (g.state === 'drive') { g.invuln = 0; g.input.btn.accel = g.pos.Y < accelTo ? 1 : 0; g.input.btn.brake = g.pos.Y > brakeAt ? 1 : 0; if (holdX !== null) g.pos.X += Math.max(-0.03, Math.min(0.03, holdX - g.pos.X)); g.phi *= 0.9; }
    else { g.input.btn.accel = 0; g.input.btn.brake = 0; }
    vmax = Math.max(vmax, g.v * 3.6); window.__upd(1/60); const s = g.state;
    if (s === 'creep' || s === 'backup') { const r = tr[s] || (tr[s] = {t0: +(k/60).toFixed(2), X0: +g.pos.X.toFixed(2), Y0: +g.pos.Y.toFixed(2), maxSpeed: 0, maxLat: 0, maxLatPure: 0, maxHeadDeg: 0, n: 0});
      const dy = (g.pos.Y - py) * 60, dx = (g.pos.X - px) * 60; r.maxSpeed = Math.max(r.maxSpeed, +Math.hypot(dx, dy).toFixed(2)); r.maxLat = Math.max(r.maxLat, +Math.abs(dx).toFixed(2));
      // "ไถลข้าง": เคลื่อนข้างโดยหัวรถไม่หันตามทิศที่เคลื่อน (มุมระหว่างทิศเคลื่อนกับหัวรถ)
      const mv = Math.atan2(Math.abs(dx), Math.abs(dy) + 1e-9) * 57.3; const hd = Math.abs(g.heading * 57.3); if (Math.hypot(dx, dy) > 0.05) r.maxSlipDeg = Math.max(r.maxSlipDeg || 0, +Math.abs(mv - hd).toFixed(1));
      r.maxHeadDeg = Math.max(r.maxHeadDeg, +hd.toFixed(1)); r.t1 = +(k/60).toFixed(2); r.X1 = +g.pos.X.toFixed(2); r.Y1 = +g.pos.Y.toFixed(2); r.n++; }
    py = g.pos.Y; px = g.pos.X; if (s === 'question' || s === 'choose') break; if (s === 'fallen') { tr.fell = (tr.fell || 0) + 1; } }
  return {k, t: +(k/60).toFixed(2), state: g.state, stopPos: g.stopPos, vmax: +vmax.toFixed(1), passed: g.passedLine, tr, score: +g.score.toFixed(1)}; })"""

async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM); await t.ev(OBST)
    await t.start(wait_drive=False); await t.ev(FREEZE)
    L = await t.ev("(()=>{const g=__game; return {L:g.L, lanes: g.laneCenters(-12), lanesStart: g.laneCenters(-172), start:{...g.pos}};})()")
    print('LAYOUT', J(L), flush=True)
    # (1) เสาจริงในฉาก: vertex ของฉาก (ไม่ใช่รถ) สูง 0.5–2 ม. รอบ (9.2, 10) และ (9.2, 34)
    sc = await t.ev(r"""(()=>{const g=__game; const V=g.player.position.constructor; const skip=new Set(); const add=o=>o.traverse(c=>skip.add(c)); add(g.player); Object.values(g.actors).forEach(add);
      const res={}; for(const [cy] of [[10],[34],[-8]]) res[cy]={n:0, rmin:9, rmax:0};
      const booth={n:0,x0:99,x1:-99,y0:99,y1:-99};
      g.scene.updateMatrixWorld(true); g.scene.traverse(o=>{ if(!o.isMesh||skip.has(o)) return; const pa=o.geometry.attributes.position; if(!pa) return; const v=new V();
        for(let i=0;i<pa.count;i++){ v.fromBufferAttribute(pa,i).applyMatrix4(o.matrixWorld); if(v.y<0.5||v.y>2) continue; const X=v.x, Y=-v.z;
          for(const cy of [10,34,-8]){ const d=Math.hypot(X-9.2,Y-cy); if(d<2.0){ const r=res[cy]; r.n++; r.rmin=Math.min(r.rmin,d); r.rmax=Math.max(r.rmax,d);} }
          if(X>4.5&&X<10.5&&Y>30.5&&Y<39 && Math.hypot(X-9.2,Y-34)>1.25){ booth.n++; booth.x0=Math.min(booth.x0,X); booth.x1=Math.max(booth.x1,X); booth.y0=Math.min(booth.y0,Y); booth.y1=Math.max(booth.y1,Y);} } });
      for(const k in res){ res[k].rmin=+res[k].rmin.toFixed(2); res[k].rmax=+res[k].rmax.toFixed(2);} for(const k of ['x0','x1','y0','y1']) booth[k]=+booth[k].toFixed(2); return {piers:res, boothBox_h0.5to2:booth};})()""".replace('boothBox_h0.5to2', 'boothBox'))
    print('SCENE-OBST', J(sc), flush=True)

    lanes = L['lanes'] or []
    nat = [('left_stop', -1.6, -30, -12), ('left_lateBrake', -1.6, -30, -5), ('mid_stop', lanes[1] if len(lanes) > 2 else 0.4, -30, -12),
           ('left_pass65', -1.6, 5, 99), ('mid_pass65', lanes[1] if len(lanes) > 2 else 0.4, 5, 99), ('right_stop', 2.6, -30, -12), ('right_pass65', 2.6, 5, 99)]
    shots = {'left_stop', 'left_pass65'}
    for tag, X0, accelTo, brakeAt in nat:
        st = await t.ev("({...__game.pos})") if False else None
        await t.ev(RESET, [-172, X0])
        holdX = X0
        r = await t.ev(DRIVE, [accelTo, brakeAt, holdX])
        print('NAT', tag, J(r), flush=True)
        if tag in shots:
            await t.pg.wait_for_function("__game.state==='choose'", timeout=90000)
            await t.ev("(()=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); const p=g.player.position; g.camera.position.set(p.x+0.01, 9, p.z); g.camera.lookAt(p.x, 0, p.z);})()")
            await t.shot(f'NAT_{tag}_topview_stop', 400)
            await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false);})()")
        sp = r['stopPos']
        for kind in ['A', 'B', 'C', 'safe']:
            await t.ev(SETUP2, [kind, sp['X'], sp['Y']])
            m = await t.ev(PLAY)
            print('NATPLAY', tag, kind, J({'X': sp['X'], 'Y': sp['Y'], **m}), flush=True)
            if tag == 'left_stop' and kind in 'ABC':
                await t.ev(SETUP2, [kind, sp['X'], sp['Y']])
                await t.ev("(()=>{const an=window.__an; let k=0; while(!an.done && an.hitT===null && k++<1500) an.update(1/60);})()")
                await t.ev(HIDEUI)
                await t.ev("(()=>{const g=__game; g.camMode='free'; const o=window.__an.hit.other.obj.position, p=g.player.position; g.camera.position.set((o.x+p.x)/2+0.01, 4.5, (o.z+p.z)/2); g.camera.lookAt((o.x+p.x)/2, 0, (o.z+p.z)/2);})()")
                await t.shot(f'NAT_left_stop_{kind}_hit_top', 400)
                await t.ev("(()=>{const g=__game; g.camMode='chase'; g.updateCamera(1/60);})()")
                await t.shot(f'NAT_left_stop_{kind}_hit_game', 400)
    # (3) sweep
    for X in [1.0, 1.5, 2.6, 3.4]:
        for Y in [-7.5, -4, -0.4]:
            for kind in ['A', 'B', 'C', 'safe']:
                await t.ev(SETUP2, [kind, X, Y]); m = await t.ev(PLAY)
                print('SW', J({'X': X, 'Y': Y, 'kind': kind, **m}), flush=True)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()
if __name__ == "__main__": run(go)
