# รอบ 3: (1) ตรวจเสา/ป้อมในฉาก v8 (2) เล่นธรรมชาติจากจุดเริ่ม เลนซ้ายสุด/กลาง/ขวา หยุดก่อนเส้น + เลยเส้นด้วยความเร็ว แล้วถอย (ติดตามทุกเฟรม)
#        แล้วเล่น A/B/C/safe จากจุดหยุดจริง (3) sweep 12 ตำแหน่ง : เวลาชน, ระยะตอนชน, ซ้อนหลังชน, คู่อื่น, เสา/เสาใหม่/ป้อม
import json, sys
from t3lib import *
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
    if (k % 6 === 0) for (const o of ms) { const r = window.__obst(o); const n = nm(o); const c = obst[n] || {pier: 1e9, booth: 1e9, newPier: 1e9}; if (r.pier < c.pier) { c.pier = r.pier; c.pierY = r.pierY; c.tp = +an.t.toFixed(2); } if (r.newPier < c.newPier) { c.newPier = r.newPier; c.tn = +an.t.toFixed(2); } if (r.booth < c.booth) { c.booth = r.booth; c.tb = +an.t.toFixed(2); } obst[n] = c; } }
  const oth = Object.entries(pairs).filter(([kk]) => !(other && (kk === 'player-' + nm(other) || kk === nm(other) + '-player')));
  return {hitT: an.hitT === null ? null : +an.hitT.toFixed(2), other: other ? nm(other) : null, atHit, postMin: post < 1e8 ? +post.toFixed(3) : null, dur: +an.t.toFixed(2),
    otherPairsMin: oth.length ? oth.reduce((a, b) => (b[1][0] < a[1][0] ? b : a)) : null, obst}; })()"""
# ขับ: ไม่เลี้ยวจริง (ดัน X เข้าเลนเป้าหมาย ≤1.8 ม./วิ) เร่งถึง Y<accelTo เบรกเมื่อ Y>brakeAt ; เป้าหมายเลนเปลี่ยนเป็น laneB เมื่อ Y > -75
DRIVE = r"""(([accelTo, brakeAt, laneA, laneB, shotAt]) => { const g = __game; let k = 0; const tr = {}; let py = g.pos.Y, px = g.pos.X, vmax = 0, vPass = null; const bk = []; window.__bkShots = [];
  const P = g.player, A = g.actors.carLeft, B = g.actors.motoLeft;
  for (; k < 60 * 70; k++) { const s0 = g.state; if (s0 === 'drive') { g.invuln = 0; g.input.btn.accel = g.pos.Y < accelTo ? 1 : 0; g.input.btn.brake = g.pos.Y > brakeAt ? 1 : 0; const hx = g.pos.Y > -75 ? laneB : laneA; g.pos.X += Math.max(-0.03, Math.min(0.03, hx - g.pos.X)); g.phi *= 0.9; }
    else { g.input.btn.accel = 0; g.input.btn.brake = 0; }
    vmax = Math.max(vmax, g.v * 3.6); const yb = g.pos.Y; window.__upd(1/60); const s = g.state; if (vPass === null && yb < 0 && g.pos.Y >= 0) vPass = +(g.v * 3.6).toFixed(1);
    if (s === 'creep' || s === 'backup') { const r = tr[s] || (tr[s] = {t0: +(k/60).toFixed(2), X0: +g.pos.X.toFixed(2), Y0: +g.pos.Y.toFixed(2), path: s === 'backup' ? JSON.parse(JSON.stringify(g.backupPath)) : null, maxSpeed: 0, maxSlipDeg: 0, slipFrames: 0, maxHeadDeg: 0, minGapA: 1e9, minGapB: 1e9, minY: 99, n: 0, maxStep: 0});
      const dy = (g.pos.Y - py) * 60, dx = (g.pos.X - px) * 60, sp = Math.hypot(dx, dy); r.maxSpeed = Math.max(r.maxSpeed, +sp.toFixed(2)); r.maxStep = Math.max(r.maxStep, +(sp/60).toFixed(3));
      if (sp > 0.05) { const h = g.heading; const ax = -Math.sin(h), ay = Math.cos(h); const slip = Math.acos(Math.min(1, Math.abs(ax * dx + ay * dy) / sp)) * 57.3; r.maxSlipDeg = Math.max(r.maxSlipDeg, +slip.toFixed(1)); if (slip > 20) r.slipFrames++; }
      r.maxHeadDeg = Math.max(r.maxHeadDeg, +Math.abs(g.heading * 57.3).toFixed(1)); r.minY = Math.min(r.minY, +g.pos.Y.toFixed(2));
      if (k % 2 === 0) { const ga = window.__vgap(P, A), gb = window.__vgap(P, B); if (ga < r.minGapA) { r.minGapA = +ga.toFixed(3); r.tA = +(k/60).toFixed(2); r.atA = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2)]; r.Apos = [+A.position.x.toFixed(2), +(-A.position.z).toFixed(2)]; } if (gb < r.minGapB) { r.minGapB = +gb.toFixed(3); r.tB = +(k/60).toFixed(2); r.atB = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2)]; r.Bpos = [+B.position.x.toFixed(2), +(-B.position.z).toFixed(2)]; } }
      if (k % 15 === 0) bk.push([+(k/60).toFixed(2), s, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(g.heading*57.3).toFixed(0), +(g.v*3.6).toFixed(1), document.getElementById('speedVal') ? document.getElementById('speedVal').innerText : null]);
      r.t1 = +(k/60).toFixed(2); r.X1 = +g.pos.X.toFixed(2); r.Y1 = +g.pos.Y.toFixed(2); r.dur = +(r.t1 - r.t0).toFixed(2); r.n++; }
    py = g.pos.Y; px = g.pos.X; if (s === 'question' || s === 'choose') break; if (s === 'fallen') { tr.fell = (tr.fell || 0) + 1; }
    if (shotAt && s === 'backup' && tr.backup && tr.backup.n === shotAt) break; }
  return {k, t: +(k/60).toFixed(2), state: g.state, stopPos: g.stopPos, vmax: +vmax.toFixed(1), vPassLine: vPass, passed: g.passedLine, tr, bk, X: +g.pos.X.toFixed(2), Y: +g.pos.Y.toFixed(2)}; })"""
TOP = """(([h]) => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); const p = g.player.position; g.camera.position.set(p.x + 0.01, h, p.z - 1.5); g.camera.lookAt(p.x, 0, p.z - 1.5); })"""

async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM); await t.ev(OBST)
    await t.start(wait_drive=False); await t.ev(FREEZE)
    L = await t.ev("(()=>{const g=__game; return {L:g.L, lanes: g.laneCenters(-12), lanes80: g.laneCenters(-70), lanesStart: g.laneCenters(-172), start:{...g.pos}};})()")
    print('LAYOUT', J(L), flush=True)
    # (1) ตำแหน่งเสา/ป้อมจาก vertex ฉากจริง (ไม่ใช่รถ) สูง 0.5–2 ม.
    sc = await t.ev(r"""(()=>{const g=__game; const V=g.player.position.constructor; const skip=new Set(); const add=o=>o.traverse(c=>skip.add(c)); add(g.player); Object.values(g.actors).forEach(add);
      const C=[[9.2,-8],[9.2,34],[9.2,52],[7.6,20.7],[9.2,10]]; const res={}; for(const c of C) res[c.join(',')]={n:0, rmin:9, rmax:0, cx:0, cy:0};
      const booth={n:0,x0:99,x1:-99,y0:99,y1:-99};
      g.scene.updateMatrixWorld(true); g.scene.traverse(o=>{ if(!o.isMesh||skip.has(o)) return; const pa=o.geometry.attributes.position; if(!pa) return; const v=new V();
        for(let i=0;i<pa.count;i++){ v.fromBufferAttribute(pa,i).applyMatrix4(o.matrixWorld); if(v.y<0.5||v.y>2) continue; const X=v.x, Y=-v.z;
          for(const c of C){ const d=Math.hypot(X-c[0],Y-c[1]); if(d<1.6){ const r=res[c.join(',')]; r.n++; r.rmin=Math.min(r.rmin,d); r.rmax=Math.max(r.rmax,d); r.cx+=X; r.cy+=Y;} }
          if(X>3.5&&X<10.5&&Y>30&&Y<39 && Math.hypot(X-9.2,Y-34)>1.25){ booth.n++; booth.x0=Math.min(booth.x0,X); booth.x1=Math.max(booth.x1,X); booth.y0=Math.min(booth.y0,Y); booth.y1=Math.max(booth.y1,Y);} } });
      for(const k in res){ const r=res[k]; r.rmin=+r.rmin.toFixed(2); r.rmax=+r.rmax.toFixed(2); if(r.n){ r.cx=+(r.cx/r.n).toFixed(2); r.cy=+(r.cy/r.n).toFixed(2);} } for(const k of ['x0','x1','y0','y1']) booth[k]=+booth[k].toFixed(2); return {piers:res, boothBox:booth};})()""")
    print('SCENE-OBST', J(sc), flush=True)
    lanes = L['lanes']
    FL, MID, RT = lanes[0], lanes[1], lanes[2]
    nat = [  # tag, laneStart, laneAfter-75, accelTo, brakeAt
        ('farleft_stop', FL, FL, -30, -12), ('farleft_lateBrake', FL, FL, -30, -5), ('mid_stop', MID, MID, -30, -12), ('right_stop', MID, RT, -30, -12),
        ('farleft_pass', FL, FL, 5, 99), ('mid_pass', MID, MID, 5, 99), ('right_pass', MID, RT, 5, 99), ('farleft_pass_coast', FL, FL, -40, 99), ('mid_pass_coast', MID, MID, -40, 99)]
    only = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != 'all' else None
    for tag, la, lb, accelTo, brakeAt in nat:
        if only and tag not in only: continue
        await t.ev(RESET, [-172, la])
        r = await t.ev(DRIVE, [accelTo, brakeAt, la, lb, None])
        print('NAT', tag, J(r), flush=True)
        if tag in ('farleft_pass', 'mid_pass', 'farleft_stop'):
            # ภาพระหว่างถอย: เล่นซ้ำแล้วหยุดที่เฟรมต่างๆ ของ backup
            n = r['tr'].get('backup', {}).get('n', 0)
            for i, fr in enumerate([1, n // 4, n // 2, (3 * n) // 4, n - 2] if n > 8 else []):
                await t.ev(RESET, [-172, la])
                rr = await t.ev(DRIVE, [accelTo, brakeAt, la, lb, max(1, fr)])
                await t.ev("__game.updateCamera(1/60)"); await t.shot(f'BK_{tag}_{i}_pov', 250)
                await t.ev(TOP, [11]); await t.shot(f'BK_{tag}_{i}_top', 300)
                await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false);})()")
                print('BKSHOT', tag, i, fr, rr['X'], rr['Y'], rr['state'], flush=True)
            await t.ev(RESET, [-172, la]); r = await t.ev(DRIVE, [accelTo, brakeAt, la, lb, None])
            await t.pg.wait_for_function("__game.state==='choose'", timeout=90000)
            await t.ev(TOP, [9]); await t.shot(f'NAT_{tag}_topview_stop', 400)
            await t.ev("(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false);})()")
        sp = r['stopPos']
        for kind in ['A', 'B', 'C', 'safe']:
            await t.ev(SETUP2, [kind, sp['X'], sp['Y']])
            m = await t.ev(PLAY)
            print('NATPLAY', tag, kind, J({'X': round(sp['X'], 2), 'Y': round(sp['Y'], 2), **m}), flush=True)
            if tag == 'farleft_stop':
                await t.ev(SETUP2, [kind, sp['X'], sp['Y']])
                if kind in 'ABC':
                    await t.ev("(()=>{const an=window.__an; let k=0; while(!an.done && an.hitT===null && k++<1500) an.update(1/60);})()")
                    await t.ev(HIDEUI)
                    await t.ev("(()=>{const g=__game; g.camMode='free'; const o=window.__an.hit.other.obj.position, p=g.player.position; g.camera.position.set((o.x+p.x)/2+0.01, 4.5, (o.z+p.z)/2); g.camera.lookAt((o.x+p.x)/2, 0, (o.z+p.z)/2);})()")
                    await t.shot(f'NAT_farleft_stop_{kind}_hit_top', 400)
                    await t.ev("(()=>{const g=__game; g.camMode='chase'; for(let i=0;i<90;i++) g.updateCamera(1/60);})()")
                    await t.shot(f'NAT_farleft_stop_{kind}_hit_game', 400)
                # ภาพมุมบนเหนือเสาใหม่ ณ เวลาที่ใกล้เสาใหม่ที่สุด (ทุกคัน)
                near = min(m['obst'].items(), key=lambda kv: kv[1]['newPier'])
                await t.ev(SETUP2, [kind, sp['X'], sp['Y']])
                await t.ev("((T)=>{const an=window.__an; let k=0; while(!an.done && an.t<T && k++<1500) an.update(1/60);})", near[1]['tn'])
                await t.ev(HIDEUI)
                await t.ev("(()=>{const g=__game; g.camMode='free'; g.camera.position.set(6.6, 16, -24.5); g.camera.lookAt(6.6, 0, -24.6);})()")
                await t.shot(f'PIER_{kind}_near_{near[0]}', 400)
                await t.ev("(()=>{const g=__game; g.camMode='free'; g.camera.position.set(2.5, 2.2, -14); g.camera.lookAt(7.6, 0.8, -21.5);})()")
                await t.shot(f'PIER_{kind}_near_{near[0]}_low', 400)
    if not only or 'sweep' in only:
        for X in [1.0, 1.5, 2.6, 3.4]:
            for Y in [-7.5, -4, -0.4]:
                for kind in ['A', 'B', 'C', 'safe']:
                    await t.ev(SETUP2, [kind, X, Y]); m = await t.ev(PLAY)
                    print('SW', J({'X': X, 'Y': Y, 'kind': kind, **m}), flush=True)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()
if __name__ == "__main__": run(go)
