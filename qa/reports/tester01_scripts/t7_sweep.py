# รอบ 7: สำเนา t6_sweep.py (ฉาก v11c, รถ/คนขี่ใหม่) — เปลี่ยนเฉพาะ import เป็น t7lib
# รอบ 6 (ฉาก v10): (1) ทุกคลิป A/B/C/safe × 12 จุดหยุด + จุดหยุดจากการเล่นจริง: ทุกคัน (รถเรา/เก๋ง A/มอไซค์ B/รถ C/คันอื่นใน movers)
#   วัดทุก 3 เฟรมด้วยแผนที่ความสูงจริง (t6lib.HMAP): ระยะถึงคันหิน/เกาะ/ทางเท้า (ต่ำ) และเสา/ป้อม/พุ่ม (สูง) เฉพาะส่วนรถที่ต่ำกว่ายอดสิ่งกีดขวาง
#   (2) ชน 36/36 เวลาชน ระยะตอนชน หลังชน คู่อื่นไม่ซ้อน safe ไม่ชน + จุดต่ำสุด (จม)
#   (3) ภาพ ณ เฟรมที่ใกล้สิ่งกีดขวางที่สุดของแต่ละคัน (มุมบน + มุมพื้น)
import sys
from t7lib import *
import t5_nat as N
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
PLAY6 = r"""(() => { const g = __game, an = window.__an; const P = g.player; const nm = o => o === P ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || ['?'])[0];
  const ms = an.movers.map(m => m.obj); const other = an.hit ? an.hit.other.obj : null; const pairs = {}; let atHit = null, post = 1e9, k = 0; const ob = {};
  while (!an.done && k++ < 1500) { const h0 = an.hitT; an.update(1/60);
    if (h0 === null && an.hitT !== null && other) atHit = +window.__vgap(P, other).toFixed(3);
    if (k % 3) continue;
    for (const o of ms) { const n = nm(o); const r = window.__hobst(o, 2500); const c = ob[n] || (ob[n] = {low: 9, high: 9, minY: 9});
      if (r.low !== null && r.low < c.low) { c.low = r.low; c.lowT = +an.t.toFixed(2); c.lowAt = r.lowAt; c.lowH = r.lowH; c.lowV = r.lowV; }
      if (r.high !== null && r.high < c.high) { c.high = r.high; c.highT = +an.t.toFixed(2); c.highAt = r.highAt; c.highH = r.highH; c.highV = r.highV; }
      const my = window.__minY(o); if (my < c.minY) c.minY = +my.toFixed(3); }
    if (other && an.hitT !== null) post = Math.min(post, window.__vgap(P, other));
    for (let i = 0; i < ms.length; i++) for (let j = i + 1; j < ms.length; j++) { const key = nm(ms[i]) + '-' + nm(ms[j]); const d = window.__vgap(ms[i], ms[j]); if (!pairs[key] || d < pairs[key][0]) pairs[key] = [+d.toFixed(3), +an.t.toFixed(2), an.hitT !== null]; } }
  const oth = Object.entries(pairs).filter(([kk]) => !(other && (kk === 'player-' + nm(other) || kk === nm(other) + '-player')));
  return {hitT: an.hitT === null ? null : +an.hitT.toFixed(2), other: other ? nm(other) : null, atHit, postMin: post < 1e8 ? +post.toFixed(3) : null, dur: +an.t.toFixed(2), movers: ms.map(nm),
    otherPairsMin: oth.length ? oth.reduce((a, b) => (b[1][0] < a[1][0] ? b : a)) : null, obst: ob}; })()"""
STEPT = r"""((T) => { const an = window.__an; while (!an.done && an.t < T - 1e-6) an.update(1/60); return +an.t.toFixed(2); })"""
CAMTOP = r"""(([x, y, h]) => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(x + 0.01, h, -(y) + 0.01); g.camera.lookAt(x, 0, -y); g.camera.updateMatrixWorld(true); for (const id of ['hud','hotspots','ask','timer','caption','modal']) { const e = document.getElementById(id); if (e) e.style.visibility = 'hidden'; } return 1; })"""
CAMGND = r"""(([x, y, fx, fy]) => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(fx, 0.45, -fy); g.camera.lookAt(x, 0.25, -y); g.camera.updateMatrixWorld(true); return 1; })"""
UNHIDE = "(()=>{for (const id of ['hud','hotspots','ask','timer','caption','modal']) { const e = document.getElementById(id); if (e) e.style.visibility = ''; } return 1;})()"
def summarize(m):
    return {n: {'low': o['low'], 'lowAt': o.get('lowAt'), 'lowH': o.get('lowH'), 'lowT': o.get('lowT'), 'high': o['high'], 'highAt': o.get('highAt'), 'highH': o.get('highH'), 'highT': o.get('highT'), 'minY': o['minY']} for n, o in m['obst'].items()}
async def shots_for(t, kind, X, Y, m, tag):
    # ภาพ ณ เวลาที่แต่ละคันใกล้สิ่งกีดขวางที่สุด (ต่ำ/สูง)
    done = set()
    for n, o in m['obst'].items():
        for typ in ('low', 'high'):
            if o[typ] >= 1.5: continue
            T = o[typ + 'T']; at = o[typ + 'At']; v = o[typ + 'V']
            key = (n, typ)
            if key in done: continue
            done.add(key)
            await t.ev(SETUP2, [kind, X, Y]); await t.ev(STEPT, T)
            cx, cy = (at[0] + v[0]) / 2, (at[1] + v[1]) / 2
            await t.ev(CAMTOP, [cx, cy, 7.0]); await t.shot(f'OB_{tag}_{kind}_{n}_{typ}_top', 300)
            # มุมพื้น: มองจากด้านตรงข้ามสิ่งกีดขวาง ผ่านจุดที่ใกล้ที่สุด
            dx, dy = v[0] - at[0], v[1] - at[1]; L = max(0.05, (dx * dx + dy * dy) ** 0.5)
            fx, fy = v[0] + dx / L * 2.2 + 0.6, v[1] + dy / L * 2.2 + 0.6
            await t.ev(CAMGND, [at[0], at[1], fx, fy]); await t.shot(f'OB_{tag}_{kind}_{n}_{typ}_gnd', 300)
            await t.ev(UNHIDE)
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM); print('HMAP', J(await t.ev(HMAP)), flush=True)
    await t.ev("window.__obst = (o) => ({pole: 9, ring: 9, uPier: 9, sign: null})")
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    args = sys.argv[1:]
    mode = args[0] if args else 'sweep'
    if mode == 'sweep':
        for X in [1.0, 1.5, 2.0]:
            for Y in [-8, -7, -6, -5]:
                for kind in ['A', 'B', 'C', 'safe']:
                    await t.ev(SETUP2, [kind, X, Y]); m = await t.ev(PLAY6)
                    print('SW', J({'X': X, 'Y': Y, 'kind': kind, 'hitT': m['hitT'], 'other': m['other'], 'atHit': m['atHit'], 'postMin': m['postMin'], 'dur': m['dur'], 'movers': m['movers'], 'otherPairsMin': m['otherPairsMin'], 'obst': summarize(m)}), flush=True)
    elif mode == 'shots':
        for (X, Y) in [(1.0, -5), (2.0, -8)]:
            for kind in ['A', 'B', 'C', 'safe']:
                await t.ev(SETUP2, [kind, X, Y]); m = await t.ev(PLAY6)
                print('SH', J({'X': X, 'Y': Y, 'kind': kind, 'obst': summarize(m)}), flush=True)
                await shots_for(t, kind, X, Y, m, f'X{X}_Y{Y}')
    elif mode == 'nat':
        L = await t.ev("(()=>{const g=__game; return g.laneCenters(-12);})()"); lanes = {'FL': L[0], 'MID': L[1], 'RT': L[2]}
        for tag in ['FL_stop', 'MID_stop', 'RT_stop', 'MID_stopNear', 'FL_pass', 'MID_pass', 'RT_pass', 'FL_pass_brake', 'MID_pass_brake', 'FL_to_Bfront', 'FL_to_mid_pass']:
            la, lb, swY, swR, accelTo, brakeAt, seed, _ = N.CASES[tag]; la = lanes.get(la, la); lb = lanes.get(lb, lb)
            await t.ev(N.SEED, seed); await t.ev(N.RESET, [-172, la]); await t.ev("__game.setRiderVisible(false)")
            while True:
                r = await t.ev(N.DRIVE, [accelTo, brakeAt, la, lb, swY, swR, 600])
                if r['repos']:
                    await t.pg.wait_for_function("__game.state!=='repos'", timeout=20000); await t.ev("window.__S.done = true"); break
                if r['done'] or r['k'] >= 60 * 90: break
            await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
            sp = await t.ev("__game.stopPos"); print('STOP', tag, J(sp), flush=True)
            for kind in ['A', 'B', 'C', 'safe']:
                await t.ev(SETUP2, [kind, sp['X'], sp['Y']]); m = await t.ev(PLAY6)
                print('NATPLAY', tag, kind, J({'X': round(sp['X'], 2), 'Y': round(sp['Y'], 2), 'hitT': m['hitT'], 'atHit': m['atHit'], 'postMin': m['postMin'], 'otherPairsMin': m['otherPairsMin'], 'obst': summarize(m)}), flush=True)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
if __name__ == "__main__": run(go)
