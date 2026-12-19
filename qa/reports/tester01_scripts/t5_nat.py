# รอบ 5 (สำเนา t4_nat + วัดระยะถึงวงคันหินรอบเสากลางช่องกลับรถ/เสาป้ายทางม้าลาย v9 ทุกคันทุกเฟรม): (1) เล่นธรรมชาติจากจุดเริ่ม (-172) เลนซ้ายสุด/กลาง/ขวา หยุดก่อนเส้น + เลยเส้นด้วยความเร็ว -> ถอย / หรี่จอ (repos)
#   ติดตามทุกเฟรม: ระยะ vertex ถึง A/B/NPC, ไถลข้าง, ความเร็วถอย, อัตราหันหัว, จุดจบ, ความทึบ #fadecut
#   (2) หน้าเลือก: วง A/B/C มีรถของตัวเองอยู่ในวงไหม (สัดส่วน vertex ที่ฉายลงจอแล้วอยู่ในวงรีของปุ่ม) + ภาพ
#   (3) เล่น A/B/C/safe จากจุดหยุดจริง (4) sweep 12 ตำแหน่ง X 1.0/1.5/2.0 × Y -8/-7/-6/-5
import json, sys
from t5lib import *
def J(x): return json.dumps(x, ensure_ascii=False)
SEED = """((s)=>{ let a = s >>> 0; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; return 1; })"""
RESET = """(([y, x]) => { const g = __game; g.resetLevel(); g.pos.Y = y; g.pos.X = x; g.heading = 0; g.syncPlayer(); g.startDrive(); window.__S = null; return g.state; })"""
DRIVE = r"""(([accelTo, brakeAt, laneA, laneB, swY, swRate, chunk]) => { const g = __game; const P = g.player, A = g.actors.carLeft, B = g.actors.motoLeft;
  const S = window.__S || (window.__S = {k: 0, vmax: 0, vPass: null, py: g.pos.Y, px: g.pos.X, ph: g.heading, bk: [], stopAt: null, maxYdrive: -999, falls: 0});
  for (let c = 0; c < chunk && S.k < 60 * 90; c++, S.k++) { const k = S.k; const s0 = g.state;
    if (s0 === 'drive') { g.invuln = 0; g.input.btn.accel = g.pos.Y < accelTo ? 1 : 0; g.input.btn.brake = g.pos.Y > brakeAt ? 1 : 0; const hx = g.pos.Y > swY ? laneB : laneA; const r = g.pos.Y > swY ? swRate : 0.03; g.pos.X += Math.max(-r, Math.min(r, hx - g.pos.X)); g.phi *= 0.9; }
    else { g.input.btn.accel = 0; g.input.btn.brake = 0; }
    S.vmax = Math.max(S.vmax, g.v * 3.6); const yb = g.pos.Y; window.__upd(1/60); const s = g.state; if (S.vPass === null && yb < 0 && g.pos.Y >= 0) S.vPass = +(g.v * 3.6).toFixed(1);
    if (s0 !== 'fallen' && s === 'fallen') S.falls++; if (k % 6 === 0 && g.pos.Y > -12) { const r = window.__obst(P); const c = S.ob || (S.ob = {pole: 9, sign: 9, ring: 9, uPier: 9}); for (const kk of ['pole','ring','uPier']) if (r[kk] < c[kk]) { c[kk] = r[kk]; c[kk + 'At'] = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), s]; } if (r.sign !== null && r.sign < c.sign) c.sign = r.sign; }
    if (s === 'drive') S.maxYdrive = Math.max(S.maxYdrive, g.pos.Y);
    if (s === 'repos' && !S.repos) { S.repos = {t: +(k/60).toFixed(2), X: +g.pos.X.toFixed(2), Y: +g.pos.Y.toFixed(2), from: s0}; S.py = g.pos.Y; S.px = g.pos.X; break; }
    if (s === 'creep' || s === 'backup') { const r = S[s] || (S[s] = {t0: +(k/60).toFixed(2), X0: +g.pos.X.toFixed(2), Y0: +g.pos.Y.toFixed(2), path: s === 'backup' ? JSON.parse(JSON.stringify(g.backupPath)).map(w => [+w.X.toFixed(2), +w.Y.toFixed(2), w.back]) : null, maxSpeed: 0, maxBackSpeed: 0, maxSlipDeg: 0, slipFrames: 0, maxHeadDeg: 0, maxHeadRate: 0, minGapA: 1e9, minGapB: 1e9, minGapNpc: 1e9, minY: 99, n: 0, maxStep: 0, revDist: 0, fwdDist: 0});
      const dy = (g.pos.Y - S.py) * 60, dx = (g.pos.X - S.px) * 60, sp = Math.hypot(dx, dy); r.maxSpeed = Math.max(r.maxSpeed, +sp.toFixed(2)); r.maxStep = Math.max(r.maxStep, +(sp/60).toFixed(3));
      if (g.v < 0) { r.revDist += sp / 60; r.maxBackSpeed = Math.max(r.maxBackSpeed, +sp.toFixed(2)); } else r.fwdDist += sp / 60;
      r.maxHeadRate = Math.max(r.maxHeadRate, +Math.abs((g.heading - S.ph) * 60).toFixed(3));
      if (sp > 0.05) { const h = g.heading; const ax = -Math.sin(h), ay = Math.cos(h); const slip = Math.acos(Math.min(1, Math.abs(ax * dx + ay * dy) / sp)) * 57.3; if (slip > r.maxSlipDeg) { r.maxSlipDeg = +slip.toFixed(1); r.tSlip = +(k/60).toFixed(2); r.slipAt = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +sp.toFixed(2)]; } if (slip > 20) r.slipFrames++; }
      r.maxHeadDeg = Math.max(r.maxHeadDeg, +Math.abs(g.heading * 57.3).toFixed(1)); r.minY = Math.min(r.minY, +g.pos.Y.toFixed(2));
      if (k % 2 === 0) { const ga = window.__vgap(P, A), gb = window.__vgap(P, B); if (ga < r.minGapA) { r.minGapA = +ga.toFixed(3); r.atA = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2)]; } if (gb < r.minGapB) { r.minGapB = +gb.toFixed(3); r.atB = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2)]; }
        for (const n of g.npcs) { if (n.actor || !n.obj || Math.abs(n.Y - g.pos.Y) > 12) continue; const d = window.__vgap(P, n.obj); if (d < r.minGapNpc) { r.minGapNpc = +d.toFixed(3); r.npcAt = [+n.X.toFixed(2), +n.Y.toFixed(2)]; } } }
      if (k % 15 === 0) S.bk.push([+(k/60).toFixed(2), s, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(g.heading*57.3).toFixed(0), +(g.v*3.6).toFixed(1), document.getElementById('speedVal').innerText]);
      r.t1 = +(k/60).toFixed(2); r.X1 = +g.pos.X.toFixed(2); r.Y1 = +g.pos.Y.toFixed(2); r.dur = +(r.t1 - r.t0).toFixed(2); r.n++; }
    else if (s0 === 'drive' && S.stopAt === null && (s === 'backup' || s === 'creep' || s === 'question')) S.stopAt = [+g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +(k/60).toFixed(2), s];
    S.py = g.pos.Y; S.px = g.pos.X; S.ph = g.heading; if (s === 'question' || s === 'choose') { S.done = true; break; } }
  const out = {k: S.k, state: g.state, X: +g.pos.X.toFixed(2), Y: +g.pos.Y.toFixed(2), done: !!S.done, repos: S.repos || null};
  if (S.done) Object.assign(out, {stopPos: g.stopPos, vmax: +S.vmax.toFixed(1), vPassLine: S.vPass, maxYdrive: +S.maxYdrive.toFixed(2), stopAt: S.stopAt, creep: S.creep, backup: S.backup, falls: S.falls, ob: S.ob || null, bk: S.bk.slice(0, 80)});
  return out; })"""
FADE = "(()=>{const e=document.getElementById('fadecut'); return e? +getComputedStyle(e).opacity : null;})()"
# วง A/B/C: สัดส่วน vertex ของรถที่ฉายแล้วอยู่ในวงรีของปุ่ม, อยู่ในจอ, จุดกลางรถในวงไหม
CIRC = r"""(() => { const g = __game; const cam = g.camera; cam.updateMatrixWorld(true); const W = innerWidth, H = innerHeight; const out = {};
  const spots = [...document.querySelectorAll('#hotspots .hotspot')].map(e => { const r = e.getBoundingClientRect(); return {k: e.innerText.trim().slice(0, 1), x: r.x, y: r.y, w: r.width, h: r.height, br: getComputedStyle(e).borderRadius}; });
  for (const c of g.level.choices) { const sp = spots.find(s => s.k === c.key); const o = g.actors[c.actor]; if (!o) continue; const vs = window.__verts(o, 3000); let inE = 0, onS = 0, n = 0, cx = 0, cy = 0;
    for (const v of vs) { const p = v.clone().project(cam); if (p.z > 1) continue; n++; const sx = (p.x * 0.5 + 0.5) * W, sy = (-p.y * 0.5 + 0.5) * H; cx += sx; cy += sy;
      if (sx >= 0 && sx <= W && sy >= 0 && sy <= H) onS++;
      if (sp) { const ex = (sx - (sp.x + sp.w / 2)) / (sp.w / 2), ey = (sy - (sp.y + sp.h / 2)) / (sp.h / 2); if (ex * ex + ey * ey <= 1) inE++; } }
    cx /= Math.max(1, n); cy /= Math.max(1, n);
    let cIn = null; if (sp) { const ex = (cx - (sp.x + sp.w / 2)) / (sp.w / 2), ey = (cy - (sp.y + sp.h / 2)) / (sp.h / 2); cIn = ex * ex + ey * ey <= 1; }
    out[c.key] = {actor: c.actor, spot: sp ? [Math.round(sp.x), Math.round(sp.y), Math.round(sp.w), Math.round(sp.h)] : null, inCircle: n ? +(inE / n).toFixed(2) : 0, onScreen: n ? +(onS / n).toFixed(2) : 0, centerIn: cIn, center: [Math.round(cx), Math.round(cy)]}; }
  out.mirrors = g.vmMirrors ? g.vmMirrors.visible : 'none'; return out; })()"""
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
PLAY = r"""(() => { const g = __game, an = window.__an; const P = g.player; const nm = o => o === P ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || ['?'])[0];
  const ms = an.movers.map(m => m.obj); const other = an.hit ? an.hit.other.obj : null; const pairs = {}; let atHit = null, post = 1e9, k = 0, minYp = 9;
  const ob = {}; while (!an.done && k++ < 1500) { const h0 = an.hitT; an.update(1/60); if (k % 3 === 0) for (const o of ms) { const n = nm(o); const r = window.__obst(o); const c = ob[n] || (ob[n] = {ring: 9, uPier: 9, pole: 9, sign: 9, pier: 9, booth: 9, minY: 9}); for (const kk of ['ring','uPier','pole','pier','booth']) if (r[kk] < c[kk]) { c[kk] = r[kk]; if (kk === 'ring') c.ringT = +an.t.toFixed(2); } if (r.sign !== null && r.sign < c.sign) c.sign = r.sign; const my = window.__minY(o); if (my < c.minY) c.minY = +my.toFixed(3); }
    if (h0 === null && an.hitT !== null && other) atHit = +window.__vgap(P, other).toFixed(3);
    if (k % 3) continue;
    if (other && an.hitT !== null) post = Math.min(post, window.__vgap(P, other));
    for (let i = 0; i < ms.length; i++) for (let j = i + 1; j < ms.length; j++) { const key = nm(ms[i]) + '-' + nm(ms[j]); const d = window.__vgap(ms[i], ms[j]); if (!pairs[key] || d < pairs[key][0]) pairs[key] = [+d.toFixed(3), +an.t.toFixed(2), an.hitT !== null]; } }
  const oth = Object.entries(pairs).filter(([kk]) => !(other && (kk === 'player-' + nm(other) || kk === nm(other) + '-player')));
  return {hitT: an.hitT === null ? null : +an.hitT.toFixed(2), other: other ? nm(other) : null, atHit, postMin: post < 1e8 ? +post.toFixed(3) : null, dur: +an.t.toFixed(2),
    otherPairsMin: oth.length ? oth.reduce((a, b) => (b[1][0] < a[1][0] ? b : a)) : null, obst: ob}; })()"""
TOP = """(([h]) => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); const p = g.player.position; g.camera.position.set(p.x + 0.01, h, p.z - 1.5); g.camera.lookAt(p.x, 0, p.z - 1.5); })"""
POV = "(()=>{const g=__game; g.camMode='pov'; g.setRiderVisible(false); g.updateCamera(1/60);})()"
# tag: laneStart, laneB, swY, swRate, accelTo, brakeAt, seed, shots
CASES = {
  'FL_stop': ('FL', 'FL', 99, 0.03, -30, -12, 21, True), 'MID_stop': ('MID', 'MID', 99, 0.03, -30, -12, 22, True), 'RT_stop': ('MID', 'RT', -75, 0.03, -30, -12, 23, False),
  'MID_stopNear': ('MID', 'MID', 99, 0.03, -30, -6, 24, False), 'FL_stopFar': ('FL', 'FL', 99, 0.03, -40, -30, 25, False),
  'FL_pass': ('FL', 'FL', 99, 0.03, 5, 99, 26, True), 'FL_pass_brake': ('FL', 'FL', 99, 0.03, -30, -3, 27, False), 'MID_pass': ('MID', 'MID', 99, 0.03, 5, 99, 28, True),
  'MID_pass_brake': ('MID', 'MID', 99, 0.03, -30, -2, 29, False), 'RT_pass': ('MID', 'RT', -75, 0.03, 5, 99, 30, False), 'FL_to_mid_pass': ('FL', 'MID', -14, 0.06, 5, 99, 31, False),
  'FL_to_Bfront': ('FL', -0.3, -10, 0.07, -30, -3, 32, False), 'MID_pass_coast': ('MID', 'MID', 99, 0.03, -40, 99, 33, False)}

async def choose_check(t, tag, shots=True):
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000); await t.pg.wait_for_timeout(500)
    c = await t.ev(CIRC); print('CIRC', tag, J(c), flush=True)
    if shots: await t.shot(f'CH_{tag}', 200)
    return c

async def go(p):
    vw, vh = (844, 390) if 'mobile' in sys.argv else (1280, 720)
    t = await T(p, '', vw, vh).open()
    await t.ev(GEOM); await t.ev(VGEOM); await t.ev(OBST)
    await t.start(wait_drive=False); await t.ev(FREEZE)
    L = await t.ev("(()=>{const g=__game; return {lanes: g.laneCenters(-12), lanesStart: g.laneCenters(-172)};})()")
    print('LAYOUT', J(L), flush=True)
    lanes = {'FL': L['lanes'][0], 'MID': L['lanes'][1], 'RT': L['lanes'][2]}
    arg = [a for a in sys.argv[1:] if a != 'mobile']
    only = arg[0].split(',') if arg and arg[0] != 'all' else ['FL_pass', 'MID_pass', 'sweep', 'RT_stop', 'RT_pass', 'FL_pass_brake', 'MID_pass_brake', 'FL_to_Bfront', 'FL_to_mid_pass', 'MID_stopNear', 'FL_stopFar', 'MID_pass_coast', 'circ12']
    sfx = '_m' if vw == 844 else ''
    stops = {}
    for tag in [x for x in only if x in CASES]:
        la, lb, swY, swR, accelTo, brakeAt, seed, shots = CASES[tag]
        la = lanes.get(la, la); lb = lanes.get(lb, lb)
        await t.ev(SEED, seed); await t.ev(RESET, [-172, la])
        await t.ev("__game.setRiderVisible(false)")
        i = 0; fadeinfo = None
        while True:
            r = await t.ev(DRIVE, [accelTo, brakeAt, la, lb, swY, swR, 20 if shots else 600])
            st = r['state']
            if r['k'] % 600 < (20 if shots else 600): print('  dbg', tag, r['k'], st, r['X'], r['Y'], flush=True)
            if r['repos'] and fadeinfo is None:
                # หรี่จอ: วัดความทึบ + ภาพกลางหรี่ + ภาพหลังสว่าง
                ops = []
                for _ in range(8):
                    ops.append([await t.ev(FADE), await t.ev("__game.state"), await t.ev("[+__game.pos.X.toFixed(2), +__game.pos.Y.toFixed(2)]")])
                    await t.pg.wait_for_timeout(70)
                if shots: await t.shot(f'FD_{tag}{sfx}_after', 50)
                fadeinfo = {'at': r['repos'], 'samples': ops}
                print('FADE', tag, J(fadeinfo), flush=True)
                await t.pg.wait_for_function("__game.state!=='repos'", timeout=10000)
                await t.ev("window.__S.done = true")
                break
            if shots and st in ('backup', 'creep') and i < 6 and r['k'] % 120 < 20:
                await t.ev(POV); await t.shot(f'BK_{tag}{sfx}_{i}_pov', 120)
                await t.ev(TOP, [14]); await t.shot(f'BK_{tag}{sfx}_{i}_top', 200); await t.ev(POV); i += 1
            if r['done'] or r['k'] >= 60 * 90: break
        if fadeinfo:
            r = await t.ev("(()=>{const g=__game; return {state:g.state, stopPos:g.stopPos, X:+g.pos.X.toFixed(2), Y:+g.pos.Y.toFixed(2), S: {stopAt: window.__S.stopAt, vmax: +window.__S.vmax.toFixed(1), vPassLine: window.__S.vPass, maxYdrive: +window.__S.maxYdrive.toFixed(2), backup: window.__S.backup||null, falls: window.__S.falls, ob: window.__S.ob||null}};})()")
        print('NAT', tag, J(r), flush=True)
        if 'stopPos' not in r:
            await t.shot(f'NAT_{tag}{sfx}_end', 300); continue
        stops[tag] = r['stopPos']
        await choose_check(t, tag + sfx, shots)
        if shots:
            await t.ev(TOP, [10]); await t.shot(f'NAT_{tag}{sfx}_top', 300); await t.ev(POV)
        sp = r['stopPos']
        for kind in ['A', 'B', 'C', 'safe']:
            await t.ev(SETUP2, [kind, sp['X'], sp['Y']]); m = await t.ev(PLAY)
            print('NATPLAY', tag, kind, J({'X': round(sp['X'], 2), 'Y': round(sp['Y'], 2), **m}), flush=True)
    if 'circ12' in only:
        for X in [1.0, 1.5, 2.0]:
            for Y in [-8, -7, -6, -5]:
                await t.ev(RESET, [-30, X]); await t.ev(f"(()=>{{const g=__game; g.pos.X={X}; g.pos.Y={Y}; g.v=0; g.heading=0; g.syncPlayer(); g.beginQuestion(); return g.state;}})()")
                await choose_check(t, f'P{X}_{Y}{sfx}', Y == -5 or (X == 1.5 and Y == -7))
    if 'sweep' in only:
        for X in [1.0, 1.5, 2.0]:
            for Y in [-8, -7, -6, -5]:
                for kind in ['A', 'B', 'C', 'safe']:
                    await t.ev(SETUP2, [kind, X, Y]); m = await t.ev(PLAY)
                    print('SW', J({'X': X, 'Y': Y, 'kind': kind, **m}), flush=True)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c][:20], flush=True)
    await t.close()
if __name__ == "__main__": run(go)
