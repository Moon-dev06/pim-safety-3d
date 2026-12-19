# รอบ 5: ขับเร็วเกินกำหนด (R-22) — จากจุดเริ่มจริง -172 ยึดกลางเลน (laneCenters) เร่งค้าง ไม่มีรถอื่น: ถึง 60 เมื่อไร เตือนอะไร + ภาพตอนเตือน (กันข้อความหายด้วย clearTimeout)
from t5lib import *
async def go(p):
    for vw, vh in [(1280, 720), (844, 390)]:
        t = T(p, '', vw, vh)
        if vw == 844: t.ctxopt = {'has_touch': True, 'is_mobile': True, 'device_scale_factor': 1}
        await t.open(); await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
        r = await t.ev(r"""(()=>{ const g = __game; g.resetLevel(); g.pos.Y = -172; g.pos.X = g.laneCenters(-172)[1]; g.heading = 0; g.syncPlayer(); g.startDrive(); const w = []; let t60 = null, vmax = 0, shotAt = null;
          for (let k = 0; k < 60 * 25; k++) { g.invuln = 99; g.npcs.forEach(n => { if (!n.actor) n.Y = 999; }); g.input.btn.accel = 1; const lc = g.laneCenters(g.pos.Y); const tx = lc[lc.length - 1] - 0.3; g.pos.X += Math.max(-0.03, Math.min(0.03, tx - g.pos.X)); g.heading *= 0.8; g.phi *= 0.8;
            window.__upd(1/60); const kmh = g.v * 3.6; vmax = Math.max(vmax, kmh); if (kmh >= 60 && t60 === null) t60 = +(k / 60).toFixed(2);
            const e = document.getElementById('warning'); if (!e.hidden && e.innerText && !w.find(x => x[0] === e.innerText)) w.push([e.innerText, +g.pos.Y.toFixed(0), +kmh.toFixed(0)]);
            if (kmh > 61 && !e.hidden && e.innerText.includes('เกิน')) { shotAt = [+g.pos.Y.toFixed(1), +kmh.toFixed(1), document.getElementById('speedVal').innerText]; clearTimeout(g.hud.warnTimer); break; }
            if (g.state !== 'drive' || g.pos.Y > -15) break; }
          g.input.btn.accel = 0; g.updateCamera(1/60); return {t60, vmax: +vmax.toFixed(1), warns: w, shotAt}; })()""")
        print('SPEED', vw, J(r), flush=True)
        await t.shot(f'S_overspeed{"_m" if vw == 844 else ""}', 300)
        await t.close()
run(go)
