# รอบ 5: คลิป A/B/C/safe จากจุดหยุดจริง — (1) กล้องคลิป C ใหม่ (chasePin): สัดส่วนรถเรา/รถ C ที่ถูกเสาบัง (ตัดเส้นสายตากับทรงกระบอกเสา) ทุก 0.25 วิ + ขนาดบนจอ + ภาพ
#   (2) วงคันหินรอบโคนเสากลางช่องกลับรถ: ระยะทุกคันทุก 3 เฟรม + ภาพมุมบน/มุมพื้นตอนที่ใกล้วงที่สุด (3) ภาพจังหวะชน A/B/C มุมเกม + มุมบน + มุมพื้น
import sys
from t5lib import *
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
OCC = r"""(() => { const g = __game; const cam = g.camera; cam.updateMatrixWorld(true); const W = innerWidth, H = innerHeight; const C = cam.position;
  const piers = [[7.6, 20.7, 0.95], [9.2, 34, 1.1], [9.2, -8, 1.1], [9.2, 52, 1.1]];
  const nm = o => o === g.player ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || ['?'])[0];
  const out = {t: +window.__an.t.toFixed(2), cam: [+C.x.toFixed(2), +(-C.z).toFixed(2), +C.y.toFixed(2)]};
  for (const o of window.__an.movers.map(m => m.obj)) { const vs = window.__verts(o, 3000); let n = 0, occ = 0, on = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let i = 0; i < vs.length; i += 6) { const v = vs[i]; const p = v.clone().project(cam); if (p.z > 1) continue; n++; const sx = (p.x * .5 + .5) * W, sy = (-p.y * .5 + .5) * H;
      if (sx >= 0 && sx <= W && sy >= 0 && sy <= H) { on++; x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); y0 = Math.min(y0, sy); y1 = Math.max(y1, sy); }
      const ax = C.x, ay = -C.z, az = C.y, bx = v.x, by = -v.z, bz = v.y; let blocked = false;
      for (const [cx, cy, r] of piers) { const dx = bx - ax, dy = by - ay; const L2 = dx * dx + dy * dy; let s = L2 > 0 ? ((cx - ax) * dx + (cy - ay) * dy) / L2 : 0; s = Math.max(0, Math.min(1, s));
        const qx = ax + s * dx - cx, qy = ay + s * dy - cy; const z = az + s * (bz - az); if (qx * qx + qy * qy < r * r && z < 7.5 && s < 0.98) { blocked = true; break; } }
      if (blocked) occ++; }
    out[nm(o)] = {occ: n ? +(occ / n).toFixed(2) : null, onScreen: n ? +(on / n).toFixed(2) : 0, box: on ? [Math.round(x0), Math.round(y0), Math.round(x1 - x0), Math.round(y1 - y0)] : null}; }
  return out; })()"""
STEPT = r"""((T) => { const an = window.__an; while (!an.done && an.t < T) an.update(1/60); for (let i = 0; i < 90; i++) __game.updateCamera(1/60); return +an.t.toFixed(2); })"""
# กล้องมุมบนเหนือเสากลาง / มุมพื้นมองวงคันหิน (เก็บ/คืนกล้องเกม)
CAMSET = r"""(([mode, tx, ty, h, ox, oy]) => { const g = __game; g.__cm = g.__cm || g.camMode; g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(tx + ox, h, -(ty + oy)); g.camera.lookAt(tx, mode === 'ground' ? 0.25 : 0, -ty); g.camera.updateMatrixWorld(true); return 1; })"""
CAMBACK = "(()=>{ const g = __game; g.camMode = 'chase'; return 1; })()"
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM); await t.ev(VGEOM); await t.ev(OBST)
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    stops = [(1.0, -5.0), (1.5, -6.5)] if 'all' in sys.argv else [(1.0, -5.0)]
    kinds = ['C', 'A', 'B', 'safe']
    for (X, Y) in stops:
        tag0 = f'X{X}_Y{Y}'
        for kind in kinds:
            await t.ev(SETUP2, [kind, X, Y])
            # ผ่านแรก: วัดทุก 0.25 วิ (บัง/ขนาด) + ระยะวงคันหินทุก 3 เฟรม หา hitT
            res = await t.ev(r"""(() => { const g = __game, an = window.__an; const P = g.player; const nm = o => o === P ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || ['?'])[0];
              const ms = an.movers.map(m => m.obj); const ob = {}; let k = 0;
              while (!an.done && k++ < 1500) { an.update(1/60); if (k % 3) continue; for (const o of ms) { const n = nm(o); const r = window.__obst(o); const c = ob[n] || (ob[n] = {ring: 9, uPier: 9, ringT: null, minY: 9, ringXY: null});
                if (r.ring < c.ring) { c.ring = r.ring; c.ringT = +an.t.toFixed(2); c.ringXY = [+o.position.x.toFixed(2), +(-o.position.z).toFixed(2)]; } if (r.uPier < c.uPier) c.uPier = r.uPier; const my = window.__minY(o); if (my < c.minY) c.minY = +my.toFixed(3); } }
              return {hitT: an.hitT === null ? null : +an.hitT.toFixed(2), dur: +an.t.toFixed(2), other: an.hit ? nm(an.hit.other.obj) : null, ob}; })()""")
            print('CLIP', tag0, kind, J(res), flush=True)
            hitT = res['hitT']
            await t.ev(SETUP2, [kind, X, Y])
            times = [x / 4 for x in range(0, int((res['dur']) * 4) + 1)]
            occ = []
            for T_ in times:
                await t.ev(STEPT, T_); occ.append(await t.ev(OCC))
            print('OCC', tag0, kind, J(occ), flush=True)
            # ภาพมุมเกม
            if kind == 'C': shotT = [2, 4, 5.5, 6.75] + ([hitT, hitT + 1.0] if hitT else [])
            elif kind == 'safe': shotT = [4, 8, 11]
            else: shotT = [hitT - 0.5, hitT, hitT + 1.0] if hitT else [5]
            if X != 1.0: shotT = [hitT] if hitT else shotT[:1]
            await t.ev(SETUP2, [kind, X, Y])
            for T_ in sorted(set(round(s, 2) for s in shotT)):
                await t.ev(STEPT, T_); o = await t.ev(OCC)
                await t.shot(f'C_{tag0}_{kind}_t{T_:.2f}', 300); print('SHOT', kind, T_, J(o), flush=True)
            # ภาพมุมบน + มุมพื้นตอนจังหวะชน (เฉพาะ X1.0) และตอนที่แต่ละคันใกล้วงคันหินที่สุด
            if X == 1.0 and hitT:
                await t.ev(SETUP2, [kind, X, Y]); await t.ev(STEPT, hitT)
                pp = await t.ev("[+__game.player.position.x.toFixed(2), +(-__game.player.position.z).toFixed(2)]")
                await t.ev(CAMSET, ['top', pp[0], pp[1], 9, 0.01, -0.5]); await t.shot(f'H_{kind}_top', 300)
                await t.ev(CAMSET, ['ground', pp[0], pp[1], 0.45, -4.5, -1.5]); await t.shot(f'H_{kind}_ground', 300)
                await t.ev(CAMBACK)
            for mv, c in res['ob'].items():
                if X == 1.0 and c['ring'] < 0.6 and c['ringT'] is not None:
                    await t.ev(SETUP2, [kind, X, Y]); await t.ev(STEPT, c['ringT'])
                    await t.ev(CAMSET, ['top', 7.6, 20.7, 7, 0.01, -0.3]); await t.shot(f'R_{kind}_{mv}_top', 300)
                    # มุมพื้น: กล้องอยู่ฝั่งตรงข้ามคันรถเทียบกับเสา หันเข้าหาจุดใกล้สุด
                    rx, ry = c['ringXY']; dx, dy = rx - 7.6, ry - 20.7; L = max(0.01, (dx * dx + dy * dy) ** 0.5)
                    ex, ey = 7.6 + dx / L * 1.18, 20.7 + dy / L * 1.18   # จุดบนขอบวงที่หันหาคันรถ
                    # วางกล้องด้านข้าง (ตั้งฉากกับแนวเสา-รถ) ระยะ 3.5 ม. สูง 0.35 ม.
                    await t.ev(CAMSET, ['ground', ex, ey, 0.35, -dy / L * 3.5, dx / L * 3.5]); await t.shot(f'R_{kind}_{mv}_ground', 300)
                    await t.ev(CAMBACK)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:20], flush=True)
    await t.close()
run(go)
