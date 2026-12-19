# รอบ 4: เล่นแบบเวลาจริง (ไม่ freeze, ลูปเกมเดินเอง) กดคีย์บอร์ดจริง — ตรวจหรี่จอ/ถอย/หน้าคำถาม/หน้าเลือก ตามเส้นทางจริงของเกม
# ปิดเรนเดอร์ระหว่างขับ (ให้ลูปเดิน 60 fps) เปิดเรนเดอร์เฉพาะตอนถ่ายภาพ
import json, sys, asyncio
from t5lib import *
def J(x): return json.dumps(x, ensure_ascii=False)
SNAP = """(()=>{const g=__game; const f=document.getElementById('fadecut'); const lm=document.getElementById('leanMeter');
  return {st:g.state, X:+g.pos.X.toFixed(2), Y:+g.pos.Y.toFixed(2), h:+(g.heading*57.3).toFixed(1), v:+(g.v*3.6).toFixed(1), sp:document.getElementById('speedVal').innerText,
    fade: f? +getComputedStyle(f).opacity : null, mirrors: g.vmMirrors? g.vmMirrors.visible : null, lean: lm? (lm.hidden || getComputedStyle(lm).display==='none' ? 'hidden':'shown') : null, t: performance.now()/1000};})()"""
CASES = {'FL_pass': (-5.5, 'pass'), 'MID_pass': (-1.5, 'pass'), 'FL_creep': (-5.5, 'stop'), 'RT_pass': (2.5, 'pass')}
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=True)
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else list(CASES)
    for tag in only:
        X0, mode = CASES[tag]
        await t.ev(f"(()=>{{const g=__game; g.resetLevel(); g.pos.Y=-60; g.pos.X={X0}; g.heading=0; g.v=8; g.syncPlayer(); g.startDrive(); g.invuln=99; return g.state;}})()")
        await t.pg.keyboard.down('ArrowUp')
        log = []; shots = 0; prev = None; fadeShot = False
        for i in range(900):
            s = await t.ev(SNAP)
            # ยึดเลน (ไม่ให้ไหลออกเลน) ระหว่างขับ — ตั้ง X ตรงๆ เฉพาะตอน drive
            if s['st'] == 'drive': await t.ev(f"(()=>{{const g=__game; g.pos.X += Math.max(-0.05, Math.min(0.05, {X0}-g.pos.X)); g.phi*=0.8; g.invuln=99;}})()")
            if mode == 'pass' and s['st'] == 'drive' and s['Y'] > 3: await t.pg.keyboard.up('ArrowUp')
            if mode == 'stop' and s['st'] == 'drive' and s['Y'] > -14:
                await t.pg.keyboard.up('ArrowUp'); await t.pg.keyboard.down('ArrowDown')
            if s['st'] != 'drive' and mode == 'stop': await t.pg.keyboard.up('ArrowDown')
            if s['st'] != (prev and prev['st']): log.append(s)
            if s['st'] == 'repos' and not fadeShot:
                fadeShot = True; await t.ev("window.__norender=false"); await t.pg.wait_for_timeout(60)
                await t.pg.screenshot(path=f'{t01lib.IMG}/RT_{tag}_fade.png', timeout=180000); log.append({'fadeShot': await t.ev(SNAP)}); await t.ev("window.__norender=true")
            if s['st'] in ('backup', 'creep') and i % 25 == 0 and shots < 4:
                await t.shot(f'RT_{tag}_{s["st"]}_{shots}', 400); shots += 1; log.append({'shot': await t.ev(SNAP)})
            if s['st'] == 'question' and not (prev and prev['st'] == 'question'):
                await t.shot(f'RT_{tag}_question', 400); log.append({'qshot': await t.ev(SNAP)})
            if s['st'] == 'choose':
                await t.pg.wait_for_timeout(300); await t.shot(f'RT_{tag}_choose', 400); log.append({'cshot': await t.ev(SNAP)}); break
            prev = s
            await t.pg.wait_for_timeout(50)
        await t.pg.keyboard.up('ArrowUp'); await t.pg.keyboard.up('ArrowDown')
        print('REAL', tag, J(log), flush=True)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c][:20], flush=True)
    await t.close()
run(go)
