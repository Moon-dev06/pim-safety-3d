# รอบ 6: R-36 เล่นจริง (ลูปเกมเดินเอง กดคีย์บอร์ดจริง) — เลยเส้น/หยุดไกล/หยุดเยื้องเลน แล้วดูการถอย/คลาน/เดินหน้าเข้าที่
#   สุ่มตัวอย่างทุก ~50 ms: ตำแหน่ง หัวรถ -> มุมระหว่างทิศเคลื่อนกับแนวหัวรถ, เวลาในสถานะ backup/creep, หรี่จอ, ระยะถึงขอบทาง/เสา (แผนที่ความสูง), ระยะถึงรถ A/B
#   ภาพ POV + มุมบนระหว่างถอย/คลาน, หน้าคำถาม, หน้าเลือก
import sys, math
from t6lib import *
SNAP = """(()=>{const g=__game; const f=document.getElementById('fadecut'); const h=(g.state==='backup'||g.state==='creep')? window.__hobst(g.player, 1500) : null;
  const ga=(g.state==='backup'||g.state==='creep')? window.__vgap(g.player, g.actors.carLeft):null, gb=(g.state==='backup'||g.state==='creep')? window.__vgap(g.player, g.actors.motoLeft):null;
  return {st:g.state, X:g.pos.X, Y:g.pos.Y, h:g.heading, v:g.v, fade: f? +getComputedStyle(f).opacity : null, bt: g.backupT||0, low: h? h.low:null, lowAt: h? h.lowAt:null, high: h? h.high:null, highAt: h? h.highAt:null, ga, gb, t: performance.now()/1000};})()"""
TOPON = "(()=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); const p=g.player.position; g.camera.position.set(p.x+0.01, 11, p.z-1.0); g.camera.lookAt(p.x, 0, p.z-1.0); g.camera.updateMatrixWorld(true); return 1;})()"
POVON = "(()=>{const g=__game; g.camMode='pov'; return 1;})()"
# X0 = เลนเริ่ม ; mode: pass = เร่งเลยเส้นแล้วปล่อย, stopAt:Y = เบรกเมื่อ Y > ค่า ; Xlane = เลี้ยวไปเลนนี้ช่วงท้าย
CASES = {'FL_pass': (-5.5, 'pass', None), 'MID_pass': (-1.5, 'pass', None), 'RT_pass': (2.5, 'pass', None), 'MID_far': (-1.5, -16, None),
         'FL_far': (-5.5, -16, None), 'RT_over2': (2.5, -1, None), 'MID_stopline': (-1.5, -3, None), 'RT_far': (2.5, -18, None)}
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM); print('HMAP', J(await t.ev(HMAP)), flush=True)
    await t.start(wait_drive=True)
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else list(CASES)
    for tag in only:
        X0, mode, _ = CASES[tag]
        await t.ev(f"(()=>{{const g=__game; g.resetLevel(); g.pos.Y=-60; g.pos.X={X0}; g.heading=0; g.v=8; g.syncPlayer(); g.startDrive(); g.invuln=99; return g.state;}})()")
        await t.pg.keyboard.down('ArrowUp')
        rows = []; prev = None; shots = 0; fadeShot = False; ent = {}
        for i in range(1400):
            s = await t.ev(SNAP)
            if s['st'] == 'drive': await t.ev(f"(()=>{{const g=__game; g.pos.X += Math.max(-0.05, Math.min(0.05, {X0}-g.pos.X)); g.phi*=0.8; g.invuln=99;}})()")
            if mode == 'pass' and s['st'] == 'drive' and s['Y'] > 3: await t.pg.keyboard.up('ArrowUp')
            if mode != 'pass' and s['st'] == 'drive' and s['Y'] > mode - 4:
                await t.pg.keyboard.up('ArrowUp')
                if s['Y'] > mode: await t.pg.keyboard.down('ArrowDown')
            if s['st'] != 'drive': await t.pg.keyboard.up('ArrowDown'); await t.pg.keyboard.up('ArrowUp')
            if s['st'] not in ent: ent[s['st']] = [round(s['t'], 2), round(s['X'], 2), round(s['Y'], 2)]
            if prev and s['st'] in ('backup', 'creep') and prev['st'] == s['st']:
                dx, dy = s['X'] - prev['X'], s['Y'] - prev['Y']; d = math.hypot(dx, dy); dt = s['t'] - prev['t']
                slip = None
                if d > 0.01:
                    hx, hy = -math.sin(s['h']), math.cos(s['h'])
                    slip = math.degrees(math.acos(min(1, abs(hx * dx + hy * dy) / d)))
                rows.append([round(s['t'], 2), s['st'], round(s['X'], 2), round(s['Y'], 2), round(math.degrees(s['h']), 1), round(s['v'] * 3.6, 1), None if slip is None else round(slip, 1), round(d / max(dt, 1e-3), 2), s['low'], s['high'], None if s['ga'] is None else round(s['ga'], 2), None if s['gb'] is None else round(s['gb'], 2), round(s['bt'], 1)])
            if s['st'] == 'repos' and not fadeShot:
                fadeShot = True; await t.ev("window.__norender=false"); await t.pg.wait_for_timeout(60)
                await t.pg.screenshot(path=f'{t01lib.IMG}/RL_{tag}_fade.png', timeout=180000); await t.ev("window.__norender=true"); print('FADE', tag, J(await t.ev(SNAP)), flush=True)
            if s['st'] in ('backup', 'creep') and i % 12 == 0 and shots < 4:
                await t.shot(f'RL_{tag}_{shots}_pov', 250)
                await t.ev(TOPON); await t.shot(f'RL_{tag}_{shots}_top', 250); await t.ev(POVON); shots += 1
            if s['st'] == 'choose':
                await t.pg.wait_for_timeout(300); await t.shot(f'RL_{tag}_choose', 300); break
            prev = s
            await t.pg.wait_for_timeout(40)
        await t.pg.keyboard.up('ArrowUp'); await t.pg.keyboard.up('ArrowDown')
        mv = [r for r in rows if r[6] is not None]
        big = [r for r in mv if r[6] > 15]
        summ = {'enter': ent, 'n': len(rows), 'maxSlip': max([r[6] for r in mv], default=None), 'slipOver15': len(big), 'slipOver15_rows': big[:8],
                'curbMin': min([r[8] for r in rows if r[8] is not None], default=None), 'tallMin': min([r[9] for r in rows if r[9] is not None], default=None),
                'gapA': min([r[10] for r in rows if r[10] is not None], default=None), 'gapB': min([r[11] for r in rows if r[11] is not None], default=None),
                'maxBackupT': max([r[12] for r in rows], default=0), 'end': await t.ev("[__game.state, __game.stopPos]")}
        print('REAL', tag, J(summ), flush=True)
        print('ROWS', tag, J(rows[::3][:120]), flush=True)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
run(go)
