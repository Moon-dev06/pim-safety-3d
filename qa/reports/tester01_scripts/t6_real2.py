# รอบ 6: R-36 เล่นจริง v2 — ลูปเกมเดินเวลาจริง (ไม่ freeze) ส่งปุ่มคีย์บอร์ดจริง (KeyboardEvent ↑/↓ ผ่าน window) จากตัวควบคุมในหน้า (rAF) ให้จังหวะเบรกตรง
#   แม้เครื่องช้า ; บันทึกทุกเฟรม: สถานะ ตำแหน่ง หัวรถ ความเร็ว -> มุมระหว่างทิศเคลื่อนกับแนวหัวรถ ; ทุก 10 เฟรมระหว่างถอย/คลาน: ระยะถึงขอบทาง/เสา (แผนที่ความสูง) และรถ A/B
import sys, math
from t6lib import *
CTRL = r"""(([X0, accelUntil, brakeAt]) => { const g = __game; const key = (k, down) => window.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', {key: k, code: k, bubbles: true}));
  const R = window.__RL = {rows: [], ev: [], done: false, t0: performance.now()}; let up = false, dn = false, n = 0, last = null;
  const tick = () => { if (R.done) { key('ArrowUp', false); key('ArrowDown', false); return; } n++; const s = g.state;
    if (s === 'drive') { g.invuln = 99; g.pos.X += Math.max(-0.05, Math.min(0.05, X0 - g.pos.X)); g.phi *= 0.8;
      const wantUp = g.pos.Y < accelUntil, wantDn = g.pos.Y > brakeAt;
      if (wantUp !== up) { key('ArrowUp', wantUp); up = wantUp; } if (wantDn !== dn) { key('ArrowDown', wantDn); dn = wantDn; } }
    else { if (up) { key('ArrowUp', false); up = false; } if (dn) { key('ArrowDown', false); dn = false; } }
    const tt = (performance.now() - R.t0) / 1000; const f = document.getElementById('fadecut');
    const row = [+tt.toFixed(3), s, +g.pos.X.toFixed(3), +g.pos.Y.toFixed(3), +(g.heading * 57.2958).toFixed(2), +(g.v * 3.6).toFixed(2), +(g.backupT || 0).toFixed(2), f ? +(+getComputedStyle(f).opacity).toFixed(2) : null];
    if ((s === 'backup' || s === 'creep') && n % 10 === 0) { const h = window.__hobst(g.player, 1500); row.push(h.low, h.lowAt, h.high, h.highAt, +window.__vgap(g.player, g.actors.carLeft).toFixed(3), +window.__vgap(g.player, g.actors.motoLeft).toFixed(3)); }
    if (!last || last[1] !== s) R.ev.push([row[0], s, row[2], row[3]]);
    if (s !== 'drive' || n % 6 === 0) R.rows.push(row); last = row;
    if (s === 'choose') R.done = true;
    requestAnimationFrame(tick); };
  requestAnimationFrame(tick); return 1; })"""
TOPON = "(()=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); const p=g.player.position; g.camera.position.set(p.x+0.01, 11, p.z-1.0); g.camera.lookAt(p.x, 0, p.z-1.0); g.camera.updateMatrixWorld(true); return 1;})()"
POVON = "(()=>{const g=__game; g.camMode='pov'; return 1;})()"
# X0 lane, accelUntil, brakeAt
CASES = {'MID_far': (-1.5, -45, -17), 'FL_far': (-5.5, -45, -17), 'RT_far': (2.5, -45, -18), 'MID_near': (-1.5, -40, -9), 'FL_near': (-5.5, -40, -9),
         'MID_over': (-1.5, -30, -3), 'RT_over': (2.5, -30, -2.5), 'FL_over': (-5.5, -30, -2.5), 'RT_left': (2.5, -30, -9)}
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM); print('HMAP', J(await t.ev(HMAP)), flush=True)
    await t.start(wait_drive=True)
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else list(CASES)
    for tag in only:
        X0, au, ba = CASES[tag]
        await t.ev(f"(()=>{{const g=__game; g.resetLevel(); g.pos.Y=-75; g.pos.X={X0}; g.heading=0; g.v=8; g.syncPlayer(); g.startDrive(); g.invuln=99; return g.state;}})()")
        await t.ev(CTRL, [X0, au, ba])
        shots = 0
        for i in range(600):
            st = await t.ev("[__game.state, window.__RL.done]")
            if st[1]: break
            if st[0] in ('backup', 'creep') and shots < 3:
                await t.shot(f'RL_{tag}_{shots}_pov', 100); await t.ev(TOPON); await t.shot(f'RL_{tag}_{shots}_top', 100); await t.ev(POVON); shots += 1
            await t.pg.wait_for_timeout(250)
        R = await t.ev("window.__RL")
        rows = R['rows']
        # มุมไถล: เทียบกับแถวก่อนหน้าที่สถานะเดียวกัน (backup/creep)
        slips = []; seg = []
        for a, b in zip(rows, rows[1:]):
            if b[1] in ('backup', 'creep') and a[1] == b[1]:
                dx, dy = b[2] - a[2], b[3] - a[3]; d = math.hypot(dx, dy); dt = b[0] - a[0]
                if d > 0.004:
                    h = math.radians(b[4]); sl = math.degrees(math.acos(min(1, abs(-math.sin(h) * dx + math.cos(h) * dy) / d)))
                    slips.append([b[0], b[1], b[2], b[3], b[4], round(sl, 1), round(d / max(dt, 1e-3), 2), round(dt, 3)])
        big = [s for s in slips if s[5] > 15]
        ext = [r for r in rows if len(r) > 8]
        summ = {'events': R['ev'], 'nMoveSamples': len(slips), 'maxSlip': max([s[5] for s in slips], default=None), 'slipOver15_n': len(big), 'slipOver15_time': round(sum(s[7] for s in big), 2), 'slipOver15': big[:10],
                'curbMin': min([r[8] for r in ext if r[8] is not None], default=None), 'curbAt': next((r[9] for r in sorted(ext, key=lambda r: 9 if r[8] is None else r[8])), None),
                'tallMin': min([r[10] for r in ext if r[10] is not None], default=None), 'gapA': min([r[12] for r in ext], default=None), 'gapB': min([r[13] for r in ext], default=None),
                'maxBackupT': max([r[6] for r in rows], default=0), 'fadeMax': max([r[7] or 0 for r in rows], default=0), 'end': await t.ev("[__game.state, __game.stopPos]")}
        print('REAL', tag, J(summ), flush=True)
        print('PATH', tag, J([[r[0], r[1], r[2], r[3], r[4], r[5]] for r in rows if r[1] in ('backup', 'creep')][::4][:150]), flush=True)
        await t.pg.wait_for_timeout(300); await t.shot(f'RL_{tag}_choose', 100)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
run(go)
