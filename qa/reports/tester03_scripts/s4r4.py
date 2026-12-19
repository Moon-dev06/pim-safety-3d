# tester03 r2 — เลยเส้นจากเลนซ้ายสุด (X -5.5) ด้วยความเร็วสูง แล้วดูการถอยกลับ (backup/creep) ทุก 0.25 วิ 4 มุม + วัด gap ทุกเฟรม
# ใช้: python3 s4_backupFL.py W H tag X
from t03lib import *
W, H, TAG, X0 = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
D = f'{IMG}/{TAG}'
LOG = open(f'/home/claude/pim-3d/qa/reports/tester03_scripts/log_r4_{TAG}.jsonl', 'w')
def log(**k): LOG.write(json.dumps(k, ensure_ascii=False) + '\n'); LOG.flush()
PAIRS = r"""(() => { const g = __game; const objs = [['player', g.player]];
  for (const [k, a] of Object.entries(g.actors)) if (a.visible) objs.push([k, a]);
  const out = []; for (let i = 0; i < objs.length; i++) for (let j = i + 1; j < objs.length; j++) {
    const a = objs[i][1], b = objs[j][1]; if (a.position.distanceTo(b.position) > 7) continue;
    out.push([objs[i][0], objs[j][0], +window.__vgap(a, b).toFixed(3)]); } return out; })()"""
HS = r"""(() => [...document.querySelectorAll('#hotspots > *, .hotspot, [class*=hotspot] > *')].map(e => { const r = e.getBoundingClientRect(); return [e.className, (e.innerText||'').trim().slice(0,3), Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height), getComputedStyle(e).display]; }))()"""
async def fade_capture(t):
    P0 = await t.ev("(()=>{const g=__game;return [g.pos.X,g.pos.Y,g.heading]})()")
    log(ph='fade_start', pos=P0)
    async def fshot(name, op):
        await t.ev(f"(()=>{{const e=document.getElementById('fadecut'); e.style.transition='none'; e.style.opacity='{op}'; return 1}})()")
        await gshot(t, f'{D}/fade/{name}.png')
    await fshot('0_before_op0', 0); await fshot('1_op0.5', 0.5); await fshot('2_op1', 1)
    n = await t.ev("window.__release(380)")
    log(ph='fade_jump', released=n, pos=await t.ev("(()=>{const g=__game;return [g.pos.X,g.pos.Y,g.heading,g.state]})()"))
    await fshot('3_after_jump_op1', 1); await fshot('4_after_jump_op0.5', 0.5)
    await t.ev("window.__release(120)")
    await fshot('5_after_op0', 0)
    await t.ev("(()=>{const e=document.getElementById('fadecut'); e.style.transition='opacity .35s'; return 1})()")

async def go(p):
    t = T(p, query='startY=-110', vw=W, vh=H, mobile=W < 1000)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    await t.ev(f"(()=>{{const g=__game; g.pos.X={X0}; g.heading=0; g.phi=0; g.syncPlayer(); return 1}})()")
    # ขับตรงเลนเดิม (ผู้เล่นคุมดี): ตรึง X/heading/phi ระหว่าง drive เร่งถึง ~40 กม./ชม. เบรกที่ Y -2 => เลยเส้น
    await gshot(t, f'{D}/ui_00_start.png')
    # เร่งเกิน 60 กม./ชม. (ดูข้อความเตือน) ช่วง Y -110..-40
    ctl = f"(g)=>{{ if(g.state==='drive'){{ g.pos.X={X0}; g.heading=0; g.phi=0; g.input.btn.accel=1; }} if (g.v*3.6>62) return false; }}"
    r = await t.ev(STEP, [60 * 20, ctl, None]); log(ph='os', r=r)
    await gshot(t, f'{D}/ui_01_overspeed.png')
    log(ph='os_ui', w=await t.ev("(()=>{const e=document.getElementById('warning');return e?[e.hidden,e.innerText,getComputedStyle(e).display]:null})()"))
    await t.ev("window.__release(1200)")
    # ขับต่อ ~40 กม./ชม. เบรกที่ Y -2 => เลยเส้น
    ctl = f"(g)=>{{ if(g.state==='drive'){{ g.pos.X={X0}; g.heading=0; g.phi=0; g.input.btn.accel=(g.v<11 && g.pos.Y<-6)?1:0; g.input.btn.brake=(g.v>11.5||g.pos.Y>-2)?1:0; }} }}"
    r = await t.ev(STEP, [60 * 20, ctl, ['backup', 'creep', 'question', 'repos']])
    log(ph='over', r=r)
    await t.ev("window.__release(1200)")
    k = 0
    while k < 200:
        st = await t.ev("__game.state")
        P = await t.ev("(()=>{const p=__game.player.position;return [p.x,p.y,p.z, __game.heading, __game.v]})()")
        tt = f'{k:03d}'
        await gshot(t, f'{D}/pov/{tt}_{st}.jpg', jpeg=True)
        await multi(t, [{'game': True},
                        {'p': [P[0] + 0.01, 5.2, P[2] - 1.0], 'l': [P[0], 0, P[2] - 1.1], 'fov': 95},
                        {'p': [P[0] - 1.6, 2.2, P[2] + 5.0], 'l': [P[0] + 0.3, 0.7, P[2] - 3], 'fov': 66},
                        {'p': [P[0] + 6.0, 0.45, P[2] - 1.0], 'l': [P[0] - 2, 0.4, P[2] - 1.0], 'fov': 70}], 2, 2,
                    [None, f'{D}/top/{tt}_{st}.jpg', f'{D}/chase/{tt}_{st}.jpg', f'{D}/low/{tt}_{st}.jpg'])
        pairs = await t.ev(PAIRS)
        spd = await t.ev("(()=>{const e=document.querySelector('#speed .v, #speed, .speed');return e?e.innerText:''})()")
        log(ph='b', k=k, st=st, X=round(P[0], 2), Y=round(-P[2], 2), hd=round(P[3] * 57.3, 1), v=round(P[4] * 3.6, 1), pairs=pairs, spd=spd)
        if st in ('question', 'choose') :
            break
        if st == 'repos':
            await fade_capture(t)
        else:
            await t.ev(STEP, [15, None, ['question', 'repos']])
        k += 1
    await t.pg.wait_for_timeout(600)
    await gshot(t, f'{D}/ui_question.png')
    log(ph='q', ui=await t.ev("(()=>{const e=document.getElementById('ask');return [e.hidden, e.innerText]})()"), pos=await t.ev("__game.pos"))
    await t.ev("window.__release(2800)")
    await t.pg.wait_for_function("__game.state==='choose'", timeout=30000)
    await t.ev("window.__rgame(0)"); await gshot(t, f'{D}/ui_choose_real.png')
    log(ph='stop', sp=await t.ev("__game.stopPos"), hs=await t.ev(HS))
    for X, Y in ((1.0, -5), (1.5, -5), (2.0, -5), (1.0, -6.5), (2.0, -6.5), (1.5, -8)):
        await t.ev(f"(()=>{{const g=__game; g.stopPos={{X:{X},Y:{Y}}}; g.resetToChoice(); g.updateHotspots(); return 1}})()")
        await t.ev("window.__rgame(0)")
        log(ph='hs', X=X, Y=Y, hs=await t.ev(HS))
        await gshot(t, f'{D}/hs_X{X}_Y{Y}.png')
    log(ph='end', errs=t.errs[:5]); LOG.close(); await t.close()
run(go)
