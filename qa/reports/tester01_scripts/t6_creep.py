# รอบ 6: ไถลข้าง (R-36/R-15) — คลานเข้าเส้น / ถอย / เดินหน้าเข้าที่ จากหลายจุดเริ่ม
#   (ก) ขับธรรมชาติจากจุดเริ่ม -172 (ชุดกรณีเดิมของ t5_nat) (ข) จอดตรงจุดต่างๆ แล้วให้เกมจัดการ (จุดของ dev01 + เพิ่ม)
#   วัดทุกเฟรม: มุมระหว่างทิศเคลื่อนกับแนวหัวรถ (ถอยนับตามแนวหัวรถเช่นกัน), เวลารวม, จบที่ question ไหม, หรี่จอ (>14 วิ หรือทางยาว), ระยะถึงรถ A/B/NPC, ขอบทาง (X), เสา
import sys
from t6lib import *
import t5_nat as N
CURB = r"""(() => { const g = __game; return {xl: g.L.ROAD_L, xr: g.L.MED_L}; })()"""
# ห่อ DRIVE: เก็บ X ต่ำสุด/สูงสุดระหว่าง creep/backup (ขอบทาง) + เวลาไถล > 15 องศา
TRACKX = r"""(() => { const g = __game; const S = window.__S; if (!S) return null; return S; })()"""
async def run_case(t, tag, la, lb, swY, swR, accelTo, brakeAt, seed, start, shots):
    await t.ev(N.SEED, seed); await t.ev(N.RESET, [start[1], start[0]])
    if start[2] is not None: await t.ev(f"(()=>{{const g=__game; g.v={start[2]}; return 1;}})()")
    await t.ev("__game.setRiderVisible(false)")
    # ติดตามเพิ่ม: X/Y ทุกเฟรมระหว่าง creep/backup -> ขอบทาง + เวลาไถล >15°
    await t.ev(r"""(() => { const g = __game; if (!window.__u6) { window.__u6 = window.__upd; } const u = window.__u6; window.__X6 = {minX: 99, maxX: -99, slip15: 0, slip30: 0, n: 0, py: null, px: null, ph: 0, worst: [], low: 9, lowAt: null, high: 9, highAt: null, maxSlip: 0, tBk: 0};
      window.__upd = (dt) => { const X = window.__X6; const s0 = g.state; const py = g.pos.Y, px = g.pos.X; u(dt); const s = g.state;
        if (s === 'creep' || s === 'backup') { X.n++; if (s === 'backup') X.tBk += dt; if (X.n % 4 === 0) { const h = window.__hobst(g.player, 2500); if (h.low !== null && h.low < X.low) { X.low = h.low; X.lowAt = [h.lowAt, h.lowH, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), s]; } if (h.high !== null && h.high < X.high) { X.high = h.high; X.highAt = [h.highAt, h.highH, +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), s]; } } X.minX = Math.min(X.minX, g.pos.X); X.maxX = Math.max(X.maxX, g.pos.X); const dx = (g.pos.X - px) / dt, dy = (g.pos.Y - py) / dt, sp = Math.hypot(dx, dy);
          if (sp > 0.05) { const h = g.heading; const sl = Math.acos(Math.min(1, Math.abs(-Math.sin(h) * dx + Math.cos(h) * dy) / sp)) * 57.3; if (sl > X.maxSlip) X.maxSlip = +sl.toFixed(1); if (sl > 15) { X.slip15 += dt; if (X.worst.length < 6) X.worst.push([s, +sl.toFixed(0), +g.pos.X.toFixed(2), +g.pos.Y.toFixed(2), +sp.toFixed(2)]); } if (sl > 30) X.slip30 += dt; } } }; return 1; })()""")
    i = 0; fadeinfo = None
    while True:
        r = await t.ev(N.DRIVE, [accelTo, brakeAt, la, lb, swY, swR, 20 if shots else 600])
        if r['repos'] and fadeinfo is None:
            fadeinfo = r['repos']
            await t.pg.wait_for_function("__game.state!=='repos'", timeout=20000)
            await t.ev("window.__S.done = true"); break
        if shots and r['state'] in ('backup', 'creep') and i < 4 and r['k'] % 60 < 20:
            await t.ev(N.TOP, [12]); await t.shot(f'BK_{tag}_{i}_top', 150); await t.ev(N.POV); i += 1
        if r['done'] or r['k'] >= 60 * 90: break
    S = await t.ev("(()=>{const S=window.__S; return {stopAt:S.stopAt, creep:S.creep||null, backup:S.backup||null, falls:S.falls, ob:S.ob||null, k:S.k};})()")
    X6 = await t.ev("window.__X6")
    st = await t.ev("[__game.state, __game.stopPos, +__game.pos.X.toFixed(2), +__game.pos.Y.toFixed(2)]")
    def pick(c):
        if not c: return None
        return {k: c.get(k) for k in ['X0', 'Y0', 'X1', 'Y1', 'dur', 'maxSlipDeg', 'slipFrames', 'maxBackSpeed', 'maxHeadRate', 'minGapA', 'minGapB', 'minGapNpc', 'minY']}
    out = {'tag': tag, 'end': st, 'repos': fadeinfo, 'creep': pick(S['creep']), 'backup': pick(S['backup']), 'slip15s': round(X6['slip15'], 2), 'slip30s': round(X6['slip30'], 2), 'worst': X6['worst'], 'maxSlipAll': X6['maxSlip'], 'backupT': round(X6['tBk'], 2), 'curbMin': X6['low'], 'curbAt': X6['lowAt'], 'tallMin': X6['high'], 'tallAt': X6['highAt'], 'minX': X6['minX'], 'maxX': X6['maxX'], 'ob': S['ob'], 'falls': S['falls'], 'totalT': round(S['k'] / 60, 2)}
    print('CASE', J(out), flush=True)
    # รอให้ป้ายคำถามของกรณีนี้จบ (timer 2.8 วิเวลาจริง) ก่อนเริ่มกรณีถัดไป ไม่ให้ timer ค้างไปเปิดหน้าเลือกกลางกรณีถัดไป
    if st[0] in ('drive', 'fallen'):
        print('STUCK', tag, J(st), 'score', await t.ev("__game.score"), flush=True)
        await t.ev("window.__upd = window.__u6"); return out
    await t.pg.wait_for_function("__game.state==='choose'", timeout=60000)
    if shots:
        await t.ev(N.TOP, [10]); await t.shot(f'END_{tag}_top', 200); await t.ev(N.POV)
    await t.ev("window.__upd = window.__u6")
    return out
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM); print('HMAP', J(await t.ev(HMAP)), flush=True)
    await t.ev("window.__obst = (o) => ({pole: 9, ring: 9, uPier: 9, sign: null})")
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    print('CURB', J(await t.ev(CURB)), flush=True)
    L = await t.ev("(()=>{const g=__game; return g.laneCenters(-12);})()"); lanes = {'FL': L[0], 'MID': L[1], 'RT': L[2]}
    cases = []
    for tag in ['FL_stop', 'MID_stop', 'RT_stop', 'MID_stopNear', 'FL_pass', 'MID_pass', 'RT_pass', 'FL_pass_brake', 'MID_pass_brake', 'FL_to_Bfront', 'FL_to_mid_pass']:
        la, lb, swY, swR, accelTo, brakeAt, seed, shots = N.CASES[tag]
        cases.append((tag, lanes.get(la, la), lanes.get(lb, lb), swY, swR, accelTo, brakeAt, seed, (lanes.get(la, la), -172, None), tag in ('MID_stop', 'FL_stop')))
    # จอดตรงจุด (X, Y, v เริ่ม) แล้วเบรกค้าง — จุดของ dev01 (/tmp/bk.py) + เพิ่ม
    for (X, Y) in [(-7, 3), (1, 8), (-3, -5), (3.4, 2), (-5, -2), (3.2, 0.5), (-2.5, -4), (-5.5, -9), (-1.5, -9), (2.5, -9), (3.4, -9), (-5.5, 8), (1, 6), (-1.5, -1), (2.5, 1), (0, -14)]:
        cases.append((f'P{X}_{Y}', X, X, 99, 0.0, -999, -999, 40, (X, Y, 1.0), (X, Y) in [(-3, -5), (3.4, 2), (-1.5, -9)]))
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    for c in cases:
        if only and c[0] not in only: continue
        await run_case(t, *c)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
run(go)
