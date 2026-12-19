# tester03 r5 — เอฟเฟกต์ A+B: fov ตามความเร็ว, สั่น, เส้นความเร็ว, แสงเรืองไฟจราจร (มุมปกติ/หลังเสา/ถูกบัง), หมอกไกล
# ใช้: python3 s13_fx.py W H
from t03lib import *
W, H = int(sys.argv[1]), int(sys.argv[2]); MOB = W < 1000
D = f'{IMG}/fx_{W}'
LOG = open(f'/home/claude/pim-3d/qa/reports/tester03_scripts/log_r5_fx_{W}.jsonl', 'w')
def log(**k):
    LOG.write(json.dumps(k, ensure_ascii=False) + '\n'); LOG.flush()

CAMST = r"""(() => { const g = __game; const c = g.camera; const sl = document.getElementById('speedlines');
  return {v: +(g.v*3.6).toFixed(1), Y: +g.pos.Y.toFixed(2), fov: +c.fov.toFixed(2), rx: +(c.rotation.x*57.2958).toFixed(4), ry: +(c.rotation.y*57.2958).toFixed(4), rz: +(c.rotation.z*57.2958).toFixed(4),
    py: +c.position.y.toFixed(4), sl: sl ? getComputedStyle(sl).opacity : null, slz: sl ? getComputedStyle(sl).zIndex : null, mode: g.camMode}; })()"""

SIGS = r"""(() => { const g = __game; return g.signals.map(s => ({role: s.role, lamps: Object.fromEntries(Object.entries(s.lamps).map(([c, ls]) => [c, ls.map(l => { const p = l.getWorldPosition(new window.__THREE.Vector3()); return [+p.x.toFixed(2), +p.y.toFixed(2), +p.z.toFixed(2), !!(l.userData.glow && l.userData.glow.visible)]; })]))})); })()"""

async def go(p):
    t = T(p, query='startY=-160', vw=W, vh=H, mobile=MOB)
    await t.open(); await t.ev(NOLOOP); await t.ev(MULTI)
    # 1) เร่งเต็มที่ เก็บ fov/สั่น/เส้นความเร็ว ทุก 0.25 วิ + ภาพ HUD ที่ความเร็วต่างๆ
    shots = [0, 20, 33, 40, 50, 58]; si = 0
    for k in range(60):
        st = await t.ev(CAMST); log(ph='accel', k=k, **st)
        if si < len(shots) and st['v'] >= shots[si]:
            await gshot(t, f'{D}/spd_{int(st["v"]):02d}kmh.png'); si += 1
        await t.step(15, "(g)=>{ g.input.btn.accel = 1; g.heading=0; g.phi=0; g.pos.X=-2; }")
        if st['v'] > 61: break
    # ถือความเร็ว ~60: ภาพติดกัน 6 เฟรม (ดูการสั่นระหว่างเฟรม) + log ทุกเฟรม 120 เฟรม
    for k in range(120):
        await t.step(1, "(g)=>{ g.input.btn.accel = g.v*3.6 < 59 ? 1 : 0; g.heading=0; g.phi=0; g.pos.X=-2; }")
        st = await t.ev(CAMST); log(ph='hold60', k=k, **st)
        if k < 6:
            await gshot(t, f'{D}/hold60_f{k}.png')
    # เกินความเร็ว 64
    await t.step(120, "(g)=>{ g.input.btn.accel = 1; g.heading=0; g.phi=0; g.pos.X=-2; }")
    st = await t.ev(CAMST); log(ph='over', **st); await gshot(t, f'{D}/over_{int(st["v"])}kmh.png')
    # เบรกลง -> เส้นความเร็วต้องหาย
    for k in range(12):
        await t.step(15, "(g)=>{ g.input.btn.accel = 0; g.input.btn.brake = 1; g.heading=0; g.phi=0; g.pos.X=-2; }")
        st = await t.ev(CAMST); log(ph='brake', k=k, **st)
        if k in (3, 11): await gshot(t, f'{D}/brake_{int(st["v"]):02d}kmh.png')
    # 2) ไฟจราจร: ตำแหน่ง + สถานะเรือง
    sigs = await t.ev(SIGS); log(ph='sigs', sigs=sigs); print(json.dumps(sigs)[:1500], flush=True)
    # บังคับให้ทุกดวงที่ใช้ทดสอบติดสีแดง (ours, opp) เพื่อตรวจ glow
    await t.ev("(()=>{__game.setSignal('ours','red'); __game.setSignal('opp','green'); __game.setSignal('prev','amber'); return 1})()")
    sigs = await t.ev(SIGS)
    views, names = [], []
    for si, s in enumerate(sigs):
        lx, ly, lz = s['lamps']['red'][0][:3]
        V = [('front8', [lx, 1.6, lz + 8], [lx, ly, lz]),            # ทิศผู้ขับมอง (ด้านหน้าดวงไฟ)
             ('front30', [lx + 2, 1.6, lz + 30], [lx, ly, lz]),
             ('behind6', [lx + 0.5, 4.5, lz - 6], [lx, ly, lz]),     # หลังเสา มองย้อน -> ไม่ควรเห็นเรือง
             ('side5', [lx - 5, ly, lz], [lx, ly, lz]),
             ('above20', [lx, ly + 18, lz + 1], [lx, ly, lz]),       # บนสะพานมองลง (ถ้ามีพื้นสะพานบัง ต้องไม่เห็นเรือง)
             ('close2', [lx - 0.6, ly - 0.3, lz + 2], [lx, ly, lz])]
        for vn, pp, ll in V:
            views.append({'p': pp, 'l': ll, 'fov': 40, 'player': False}); names.append(f'{D}/glow/s{si}_{s["role"]}_{vn}.jpg')
    for i in range(0, len(views), 4):
        vv, nn = views[i:i + 4], names[i:i + 4]
        while len(vv) < 4: vv.append(vv[0]); nn.append(None)
        await multi(t, vv, 2, 2, nn)
    # ปิด glow แล้วถ่ายมุมเดียวกัน (เทียบว่าเห็นอะไรทะลุไหม)
    await t.ev("(()=>{for(const s of __game.signals) for(const c in s.lamps) s.lamps[c].forEach(l=>{ if(l.userData.glow){ l.userData._gv=l.userData.glow.visible; l.userData.glow.visible=false; } }); return 1})()")
    for i in range(0, len(views), 4):
        vv, nn = views[i:i + 4], [n.replace('/glow/', '/glow_off/') if n else None for n in names[i:i + 4]]
        while len(vv) < 4: vv.append(vv[0]); nn.append(None)
        await multi(t, vv, 2, 2, nn)
    await t.ev("(()=>{for(const s of __game.signals) for(const c in s.lamps) s.lamps[c].forEach(l=>{ if(l.userData.glow) l.userData.glow.visible=!!l.userData._gv; }); return 1})()")
    # 3) หมอก/ไกล: มองไปข้างหน้าจากจุดเริ่ม, มองย้อน, มุมสูงไกล 150 ม. (ปิด/เปิดหมอกเทียบ)
    FV = [('far_fwd_eye', [0, 1.6, 160], [0, 3, -200]), ('far_back_eye', [0, 1.6, 0], [0, 3, 300]),
          ('far_air150', [-40, 30, 150], [10, 0, -20]), ('far_side_left', [0, 1.6, 60], [-200, 5, 60])]
    vv = [{'p': a, 'l': b, 'fov': 60, 'player': False} for _, a, b in FV]
    await multi(t, vv, 2, 2, [f'{D}/fog/{n}_fogon.jpg' for n, _, _ in FV])
    fd = await t.ev("(()=>{const f=__game.scene.fog; const d=f.density; f.density=0; return [d, f.color.getHexString()]})()"); log(ph='fog', density=fd)
    await multi(t, vv, 2, 2, [f'{D}/fog/{n}_fogoff.jpg' for n, _, _ in FV])
    await t.ev(f"(()=>{{__game.scene.fog.density={fd[0]}; return 1}})()")
    print('errs', t.errs[:5]); await t.close()
run(go)
