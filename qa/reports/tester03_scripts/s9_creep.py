# tester03 r4 — หยุดไกลเส้น (Y -14) นอกช่วง X 1.0–2.0 -> state creep: ดูว่ารถไถลข้างหรือไม่ ทุก 0.25 วิ (บน/ไล่หลัง/POV)
from t03lib import *
W, H, TAG, X0 = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
D = f'{IMG}/{TAG}'
LOG = open(f'/home/claude/pim-3d/qa/reports/tester03_scripts/log_r5_{TAG}.jsonl', 'w')
def log(**k): LOG.write(json.dumps(k, ensure_ascii=False) + '\n'); LOG.flush()
async def go(p):
    t = T(p, query='startY=-40', vw=W, vh=H, mobile=W < 1000)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    await t.ev(f"(()=>{{const g=__game; g.pos.X={X0}; g.heading=0; g.phi=0; g.syncPlayer(); return 1}})()")
    ctl = f"(g)=>{{ if(g.state==='drive'){{ g.pos.X={X0}; g.heading=0; g.phi=0; g.input.btn.accel=(g.v<6 && g.pos.Y<-13)?1:0; g.input.btn.brake=g.pos.Y>-13?1:0; }} }}"
    r = await t.ev(STEP, [60 * 30, ctl, ['backup', 'creep', 'question', 'repos']]); log(ph='stop', r=r)
    k = 0
    while k < 120:
        st = await t.ev("__game.state")
        P = await t.ev("(()=>{const p=__game.player.position;return [p.x,p.y,p.z, __game.heading, __game.v]})()")
        tt = f'{k:03d}'
        await gshot(t, f'{D}/pov/{tt}_{st}.jpg', jpeg=True)
        await multi(t, [{'game': True},
                        {'p': [P[0] + 0.01, 6.5, P[2] - 1.0], 'l': [P[0], 0, P[2] - 1.1], 'fov': 80},
                        {'p': [P[0] - 1.6, 2.2, P[2] + 5.0], 'l': [P[0] + 0.3, 0.7, P[2] - 3], 'fov': 66},
                        {'p': [P[0] + 0.0, 1.0, P[2] + 6.0], 'l': [P[0], 0.6, P[2]], 'fov': 50}], 2, 2,
                    [None, f'{D}/top/{tt}_{st}.jpg', f'{D}/chase/{tt}_{st}.jpg', f'{D}/rear/{tt}_{st}.jpg'])
        log(ph='c', k=k, st=st, X=round(P[0], 3), Y=round(-P[2], 3), hd=round(P[3] * 57.3, 1), v=round(P[4] * 3.6, 1))
        if st in ('question', 'choose'): break
        if st == 'repos': await t.ev("window.__release(380)"); await t.ev("window.__release(120)")
        await t.ev(STEP, [15, None, ['question']]); k += 1
    log(ph='end', errs=t.errs[:5]); LOG.close(); await t.close()
run(go)
